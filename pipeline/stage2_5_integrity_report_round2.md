# Stage 2.5 Integrity Report, round 2 (re-verification after corrections)

- Draft: `paper/main.tex` and `paper/refs.bib` at commit 583a322 (2026-12-07)
- Verifier: integrity_verification_agent role, run inline (same model family as the drafting assistant; same-source risk applies). Cross-model check: off.
- Scope: every item on the round-1 correction list, plus the passages the corrections touched (new wording and new numbers).
- **Verdict: PASS.** 0 SERIOUS, 0 MEDIUM open. Failure-mode checklist: all CLEAR (Mode 6 moved from SUSPECTED to CLEAR).

## Round-1 items

| Item | Fix in draft | Re-check against source | Status |
|---|---|---|---|
| C-M3 / Mode 6 | "medians 256 and 128 tokens; realized means 303 and 150" (Methods); "median 1,024 … realized mean 1,052" (long prompts, table note); "median 256" (Limitations) | `profile_vllm.py:198` uses `lognormal(log(mu), 0.6)`. `data/results_run1`: prompt mean 303 / median 257, max_tokens mean 150 / median 125. `data/results_longctx_run1`, rate files, completed requests: mean 1,052 (1,053 if warmup is included), median 1,058 | RESOLVED |
| C-M1 | "37 to 70 times" | `trace_stab300_summary.txt`: 441/9=49, 461/9=51, 569/9=63, 1121/16=70, 1063/16=66, 589/16=37 | RESOLVED |
| C-M2 | Abstract: "within 0.05 in the main campaign and within 0.09 in all campaigns" | `kind_vs_sim.txt`: max abs diff 0.049 (ramp ttft). `followup_kind_vs_sim.txt`: max 0.093 (ramp running-floor2) | RESOLVED |
| B-M1 | Related Work and Trace section attribute late reaction, overshoot and oscillation to TTFT-based scaling; TBT named as the clearer signal | Round-1 Phase B reading of HeteroScale | RESOLVED |
| C-m1 | "0.14 at 300 s and 0.13 at 600 s" | Sweep values quoted in round 1 | RESOLVED |
| C-m2 | "about 9% on average" | 8.9–9.1% depending on sample set | RESOLVED |
| C-m3 | "fell by 35–71%" | 1546→441 (−71%), 1409→461 (−67%), 1031→569 (−45%), 2463→1121 (−54%), 2431→1063 (−56%), 901→589 (−35%) | RESOLVED |
| C-m4 | "raised attainment by at most 0.06 above the defaults" | Round-1 Phase C | RESOLVED |
| C-m5 | "up to 0.11 for the policies in Table tab:routing" | Round-1 Phase C | RESOLVED |
| C-m6 | See C-M3 | | RESOLVED |
| C-m7 | Spearman written to `analysis/results/kind_vs_sim.txt` (0.970 step, 0.970 ramp; n=8); source comment added in main.tex | Re-run of `analysis/kind_vs_sim.py` with `sweep_v2.csv` reproduces the saved table byte for byte | RESOLVED |
| C-m8 | "public vLLM emulator" (Abstract, Intro) | No usage claim remains | RESOLVED |
| GKE distortion | "notes that GPU utilization does not measure how much work the GPU does" | Round-1 Phase B | RESOLVED |
| Liu & Hu distortion | "a single small-scale run per controller" | Round-1 Phase B | RESOLVED |
| A-m1, A-m2 | Pages added: kwon2023vllm 611–626, fu2024serverlessllm 135–153, romero2021infaas 397–411 | Round-1 Phase A | RESOLVED |
| A-m3 | No change needed | v0.9.0 `configmap-saturation-scaling.yaml` and `docs/developer-guide/saturation-scaling-config.md`: kvCacheThreshold 0.80 and queueLengthThreshold 5 are "Shared by V1 and V2" as the per-replica saturation test; scaleUpThreshold 0.85 is a separate model-level V2 step. Old repository URL redirects | RESOLVED |
| N1 | Committed in a644d4c | | RESOLVED |
| N2 | Acknowledgment rewritten from the project record: user ran the Kaggle/Colab GPU runs; Claude wrote most code, ran the kind and simulator experiments, drafted most text and figures, and did the simulated review and integrity check. "Reviewed the code" removed as unverifiable | Project memory (2026-10-25 note), git history, Nov–Dec session logs | RESOLVED (user-approved) |

## New findings from round 2

- Provenance (no paper change): `kind_vs_sim.txt` and the sweep figures come from `sim/results/sweep_v2.csv`. The usage lines in `analysis/kind_vs_sim.py`, `analysis/plots.py` and `CLAUDE.md` said `sweep_v1`. Fixed to v2. Regenerating `fig_sweeps_{step,ramp,steady}.pdf` from v2 reproduces the committed figures (ignoring PDF timestamps); v1 cannot produce them.
- Token-length means are over completed requests: failed requests have no recorded prompt length. Bias is negligible (the medians match the generator).

## Still advisory (non-blocking, carried to Stage 3)

- Phase D originality coverage about 6% of paragraphs (target 30%).
- ADV-E5-1: "closest prior comparison is HeteroScale" has no documented systematic search.
- N4: Liu & Hu's hindsight-tuned static baseline result could be cited as agreement with the burst result.

## Failure-mode checklist (round 2)

| Mode | Outcome |
|---|---|
| 1 Implementation bug | CLEAR |
| 2 Hallucinated citation | CLEAR |
| 3 Hallucinated result | CLEAR |
| 4 Shortcut reliance | CLEAR (flag-only) |
| 5 Bug reframed as insight | CLEAR |
| 6 Methodology fabrication | CLEAR: workload description now matches `profile_vllm.py` and the raw data |
| 7 Frame-lock | CLEAR |
