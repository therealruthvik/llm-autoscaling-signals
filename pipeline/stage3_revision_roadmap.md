# Stage 3 Revision Roadmap

- Companion to `pipeline/stage3_editorial_decision.md` (decision: **Major Revision**). `calibration_status: NOT_CALIBRATED`.
- **Order**: items are grouped by priority. Within each priority they appear in source order: first by seat (EIC, R1, R2, R3, DA), then by the finding ID that first raised them. That order does not suggest a work order; you decide what to address and when.
- **Priority** maps to obligation class: P0 = `must_fix`, P1 = `should_fix`, P2 = `consider`. Severity is copied from each seat's own tag and is a separate field from priority.
- **Types**:
  - text-only
  - reanalysis of existing logs
  - new simulator runs
  - new kind runs
  - new GPU runs (free Kaggle/Colab T4)
- **Resources**: every remedy fits the stated budget (laptop with kind and the simulator, plus free T4 sessions). Costs are rough, reviewer-derived estimates, not commitments.
- **Repository rules that apply to every item**:
  - New runs go to new versioned outputs (`trace_v2.csv`, `trace30_v2.csv`, and so on). Nothing in `sim/results/*_v1.csv`, `runs/` or `analysis/results/` is overwritten.
  - Every simulator number in the paper carries a SIMULATED label.
  - The DA's one-seed `[DA-SIMULATED]` probes are reviewer evidence only. The paper may quote only the author's own runs.
- **Machine artifact**: no block manifest exists, so the closed `revision-roadmap/1.0` JSON is not emitted. This file is its human-readable source.

Summary: 10 P0, 18 P1, 10 P2.

---

## P0: must fix

### REV-01: Rescope the trace reversal and what the cluster replay confirms
- **Sources**:
  - EIC W1 (Major, conf 4)
  - R1 W1 (Major, conf 4) and R1 W6 (the §10 recommendation sentence has no tier label)
  - R3 W3 (Major, conf 4) and R3 W7b (Minor, conf 5)
  - DA M4 (Major, conf 5), whose hour-0 point was upheld
  - Sub-claims SC-1 and SC-3. SC-1 is CONSENSUS-3; R2 was silent.
- **Priority**: P0. **Type**: text-only, plus reanalysis of existing logs (hourly attainment from `sim/results/trace_v1.csv`).
- **Minimum remedy**: Make the same changes in the abstract, the introduction (paragraph 3), §8, §9 and the conclusion.
  - State that the full-day attainment ranking is SIMULATED only.
  - State what the 30-minute kind window confirms: simulator numbers within 0.02, running's oscillation (42 vs 35 replica changes), and about 2× pod-seconds. Then state that on this window running out-attained ingress (0.914 vs 0.848, n = 2).
  - Move the abstract sentence "a 30-minute cluster replay matches the simulator within 0.02" so that it no longer reads as confirmation of the reversal.
  - Add "(simulated)" to the operator recommendation sentence.
  - Correct main.tex:875 ("ingress starts from the night trough and does not pay this cost"). On the 24 h replay, all of ingress's misses fall in hour 0, so the start cost is amortized, not avoided. Note that ingress's "worst h" in Table IV is a start-up effect.
- **Optional stronger remedy**: none here. See REV-11 for a non-simulated test.
- **Cost**: about 1–2 h of editing, plus a short script over the `hourly_attainment` column of `trace_v1.csv`.
- **Acceptance criteria**:
  - No sentence in the abstract or conclusion implies that a non-simulated tier shows ingress out-attaining running.
  - The kind window result appears wherever the reversal is claimed.
  - The hour-0 statement matches `trace_v1.csv`.

### REV-02: Stop calling emulated results "measured"
- **Sources**:
  - EIC W3 (Minor, conf 5)
  - R1 W6 (Minor, conf 5)
  - DA M2 (Major, conf 5)
  - Sub-claim SC-4, corroborated by 2 of 4 seats
- **Priority**: P0. **Type**: text-only, plus one regenerated result header.
- **Minimum remedy**:
  - Replace "measured" with "emulated" or "cluster" at the five sites the reviewers list:
    - §1, line 84 ("ranks the policies in the measured order")
    - the contribution bullet ("sensitivity of the measured results")
    - §5, line 485 ("Measured attainment lies…")
    - §5, line 492 ("reproduces the measured SLO attainment")
    - §7, line 634 ("the measured cluster trials")
  - Fix the source comment at line 616.
  - Then run `grep -n -i measured paper/main.tex` and audit every hit.
  - Regenerate the "MEASURED kind campaign" header of `analysis/results/slo_sensitivity.txt` as a new versioned file. Do not edit it in place.
