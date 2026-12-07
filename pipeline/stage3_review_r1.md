# Methodology Review Report (Peer Reviewer 1)

Manuscript: `paper/main.tex` (+ `fidelity_table.tex`, `routing_table.tex`, `refs.bib`) at commit 4b8667b. Mode: ARS academic-paper-reviewer, full mode, Stage 3, standard-mode output (no sprint contract was supplied, so the Phase 2 machine grammar and checker scripts were not run). Phase 1 commitment: `pipeline/stage3_phase1_r1.md` (dimensions M1–M5).

criteria_binding_unavailable — no target-criteria binding exists for this venue (arXiv cs.DC); no venue-alignment claim is made.

### Reviewer Identity
Performance-evaluation researcher (queueing models, discrete-event simulation, experimental design for systems benchmarks) who has validated simulators against testbeds and is strict about statistical reporting with small n. (Configuration Card #2.)

### Overall Recommendation
**Major Revision**

### Confidence Score
4 — core competence in simulator validation and small-n experimental statistics; adjacent knowledge of vLLM internals and the Kubernetes HPA.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| M1 Research design fit | Phase 1 commitment, Card #2 | MEETS (burst) / PARTLY_MEETS (trace) | text: §3.3 "trial $k$ uses the same random seed for every policy"; absence: §8 — expected target sweep on the trace; checked §7, §8, sim/trace_study.py | Burst design is controlled, paired and shuffled, with targets swept in sim. Trace design tests one target per signal, so "saturation signals oscillate" is shown only at the operating points chosen. | Pairing on arrivals does not control HPA/scrape phase, which drives most step variance (see W7) | yes: trace claim is a headline |
| M2 Simulator/emulator validity | Phase 1, Card #2 focus 1 | PARTLY_MEETS | text: §3.5 "choose $\gamma = 2.5$ by grid search on log error over TTFT, TPOT and goodput at all rates"; text: §5 "Attainment was lower on real hardware for every policy except static-2, by 0.08--0.14" | Single-replica fidelity is in-sample. Kind–sim agreement validates the control-loop model, not the server model (both share one calibration). The only independent server check (2×T4) shows a gap even with no scaling (static-1). Capacity misfit near the knee is dismissed but is relevant to the trace regime. | My own check: the sim reproduces measured running-per-req/s convexity at 1–4 req/s, which partly supports the trace mechanism | yes |
| M3 Statistical inference | Phase 1, Card #2 focus 2 | PARTLY_MEETS | text: §5 "running beats kv-cal by a small 0.012 [0.001, 0.023]" | Paired t intervals correctly computed (verified against analysis/results/paired_stats.txt); intervals that include zero are read correctly. No multiplicity statement over about 40 paired comparisons; one uncorrected p≈0.04 difference is called "beats"; n = 2 interval reported; trace table gives means without seed spread. | Seed spread on the trace is small relative to the main gaps, so the within-simulator ranking itself is not in statistical doubt | partly |
| M4 Evidence-tier labelling | Phase 1, CLAUDE.md rule, Card #2 focus 3 | PARTLY_MEETS | text: §7 "except the SLO sensitivity, which uses the measured cluster trials" | Tables, figure captions and section titles are labelled well. Five sentences call emulated cluster results "measured"; the operator recommendation in §10 rests mainly on the simulated trace without saying so in that sentence. | Wording fixes only | no (repairable by editing) |
| M5 Reproducibility/traceability | Phase 1 | EXCEEDS | dataset: analysis/results/*.txt, sim/results/trace_v1.csv | Every number I spot-checked (about 40) traces to a results file and matches after rounding. Code, configs, seeds and raw logs are released. | I did not rerun the kind or heavy simulator campaigns | no |

Judgements are not totalled or mapped mechanically to the recommendation.

### Summary Assessment
The paper asks which reactive signal to autoscale vLLM on, and answers with three tiers: a measured single-T4 profile, an 80-trial comparison on a real Kubernetes control plane with a calibrated emulator, and a calibrated discrete-event simulator for sweeps and a 24 h trace replay, plus a small 2×T4 real-vLLM check. The burst half of the paper is methodologically solid. The design is paired and shuffled, the mechanisms are instrumented directly, and the signal-independent bound is derived correctly. My own regression on the released trials shows that time-to-first-added-replica explains 96% of the variance in step attainment, which supports the "timing, not signal" conclusion more strongly than the paper itself argues.

The second headline, that the ranking reverses on production traffic, is weaker than its prominence in the abstract and conclusion suggests. It is simulated only. The cluster window offered as corroboration does not show the attainment reversal (running 0.91 vs ingress 0.85 on kind). It was tested at one target per signal. And it depends on the simulator's behavior at 6–9 req/s per replica, which is the regime where the simulator's capacity is known to be low relative to the T4. The validation evidence for the server model is largely in-sample, and the one out-of-model test shows an unexplained gap of about 0.08 even for a single static replica. None of this is fatal. All of it can be addressed cheaply: a 2×T4 experiment that directly provokes scale-in undershoot, a few simulator sensitivity runs, and rewording. Major Revision.

### Strengths

**S1. Controlled, paired comparison on a real control plane.** Policies run through real Prometheus, KEDA and HPA rather than a model of them, with the same arrival seeds per trial, policy order shuffled per trial, and a fresh emulator pod before every trial. This isolates the signal from the control loop far better than the one or two reactive baselines typical of the related work.
Evidence Anchor: text: §3.4 "trial $k$ uses the same random seed for every policy ... Policy order is shuffled per trial"

**S2. Correct, signal-independent burst bound.** The derivation in `analysis/burst_bound.py` is sound (t_fill ≤ 256/(20−7.85) = 21.1 s; from then on, each arrival has more than 1 s of queued work ahead of it while the first replica is alone). I recomputed it per trial: the bound holds in all 35 scaling-policy step trials, with no violation.
Evidence Anchor: text: §5 "bounds attainment at 0.52 for kv-cal, 0.50 for running, 0.43 for combined"

**S3. Mechanisms are measured, not asserted.** Backlog pinning (share on original pod = 1.00 at the moment the second pod is ready, in every step trial), KV peaks, and the combined policy's KV branch never firing are all read from Prometheus exports and pod timelines (`analysis/results/mechanisms.txt`).
Evidence Anchor: text: §6 "In every step trial of every scaling policy, when the second pod became ready, all waiting requests were on the original pod."

**S4. Traceability is exemplary.** I checked kind summaries, paired differences, kind-vs-sim deltas, burst bound, trace and stab300 tables, the follow-up campaign and 2×T4 numbers, and the derived ratios (for example 37–70× replica changes, 35–71% reductions). All match their source files after rounding.
Evidence Anchor: dataset: analysis/results/{kind_summary,paired_stats,kind_vs_sim,trace_summary,trace_stab300_summary,val_t4x2_compare}.txt — reported values

**S5. Disclosure of unfavorable and unexplained results.** The emulator TTFT definition bug, the unexplained running-floor2 kind–sim gap, the 2×T4 attainment gap, and the step intervals that include zero are all reported rather than omitted.
Evidence Anchor: text: §9 "It preserved the policy ranking but attained 0.08--0.14 less than the emulated cluster, a gap we have explained only in part."

**S6. The trace mechanism is grounded in measured data, and the simulator reproduces it where it matters.** Running requests per req/s on the T4 (2.4, 2.8, 3.8, 8.9) are measured. I ran the simulator's single replica at 1, 2, 4 and 8 req/s (3 seeds, 10–60 s window) and got 2.43, 2.79 and 3.74 per req/s at 1–4 req/s, which matches the T4 within 3%. At 8 req/s it gave 87.6 running requests against 76–78 measured on the same window, about 13% steeper. The undershoot regime (low per-replica load) is therefore modelled faithfully.
Evidence Anchor: text: §8 "the mean number of running requests per request/s of offered load was 2.4 at 1 request/s, 3.8 at 4 and 8.9 at 8 (measured)"

### Weaknesses

### W1: The trace ranking reversal has no non-simulated test of its attainment claim
The abstract and conclusion present the 24 h reversal as the second main result and cite the 30-minute cluster replay as support. But on that window the cluster shows the opposite attainment order: running 0.91 > ingress 0.85; ingress − running = −0.066 [−0.154, 0.022], n = 2. The window starts at one replica mid-busy-period, so it tests startup, not the scale-in undershoot that drives the day-level result. The cluster window does corroborate oscillation (42 vs 35 replica changes) and the cost gap (about 2× pod-seconds). That is useful, but the emulator's batch-latency curve shares the simulator's calibration, so even that is not independent of the T4 fit. The 2×T4 real run did not include any decreasing load.
**Why it matters**: the reversal underpins the operator recommendation (§10, "we suggest scaling on requests arriving at the gateway"). That sentence does not say the trace evidence is simulated.
**Suggestion** (feasible on free Kaggle 2×T4 with the existing `validation/two_replica_t4.py` harness): the paper's own convexity argument predicts undershoot with only two GPUs. At a steady 9–10 req/s, two replicas each see about 4.5–5 req/s, the measured running count is about 17–20 per replica, the total of about 35–40 is below the target of 50, so the HPA scales to one replica. That replica saturates (running → 256), and the HPA scales out again. Run a 20–30 min schedule (steady 9.5 req/s, or a slow 12 → 5 → 12 req/s triangle) with max 2 replicas for running, ingress and static-2, with 2–3 seeds, first in sim and on kind, then on 2×T4. If real vLLM oscillates and loses attainment as predicted, the mechanism is validated on hardware. If not, the trace section must be scoped down. Separately, reword the abstract so the 30-minute replay is described as confirming oscillation and cost, not the full-day ranking.
**Severity**: Major
**Evidence Anchor**: text: Abstract "The full-day result is simulated; a 30-minute cluster replay matches the simulator within 0.02"
**Confidence**: 4 — core: simulator validation design

### W2: Server-model validation is in-sample, and kind–sim agreement is shared calibration
γ is grid-searched on the same seven rates that Table II then shows as fidelity evidence, and α is set from the same runs. The kind–sim agreement (within 0.05, Spearman 0.97) compares two models that are both fitted to the same T4 profile, so it validates the simulator's control-loop model (HPA, KEDA, scrape timing, routing, drain) against the real control plane, not its server model. The paper does not say this. The abstract states the agreement ("matches the cluster's SLO attainment within 0.05") as if it validated the simulator generally.
**Why it matters**: every simulated section (sweeps, routing, trace) relies on the server model away from the calibration points.
**Suggestion**: (a) State explicitly what each agreement validates. (b) Run a held-out check that costs nothing new: the long-prompt T4 session (`data/results_longctx_run1`) was not used for calibration. Run the simulator single-replica with its length distribution (median 1,024) at 0.5–16 req/s and report TTFT, TPOT, goodput and KV against the measured values. This tests the prefill-per-token fit and the KV model out of sample. (c) Report calibration with more than one seed (calibrate.py uses seed 42 only).
**Severity**: Major
**Evidence Anchor**: text: §3.5 "choose $\gamma = 2.5$ by grid search on log error over TTFT, TPOT and goodput at all rates"
**Confidence**: 5 — core: simulator calibration and validation

### W3: The real-hardware gap appears without any scaling, contradicting "where all three agree"
On 2×T4, static-1 attained 0.19 against 0.27 (kind) and 0.30 (sim) (`val_t4x2_compare.txt`), with TTFT p99 of 53 s vs 45/44 s. A single static replica involves no startup, routing choice or HPA, so this 0.08 gap is a server-model or testbed discrepancy in the overloaded regime. The paper attributes "part of the gap" to the 82 s autoscaler startup. Static-1 shows that a gap of the same size exists without it. It also conflicts with the profile: at 16 req/s the profiling T4 outperformed both models. So the 2×T4 host is apparently slower than the profiling host, or the Python router adds latency.
**Why it matters**: §3.5 justifies all burst comparisons by "the overloaded regime, where all three agree"; the only independent test of that regime disagrees by about 0.08–0.14.
**Suggestion**: use data already collected. Compare per-request TTFT over time and completions/s for static-1 on 2×T4 against the single-T4 profile at a comparable rate, and recompute the burst bound with the real ready lags. If budget allows, one 10-minute single-replica profile at 8, 12 and 16 req/s on the 2×T4 host, with and without the router script, would separate host from router (one Kaggle session). Revise the sentence in §3.5 and the explanation in §5 accordingly.
**Severity**: Major
**Evidence Anchor**: text: §3.5 "operate in the overloaded regime, where all three agree"
**Confidence**: 4 — core: testbed-vs-model validation; numbers from val_t4x2_compare.txt

### W4: The knee misfit is dismissed for bursts but is relevant to the trace regime
The simulator's iteration scale α is fitted so that saturated completions equal 7.85 req/s (deep overload at 32 req/s). Yet at 16 req/s the T4 completed 994 requests in 111–112 s, or 8.85–8.94 req/s (`data/results_run{1,2,3}/summary.csv`), with token throughput 13–15% above the 24/32 req/s levels. Real vLLM therefore sustains about 13% more than the simulator in moderate overload. On the trace, undershoot episodes put replicas at about 6–9 req/s each (for example running at 2 replicas with 15 req/s offered, `trace_mechanism.txt`). That is exactly where the simulator saturates earlier than the T4, so the attainment cost of oscillation is plausibly overstated. The cost penalty is not affected, because the running signal still exceeds its target there.
**Why it matters**: the trace attainment gap (running 0.92 vs ingress 1.00 at 60 s; 0.994 vs 1.000 at 300 s) is small enough that a 13% capacity error could change its size.
**Suggestion**: a sensitivity run in the simulator (cheap). Set TPOT_SCALE so the simulator's moderate-overload throughput matches the 16 req/s measurement (about 8.9 req/s). Rerun trace30 and a 4–6 h trace segment that includes the evening decline for running, kv-cal and ingress, and report whether the attainment gap survives. Also qualify the §3.5 sentence that the knee matters only at 16 req/s.
**Severity**: Major
**Evidence Anchor**: text: §3.5 "the real server entered overload only late in that window, while the models reach their 256-request limit sooner"
**Confidence**: 4 — core: performance modelling; computed from released summary.csv

### W5: The trace conclusion about "saturation signals" rests on one target per signal
§8 and §10 generalize to running requests and KV-cache usage as signal classes ("grow faster than load, so the HPA's proportional rule scales in too far"). The trace scripts (`sim/trace_study.py`, `trace30.py`, `trace_stab300.py`) use only the default targets (running 50, kv-cal 0.06), derived at 6.4 req/s. The convexity argument implies that undershoot depends on how far the per-replica load at trough sits below the target derivation point. A lower target (for example running 20–30) shifts this. The burst sweeps vary targets, but the trace does not.
**Why it matters**: without it, the result supports "at these targets" rather than "these signals".
**Suggestion**: a simulated target sweep on trace30 and one 4–6 h segment: running {20, 30, 50, 70}, kv-cal {0.03, 0.06, 0.1}, at stabilization 60 and 300 s; add startup 82 s (the real autoscaler scale-up median) as one more point. This costs a few CPU-hours on a laptop. Report the attainment and cost frontier against ingress.
**Severity**: Major
**Evidence Anchor**: absence: §8 Production Trace Replay — expected a sweep of running/kv-cal targets on the trace; checked §7, §8, Table IV, sim/trace_study.py, sim/trace30.py, sim/trace_stab300.py
**Confidence**: 4 — core: sensitivity-analysis design

### W6: Emulated results are called "measured" in five places
This violates the paper's own three-tier discipline (and the repository's rule): §1 "ranks the policies in the measured order"; contributions list "the sensitivity of the measured results to the SLO definition"; §5 "Measured attainment lies 0.16–0.25 below each bound"; §5 "reproduces the measured SLO attainment within 0.05"; §7 "the measured cluster trials". The source file `analysis/results/slo_sensitivity.txt` is headed "MEASURED kind campaign". All of these refer to emulated kind trials. Separately, the §10 recommendation sentence draws mainly on simulated trace results without a tier label in that sentence.
**Suggestion**: replace with "emulated" or "cluster" throughout, fix the results-file header (as a new versioned output, per the repository's rule), and add "(simulated)" to the §10 recommendation.
**Severity**: Minor
**Evidence Anchor**: text: §7 "except the SLO sensitivity, which uses the measured cluster trials"
**Confidence**: 5 — direct reading

### W7: The burst-bound wording overstates per-trial agreement and understates the strongest evidence
"0.16–0.25 below each bound, in every trial" is true only for policy means (0.155–0.248). Per trial, the gap ranges from 0.126 (queue, trial 0) to 0.282 (kv-default, trial 2). More importantly, ready lag in the step trials is quantized near 85, 100 and 115 s, presumably by the 15 s scrape/sync phase relative to the burst onset. Within policy, trials with an 85 s lag attain about 0.35 and those with 100 s about 0.28. Across the 25 trials of running, kv-cal, queue, combined and ttft, a linear fit of attainment on ready lag gives R² = 0.96 (slope −0.0055 per s, policy-mean residuals within ±0.015). This is stronger support for "timing, not signal" than the across-policy rank match of 7 points. It also means that pairing on arrivals does not pair the dominant noise source, which explains the wide step intervals.
**Suggestion**: correct the sentence; report the within-trial regression; in simulation, pair or randomize the scrape/sync phase explicitly and report how much of the step variance it explains.
**Severity**: Minor
**Evidence Anchor**: text: §5 "Measured attainment lies 0.16--0.25 below each bound, in every trial, and in the same order."
**Confidence**: 5 — recomputed from analysis/results/kind_trials.csv

### W8: Multiplicity and small-n reporting
About 40 paired comparisons (2 metrics × 10 pairs × 2 loads, plus trace30) are reported with uncorrected 95% t intervals and no statement of the family. The ramp running − kv-cal difference of 0.012 [0.001, 0.023] (t p = 0.040) would not survive Holm correction but is phrased "running beats kv-cal". The artifact also computes exact Wilcoxon tests, whose minimum two-sided p at n = 5 is 0.0625, so they can never reject. If they are mentioned anywhere, that floor must be stated. The n = 2 interval for trace30 (t multiplier 12.7) is uninformative and should be replaced by the two raw paired differences.
**Suggestion**: declare the comparisons descriptive or apply Holm within each load; soften "beats" for the 0.012 difference; report n = 2–3 results as per-seed values.
**Severity**: Minor
**Evidence Anchor**: text: §5 "running beats kv-cal by a small 0.012 [0.001, 0.023]"
**Confidence**: 5 — core: small-n inference

### W9: Floor variants at peak 40 differ substantially from base policies, which indicates sensitivity to initial conditions
At a peak of 40, the paper says a floor of two "is never binding" and the floor variants "oscillate like the base policies". But queue-floor2 attains 0.573 against queue at 0.737, and running-floor2 0.783 against running at 0.852, with running-floor2 seeds ranging from 0.716 to 0.867 (`sim/results/trace_v1.csv`). If the floor never binds, the only difference is the initial replica count (the simulator starts floor policies at 2). In that case a one-replica change in the initial state moves day-level attainment by up to 0.16. Either the floor does bind, which contradicts the text, or the oscillating policies' outcomes are highly sensitive to initial conditions, which the three thinning seeds do not capture.
**Suggestion**: count syncs at which the floor binds; add per-seed ranges to Table IV (already in trace_v1.csv); optionally add a perturbation seed (initial replica count or HPA phase) for the oscillating policies.
**Severity**: Minor
**Evidence Anchor**: text: §8 "a floor of two is never binding, and the floor variants oscillate like the base policies (0.57--0.78)"
**Confidence**: 4 — reasoning from released CSV; I did not instrument floor binding

### W10: Thinning does not preserve burstiness
Independent thinning with p = 0.24 or 0.48 preserves the rate curve but pulls the count dispersion index toward 1 (D′ = 1 + p(D − 1)), so sub-minute bursts are attenuated relative to the real service at the reduced scale.
**Suggestion**: report the dispersion index of 10 s counts for original vs thinned arrivals, or reword to "keeps the diurnal and minute-scale rate shape".
**Severity**: Minor
**Evidence Anchor**: text: §8 "thinning keeps the trace's bursts and diurnal shape"
**Confidence**: 4 — standard point-process result

### W11: The burst cost ratio is truncated by the +30 s window
Kind cost stops 30 s after the load ends, while reactive policies hold extra pods for at least the 60 s stabilization window plus a 120 s drain. "1.8 times the GPU time" is therefore a lower bound for reactive policies. Static cost is unaffected.
**Suggestion**: say so where 1.8× first appears, and give the simulator's +120 s ratio next to it.
**Severity**: Minor
**Evidence Anchor**: text: §3.4 "Cost is pod-seconds from the start of the load until 30\,s after its end"
**Confidence**: 4

### Detailed Comments

#### Research Questions & Hypotheses
The questions (how the signals compare, why they fail, and how sensitive they are to loop settings) are clear and answerable with the chosen design. The burst questions are answered well. The trace question is answered only in simulation (W1, W4, W5).

#### Research Design
Strong internal validity on the cluster: real control plane, paired arrivals, shuffled order, fresh pods. Targets are partly tuned (running, kv-cal, qps, ingress) and partly default (queue, kv-default, combined). This confounds "signal" with "threshold provenance" in the headline ranking, but the simulated target sweep (queue 1–10 gives 0.27; best step attainment over all targets 0.33) largely discharges it for bursts. The static-3 reference assumes known peaks, which is disclosed.

#### Sampling Strategy
n = 5 paired trials per cell on kind; n = 3 for step12 and 2×T4; n = 2 for trace30; 5 seeds for sweeps; 3 thinning seeds for the trace. Trace seed spread is small (for example running 0.905–0.939, ingress 0.999–1.000 at a peak of 20), so the simulated ranking is not seed-limited. The concerns are model validity (W2–W4) and structural sensitivity (W9). Step-load variance is dominated by sync-phase quantization (W7), so n = 5 cannot separate running, kv-cal and queue at step. The paper correctly declines to rank them.

#### Data Collection
T4 profiles in three sessions on two providers, with close agreement. Cold-start distribution reported. The emulator TTFT definition problem is identified and its effect bounded to the ttft policy (pod-seconds differ by 16–21%, attainment within 0.05).

#### Analysis Methods
Paired t intervals verified. Burst bound derivation verified. Note that the bound uses the T4 μ = 7.85 for emulator trials; it held empirically, but if real vLLM sustains about 8.9 req/s in moderate overload (W4), the "at most 7.85 requests/s" premise is not strictly true for real hardware. The effect on t_fill is about 2 s, which is negligible. The "need" in §8 is defined at the 6.4 req/s target (80% of capacity), so "fewer ready replicas than the offered load needs" overstates under-provisioning relative to capacity. Report both.

#### Results Presentation
Tables and figures are clearly tier-labelled in captions. Table IV should carry seed ranges. The §7 mix of +30 s and +120 s pod-second windows is labelled but easy to misread. Consider one window per paragraph.

#### Reproducibility
Excellent; see S4. The Azure trace is not redistributed, but a URL and checksum are given.

#### Methodological Fallacies Detected
- Circular validation risk: kind–sim agreement from shared calibration (W2).
- Over-generalization from one operating point: trace targets (W5).
- Apparent corroboration from a test that does not probe the claimed mechanism: trace30 window (W1).
- No p-hacking, selective reporting or survivorship issues found. Failed runs are kept, and negative results are reported.

### Questions for Authors
1. On the 2×T4 host, what single-replica completion rate does vLLM sustain at 12 req/s? Is the static-1 gap (W3) host or router?
2. In the trace simulation, how often does the floor of two bind at a peak of 40 (W9)?
3. Is the ready-lag quantization at about 85, 100 and 115 s caused by the KEDA polling or Prometheus scrape phase relative to burst onset? Could it be controlled in the kind driver?
4. Why does the simulator's running count at 8 req/s exceed the T4 by about 13% (87.6 vs 76–78 on a 10–60 s window, my run)? Does this matter for kv-cal and running behavior near target on the trace?

### Minor Issues
- Abstract, "within 0.09 in all campaigns": the largest difference is 0.093 (running-floor2, ramp). Say "0.093" or "under 0.1".
- §3.5 says α matches "the measured 7.85 requests/s at 32 requests/s", while summary.csv goodput at 32 req/s is 7.45–7.53. 7.85 is the mid-window completion rate (calibrate.py). Name the window.
- §5 two-real-replicas paragraph: give the per-seed paired differences (running − queue: +0.014, +0.053, +0.062), which support "ranking held" better than the means.

## Arithmetic Receipts
no_recomputable_statistics: the manuscript reports paired mean differences with 95% t intervals but no test statistics, df-bearing tests, or integer-scale means; I instead recomputed the intervals, the burst bound and the derived ratios from the released result files (all consistent except the per-trial range noted in W7).
