# Peer Review Report — Stage 3, Seat EIC (Journal-Fit Reviewer)

## Manuscript Information
- **Title**: Which Signal Should LLM Inference Scale On? A Controlled Comparison of Reactive Kubernetes Autoscaling Signals Calibrated to Measured vLLM Behavior
- **Manuscript**: `paper/main.tex` at commit 4b8667b, with `fidelity_table.tex`, `routing_table.tex`, `refs.bib` (13 pages, IEEEtran conference format)
- **Review Date**: 2026-12-07
- **Review Round**: Round 1 (Stage 3 full-mode panel)
- **Target**: arXiv preprint, cs.DC (no journal)

## Reviewer Information

### Reviewer Role
Journal-Fit Reviewer (contract role: eic)

### Reviewer Identity
I'm a program-committee member for systems conferences (SoCC, Middleware, EuroSys workshops). I triage cs.DC preprints on ML-serving infrastructure and have seen many "we compared knobs X, Y, Z" papers.

### Review Focus
Whether the contribution is more than a configuration study. Whether the regime-dependent answer is the real headline and is supported at the evidence tier the paper claims. Whether the novelty positioning against HeteroScale, Liu & Hu and Knative KPA holds. Whether the title and abstract promise more generality than one 1.5B model on one T4 supports.