- **Optional stronger remedy**: add a tier-vocabulary sentence near the start of §3 (measured = T4/real vLLM; emulated = kind; simulated = DES), and check every caption against it.
- **Cost**: under 1 h.
- **Acceptance criteria**: every remaining "measured" refers to T4 or real-vLLM data.

### REV-03: Correct the Knative KPA and TokenScale characterizations
- **Sources**:
  - EIC W6 (Minor, conf 3)
  - R2 W7 (Minor, conf 4)
  - R2 W2 (Major, conf 4; verified against arXiv 2512.03416)
  - Sub-claims SC-21 (corroborated by 2 of 4 seats) and SC-20 (single seat)
- **Priority**: P0. These are factual statements about cited work. **Type**: text-only.
- **Minimum remedy**:
  - **§2, KPA**:
    - KPA concurrency counts in-flight HTTP requests, which under vLLM is running + waiting, not running alone.
    - KPA's `rps` mode corresponds to the paper's ingress policy.
    - KPA's panic and stable-window algorithm is not evaluated. The oscillation result applies to the HPA average-value rule.
  - **§2 and §8 (line 919), TokenScale**:
    - TokenScale's demand signal is the input-token arrival rate divided by profiled per-instance velocity. That is offered load, not served work.
    - Remove the prediction that it would "share [qps's] lag".
    - Position ingress as the per-request, colocated, reactive-HPA analogue of TokenScale's arrival-rate demand.
- **Optional stronger remedy**: see REV-29, which adds a KPA-rule policy to the simulator.
- **Cost**: about 1 h, including rereading TokenScale §3.2 and §4.3.1.
- **Acceptance criteria**:
  - Neither system is described as using a signal it does not use.
  - The text states which paper policy each system's signal corresponds to.

### REV-04: State what each cross-tier agreement validates; lead the 2×T4 gap with the static-1 control
- **Sources**:
  - R1 W2, text part (Major, conf 5)
  - R1 W3 (Major, conf 4)
  - R2 W5 (Major, conf 4)
  - DA M6 (Major, conf 4)
  - Disagreement 5 (EIC S1 vs R1 W2), resolved as both views standing
  - Sub-claims SC-8 (text part) and SC-9 (corroborated by 2 of 4 seats)
- **Priority**: P0. **Type**: text-only, plus reanalysis of existing logs (`val_t4x2_compare.txt` and the 2×T4 request logs).
- **Minimum remedy**:
  - **Abstract and §3.5, what each agreement validates**:
    - Single-replica fidelity is in-sample: γ was grid-searched on the same rates.
    - Kind–sim agreement validates the control-loop model (HPA, KEDA, scrape, routing, drain), not the server model, because both share one T4 calibration.
  - **§5, the 2×T4 paragraph**:
    - Lead with static-1. Real attainment was 0.189, against 0.269 on kind and 0.297 in the simulator, with no scaling involved.
    - Revise "Part of the gap is startup".
  - **§3.5**: revise "operate in the overloaded regime, where all three agree".
  - **Absolute attainment**: say that emulated and simulated absolute attainment (0.32, 0.68–0.70) may be optimistic near the knee.
  - **Direction of error**: note that the direction of server-model error is unresolved. Models are optimistic at 12 req/s on the 2×T4 host (R2 W5, DA M6) but saturate earlier than the profiling T4 at 16 req/s (R1 W4).
- **Optional stronger remedy**:
  - **Reanalysis (R1 W3)**: compare static-1 per-request TTFT over time and completions/s on 2×T4 against the single-T4 profile, and recompute the burst bound with the real ready lags.
  - **New GPU run (R1 W3, DA M6, R2 W5)**: one Kaggle T4x2 session running `profile_vllm.py` single-replica at 8, 12 and 16 req/s (R2 also suggests 10 and 14), with and without the router script. This separates host from router from knee calibration.
- **Cost**:
  - Text: 1–2 h.
  - Reanalysis: a few hours.
  - GPU option: one free Kaggle session of about 30–60 min.
- **Acceptance criteria**:
  - The abstract says which model component each agreement validates.
  - The 2×T4 explanation cites the static-1 control.
  - The "where all three agree" sentence is consistent with `val_t4x2_compare.txt`.

### REV-05: Sweep running and kv-cal targets on the trace (simulated), and scope the oscillation claim to the result
- **Sources**:
  - R1 W5 (Major, conf 4)
  - R2 W6, check (a) (Major, conf 4)
  - R3 W1, "why it matters" (Major, conf 4)
  - DA M3 (Major, conf 4; one-seed probe)
  - Sub-claim SC-11, CONSENSUS-3; EIC was silent
