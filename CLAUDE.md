# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Research preprint: which reactive Kubernetes autoscaling signal (queue depth, running requests, KV-cache usage, TTFT, QPS, combined) to use for vLLM inference. Plain Python scripts plus a LaTeX paper. There is no package, build system, test suite or linter.

The evidence comes from three tiers, and they must never be mixed up in prose or tables:

1. **Measured**: real vLLM on an NVIDIA T4 (Kaggle/Colab), single replica, rate sweep 1–32 rps. Produced by `profile_vllm.py` (see `KAGGLE_RUNBOOK.md`), stored in `data/results_run{1,2,3}/`. Provenance and known caveats are in `data/PROVENANCE.md`.
2. **Emulated cluster**: local kind cluster running `llm-d-inference-sim` (a vLLM emulator calibrated to the T4 data), Prometheus, and KEDA ScaledObjects. Raw trial logs go in `runs/`.
3. **Simulated**: discrete-event simulator `sim/autoscale_sim.py`, used for sweeps too slow to run on kind. Every simulator result must be labelled SIMULATED.

## Commands

Use the venv: `.venv/bin/python` (deps: `aiohttp numpy scipy matplotlib`).

```bash
# Cluster (kind + Prometheus/KEDA + emulator at 1 replica; arg = startup delay, default 73s)
cluster/01_create_cluster.sh && cluster/02_install_monitoring.sh && cluster/03_deploy_sim.sh [73s]

# Single-replica emulator validation against the T4 sweep
experiments/emulator_validation.sh runs/emuval_v2

# One kind trial / full campaign (campaign is resumable: it skips trials that have done.json)
python experiments/run_trial.py --policy queue --load step --trial 0 --out runs/main
python experiments/run_campaign.py --out runs/main [--trials 5]

# Simulator: single run, calibration, sweeps, follow-up studies
python sim/autoscale_sim.py --policy queue --load step [--startup 73 --scrape 15 ...]
python sim/calibrate.py
python sim/sweep.py --out sim/results/sweep_v2.csv [--workers 2] [--seeds 5]
python sim/followup.py --out sim/results/followup_v1.csv [--workers 8]
python sim/followup2.py --out sim/results/followup2_v1.csv     # ingress, floor, max_num_seqs studies

# Azure trace (raw CSV not in git; URL + SHA-256 in data/PROVENANCE.md)
python sim/trace.py extract 2024-05-13                          # -> data/traces/azure2024/conv_<day>.npy
python sim/trace.py arrivals 2024-05-13                         # 30-min window files for kind + sim
python sim/trace_study.py --out sim/results/trace_v1.csv --workers 2   # 24 h replay, resumable, heavy
python sim/trace30.py --out sim/results/trace30_v1.csv
python analysis/trace_summary.py > analysis/results/trace_summary.txt
python analysis/trace_mechanism.py > analysis/results/trace_mechanism.txt
python analysis/paired_stats.py                                 # -> analysis/results/paired_stats.txt
python analysis/followup2_summary.py > analysis/results/followup2_summary.txt

# Follow-up kind campaigns (ingress, floor, step12 2-replica, trace30)
experiments/run_followup_kind.sh
python analysis/followup_kind_vs_sim.py > analysis/results/followup_kind_vs_sim.txt
# Real 2xT4 validation and long-prompt profile: see validation/RUNBOOK.md (Kaggle)
python analysis/longctx_summary.py > analysis/results/longctx_summary.txt   # long-prompt T4 profile
python analysis/summarize_trials.py runs/val_t4x2_v1 --csv analysis/results/val_t4x2_v1.csv > analysis/results/val_t4x2_v1_summary.txt
python analysis/val_t4x2_compare.py > analysis/results/val_t4x2_compare.txt   # real 2xT4 vs kind vs sim, step12
python analysis/burst_bound.py > analysis/results/burst_bound_v2.txt   # signal-independent attainment bound, step load
# Revision round 1 (2026-12): sim checks and variants; analysis outputs are versioned
python sim/calibration_check.py > sim/results/calibration_check_v1.txt   # multi-seed fit + held-out long-prompt check
python sim/followup3.py --out sim/results/followup3_v1.csv               # trace30 variants (targets, tpot scale, sdrate, KPA, ...)
python sim/trace30.py --window trough30 --out sim/results/trough30_v1.csv
python sim/trace_variants.py --out sim/results/trace_variants_v1.csv --studies targets   # 24 h target sweep, heavy
python analysis/trace_variants_summary.py > analysis/results/trace_variants_summary.txt
python analysis/trace_mix.py > analysis/results/trace_mix.txt
python analysis/engine_config.py > analysis/results/engine_config.txt
python analysis/draining_check.py > analysis/results/draining_check.txt
python analysis/burst_cost_tail.py > analysis/results/burst_cost_tail.txt
python analysis/val_t4x2_paired.py > analysis/results/val_t4x2_paired.txt

# Analysis -> analysis/results/*.txt, paper tables and figures
python analysis/summarize_trials.py runs/main [--csv analysis/results/kind_trials.csv]
python analysis/kind_vs_sim.py analysis/results/kind_trials.csv sim/results/sweep_v2.csv
python analysis/plots.py --campaign runs/main --sweep sim/results/sweep_v2.csv
python analysis/fidelity_latex.py runs/emuval_v2/fidelity.csv > paper/fidelity_table.tex
python analysis/routing_latex.py sim/results/followup_v1.csv > paper/routing_table.tex

# Paper (tectonic is installed; pdflatex/latexmk are not)
cd paper && tectonic main.tex
```

