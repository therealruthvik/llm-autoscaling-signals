# Stage 3' Re-review: Verdicts on the Round-1 Revision Roadmap

## Judge record

- Judge: one model (Claude Opus 5.5), fresh context, a single verification seat.
- Persuasion-blind: `pipeline/stage4_response_to_reviewers.md` (the author's response letter) was **not** read. Verdicts rest only on `pipeline/stage3_revision_roadmap.md`, the revised `paper/main.tex` (1,209 lines, as of 2026-12-07) and the results files under `analysis/results/` and `sim/results/`.
- Procedure: I wrote the Phase 1 criteria from the roadmap's "Minimum remedy" and "Acceptance criteria" before reading main.tex. Phase 2 verdicts cite main.tex line numbers. I recomputed spot checks directly from the results files, including grouped means over `sim/results/followup3_v1.csv`.
- Verdict scale: ADDRESSED / PARTIALLY / NOT ADDRESSED / DECLINED-IN-TEXT. Because the letter was not read, an item whose minimum remedy is "explain in the response letter" can be judged only on what the manuscript says.

## Phase 1: acceptance criteria (written before reading main.tex)

| Item | Acceptance criterion |
|---|---|
| REV-01 | The abstract, the introduction (para 3), §8 and the conclusion label the full-day ranking SIMULATED. The kind 30-min window result (running 0.914 vs ingress 0.848, n=2; churn; about 2x pod-seconds) appears wherever the reversal is claimed. The abstract's "matches within 0.02" no longer reads as confirmation. The recommendation carries "(simulated)". The hour-0 sentence says that ingress misses fall in hour 0 (amortized, not avoided). |
| REV-02 | Every remaining "measured" refers to T4 or real-vLLM data. The SLO-sensitivity header is regenerated as a new versioned file labelled emulated. |
| REV-03 | KPA concurrency = running + waiting; KPA `rps` = ingress. TokenScale = offered input-token arrival rate / velocity, and the "shares qps's lag" prediction is removed. Ingress is positioned as the analogue. |
| REV-04 | The abstract says what each agreement validates (control loop, not server model; single-replica fidelity is in-sample). The 2xT4 gap leads with static-1 (0.189 vs 0.269/0.297). The "where all three agree" sentence is consistent with `val_t4x2_compare.txt`. The text notes that absolute attainment may be optimistic and that the direction of the error is unresolved. |
| REV-05 | A table shows trace outcomes for running and kv-cal at three or more targets, both windows (60/300 s), both peaks, with seed ranges, plus a trace30 repeat. The abstract and conclusion wording matches it (a cost/churn result if the gap closes). |
| REV-06 | The burst-bound sentence gives policy-mean gaps of 0.16–0.25 and per-trial gaps of 0.13–0.28, and qualifies the order (combined vs queue tie). It traces to a per-trial results file. |
| REV-07 | Limitations no longer claim that "cap before KV" is model-independent and state the KV-pool condition. Table II lists the KV pool, bytes per token, V1, chunked prefill, prefix caching, attention backend and CUDA-graph mode. The text clarifies that the emulator and simulator do not model preemption or prefix caching, and cites Sarathi-Serve. |
| REV-08 | §7/§8 and the recommendation state the i.i.d. stationary mix and the need to re-derive the target. The hourly mean and p90 of context and output trace to a results file. |
| REV-09 | §8 gives D(N) = ceil(N s(λ/N)/T), slope 1−e, and the e=1 / 1<e<2 / e>2 regimes, with e computed by the author from T4 data and with citations. The claim wording (abstract, intro, conclusion) matches the condition. |
| REV-10 | The abstract, intro and conclusion say that startup caps every signal and that policies rank by detection lag within the cap. Detection lag is reported per policy. "Whatever the signal" is fixed. The conclusion no longer sets within-signal tuning (≤0.06) against startup as if it were the between-signal choice. |
| REV-11 | A non-simulated result for the revised trace claim with a tier label, or (letter) an answer to R1 W1. Judged here on what the text concedes. |
| REV-12 | The abstract names Qwen2.5-1.5B and the 256-token prompts. Operator advice is scoped in the same sentence. The text says which results transfer. |
| REV-13 | "Pod-seconds (a proxy for GPU time)". Intro para 3 and the conclusion's cost numbers carry (emulated)/(simulated). |
| REV-14 | "The closest prior comparison we found". |
| REV-15 | 3–4 contribution bullets; the burst result is stated to confirm prior work. |
| REV-16 | 300 s results in a trace table, the window named in each caption, and a statement that the 300 s run omits ttft and the floors. |
| REV-17 | An out-of-sample (long-prompt) fidelity result labelled SIMULATED vs MEASURED, and multi-seed calibration. |
| REV-18 | Trace30 and a 4–6 h segment rerun at a TPOT_SCALE fitted to 16 rps; the text says whether the gap survives; the §3.5 knee statement is qualified. |
| REV-19 | Comparisons declared descriptive or Holm-adjusted; "running beats kv-cal" softened; Wilcoxon floor 0.0625; n=2 / n=3 results given per seed; "best reactive" qualified. |
| REV-20 | A count of the syncs at which the floor binds at peak 40, the "never binding" claim corrected, and per-seed ranges in Table IV. |
| REV-21 | "Keeps the diurnal and minute-scale rate shape"; excess dispersion scaled by p. |
| REV-22 | The +30 s ratio is called a lower bound, with the simulated +120 s ratio beside it. |
| REV-23 | A paragraph that maps policies to Ray Serve, Knative, AIBrix, the llm-d WVA, HeteroScale and TokenScale; engages AIBrix; adds references. |
| REV-24 | A trace replay with time-varying lengths, if the hourly mix varies meaningfully. |
| REV-25 | The abstract says "scripted HPA, three seeds, running/kv-cal swapped, ≤2 replicas", and that the test checks scale-up ordering, not overshoot or oscillation. |
| REV-26 | A scale-down rate limit tested on trace30 (and on 24 h if the picture changes); the abstract scoped to "default scale-down behavior". |
| REV-27 | Ingress with the target misset by ±25% and ±50% on trace30 and on the 24 h replay. |
| REV-28 | A node-level cost post-process, and one sentence per effect (node, dead time) giving its direction. |
| REV-29 | (P2) A KPA-rule policy on the step load and the 24 h trace, 3 seeds. |
| REV-30 | (P2) The abstract opens with the regime answer and keeps about five numbers. |
| REV-31 | (P2) "0.093"; the α window named; per-seed 2xT4 diffs; repo paths out of running text; the stab300 source comment; the policy named in the startup sentence; tolerance per HPA. |
| REV-32 | (P2) Ready-lag regression (R²) and quantization (85/100/115 s). |
| REV-33 | (P2) The ingress counter is client-side; deployable equivalents named. |
| REV-34 | (P2) GIE/llm-d routing cited; optional least-request on trace30. |
| REV-35 | (P2) Cold-start time breakdown. |
| REV-36 | (P2) Draining-pod series checked, and simulated or documented. |
| REV-37 | (P2) Under-provisioned fraction against λ/7.85 as well as λ/6.4. |
| REV-38 | (P2) "All but a handful" replaced; Table IV caption notes draining pods; the four signal families noted. |

## Phase 2: verdict table

| Item | Pri | Verdict | Evidence (main.tex lines) / note |
|---|---|---|---|
| REV-01 | P0 | **PARTIALLY** | Done: the abstract labels the replay "simulated" (34) and says "The full-day result is simulated" (42–43). The "within 0.02" sentence is gone from the abstract. §8 reports the kind window with running 0.91 vs ingress 0.85, per-seed −0.059/−0.073, 42 vs 22 changes, and about 2x pod-seconds, and says it "does not test the full-day attainment difference, which is simulated only" (1069–1081). The hour-0 sentence is corrected: ingress misses come "all in the first hour, while the first added replicas started from the midnight minimum of one" (952–954), which matches `trace_variants_summary.txt`. The recommendation sits in the "(simulated)" paragraph (1174–1187). Missing: intro para 3 states the trace result ("On a day of production traffic … reactive scaling does save GPU time … 1.2–2.0 times the static cost and with hundreds to thousands of replica changes", 88–93) with **no simulated label**. The kind-window result (running out-attained ingress on the cluster) does not appear in the abstract, the intro or the conclusion. The revised claim is now framed as cost and churn, which softens this. |
| REV-02 | P0 | ADDRESSED | All `measured` hits (22, 98, 237–279, 308–313, 349–366, 379, 412, 727–736, 892, 951, 1006–1020, 1102, 1138) refer to T4/real-vLLM data or are the verb "measured against". The five listed sites now say "emulated" (e.g., 540, 557, 847). `slo_sensitivity_v2.txt` has the header "EMULATED (kind campaign)", and the source comment at 700 says "(emulated)". |
| REV-03 | P0 | ADDRESSED | KPA: "in-flight requests per replica, that is running plus waiting" and "requests per second, which corresponds to our ingress policy" (156–161). The KPA rule is now simulated (742–752, 1026–1027). TokenScale: "token rates measured against each instance's token capacity" (151–154). §9 says that "A rate of arriving tokens is a measure of offered work, closer to our ingress policy than to qps" (1120–1124). The "share qps's lag" prediction is gone. Small residue: §2 (151) does not say *input-token arrival* rate explicitly, and 191–192 groups TokenScale under "throughput or token rates". |
| REV-04 | P0 | **PARTIALLY** | Done: §5 says that kind–sim agreement "validates the control-loop model, not the server model" and that single-replica fidelity "is in-sample" (565–572). The conclusion repeats this (1157–1159). The 2xT4 paragraph leads with static-1, 0.19 vs 0.27 vs 0.30 (603–609), and adds that "Absolute attainment … may therefore be optimistic" (608–609). The error is bracketed in both directions (1015–1019). Missing: (a) the abstract does not say which component the 0.05/0.093 agreement validates (25–27), although it does mention the held-out long-prompt failure (43–44). (b) The §3.5 sentence "Policy comparisons at our workload peaks … operate in the overloaded regime, where all three agree" (375–377) is **unchanged** and sits uneasily with static-1 at 0.189 real vs 0.27/0.30. (c) "Direction of error unresolved" is implied by the bracket but never stated. |
| REV-05 | P0 | ADDRESSED | Table V (924–947) gives running 20/30/50/70 and kv-cal 0.03/0.06/0.1 at peaks 20/40 and 60/300 s windows, with ingress as reference, 3 seeds. Trace30 is repeated (1059–1063). Claims are rewritten as a cost and churn result (963–976, abstract 37–41, conclusion 1177–1180). Minor: the table has no seed ranges, although they are in `trace_variants_summary.txt`. |
| REV-06 | P0 | ADDRESSED | "0.16–0.25 below the bound in the policy means and 0.13–0.28 below it in individual trials; the bound holds in all 35 trials … combined and queue, 0.02 apart, are effectively tied" (540–543). Traces to `burst_bound_v2.txt`. |
| REV-07 | P0 | ADDRESSED | Limitations state the condition: "KV pool holds more tokens than max_num_seqs times the typical in-flight context (here 324,704 … against … 116,000)" and "can reverse the order" (1088–1097). The Table II footnote gives the V1 engine, chunked prefill, prefix caching, TRITON_ATTN, FULL_AND_PIECEWISE, fp16 KV, 324,704 tokens, 8.67 GiB and about 28.7 kB/token (401–406). `max_num_batched_tokens` is honestly reported as not printed. Prefix-cache hits are reported (they were not 0%, which is better than the roadmap assumed) (246–254). "Neither the emulator nor the simulator models preemption, prefix caching or chunked prefill" plus a Sarathi citation (1107–1112). |
| REV-08 | P0 | ADDRESSED | i.i.d. mix, "proportional to the work offered by construction", and the hourly mean context 1,511–1,802, output 93–115, r = −0.52/−0.36 (872–880). The misset target study follows (1034–1042). The recommendation says "with a target re-derived when the mix changes" (1185–1186). The numbers trace to `trace_mix.txt` (p90 is in the file but not quoted, which is acceptable). |
| REV-09 | P0 | **PARTIALLY** | The paragraph is present and correct (982–1009): D(N), slope 1−e, the three regimes, citations Hellerstein 2004 and Åström & Murray 2008 (both in refs.bib), T4 e = 1.2/1.4/2.2 from `trace_mechanism_v2.txt`, the simulator's local e of 2.1–4.3 and the headroom explanation. Missing: the headline wording does not match the condition. The abstract (37–38: "grow faster than load, so the HPA's proportional rule makes them oscillate"), the intro (90–92) and the conclusion (1177–1178) all imply that e > 1 gives oscillation, but the paper's own condition says 1 < e < 2 converges and only e > 2 alternates. |
| REV-10 | P0 | **PARTIALLY** | Done: the abstract (31–34), the intro (84–86) and §5 (550–552) now say that startup caps every signal and policies rank by detection lag. Per-policy detection lag is given as 18/21/30/33/39/≥47 s (546–549), matching `burst_bound_v2.txt`. "Whatever the signal" is gone. Missing: the conclusion (1164–1172) still sets within-signal tuning ("at most 0.06 above the defaults") against startup and concludes that cold-start work "matters more for burst handling than the choice of signal". The roadmap asked for exactly this comparison to be reworded. Between-signal spread on kind is 0.06–0.32, comparable to the 0.25 startup effect. It does not say the choice is irrelevant, so the literal acceptance test passes. |
| REV-11 | P1 | DECLINED-IN-TEXT | No non-simulated trace-claim test is reported. The text concedes that the kind window "does not test the full-day attainment difference, which is simulated only" (1079–1081), and Limitations say the trace was not run on real replicas (1149–1150). The response-letter answer to R1 W1 was not inspected (blind). Note: `pipeline/rev11_trough30_preregistration.md`, `data/traces/azure2024/trough30/` and simulated `sim/results/trough30_v1.csv` exist, but no kind trough run is reported. |
| REV-12 | P1 | ADDRESSED | Subtitle "for a Small Model on One GPU Type" (12–14). The abstract names Qwen2.5-1.5B, T4 and median 256 (22–23). The intro scopes "for one small model on one GPU type with short prompts" (75–76). The advice is scoped "For operators in a similar regime" (1184–1189). Limitations say which mechanisms transfer (1088–1098). |
| REV-13 | P1 | **PARTIALLY** | "GPU time" remains unqualified in the abstract (31) and the intro (82, 89), with no "pod-seconds (a proxy for GPU time)". The intro para 3 numbers ("about a third", "1.8 times", "1.2–2.0 times", 81–93) carry no emulated/simulated labels, except for "In simulation" (86). The conclusion's cost sentence is inside the "(simulated)" paragraph (1174–1180), which is acceptable. |
| REV-14 | P1 | ADDRESSED | "The closest prior comparison of scaling signals we found" (171). Liu & Hu's hindsight static baseline is cited as agreeing (145–147). |
| REV-15 | P1 | ADDRESSED | Four bullets (95–120). The burst result is said to agree with Liu & Hu (145–147) and to be an instance of Gandhi et al. (222–224). Minor: bullet 1 says "seven reactive scaling policies", while Table I lists eight reactive signals plus floors. |
| REV-16 | P1 | **PARTIALLY** | 300 s results are in Table V (924–947). The Table IV caption names the 60 s window (892–893). There is no statement that the 300 s runs omit ttft, queue, qps and the floor variants. Table IV still shows those only at 60 s. |
| REV-17 | P1 | ADDRESSED | Multi-seed calibration gives α 0.92–0.94 and γ 2.0–2.5. The held-out long-prompt result (1.81 vs 1.64; 3.84 vs 2.54; 6.24 vs 2.98; TPOT 24/82 vs 134/318 ms) is labelled, and the scope is restricted (721–733). Traces to `calibration_check_v1.txt`. |
| REV-18 | P1 | **PARTIALLY** | TPOT_SCALE 0.80 (fit to 16 rps) and 1.12 (fit to 2xT4) on trace30: "kept running and kv-cal within 0.02 of ingress or above it" (1015–1019). The 4–6 h segment with the evening decline was not run. The §3.5 knee statement (372–377) is not qualified. |
| REV-19 | P1 | ADDRESSED | Comparisons are declared descriptive, with Holm and the Wilcoxon floor 0.0625 (506–518). Running vs kv-cal is treated as tied (Holm p = 0.08). Trace30 is reported per seed (1073–1075); 2xT4 per seed (613–617). Minor: the abstract still says "the best reactive policies" (29) for the step load, where intervals against queue include zero. |
| REV-20 | P1 | **PARTIALLY** | "Never binding" is gone. The peak-40 floor text (1048–1050) gives a trough-based reason, but no count of binding syncs is reported (the `floor_bind` column in `trace_variants_summary.txt` is empty). Per-seed ranges are pointed to in the CSV (893–894) but are not in Table IV. |
| REV-21 | P1 | ADDRESSED | "Keeps the diurnal and minute-scale rate shape … scales the excess dispersion … by p", with dispersion 19.0 → 5.3–5.4 / 9.6–9.7 (866–872). |
| REV-22 | P1 | ADDRESSED | The +30 s truncation is noted, with simulated +120 s ratios of 1.78–1.84 and 1.69–1.71 (493–497). |
| REV-23 | P1 | ADDRESSED | The "Signals in deployed systems" paragraph (183–200) covers Ray Serve, Knative, AIBrix (engaged, with a stated regime), WVA, HeteroScale/TokenScale and GIE. New bib entries are present. |
| REV-24 | P1 | **PARTIALLY** | The hourly mix varies by about 20% (meaningful), but no replay with lengths that vary over time was run. A target-misestimation study on trace30 stands in for it (1034–1042). The text says that the lengths lie outside the calibrated range (872–874, 1134–1136), which partly justifies this. |
| REV-25 | P1 | **PARTIALLY** | The body is complete: the scripted HPA, three seeds, the swap within seed spread, and "checks the order … not overshoot, oscillation or the trace" (598–629). The abstract (44–46) says only "real vLLM on two T4 GPUs preserved the burst ranking". There is no scripted-HPA, seed-count or running/kv-cal-swap qualifier. |
| REV-26 | P1 | **PARTIALLY** | A scale-down rate limit was run on trace30: running 0.88 → 0.92 at 12–15% fewer pod-seconds; kv-cal and ingress unchanged (1023–1026). Not repeated on 24 h, which is defensible because the picture did not change qualitatively. The abstract is not scoped to "default scale-down behavior (no rate limit)" (37–41). |
| REV-27 | P1 | **PARTIALLY** | Misset ±25/±50% on trace30 only: 0.90/0.92 low, 0.74/0.44 high (1034–1042). Not run on the 24 h replay. The optional alarm policy was tested ("did not fire"). |
| REV-28 | P1 | ADDRESSED | Node model k=1/k=4 with a 10-min release (977–980). The startup-82 s dead-time direction is given (1019–1021). Minor range error, see N-5. The optional 180/300 s startup runs on the trace were not done. |
| REV-29 | P2 | PARTIALLY | The KPA rule is on the step load (5 seeds) and trace30 (3 seeds), not on the 24 h trace (742–752, 1026–1027). |
| REV-30 | P2 | NOT ADDRESSED | The abstract (21–46) still opens with context, not the regime answer, and carries about 25 numbers. |
| REV-31 | P2 | PARTIALLY | Done: "0.093" (27), the α window (354–356), per-seed 2xT4 diffs (613–617), the policy named in the startup sentence (1168), and per-HPA tolerance (799). Not done: repo paths now appear *more* often in running text (251, 496, 507, 724, 870, 995, 1019, 1031). The stab300 source comment is moot (Table V cites `trace_variants_summary.txt`). |
| REV-32 | P2 | ADDRESSED | R² = 0.96, −0.0055/s, lags clustered at about 85/100/115 s (543–546). |
| REV-33 | P2 | ADDRESSED | Client-side counter; Envoy/GIE/Knative rps named (285–290). |
| REV-34 | P2 | ADDRESSED | GIE cited (193–194, 289). Least-request on trace30 raised both to 0.93 (1028). |
| REV-35 | P2 | ADDRESSED | Breakdown 17–23 / 9–22 / 18–48 / 2 / 14–16 s (461–468), matching `engine_config.txt` §3. |
| REV-36 | P2 | ADDRESSED | Draining series up to 134 s; simulated count-draining changed nothing by more than 0.001 (1029–1032). |
| REV-37 | P2 | ADDRESSED | 7% vs 50% under-provisioned syncs; ingress 3% (1006–1009). Minor: this is from one seed (1000), which the text does not say. |
| REV-38 | P2 | ADDRESSED | "All but a handful" replaced by counts and percentages (952–953). The Table IV caption includes starting/draining pods (895–896). Four signal families (96–97). |

**Counts**

- Must-fix (REV-01–10): 6 ADDRESSED, 4 PARTIALLY (01, 04, 09, 10), 0 NOT ADDRESSED.
- Should-fix (REV-11–28): 9 ADDRESSED, 8 PARTIALLY, 1 DECLINED-IN-TEXT (11).
- Consider (REV-29–38): 7 ADDRESSED, 2 PARTIALLY, 1 NOT ADDRESSED (30).
- Overall: 22 ADDRESSED, 14 PARTIALLY, 1 NOT ADDRESSED, 1 DECLINED-IN-TEXT.

Every must-fix PARTIALLY is a text-only gap. The required analyses and runs exist and are correct in the body.

## Spot checks (number in main.tex → results file)

| # | main.tex | Claim | Source | Result |
|---|---|---|---|---|
| 1 | 540–542 | gap 0.16–0.25 means, 0.13–0.28 trials, 35/35 | `burst_bound_v2.txt` (0.155–0.248; 0.126–0.282; 35 of 35) | PASS |
| 2 | 546–549 | detection lag 18/21/30/33/39/≥47 s | `burst_bound_v2.txt` (18.0/20.7/29.5/32.8/39.4/47.0) | PASS |
| 3 | 544–546 | R² 0.96, −0.0055/s, lags about 85/100/115 | `burst_bound_v2.txt` | PASS |
| 4 | 495 | +120 s ratios 1.78–1.84 step, 1.69–1.71 ramp (sim) | `burst_cost_tail.txt` | PASS |
| 5 | 510–518 | ramp 0.138/0.126 survive Holm; running−kv-cal 0.012 [0.001,0.023] Holm p=0.08; step none survive | `paired_stats_v2.txt` | PASS |
| 6 | 404 | KV pool 324,704, 8.67 GiB, about 28.7 kB/token | `engine_config.txt` (28,670 B) | PASS |
| 7 | 249–250 | prefix-cache hits 0 / 11–42 / 30–69 / 2–45 / 0–2% | `engine_config.txt` §2 | PASS |
| 8 | 461–468 | cold-start breakdown 17–23 / 9–22 / 18–48 / 2 / 14–16 s | `engine_config.txt` §3 (warm rows; outside_log 13.8–16.0) | PASS |
| 9 | 723–730 | α 0.92–0.94, γ 2.0–2.5; long-prompt 1.81/1.64, 3.84/2.54, 6.24/2.98, TPOT 24/82 vs 134/318 | `calibration_check_v1.txt` | PASS |
| 10 | 869–879 | dispersion 19.0 → 5.3–5.4 / 9.6–9.7; ctx 1,511–1,802; out 93–115; r −0.52/−0.36 | `trace_mix.txt` | PASS |
| 11 | 952–954 | ingress misses 0–676 (≤0.06%) / 3,338–3,910 (0.15–0.18%), all hour 0 | `trace_variants_summary.txt` (pre-revision block) | PASS |
| 12 | 937–944 | Table V cells (e.g., running 30 p40 60 s: 1.00, 1.99, 1849; kv-cal 0.06 p40 300 s: 0.96, 2.11, 1063) | `trace_variants_summary.txt` | PASS |
| 13 | 39–41, 966–970 | lower targets 0.996–1.000, 1.19–1.99x, 173–1,849 changes; ingress 0.84–0.94, 9–89 | `trace_variants_summary.txt` | PASS |
| 14 | 993–1006 | T4 e 1.2/1.4/2.2 (KV 1.2/1.4/2.2); sim e 2.1–2.3 / 3.0 / 4.3; 58–69%, 78%, 87% | `trace_mechanism_v2.txt` (sim op point 6.16/7.85 = 78%) | PASS |
| 15 | 1006–1009 | running below need 50% @6.4 vs 7% @7.85; ingress 3% | `trace_mechanism_v2.txt` (seed 1000 only) | PASS (single seed, unstated) |
| 16 | 1012–1014 | flat TPOT: running 50/30 0.999 at 0.82/0.94, 605–810 changes | `trace_variants_summary.txt` (tpotflat) | PASS |
| 17 | 1019–1021 | startup 82 s changed peak-40 results by ≤0.024 | `trace_variants_summary.txt` (kv-cal 0.867 → 0.843) | PASS |
| 18 | 1023–1026 | rate limit: running 0.88 → 0.92, 12–15% fewer pod-s; kv-cal, ingress unchanged | `followup3_v1.csv` (0.879 → 0.916; 10,255 → 9,056/8,758) | PASS |
| 19 | 1026–1027 | KPA trace30 0.92–0.94 at 11,889–12,764, 46–81 changes | `followup3_v1.csv` (per-seed changes 46–81) | PASS |
| 20 | 748–751 | KPA step 0.39 / 0.41 vs running 0.31, queue 0.27; 2,590–2,625 pod-s | `followup3_v1.csv` | PASS |
| 21 | 1036–1039 | misset −25/−50%: 0.90/0.92 at 1.3–1.7x; +25/+50%: 0.74/0.44; alarm did not fire | `followup3_v1.csv` (0.901/0.916; 6,995 and 9,476 / 5,440; 0.743/0.436; alarm = ingress) | PASS |
| 22 | 1015–1019 | "12% slower (scale 1.12)" / "15% faster (0.80)" | `calibration_check_v1.txt` (calibrated 0.94: 1.12/0.94 = +19%, 0.80/0.94 = −15%) | **FAIL** (12% is relative to 1.0, 15% to 0.94) |
| 23 | 977–980 | node k1 ingress 0.87–0.95, k4 0.79–1.00; saturation 1.18–2.09 | `trace_variants_summary.txt` (low-target k1 range is 1.43–3.06; 1.18–2.09 is k4 only) | **FAIL** (range understates the k1 cost) |
| 24 | 1070–1075 | kind trace30: static-3 1.00/5,490; ingress 0.85/5,396, 2 changes; running 0.91/11,433, 42; queue 0.56/17,025, 22; sim 0.87/0.91/0.57; per-seed −0.059/−0.073, −5,695/−6,378 | `kind_trace30_kind_v1_summary.txt`, `followup_kind_vs_sim.txt`, `paired_stats_v2.txt` | PASS |
| 25 | 605–621 | 2xT4 static-1 0.19 vs 0.27/0.30; per-seed diffs; gap 0.08–0.14; 82 s scale-up | `val_t4x2_compare.txt`, `val_t4x2_paired.txt` | PASS |
| 26 | 27, 634–637 | sim–kind within 0.093 overall; running-floor2 0.07/0.09 | `followup_kind_vs_sim.txt` (ramp 0.817 vs 0.910) | PASS |
| 27 | 1059–1062 | trace30 sim: ingress 0.87/5,440; running 0.88/10,255; running 20/30 0.93 at 10,458–12,933; floor2 0.98/10,494; queue 0.57/16,497; static-2 0.71 | `trace30_v1.csv`, `followup3_v1.csv` | PASS |
| 28 | 1029–1032 | draining scraped up to 134 s; ≤0.001 change | `draining_check.txt`, `followup3_v1.csv` (running 0.879 = 0.879, kv-cal 0.917 = 0.917, queue 0.570 = 0.570) | PASS |
| 29 | 849–851 | SLO relax: TTFT ≤0.003, TPOT +0.04–0.07 (emulated) | `slo_sensitivity_v2.txt` | PASS |

Result: 27 PASS, 2 FAIL (both minor).

## New issues introduced or left by the revision

| ID | Severity | Location | Issue |
|---|---|---|---|
| N-1 | major | abstract 37–38; intro 90–92; conclusion 1177–1178 | The headline mechanism says that signals which "grow faster than load" make the proportional rule oscillate. By the paper's own new derivation (982–990), e > 1 alone overshoots and converges; oscillation needs e > 2. The body is right and the headline overstates it. Text fix: "grow so much faster than load (elasticity above 2 near the target)". This is the residual of REV-09. |
| N-2 | major | intro 88–93 (and 79–82) | Tier labels are missing in intro para 3. The trace claim ("reactive scaling does save GPU time … 1.2–2.0 times the static cost … hundreds to thousands of replica changes") is simulated but unlabelled. The burst numbers ("about a third", "1.8 times") are emulated but unlabelled. This breaks the paper's own labelling rule and is the residual of REV-01 and REV-13. |
| N-3 | minor | 375–377 | The stale "operate in the overloaded regime, where all three agree" now contradicts §5's static-1 finding (603–609) that the models overstate a single overloaded replica on the 2xT4 host. Residual of REV-04. |
| N-4 | minor | conclusion 1164–1172 | "matters more for burst handling than the choice of signal" still rests on comparing within-signal tuning (≤0.06) with startup. Between-signal differences on kind (up to 0.26) are about as large as the startup effect (0.25). Residual of REV-10. |
| N-5 | minor | 977–980 | The node-cost comparison range "1.18–2.09" for running 20/30 and kv-cal 0.03 holds only for four replicas per node. With one replica per node these policies span 1.43–3.06 (`trace_variants_summary.txt`). |
| N-6 | minor | 1015–1016 | "12% slower (iteration time scale 1.12)" is measured against 1.0, while "15% faster (0.80)" is measured against the calibrated 0.94. Against the calibrated value, 1.12 is 19% slower. Use one baseline. |
| N-7 | minor | 1132–1135 | Limitations say that the trace replay "runs only in simulation", but §8 runs the 30-minute trace window on kind (1065–1081). Specify "the 24-hour replay". |
| N-8 | minor | 44–46; 1146–1147 | The abstract and Limitations say that 2xT4 "preserved the (burst/policy) ranking", but running and kv-cal swapped (real: kv-cal > running). §5 handles this correctly as within seed spread, so the abstract should qualify it (REV-25). |
| N-9 | minor | 96 | "seven reactive scaling policies", while Table I lists eight reactive signal policies (including ingress) plus floor variants. |
| N-10 | minor | 1006–1009 | The under-provisioned fractions (50% / 7% / 3%) come from one seed (seed 1000 in `trace_mechanism_v2.txt`). The text does not say so. |
| N-11 | minor | Table V (924–947) | Seed ranges are missing from the new frontier table (REV-05 acceptance asked for them). They exist in `trace_variants_summary.txt`. |
| N-12 | minor | 251, 496, 507, 724, 870, 995, 1019, 1031 | The revision added many repository paths to running text, the opposite of REV-31. Move them to footnotes or comments. |
| N-13 | observation | — | A simulated trough-start window (`sim/results/trough30_v1.csv`) and a pre-registration (`pipeline/rev11_trough30_preregistration.md`) exist but are not reported. Because the kind run is pending, leaving them out is reasonable, and they do not favor the author's claim selectively. If the kind run is not done, the response letter should mention them. |

There are no critical new issues. No simulated or emulated result is called "measured". All new numbers checked trace to versioned results files, apart from the two minor misstatements (N-5, N-6).

## Recommended decision

**Minor Revision.**

- No must-fix item is NOT ADDRESSED. Six of ten are fully addressed. The four PARTIALLY verdicts (REV-01, 04, 09, 10) are text-only residues in the abstract, introduction, §3.5 and conclusion. In each case the required analysis or run exists and is reported correctly in the body.
- There is no critical new issue. The two major new issues (N-1 oscillation wording, N-2 missing tier labels in intro para 3) are a few sentences of editing.
- The substantive revision is strong. It adds new simulated target, window and peak frontiers, the elasticity condition, held-out calibration, engine flags, hourly mix and dispersion, the KPA rule, the rate limit, misestimation, draining, node cost and per-trial burst bounds, and spot checks are 27/29 PASS.

Before acceptance:

1. Fix N-1 to N-4 (abstract, intro para 3, §3.5, conclusion).
2. Qualify the abstract's 2xT4 sentence (REV-25 / N-8).
3. Correct N-5 and N-6.
4. Optionally add a sentence on which 300 s variants were not run (REV-16) and seed ranges to Table V.

The remaining should-fix gaps are acceptable if they are acknowledged in text or in the letter: the 24 h misestimation and rate-limit runs, the 4–6 h TPOT_SCALE segment, the time-varying-length replay and the non-simulated trace test.