- **Priority**: P0. **Type**: new simulator runs, plus text.
- **Minimum remedy**:
  - **Runs**:
    - On the 24 h replay, at peaks 20 and 40, with 3 thinning seeds, run:
      - running at targets {15 or 20, 30, 50, 70}
      - kv-cal at {0.03, 0.06, 0.1}
      - ingress as reference
    - Run at both the 60 s and 300 s scale-down windows.
    - Repeat on trace30.
  - **Report**: attainment, cost ratio and replica-change count as an attainment–cost frontier against ingress.
  - **Rewrite claims to match the result**:
    - If the attainment gap closes at lower targets, as the DA's one-seed probe suggests, restate the trace finding as a cost and churn result. Qualify "the ranking reverses" and "saturation signals … oscillate" with "at a target set to 80% of capacity".
    - If the gap persists, say so with the frontier as evidence.
  - **Labels and outputs**: label everything SIMULATED and write to new versioned outputs.
- **Optional stronger remedy**: add startup 82 s (R1 W5) as one more point, and a flattened `TPOT_TABLE` (slope halved) as a stand-in for faster hardware (R2 W6 check (b)).
- **Cost**:
  - The DA reports about 1 min per 24 h run (one policy, one seed) on a laptop.
  - The minimum grid is about 8 policy-targets × 2 peaks × 2 windows × 3 seeds ≈ 96 runs, or roughly 2–4 laptop-hours with `--workers 2`.
  - Trace30 adds minutes.
- **Acceptance criteria**:
  - A table or figure shows the trace outcome for each signal across at least three targets and both windows, with seed ranges.
  - The abstract and conclusion wording matches what that table shows.

### REV-06: Correct the per-trial burst-bound range and the order claim
- **Sources**:
  - R1 W7 (Minor, conf 5), upheld in Disagreement 3 against R3 S1
  - DA m4 (Minor, conf 4)
  - Orchestrator recomputation over the 35 step trials: 0.126–0.282 per trial
  - Sub-claim SC-6, a SPLIT adjudicated for R1
- **Priority**: P0. It is a factual misstatement of the paper's strongest burst evidence. **Type**: text-only.
- **Minimum remedy**:
  - Rewrite main.tex:485. Policy means lie 0.16–0.25 below their bounds, and individual trials lie 0.13–0.28 below. The bound holds in every trial.
  - Qualify "in the same order", because combined vs queue is a near-tie.
  - Optionally have `burst_bound.py` print the per-trial range to a new versioned output, so that the number traces to a file.
- **Optional stronger remedy**: see REV-32, which covers the within-policy ready-lag regression.
- **Cost**: under 1 h.
- **Acceptance criteria**: the sentence matches a results file that reports per-trial values.

### REV-07: Withdraw the generality claim for "scheduling cap before KV memory"; report the KV pool and engine configuration
- **Sources**:
  - R2 W1 (Major, conf 5)
  - R2 W6, suggestions, and R2's minor issues (engine flags, prefix-caching wording)
  - Related: EIC W2 notes that the long-prompt profile changes the KV regime
  - Sub-claims SC-18 and SC-32
- **Priority**: P0. As written, the sentence conflicts with the paper's own long-prompt data (KV usage reached 0.94). **Type**: text-only.
- **Minimum remedy**:
  - In Limitations, remove "a scheduling cap reached before KV-cache memory" from the mechanisms that "do not depend on these numbers". State the condition under which it holds: KV pool tokens > `max_num_seqs` × typical in-flight context.
  - Add to Table II:
    - KV pool size (324,704 tokens) and KV bytes per token
    - V1 engine, chunked prefill and its `max_num_batched_tokens`
    - prefix caching on, with 0% hits
    - TRITON_ATTN backend
    - CUDA-graph mode
  - Clarify that "Neither models preemption or prefix caching" refers to the emulator and the simulator.
  - Cite Sarathi-Serve for TPOT growth under chunked prefill.
- **Optional stronger remedy**: new GPU run (R2 W1). On one free T4, profile a model whose KV footprint per token is at least 4× that of Qwen2.5-1.5B, using the 256-token mix at 1–16 req/s. Report what binds first, whether preemptions occur, and running requests per req/s.
- **Cost**:
  - Text: 1 h; the flags are in `data/results_run2/server_coldstart_1.log`.
  - GPU option: one Kaggle session.
- **Acceptance criteria**:
  - No mechanism is claimed to be model-independent if it depends on KV footprint.
  - Table II lists the engine flags.

