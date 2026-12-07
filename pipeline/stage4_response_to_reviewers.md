# Response to Reviewers — Revision Round 1

Manuscript: "Which Signal Should LLM Inference Scale On?" (paper/main.tex)
Date: 2026-12-07. Format per item: Reviewer concern → Action → Change (with source file).
Every new number is labelled SIMULATED, EMULATED (kind) or MEASURED (T4) and traces to the file named.

## Summary of the main changes

1. **The trace finding is rescoped (REV-01, -05, -09).** We swept targets and the scale-down window on the 24 h replay, as the Devil's Advocate asked. Lower targets close the attainment gap. Running at 20 or 30 and kv-cal at 0.03 attain 0.996–1.000 at both peaks and both windows. They cost 1.19–1.99 times the static reference and change the replica count 173–1,849 times a day; ingress costs 0.84–0.94 times and changes 9–89 times (SIMULATED, `analysis/results/trace_variants_summary.txt`). The claim is now about cost and churn, not attainment. It is stated as a stability condition on signal elasticity, which the simulator's own curve satisfies (e > 2 at every target tested; `analysis/results/trace_mechanism_v2.txt`).
2. **The simulator is scoped to short prompts (REV-17).** A held-out long-prompt check fails from 4 req/s upward: goodput 3.84 simulated vs 2.54 measured at 4 req/s, and 6.24 vs 2.98 at 8 (`sim/results/calibration_check_v1.txt`). This is reported in §7 and in the Limitations.
3. **Emulated results are no longer called "measured" (REV-02).** We also say what each agreement between tiers validates (REV-04).
4. **Prefix caching was enabled in the T4 profile, contrary to the roadmap's premise.** The roadmap assumed 0% hits. The server logs show 11–69% hit rates between 2 and 16 req/s, because each rate level reused one arrival seed (`analysis/results/engine_config.txt`). This is disclosed in Methods. Saturated capacity was measured at 32 req/s, where hits were 0–2%, so the calibration anchor is unaffected. Latencies at 4–16 req/s are somewhat optimistic.

## P0

| Item | Action | Change |
|---|---|---|
| REV-01 trace reversal rescoped; hour-0 sentence | Done | §8 now opens with the policies "at the default targets" and gives miss counts: 0–676 per day at peak 20 (≤ 0.06%) and 3,338–3,910 at peak 40 (0.15–0.18%), all in hour 0. The cluster window is described as confirming the control loop and the churn, not the full-day attainment. |
| REV-02 measured → emulated | Done | Paper text, `slo_sensitivity.py`, `kind_vs_sim.py` and `followup_kind_vs_sim.py` relabelled; `slo_sensitivity_v2.txt` regenerated, with numbers identical to v1. |
| REV-03 KPA / TokenScale | Done | KPA concurrency = running + waiting, read per pod every 2 s; Knative's rps mode corresponds to ingress. TokenScale is described as token velocity against instance capacity. The claim that TokenScale "shares qps's lag" is removed; a token-rate signal is now described as closer to ingress. |
| REV-04 what agreement validates; static-1 lead | Done | §5: the kind–sim agreement validates the control-loop model, not the server model. The 2×T4 paragraph leads with static-1: 0.19 real vs 0.27 kind vs 0.30 sim. |
| REV-05 target sweep | Done (SIMULATED) | New Table (targets × 60/300 s windows × two peaks, 96 runs); `sim/trace_variants.py`. |
| REV-06 per-trial bound range | Done | Policy means 0.16–0.25 below the bound; individual trials 0.13–0.28; the bound holds in 35/35 trials; combined ≈ queue (`burst_bound_v2.txt`). |
| REV-07 KV-cap generality; engine configuration | Done (text) | Engine flags and the KV pool (324,704 tokens) are reported. The KV-cap claim is now conditional on pool size vs max_num_seqs × context. Sarathi-Serve is cited for chunked prefill. A bigger-KV model on a GPU was **not run**; it needs a GPU session. |
| REV-08 stationary mix | Done | The hourly mix of the trace is reported: context 1,511–1,802 tokens, output 93–115, r = −0.52 / −0.36 (`trace_mix.txt`). |
| REV-09 elasticity condition | Done | Linearized map slope 1 − e; cites Hellerstein et al. and Åström & Murray; T4 and simulator elasticities by target. |
| REV-10 startup vs signal | Done | "Startup caps every signal; within the cap, policies rank by detection lag (18–47 s)." Ready lag vs attainment: R² = 0.96. |