## Architecture notes

- **Policies are defined twice and must stay in sync**: as KEDA ScaledObjects in `cluster/policies/*.yaml` (generated by `cluster/policies/generate.py`; rerun it after edits) and as `POLICIES` in `sim/autoscale_sim.py`. YAML placeholders `MAX_REPLICAS`, `STABILIZATION`, `QUEUE_T` are substituted by `experiments/run_trial.py` at apply time. Thresholds labelled "80% of measured capacity" are derived from T4 data at 6.4 req/s.
- **Load schedules** (`step`, `ramp`, `steady`, as `rate:duration` segments) are duplicated in `experiments/run_trial.py` and `sim/autoscale_sim.py` `LOADS`. `cluster/loadgen.py` takes the same segment syntax and reproduces `profile_vllm.py`'s request mix (lognormal 256/128 tokens, same seed).
- **Simulator calibration**: constants at the top of `sim/autoscale_sim.py` (`TPOT_TABLE`, `G`, `TPOT_SCALE`, prefill fit, `KV_TOKENS`) come from the T4 runs; `G` and `TPOT_SCALE` are fit by `sim/calibrate.py` (result in `sim/calibration_result.txt`). `PRESTOP` matches `cluster/vllm-sim.yaml`. `DEFAULT_CFG` holds the baseline knobs that `sweep.py` and `followup.py` vary one at a time.
- **Trial output layout**: `runs/main/<load>/<policy>/trial<k>/` with `requests.jsonl`, `pods.jsonl`, `prometheus.json`, `config.json`, `done.json`. The campaign snapshots the exact emulator and policy configs into `runs/main/config_snapshot/`.
- **Pod-seconds window**: kind trials are polled over schedule + 30 s, and the simulator summarizes over the same window so kind and sim numbers are comparable (`pod_seconds_tail120` adds the scale-down tail).
- **Known emulator/vLLM mismatch**: the emulator's TTFT metric excludes queueing time, but vLLM's (and the simulator's) includes it. This affects only the `ttft` policy on kind; see `data/PROVENANCE.md`.
- `paper/main.tex` `\input`s the generated `fidelity_table.tex` and `routing_table.tex`; figures live in `paper/figures/`. Numbers quoted in the paper should trace back to `analysis/results/*.txt`.

## Research integrity rules

- Report only real runs. Do not invent, smooth or extrapolate numbers. Label every number as measured (T4), emulated (kind) or simulated.
- Keep raw logs in `runs/` and `data/`, including failed runs (for example `runs/demo_queue_FAILED_fdlimit.jsonl`). When a config changes, create a new versioned directory (`emuval_v1` → `v2`, `sweep_v1` → `v2`) instead of overwriting the old one.
- `scripts/autopush.sh` commits and pushes `runs/main` periodically while a campaign runs.