### REV-08: State the stationary-mix assumption and what it means for the ingress target
- **Sources**:
  - R2 W4, text part (Major, conf 4)
  - R3 W3, part (c) (Major, conf 4)
  - DA M5a (Major, conf 4)
  - Sub-claim SC-15, corroborated by 2 of 4 seats
- **Priority**: P0. **Type**: text-only, plus reanalysis of the Azure trace CSV that is already downloaded.
- **Minimum remedy**:
  - In §7, §8 and the recommendation, state that the replay draws lengths i.i.d. from the 256/128 mix on which the 6.4 req/s ingress target was calibrated. Request rate is therefore proportional to work by construction.
  - State that the ingress or qps target must be re-derived whenever per-request work changes.
  - Report the hourly mean and p90 of ContextTokens and GeneratedTokens for 2024-05-13. The DA found hourly mean context of 1,511–1,802 and output of 93–115, with heavier requests in quieter hours. The author must recompute and cite these from a results file.
- **Optional stronger remedy**: see REV-24 (trace replay with lengths that vary over time) and REV-27 (target misestimation).
- **Cost**: 1–2 h, including a short script over the trace CSV with output to `analysis/results/`.
- **Acceptance criteria**:
  - The recommendation sentence carries the stationary-mix caveat.
  - The hourly mix numbers trace to a results file.

### REV-09: Present the oscillation as a stability condition on elasticity, not as a property of the signal family
- **Sources**:
  - R2 W6 (Major, conf 4)
  - R3 W1 (Major, conf 4)
  - DA M3 (Major, conf 4)
  - Sub-claim SC-12, corroborated by 2 of 4 seats. Three seats each derived e ≈ 2.2 between 4 and 8 req/s; this is reproduced arithmetic from one model family.
- **Priority**: P0. **Type**: text-only.
- **Minimum remedy**: add a short paragraph or appendix equation to §8.
  - Write the AverageValue map as D(N) = ceil(N·s(λ/N)/T). Linearized around its fixed point, its slope is 1 − e, where e is the elasticity of the per-replica signal with respect to per-replica load. So e = 1 converges in one step, e > 1 alternates, and e > 2 is locally unstable.
  - Give e from the measured T4 means at each target used: about 2.2 at the running target derived at 6.4 req/s, and about 1.2–1.4 below 4 req/s.
  - Optionally include R3's integer period-2 example (2↔3 at λ = 15).
  - Note that tolerance, dead time and the 256 cap modify the result.
  - Cite a standard treatment (Hellerstein et al. 2004; Åström and Murray 2008).
  - Recompute e yourself from `trace_mechanism.txt`, and present it as the author's analysis, not the reviewers'.
- **Optional stronger remedy**: overlay the e-based prediction on the REV-05 frontier.
- **Cost**: 2–3 h.
- **Acceptance criteria**: a reader can predict from a single-replica profile whether a given target will oscillate, and the claim wording matches that condition.