### Disclosures
- `criteria_binding_unavailable`: no target-criteria binding or sprint contract JSON exists. The dimensions D1–D5 are my own, derived from Card #1 and committed before reading in `pipeline/stage3_phase1_eic.md`. I make no venue-alignment claim beyond general cs.DC norms.
- I did not run the sprint-contract checker scripts. I spot-checked four claims against `analysis/results/` (`trace_stab300_summary.txt`, `burst_bound.txt`, `kind_trace30_kind_v1_summary.txt`, and the abstract's trace numbers). All four matched. I did not audit the simulator internals.

## Overall Assessment

### Recommendation
**Minor Revision** (for arXiv posting). The condition: W1 must be addressed, at least through the textual remedy.

### Confidence Score
4. This is within my area (cs.DC autoscaling and ML serving). I did not verify numbers beyond the spot checks.

### Calibration Status
`NOT_CALIBRATED`

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D1 Contribution clarity | Phase 1 commitment, Card #1 focus 1 | PARTLY_MEETS | text: §1 "The short answer is that the best signal depends on how fast the load changes" | The regime-dependent answer is stated early. But eight contribution bullets dilute it, and the burst half is largely confirmatory. | none identified | yes: it shapes the framing revisions |
| D2 Originality and positioning | Phase 1, Card #1 focus 2, ADV-E5-1 | PARTLY_MEETS | text: §2 "The closest prior comparison of scaling signals is HeteroScale" | The related work is broad and accurate as far as I can tell. The "closest" claim has no documented search, and KPA's own rule is not tested. | I did not run a literature search myself | no: wording fix |
| D3 Significance and actionability | Phase 1, Card #1 focus 3 | MEETS | text: §9 "we suggest scaling on requests arriving at the gateway" | The guidance is concrete and practitioner-relevant, and the limitations are candid. Its strength depends on W1. | The guidance rests on short prompts and a 1.5B model | yes, via W1 |
| D4 Structural coherence and scope honesty | Phase 1 | PARTLY_MEETS | text: §5 "Measured attainment lies 0.16--0.25 below each bound" | Tier labels are mostly good (captions say SIMULATED and the abstract flags the full day as simulated). There are local slips: "measured" is used for emulated results, and "GPU time" for emulated pods. | none identified | no: local fixes |
| D5 Venue fit | Phase 1 | MEETS | text: §2 "Reactive autoscaling on Kubernetes" | Squarely in cs.DC. The references cover the systems community (OSDI, SoCC, ATC, HPCA). At 13 pages it is fine for arXiv but would need cutting for a 12-page SoCC submission. | none identified | no |

contract_role: eic

## Dimension Scores

### D1: Contribution clarity
score: warn
trigger: "contribution present but buried"

### D2: Originality and positioning
score: warn
trigger: "claims without a documented search"

### D3: Significance and actionability
score: pass

### D4: Structural coherence and scope honesty
score: warn
trigger: "isolated places where tier labels are missing or ambiguous"

### D5: Venue fit
score: pass

## Review Body

### Summary Assessment
The paper asks which metric a reactive HPA/KEDA autoscaler should use for vLLM. It answers with three evidence tiers:
- **Measured:** a three-session T4 profile of Qwen2.5-1.5B, plus a long-prompt session.
- **Emulated:** 80 + 20 + 15 + 8 kind trials against a calibrated emulator.
- **Simulated:** a discrete-event simulator calibrated to the T4 and checked against the cluster, used for sweeps and a 24-hour Azure trace replay.

A small 2×T4 real-vLLM check sits on top.

The answer is regime-dependent:
- **Short bursts:** startup delay, not the signal, sets attainment. A signal-independent bound explains the ranking.
- **Diurnal trace:** load-proportional signals (ingress, qps) win. The saturation signals (running, KV) oscillate because they grow faster than load under the HPA's proportional rule.

This is more than a configuration study. The burst bound and the Little's-law convexity argument are mechanisms that transfer beyond the T4 numbers. Two practical findings are useful to the community: a KV threshold of 0.8 is unreachable with short prompts, and the emulator's TTFT metric excludes queueing time. Tier hygiene is better than in most papers of this kind.

The main weakness is W1. The reversal that drives the operator recommendation is supported for attainment only in simulation. The one cluster replay of the trace shows the opposite attainment order, and the abstract's "matches the simulator within 0.02" can be read as a confirmation it is not. There are smaller issues with framing, positioning and tier vocabulary.

For an arXiv cs.DC preprint I recommend Minor Revision. At minimum, W1 needs a scoped restatement. A cheap kind run would make it substantially stronger.

### Strengths

#### S1: Cross-tier fidelity is quantified, not asserted
Each tier is checked against the one below it:
- Table 2 (fidelity) compares T4, emulator and simulator for a single replica, and states where they disagree (16 rps knee, emulator TTFT inflation).
- Kind vs sim agrees within 0.05, with Spearman 0.97.
- The 2×T4 run checks the emulated ranking on real vLLM, and reports the 0.08–0.14 attainment gap rather than hiding it.

For a laptop-and-free-GPU budget this is a well-designed evidence ladder, and the design choice deserves to be visible to cs.DC readers.
**Evidence Anchor**: `table: Table tab:fidelity (single-replica fidelity, T4 vs emu vs sim)`

#### S2: A signal-independent burst bound turns a ranking into an explanation
The bound in §5 is computed only from when the first added replica becomes ready. It reproduces the policy order in every trial. This is the strongest argument that the burst result is about timing, not signal choice, and it lifts the paper above a knob comparison.
**Evidence Anchor**: `text: §5 "bounds attainment at 0.52 for kv-cal, 0.50 for running, 0.43 for combined"`

#### S3: The convexity mechanism is grounded in measured data and generalises
The argument that running requests grow faster than load, combined with the HPA's average-value rule, explains the oscillation. It rests on measured per-rate running counts (2.4, 3.8, 8.9 per req/s), not on the simulator. It applies to any server whose per-token latency grows with batch, which is the most transferable insight in the paper.
**Evidence Anchor**: `text: §8 "the mean number of running requests per request/s of offered load was 2.4 at 1 request/s"`

#### S4: Concrete, falsifiable practitioner findings
Two findings are directly actionable and correct published defaults or tools:
- The 0.8 KV default (llm-d WVA) never fires with 256-token prompts, and fires only far past capacity with 1,024-token prompts.
- llm-d-inference-sim's TTFT metric omits queueing.
**Evidence Anchor**: `text: §5 "kv-default stayed at one pod in all ten trials, identical to having no autoscaler"`

#### S5: Candid limitations, paired design, released artifact
The paper is built and reported in ways that make it easy to trust and reproduce:
- Paired seeds with t-intervals.
- Explicit statements of what was not tested (CPU/GPU utilization, token-rate signals, autoscaling under long prompts).
- A 60 s-vs-300 s robustness check added rather than hidden.
- Full logs released.
**Evidence Anchor**: `text: §10 "we have not run autoscaling policies in that regime"`

### W1: The trace reversal, which drives the operator recommendation, has no non-simulated support for attainment
**Problem**: The conclusion recommends scaling on gateway arrivals. That rests on the 24 h trace result, in which ingress beats running on attainment and cost. The full day is simulated, which the abstract says.

The only non-simulated trace evidence is the 30-minute kind replay (2 seeds). There, running attained more than ingress: kind 0.91 vs 0.85, sim 0.91 vs 0.87, consistent with `analysis/results/kind_trace30_kind_v1_summary.txt`. The paper attributes this to the window starting at one replica in a busy period. That is plausible, but untested on the cluster.

The kind window therefore validates simulator fidelity, oscillation and cost (running 42 replica changes, about 2× pod-seconds). It does not validate the attainment reversal. The 2×T4 run did not include the trace. Yet the abstract's sentence "a 30-minute cluster replay matches the simulator within 0.02" sits directly after the reversal claim, where a reader will take it as confirmation.

**Evidence Anchor**: `text: §8 "On this window ingress attained 0.066 less than running"`

**Why it matters**: The regime-dependent answer is the paper's headline and its most cited takeaway for operators. Its attainment half currently rests on one tier, while the abstract's framing implies two.

**Suggestion**:
- **Minimum, no new data:** in the abstract and conclusion, state what the cluster replay does and does not confirm. For example, the cluster reproduces the simulator's numbers and the oscillation and cost penalty of running, but on that window running out-attained ingress, so the full-day attainment ranking is simulated only.
- **Stronger, laptop-feasible:** replay on kind a multi-hour window that starts at the night trough (for example 02:00–06:00 or 12:00–16:00 UTC at peak 20), with ingress, running and static-3, 2–3 seeds. That is roughly 4 h per trial on the existing harness. It tests the reversal under the full-day starting condition the paper says matters.
- **Optional, Kaggle:** thin the trace so peak load fits two replicas (about 5–6 req/s), and run ingress vs running vs static-2 on the existing 2×T4 harness. This checks the convexity-driven oscillation on real vLLM.

**Severity**: Major
**Confidence**: 4 — core expertise: autoscaling evaluation methodology; numbers spot-checked against analysis/results

### W2: The title promises a general answer from one small model on one older GPU
**Problem**: The question-form title ("Which Signal Should LLM Inference Scale On?") reads as a general prescription. The abstract names the T4 and, for the KV finding only, 256-token prompts. It never says the model is 1.5B parameters, or that every autoscaling experiment used short prompts. The conclusion's operator advice is stated without scope until its last sentence.

The limitations section (§10) argues that the mechanisms are independent of these numbers but every threshold is not. That argument belongs near the claims.

**Evidence Anchor**: `text: title "Which Signal Should LLM Inference Scale On?"`

**Why it matters**: cs.DC readers who skim title and abstract will take the recommendation to 70B-class models on H100s with long contexts, where KV pressure, capacity per replica and startup times differ. §6's own long-prompt profile shows the KV regime changes.

**Suggestion**:
- Add "Qwen2.5-1.5B" and "short (256-token) prompts" to the abstract's first measured-setup sentence.
- Consider a scoping subtitle, for example "…: A Calibrated Case Study on a Single-GPU Model", or drop the question form.
- In the conclusion, scope the operator advice to the tested regime in the same sentence. Then name which parts you expect to transfer (the convexity mechanism, the startup-dominated bursts) and which you do not (thresholds).

**Severity**: Minor
**Confidence**: 4 — journal-fit judgement on framing

### W3: "Measured" is used for emulated cluster outcomes
**Problem**: The paper uses "measured" both for the T4 profile and for kind (emulated) results:
- §5: "Measured attainment lies 0.16--0.25 below each bound" and "reproduces the measured SLO attainment within 0.05". Both refer to kind trials. The script output `burst_bound.txt` itself is headed "kind cluster (emulated)".
- §7 intro calls the SLO-sensitivity input "the measured cluster trials", while the same section's paragraph heading says "(emulated)".
- §1 says the bound "ranks the policies in the measured order".

**Evidence Anchor**: `text: §5 "Measured attainment lies 0.16--0.25 below each bound"`

**Why it matters**: The paper's credibility rests on keeping measured, emulated and simulated separate. A reader of §5 could believe the burst bound was validated on hardware.

**Suggestion**: Reserve "measured" for T4 / real-vLLM data. Replace with "emulated" or "cluster" in §1 (line 84), §5 (lines 485, 492), §7 (line 634) and the source comment at line 616. Run one `grep -n -i measured` pass to confirm.

**Severity**: Minor
**Confidence**: 5 — verified each occurrence in main.tex

### W4: The abstract and introduction report emulated and simulated results without tier labels, and call emulated pods "GPU time"
**Problem**: The abstract labels the full-day result simulated, but the burst numbers (32%, 68–70%, 1.8×) are emulated and are costed as "GPU time". Emulated pods hold no GPU; pod-seconds are a GPU proxy. The intro's paragraph 3 presents the emulated burst result and the simulated trace result ("On a day of production traffic … reactive scaling does save GPU time") with no tier label. The conclusion's "1.2–2.2 times the static reference" is also unlabelled in its sentence.

**Evidence Anchor**: `text: Abstract "at 1.8 times the GPU time"`

**Why it matters**: The abstract and intro are what most readers see. Unlabelled numbers there undo the careful labelling inside the body.

**Suggestion**:
- Write "pod-seconds (a proxy for GPU time)" in the abstract and intro.
- Add "(emulated)" and "(simulated)" in intro paragraph 3 and in the conclusion's cost sentence.

**Severity**: Minor
**Confidence**: 5 — direct reading of text

### W5: The "closest prior comparison" claim has no documented search (ADV-E5-1)
**Problem**: §2 asserts that HeteroScale is the closest prior comparison of scaling signals, and builds its novelty claim on what HeteroScale omitted. No search procedure (sources, queries, date) is described.

**Evidence Anchor**: `text: §2 "The closest prior comparison of scaling signals is HeteroScale"`

**Why it matters**: A cs.DC PC member's first question will be "what about X?". An unsupported superlative invites that, and a single missed comparison would undercut the framing.

**Suggestion**: Either add one sentence describing the search (for example, arXiv cs.DC/cs.LG plus the OSDI/SoCC/EuroSys/ATC 2023–2026 proceedings, with the queries used and a cut-off date), or soften to "the closest prior comparison we found". Also consider citing Liu & Hu's hindsight-tuned static baseline as agreement with the burst result (open item N4). This honestly positions the burst half as confirmatory, which strengthens the trace half's claim to novelty.

**Severity**: Minor
**Confidence**: 4 — integrity report advisory plus reading of §2

### W6: Knative KPA, the default in KServe, is named as close to "running" but its rule is not tested
**Problem**: §2 says KPA scales on in-flight requests, "a signal close to our running policy", and has a panic mode that does not scale in. The paper's strongest trace finding is that running-request signals oscillate under scale-in. KPA's no-scale-in panic mode and stable-window averaging are exactly the mechanisms that might suppress that oscillation. Operators on KServe, probably the largest single user group for this paper, cannot tell whether the finding applies to them.

**Evidence Anchor**: `text: §2 "a signal close to our running policy"`

**Why it matters**: It limits actionability for a large audience and leaves an obvious reviewer question open.

**Suggestion**:
- **Cheap:** add a KPA-rule policy to the simulator (stable window 60 s, panic window 6 s with a 2× threshold, no scale-in while panicking) and run it on the 24 h trace (three seeds) and the step load.
- **Alternative:** state explicitly that KPA's algorithm is not evaluated, and that the oscillation result applies to the HPA average-value rule only.

**Severity**: Minor
**Confidence**: 3 — I know KPA's documented behaviour; I have not checked how the simulator would need to change

### W7: The contribution list reads as an inventory and mixes findings with methodology
**Problem**: The introduction lists eight contributions. Some are datasets or methods (profile, emulated comparison, sweeps, trace replay, 2×T4 run, artifact) and some are findings (mechanisms, emulator TTFT bug). The insights that make this more than a configuration study are buried in bullet 3, alongside routine items: the burst bound, the convexity-driven oscillation, and KV-default unreachability. The burst conclusion (startup dominates, static wins for short bursts) is largely expected from Gandhi et al. and Liu & Hu.

**Evidence Anchor**: `text: §1 "A simulated 24-hour replay of the Azure LLM inference trace"`

**Why it matters**: PC members triage on the contribution list. As written, it invites the "configuration study" verdict that the paper's mechanisms actually refute.

**Suggestion**: Reduce to three or four bullets:
1. The regime-dependent answer.
2. Two mechanisms: the signal-independent burst bound, and convexity under the proportional rule.
3. Practical findings: KV default unreachable with short prompts, emulator TTFT definition.
4. A low-cost three-tier methodology with quantified fidelity, plus the artifact.

Say plainly that the burst result confirms prior work.

**Severity**: Minor
**Confidence**: 4 — framing judgement

### W8: The trace table shows only the non-default 60 s window
**Problem**: Table 4 (the trace) uses the 60 s scale-down window. The results at the Kubernetes default of 300 s, which matter more to operators and narrow the gap substantially (running 0.994 vs 0.920 at peak 20), appear only in prose. The 300 s run also omits the ttft and floor variants without saying so.

**Evidence Anchor**: `table: Table tab:trace (SIMULATED 24 h replay), 60 s stabilization only`

**Why it matters**: Readers compare against defaults. The headline table currently shows the more dramatic, non-default configuration.

**Suggestion**: Add the 300 s columns, or a compact second table, from `analysis/results/trace_stab300_summary.txt`. State which policies the 300 s run covered.

**Severity**: Minor
**Confidence**: 5 — checked against trace_stab300_summary.txt

### W9: The abstract is overloaded with numbers
**Problem**: The abstract carries about twenty numeric ranges: two fidelity bounds, burst attainments, cost ratios at two windows, and trace attainments at two windows. The regime-dependent headline gets lost.

**Evidence Anchor**: `text: Abstract "they attained 0.94--0.995 at 1.2--2.2 times the cost"`

**Why it matters**: arXiv readers decide from the abstract. Density hides the contribution.

**Suggestion**: Keep about five numbers: 73 s startup, static vs best-reactive burst attainment, ingress trace attainment and cost, and the saturation-signal cost at the default window. Move the rest to the body. Lead with the one-sentence regime answer.

**Severity**: Minor
**Confidence**: 4 — editorial judgement

### Detailed Comments

#### Journal Fit
The paper fits squarely in cs.DC: Kubernetes autoscaling, control loops, queueing, LLM-serving infrastructure. The style is plain and systems-community appropriate. The references span OSDI/SoCC/ATC/HPCA plus the relevant practitioner docs. At 13 IEEE two-column pages it is fine for arXiv. For a SoCC/Middleware submission, §7 would need compressing, perhaps with the routing table and the per-knob prose moved to an appendix.

#### Originality
Originality is moderate to good. The burst-regime finding is confirmatory (Gandhi et al.; Liu & Hu). The original parts are:
- the signal-independent bound;
- the Little's-law convexity explanation of running/KV oscillation under the HPA average-value rule, which extends HeteroScale's TTFT observation to signals it did not evaluate;
- the KV-default and emulator-TTFT findings;
- the low-cost, quantified three-tier methodology.

The paper should claim these and not the comparison per se.

#### Significance
Operators would act on the advice: prefer arrival-rate signals, provision floors for troughs, invest in cold start over signal tuning for bursts. The advice is cheap to adopt. Its strength is capped by W1 (attainment reversal simulated only) and W6 (KServe/KPA users). The 1.5B/T4 setting limits the thresholds' interest but not the mechanisms'. The paper argues this correctly in §10 but should do so up front (W2).

#### Structural Coherence
Title → RQ → results → conclusion line up. The conclusion answers the question in two regimes and states its untested suggestion ("we have not tested the last suggestion"), which is good practice. I found no over-claim beyond W1/W2. Tier slips are local (W3, W4).

#### Title & Abstract
See W2 (scope) and W9 (density). The abstract does flag the full-day result as simulated and reports the real-hardware gap, which many papers would omit.

#### Conclusion
Well aligned with the findings. Add tier labels to the cost sentence (W4) and scope the advice (W2).

### Questions for Authors
1. On the kind trace window, running out-attained ingress. Do you have any non-simulated evidence that ingress out-attains running when the window starts from the trough? If not, will you scope the abstract accordingly?
2. Does the oscillation persist under Knative KPA's stable/panic algorithm?
3. Did you run any systematic search before calling HeteroScale the closest prior comparison?
4. The 300 s trace run omits ttft and the floor variants. Is that deliberate?

### Minor Issues
- Line 616: the source comment labels `slo_sensitivity.txt` as "(measured)". It is emulated.
- §5 "Two real replicas": "(validation/RUNBOOK.md)" is a repo path in running text. Move it to a footnote or the Artifact section.
- §8: `sim/trace_stab300.py` is cited, but the result file (`analysis/results/trace_stab300_summary.txt`) is not named in a source comment, unlike every other result.
- Abstract: "within 0.09 in all campaigns" and §5's "within 0.06 … except running-floor2 … 0.07 … 0.09" are consistent, but the abstract's single bound hides that the worst case is one specific policy. Name it or drop the number.