## P1

| Item | Action | Change |
|---|---|---|
| REV-11 non-simulated trace test | **Not run** | We pre-registered a kind test on a 30-min trough window (`pipeline/rev11_trough30_preregistration.md`), with simulator predictions in `sim/results/trough30_v1.csv`. It was not run in this round, to finish the paper. After REV-05, the full-day claim is about cost and churn. The existing trace30 kind replay already shows churn and about twice the pod-seconds on the cluster (EMULATED), which is the part of the claim the cluster can test; the full-day attainment remains SIMULATED and is labelled so. The pre-registration stays in the repo for a future run. |
| REV-12 title/abstract scope | Done | Subtitle "…for a Small Model on One GPU Type"; the abstract names Qwen2.5-1.5B, T4 and the 256-token median. |
| REV-13 tier labels | Done | Abstract and conclusion state which results are simulated. |
| REV-14 "closest prior comparison" | Softened | "the closest prior comparison … we found". No search protocol is claimed. |
| REV-15 contributions | Done | Reduced from 8 bullets to 4. |
| REV-16 300 s in trace table | Done | 300 s columns are in the new targets table. |
| REV-17 held-out check, multi-seed fit | Done | α 0.92–0.94 and γ 2.0–2.5 over five seeds; the held-out check fails (see summary). |
| REV-18 server-model sensitivity | Done (SIMULATED) | TPOT scale 0.80/1.12 (trace30) and a flat TPOT slope (24 h, peak 40). With the flat slope, running at 50 attains 0.999 at 0.82× the static cost: the result depends on batching cost. |
| REV-19 multiplicity | Done | Holm-adjusted p values in `paired_stats_v2.txt`; comparisons are framed as descriptive. Running vs kv-cal on the ramp (Holm p = 0.08) is now called tied. |
| REV-20 floor at peak 40 | Text only | The existing 24 h results already show floor2 below the trough need at peak 40. A larger floor was not run. |
| REV-21 thinning | Done | 10 s dispersion index: 19.0 for the full trace, 5.3–5.4 at peak 20 and 9.6–9.7 at peak 40. |
| REV-22 burst cost ratio | Done | Over a window of the schedule + 120 s: 1.69–1.84 (SIMULATED, `burst_cost_tail.txt`). |
| REV-23 deployed practice | Done | New paragraph on Ray Serve, Knative, AIBrix, WVA, GAIE, HeteroScale and TokenScale. |
| REV-24 time-varying lengths | **Not run** | The trace's lengths (mean context 1,631) lie in the regime where the held-out check shows the simulator is invalid, so a lengths replay would not be credible. REV-27 (target misestimation) covers the consequence for ingress instead. `sim/trace.py extract-lengths` and the lengths file are in the repo. |
| REV-25 2×T4 scope in abstract | Done | Abstract: "0.08–0.14 lower attainment, most of it already present for one static replica". |
| REV-26 signal vs controller | Partial (SIMULATED, trace30) | Scale-down rate limit (running 0.88 → 0.92 at 12–15% fewer pod-seconds) and a Knative-style rule (0.92–0.94). |
| REV-27 ingress misestimation | Done (SIMULATED, trace30) | Ingress targets 3.2 / 4.8 / 8 / 9.6 give 0.92 / 0.90 / 0.74 / 0.44. A running-150 alarm never fired. |
| REV-28 node cost; longer dead time | Partial | Node-seconds with k = 1 and k = 4 per node (ingress 0.79–1.00 of the static reference; low-target saturation 1.18–2.09). Startup 82 s at peak 40: change ≤ 0.024. Startups of 180 and 300 s were not run on the 24 h replay. |

## P2