### REV-10: Reword "startup, rather than the signal, sets the outcome"
- **Sources**:
  - R3 W6 (Minor, conf 4)
  - DA M1 (Major, conf 5)
  - Disagreement 4 (EIC S2 and R1's summary vs R3 and DA), resolved for rewording; R1's ready-lag regression supports the rewording
  - Sub-claim SC-7
- **Priority**: P0. This is a headline abstract sentence that conflicts with the paper's own bound. **Type**: text-only, plus reanalysis of existing logs (the detection lag per policy is already in `burst_bound.txt`).
- **Minimum remedy**:
  - In the abstract, the introduction and the conclusion, say that the replica startup caps every reactive signal far below static. Within that cap, policies rank by detection latency (ready lag minus 73 s, here 18–47 s).
  - Report detection lag per policy.
  - Fix "whatever the signal" in §5.
  - Reword the conclusion's comparison so that it does not set within-signal tuning (at most 0.06) against startup as if it were between-signal choice.
- **Optional stronger remedy**: none.
- **Cost**: about 1 h.
- **Acceptance criteria**: no sentence implies that the choice of signal is irrelevant under bursts, and detection lag appears per policy.

---

## P1: should fix

### REV-11: Non-simulated test of the trace reversal
- **Sources**:
  - EIC W1, stronger remedy
  - R1 W1 (Major, conf 4)
  - DA M4 remedy
  - Sub-claim SC-2, a SPLIT. Disagreement 2 resolved this as should-fix, with **R1's dissent recorded**: R1 holds that hardware validation is needed. Answer it explicitly.
- **Priority**: P1. **Type**: new kind runs. The optional part needs new GPU runs.
- **Minimum remedy**: if you do not run it, explain in the response letter why the rescoped claim from REV-01 and REV-05 stands without it.
- **Stronger remedy** (any one):
  - **(a) Kind, trough start**: replay a window that starts in the trough on kind, with ingress, running and static-3 at 2–3 seeds:
    - the EIC's version: a multi-hour window such as 02:00–06:00 or 12:00–16:00 UTC at peak 20
    - the DA's version: a 30–60 min window, or every policy started at the static reference size
  - **(b) Simulator, kind, then 2×T4 (R1)**: a 20–30 min undershoot schedule (steady 9.5 req/s, or a 12 → 5 → 12 req/s triangle) with at most 2 replicas, for running, ingress and static-2, at 2–3 seeds. Run it in the simulator first, then on kind, then on 2×T4 with `validation/two_replica_t4.py`.
  - **(c) 2×T4 thinned trace (EIC)**: thin the trace so that its peak fits two replicas, and run it on 2×T4.
  - Design it after REV-05, so that it tests the claim as it stands after revision.
- **Cost**:
  - (a) about 2 h of kind time (DA's short version) up to about 4 h per trial, or 24–36 h in total (EIC's version)
  - (b) minutes in the simulator, about 1–2 h on kind, and one or two Kaggle sessions
  - (c) one or two Kaggle sessions
- **Acceptance criteria**: either a non-simulated result for the revised trace claim is reported with its tier label, or the response letter answers R1 W1.

### REV-12: Scope the title and abstract to the tested setting
- **Sources**: EIC W2 (Minor, conf 4). Related: R2 W1. Sub-claim SC-19.
- **Priority**: P1. **Type**: text-only.
- **Minimum remedy**:
  - Name Qwen2.5-1.5B and the short (median 256-token) prompts in the abstract's first sentence on the measured setup.
  - Scope the operator advice in the conclusion in the same sentence that gives it.
  - Say which parts are expected to transfer (the convexity condition, startup-dominated bursts) and which are not (thresholds).
- **Optional stronger remedy**: add a scoping subtitle, or drop the question form of the title.
- **Cost**: under 1 h.

### REV-13: Tier labels and "GPU time" in the abstract, introduction and conclusion
- **Sources**: EIC W4 (Minor, conf 5). Sub-claim SC-5.
- **Priority**: P1. **Type**: text-only.
- **Minimum remedy**:
  - Write "pod-seconds (a proxy for GPU time)".
  - Add "(emulated)" and "(simulated)" to the numbers in introduction paragraph 3 and to the conclusion's cost sentence ("1.2–2.2 times").
- **Cost**: under 1 h.

### REV-14: Document the search behind "closest prior comparison", or soften it
- **Sources**: EIC W5 (Minor, conf 4). Integrity advisory ADV-E5-1. Sub-claim SC-23.
- **Priority**: P1. **Type**: text-only.
- **Minimum remedy**: write "the closest prior comparison we found".
- **Optional stronger remedy**:
  - Add one sentence on the search: sources, queries, cut-off date.
  - Cite Liu & Hu's hindsight-tuned static baseline as agreeing with the burst result (integrity item N4).
- **Cost**: under 1 h for the minimum; a few hours for a documented search.

### REV-15: Restructure the contribution list
- **Sources**: EIC W7 (Minor, conf 4). Related: R2 W3 ("reads as a configuration study"). Sub-claim SC-24.
- **Priority**: P1. **Type**: text-only.
- **Minimum remedy**: reduce the list to 3–4 bullets:
  - the regime-dependent answer
  - the mechanisms: the burst bound and the elasticity condition
  - the practical findings: the KV default is unreachable with short prompts, and the emulator's TTFT definition
  - the three-tier methodology and the artifact

  Say plainly that the burst result confirms prior work (Gandhi et al.; Liu & Hu).
- **Cost**: about 1 h.

### REV-16: Put the 300 s window in the trace table
- **Sources**: EIC W8 (Minor, conf 5); R3 minor issue (the caption should name the 60 s window). Sub-claim SC-14, corroborated by 2 of 4 seats.
- **Priority**: P1. **Type**: text-only. The data already exist in `trace_stab300_summary.txt`.
- **Minimum remedy**:
  - Add 300 s columns or a second compact table.
  - Name the window in each caption.
  - State that the 300 s run omits ttft and the floor variants.
- **Optional stronger remedy**: run ttft and the floor variants at 300 s, which needs new simulator runs.
- **Cost**: 1 h, or about 1 laptop-hour for the optional runs.

### REV-17: Held-out server-model check and multi-seed calibration
- **Sources**: R1 W2, parts (b) and (c) (Major, conf 5). Sub-claim SC-26.
- **Priority**: P1. **Type**: new simulator runs against data already measured.
- **Minimum remedy**:
  - Run the simulator single-replica with the long-prompt length distribution (median 1,024) at 0.5–16 req/s.
  - Report TTFT, TPOT, goodput and KV against `data/results_longctx_run1`, which was not used in calibration.
  - Report calibration (`sim/calibrate.py`) over more than one seed.
- **Cost**: about 1–2 laptop-hours.
- **Acceptance criteria**: an out-of-sample fidelity table, or one sentence giving its result, labelled SIMULATED vs MEASURED.

### REV-18: Server-model sensitivity in the trace regime
- **Sources**: R1 W4 (Major, conf 4). Related to the error-direction tension with R1 W3, R2 W5 and DA M6 recorded in the letter. Sub-claim SC-10.
- **Priority**: P1. **Type**: new simulator runs.
- **Minimum remedy**:
  - Set `TPOT_SCALE` so that the simulator's moderate-overload throughput matches the 16 req/s measurement (about 8.9 req/s).
  - Rerun trace30 and one 4–6 h trace segment that includes the evening decline, for running, kv-cal and ingress.
  - Report whether the attainment gap survives.
  - Qualify the §3.5 statement that the knee matters only at 16 req/s.
- **Optional stronger remedy**: also run an optimistic-direction variant matched to the 2×T4 static-1 gap, to bracket the error in both directions.
- **Cost**: about 1–2 laptop-hours.

### REV-19: Multiplicity and small-n reporting
- **Sources**: R1 W8 (Minor, conf 5); DA m3 (Minor, conf 5). Sub-claim SC-27.
- **Priority**: P1. **Type**: text-only, plus reanalysis of `paired_stats.txt`.
- **Minimum remedy**:
  - Either declare the paired comparisons descriptive, or apply Holm within each load.
  - Soften "running beats kv-cal" (0.012 [0.001, 0.023]).
  - State the exact Wilcoxon p floor of 0.0625 at n = 5, if those tests are mentioned.
  - Report the n = 2 trace30 result and the n = 3 results as per-seed values.
  - Qualify "the best reactive policies" in the abstract, since the step intervals include zero.
- **Cost**: about 1–2 h.

### REV-20: Floor variants at peak 40
- **Sources**: R1 W9 (Minor, conf 4). Sub-claim SC-28.
- **Priority**: P1. **Type**: reanalysis of existing logs, with an optional new simulator run.
- **Minimum remedy**:
  - Count the syncs at which the floor of two binds at peak 40.
  - Correct "a floor of two is never binding" if needed.
  - Add per-seed ranges to Table IV; they are already in `trace_v1.csv`.
- **Optional stronger remedy**: add a perturbation seed (initial replica count or HPA phase) for the oscillating policies.
- **Cost**: a few hours.

### REV-21: Thinning and burstiness
- **Sources**: R1 W10 (Minor, conf 4); DA M5b. Sub-claim SC-29.
- **Priority**: P1. **Type**: text-only, with optional reanalysis.
- **Minimum remedy**: change "thinning keeps the trace's bursts" to "keeps the diurnal and minute-scale rate shape". Independent thinning scales the excess dispersion by p.
- **Optional stronger remedy**: report the dispersion index of 10 s counts for the original and thinned arrivals.
- **Cost**: under 1 h, or 1–2 h with the reanalysis.

### REV-22: The burst cost ratio is a lower bound
- **Sources**: R1 W11 (Minor, conf 4). Sub-claim SC-30.
- **Priority**: P1. **Type**: text-only. The simulator's +120 s figures already exist.
- **Minimum remedy**: where "1.8 times" first appears, say that the +30 s window truncates the reactive policies' tail. Give the simulator's +120 s ratio, labelled SIMULATED, beside it.
- **Cost**: under 1 h.

### REV-23: Position the recommendations against deployed practice
- **Sources**: R2 W3 (Major, conf 4; sources checked 2026-12-07). Sub-claim SC-22.
- **Priority**: P1. **Type**: text-only.
- **Minimum remedy**:
  - Add a short paragraph to §2 or §9 that maps each policy to the systems that use it:
    - Ray Serve `target_ongoing_requests` → running
    - Knative KPA concurrency → running + waiting
    - Knative `rps` → ingress
    - AIBrix and the llm-d WVA → KV and queue
    - HeteroScale and TokenScale → load-proportional signals
  - Engage AIBrix's stated position against QPS and concurrency signals.
  - Say which positions the results support or contradict, and in which regime.
  - Add the missing references (Ray Serve LLM docs, Knative rps docs, GIE).
- **Cost**: 2–3 h.

### REV-24: Trace replay with lengths that vary over time
- **Sources**: R2 W4, step 2 (Major, conf 4); DA M5 remedy. Sub-claim SC-15.
- **Priority**: P1. **Type**: new simulator runs.
- **Minimum remedy**: if REV-08's hourly mix shows meaningful variation, rerun `sim/trace_study.py` for ingress, running and kv-cal with per-request lengths taken from the trace, rescaled by one constant into the calibrated range.
- **Optional stronger remedy**: one run with a deliberate mix shift of ±30% that the target is not re-tuned for (DA).
- **Cost**: about 1–3 laptop-hours.

### REV-25: Scope the 2×T4 claim in the abstract
- **Sources**: R2 minor issue (abstract) [SEVERITY-SOURCE: letter-fallback]; R3 W7a (Minor, conf 5); DA m7 (Minor, conf 4). Sub-claim SC-31, corroborated by 2 of 4 seats.
- **Priority**: P1. **Type**: text-only.
- **Minimum remedy**: write "real vLLM on two T4 GPUs, with a scripted HPA in place of Kubernetes (three seeds; running and kv-cal swapped; at most two replicas), preserves the burst ranking…". Say that the test checks the ordering of first scale-up times, not overshoot or oscillation.
- **Cost**: under 1 h.

### REV-26: Separate signal from controller on the trace
- **Sources**: R3 W2 (Major, conf 4); DA M3 and DA's "Unexamined Premise". Sub-claim SC-13.
- **Priority**: P1. **Type**: new simulator runs, plus a simulator feature.
- **Minimum remedy**:
  - Add an HPA `behavior.scaleDown.policies` rate limit to the simulator (1 pod per 60 s and per 120 s).
  - Run running, kv-cal and ingress on trace30.
  - If the picture changes, repeat on the 24 h replay with 3 seeds.
  - Scope the abstract sentence to "with the HPA's default scale-down behavior (no rate limit)".
  - If the rate limit is added to `POLICIES`, keep `cluster/policies/generate.py` in sync.
- **Optional stronger remedy**: per-HPA tolerance (Kubernetes 1.33+) and the scale-up stabilization window as further knobs.
- **Cost**: a few hours of code plus 1–2 laptop-hours of runs.

### REV-27: Ingress under capacity misestimation; feedforward plus feedback trim
- **Sources**: R3 W3, parts (a) and (b) (Major, conf 4). Sub-claim SC-16.
- **Priority**: P1. **Type**: new simulator runs.
- **Minimum remedy**: rerun ingress on trace30 and the 24 h replay with its target misset by ±25% and ±50%.
- **Optional stronger remedy**: test the paper's own untested suggestion as a two-trigger policy: ingress at 6.4 plus running at a high "alarm" target such as 150, taking the max. Mirror it in `cluster/policies/generate.py`.
- **Cost**: about 1–2 laptop-hours.

### REV-28: Node-level cost and longer dead time on the trace
- **Sources**: R3 W4 (Major, conf 4); DA m6 (Minor, conf 3). Direction disagreement 6 is unresolved on current evidence. Sub-claim SC-17.
- **Priority**: P1. **Type**: reanalysis of existing logs (replica timelines). The optional part needs new simulator runs.
- **Minimum remedy**:
  - Post-process the 24 h replica timelines under a node model: k replicas per node, with a node released 10 min after its last pod. Report cost ratios for ingress, running and static.
  - Add one sentence per effect in §7 giving its direction.
- **Optional stronger remedy**: run ingress, running and running-floor2 at startup 180 s and 300 s on the trace (about 18 runs).
- **Cost**: a few hours, plus about 1 laptop-hour for the optional runs.

---

## P2: optional

### REV-29: Add a KPA-rule policy to the simulator
- **Sources**: EIC W6, cheap remedy (Minor, conf 3). Sub-claim SC-21.
- **Type**: new simulator runs.
- **Remedy**: stable window 60 s, panic window 6 s with a 2× threshold, and no scale-in while panicking. Run it on the step load and the 24 h trace with 3 seeds.
- **Cost**: a few hours of code plus about 1 laptop-hour.

### REV-30: Thin out the numbers in the abstract
- **Sources**: EIC W9 (Minor, conf 4). Sub-claim SC-25.
- **Type**: text-only.
- **Remedy**: open with the one-sentence regime answer. Keep about five numbers and move the rest to the body.
- **Cost**: about 1 h.

### REV-31: Small numeric and wording fixes
- **Sources**: EIC minor issues; R1 minor issues; R3 minor issues. Sub-claim SC-39.
- **Type**: text-only.
- **Remedy**:
  - "within 0.09" → "0.093 (running-floor2, ramp)" or "under 0.1" (EIC, R1)
  - name the window behind α's 7.85 req/s (R1)
  - give the per-seed 2×T4 paired differences (R1)
  - move the repo path out of running text (EIC)
  - add a source comment for `trace_stab300_summary.txt` (EIC)
  - name the policy in "cutting startup from 73 s to 30 s nearly doubled it" (R3)
  - note that HPA tolerance is configurable per HPA (R3)
- **Cost**: about 1 h.

### REV-32: Ready-lag regression and sync-phase noise
- **Sources**: R1 W7, second part (Minor, conf 5); R1 Q3. Sub-claim SC-37.
- **Type**: reanalysis of existing logs, with optional new simulator runs.
- **Remedy**:
  - Report the within-trial regression of attainment on ready lag. R1 found R² = 0.96 across 25 trials; recompute it.
  - Report the quantization of ready lag at about 85, 100 and 115 s.
  - Optionally pair or randomize the scrape and sync phase in the simulator.
- **Cost**: a few hours.

### REV-33: Ingress counter is client-side
- **Sources**: R2 W8 (Minor, conf 4). Sub-claim SC-33.
- **Type**: text-only.
- **Remedy**: say in §3.3 that the kind counter is exported by the load generator. Name deployable equivalents (Envoy or GIE request counters, Knative `rps`).
- **Cost**: under 1 h.

### REV-34: Load-aware routing on the trace
- **Sources**: R2 W9 (Minor, conf 4); DA's "Missing Stakeholders". Sub-claim SC-34.
- **Type**: text-only, with optional new simulator runs.
- **Remedy**: cite GIE and llm-d routing in §2 and §8. Optionally add the existing least-request option to `trace30.py` for running and ingress.
- **Cost**: about 1 h, plus under 1 laptop-hour.

### REV-35: Break down the 73 s cold start
- **Sources**: R2 minor issue. Sub-claim SC-38.
- **Type**: reanalysis of existing logs (`coldstart.json`, server logs).
- **Remedy**: say where the roughly 50 s outside weight load, model load and graph capture goes.
- **Cost**: 1–2 h.

### REV-36: Draining pods in the cluster signal
- **Sources**: R3 W5 (Minor, conf 3). Sub-claim SC-35.
- **Type**: reanalysis of existing logs, with optional new simulator runs.
- **Remedy**:
  - Check `runs/trace30_kind_v1/*/prometheus.json` for series from pods after their removal time in `pods.jsonl`.
  - If they are present, either add a `count_draining` option to the simulator and rerun trace30, or document the difference in §3.5.
  - Check whether this explains the running pod-seconds gap (+14%) and the running-floor2 gap.
- **Cost**: a few hours.

### REV-37: Measure "replicas needed" against capacity as well
- **Sources**: R3 W8 (Minor, conf 4); R1's Analysis Methods comment. Sub-claim SC-36, corroborated by 2 of 4 seats.
- **Type**: reanalysis of existing logs.
- **Remedy**: report the under-provisioned fraction against λ/7.85 alongside λ/6.4 in `trace_mechanism.txt` and in the text.
- **Cost**: about 1 h.

### REV-38: Devil's Advocate presentation points
- **Sources**: DA m1, m2, m5 (Minor, conf 4–5). Sub-claim SC-40. These are DA-only.
- **Type**: text-only.
- **Remedy**:
  - Replace "all but a handful of requests" with counts or "about 0.05%".
  - Say in Table IV's caption that mean replicas include draining pods (queue 9.20 and 18.28 vs maxima of 8 and 16).
  - When counting policies, note that the seven policies form about four signal families.
- **Cost**: under 1 h.

---

## Source-traceability checklist (no work order implied)

- [ ] REV-01 `must_fix`: rescope the trace reversal and the cluster-replay corroboration; correct the hour-0 sentence
- [ ] REV-02 `must_fix`: replace "measured" for emulated results
- [ ] REV-03 `must_fix`: correct the KPA and TokenScale characterizations
- [ ] REV-04 `must_fix`: state what each cross-tier agreement validates; lead with the static-1 control
- [ ] REV-05 `must_fix`: trace target sweep (simulated); scope the oscillation claim
- [ ] REV-06 `must_fix`: per-trial burst-bound range
- [ ] REV-07 `must_fix`: KV-cap generality; KV pool and engine flags
- [ ] REV-08 `must_fix`: stationary-mix caveat; hourly mix from the trace
- [ ] REV-09 `must_fix`: elasticity stability condition
- [ ] REV-10 `must_fix`: reword startup vs signal; report detection lag
- [ ] REV-11 to REV-28 `should_fix`
- [ ] REV-29 to REV-38 `consider`