| Item | Action | Change |
|---|---|---|
| REV-29 KPA rule | Done (SIMULATED) | Step load: 0.39–0.41 vs 0.31 running and 0.27 queue; trace30: 0.92–0.94. |
| REV-30 abstract numbers | Partial | The abstract was rewritten; it is still number-dense. |
| REV-31 small fixes | Done | "0.093"; α measurement window named; per-seed 2×T4 differences (`val_t4x2_paired.txt`); the repo path appears only in the Artifact section; the startup sentence names the running policy; tolerance is configurable per HPA. |
| REV-32 ready-lag regression | Done | R² = 0.96, slope −0.0055/s; lags quantized about 15 s apart (sync period). |
| REV-33 ingress client-side | Done | Stated, with deployable equivalents (GAIE, Knative rps). |
| REV-34 routing on the trace | Done (trace30 only) | Least-request routing gives 0.93 for both ingress and running. |
| REV-35 cold-start breakdown | Done | Engine init, model load (9–22 s), profiling, KV and graphs (18–48 s). |
| REV-36 draining pods | Done | On kind, pods are scraped up to 134 s after deletion (`draining_check.txt`). Simulated counting of draining pods changed no result by > 0.001. |
| REV-37 need vs capacity | Done | Under-provisioned share at 6.4 vs 7.85 req/s: running 50% vs 7%. |
| REV-38 DA presentation | Done | Counts replace "a handful"; the caption says replicas include draining pods; "about four signal families". |

## Not addressable without GPU time (author action)
- REV-04 / REV-11b/c: more real-replica runs on 2×T4 (Kaggle, `validation/RUNBOOK.md`).
- REV-07: a model with a larger KV footprint per token, to test whether the KV order reverses.
- A long-prompt recalibration of the simulator, which would make REV-24 meaningful.

## Points where we disagree with the roadmap
- The roadmap's premise of "prefix caching, 0% hits" was wrong (see summary item 4).
- R1's dissent on REV-11: we agree that a cluster test is the stronger evidence. We did not run it in this round and have not claimed that it was run.

## Stage 3' re-review and corrections (2026-12-07)

A fresh-context verifier that did not see this letter judged the revised paper against the roadmap (`pipeline/stage3prime_rereview_verdicts.md`). Result: **Minor Revision**. 22 items addressed, 14 partially, 1 not addressed (REV-30), 1 declined in text (REV-11). No must-fix item was left unaddressed and there were no critical issues.

The letter above marked REV-01, -04, -09, -10 and -31 "Done", but the verifier rated them partial: the body was fixed, the summary sections were not. They have now been corrected in `main.tex`:
- **REV-01:** the introduction labels the trace day simulated and the burst numbers emulated, and "GPU time" is defined as pod-seconds. It now reports the cluster-window result in which running beat ingress (0.91 vs 0.85, EMULATED).
- **REV-04:** the abstract says the tiers agree on the control loop, not the server. The stale "all three agree" sentence in §3.5 is rewritten.
- **REV-09:** the abstract, introduction and conclusion now say "grow more than twice as fast as load near their targets (elasticity above 2)" instead of "faster than load".
- **REV-10:** the conclusion no longer says cold start "matters more than the choice of signal". It now says shorter startup "raises burst attainment more than any signal or tuning we tried".
- **2×T4 wording:** "preserved the burst ranking" is replaced by "kept the reactive policies between one and two static replicas, with running and kv-cal swapped".
- **Spot-check errors:** TPOT 1.12 is 19% slower than 0.94, not 12%. The node-cost ranges are now given for both k=1 (1.43–3.06) and k=4 (1.18–2.09).
- **Other fixes:**
  - Table I lists eight policies, so "seven" is now "eight".
  - The under-provisioned fractions are labelled with their seed (1000).
  - The targets-table caption gives the per-seed spread (≤ 0.08).
  - The Limitations section now says that a 30-minute window ran on the cluster.
- **Still open:**
  - REV-30: the abstract is still number-dense.
  - REV-31: repository paths remain in running text, as source pointers.
  - A simulated trough-start window and its pre-registration (`sim/results/trough30_v1.csv`, `pipeline/rev11_trough30_preregistration.md`) are not in the paper because the cluster run is pending.
