# Editorial Decision Package: Stage 3 (full-mode panel, Round 1)

## Calibration Resolution

`calibration_status: NOT_CALIBRATED`

None of the five seats, and not this synthesis, has been calibrated against a user-adjudicated target set. Treat the decision and every severity as reviewer judgement, not as a measured error profile.

## Decision engine used

No sprint contract was supplied. The mechanical v2 synthesizer (dimension matrix, `failure_conditions[]`, precedence) and `scripts/check_panel_synthesis.py` therefore do not apply and were not run. The decision follows the no-contract path in `references/editorial_decision_standards.md` §0: the Synthesis Protocol (sub-claim inventory, consensus counting over the four non-DA seats, arbitration), the qualitative criteria for each decision category, and the recommendation matrix in §2. Each seat's dimension scores (warn/pass, or MEETS/PARTLY_MEETS) are quoted as reviewer evidence only and were not aggregated. Cross-model decision check: not run (`ARS_CROSS_MODEL` not set).

## Manuscript Information
- **Title**: Which Signal Should LLM Inference Scale On? A Controlled Comparison of Reactive Kubernetes Autoscaling Signals Calibrated to Measured vLLM Behavior
- **Manuscript**: `paper/main.tex` at commit 4b8667b (with `fidelity_table.tex`, `routing_table.tex`, `refs.bib`)
- **Target**: arXiv preprint, cs.DC (no journal; `criteria_binding_unavailable` for all seats)
- **Decision Date**: 2026-12-07
- **Review Round**: Round 1 (Stage 3)

## Review Panel Provenance

There is no typed `review-panel-provenance/1.0` artifact for this panel, so no digest, replay or carrier check could be run. The values below come from the orchestrator's statement of how the panel was dispatched, plus what each report says about itself. They are not artifact-verified.

| Seat | Role | Actor type | Peer outputs visible | Model family | Provider | Human reviewer |
|---|---|---|---|---|---|---|
| EIC | Journal-Fit Reviewer | subagent | no (orchestrator-reported) | Claude | Anthropic | none |
| R1 | Methodology | subagent | no (orchestrator-reported) | Claude | Anthropic | none |
| R2 | Domain: LLM serving | subagent | no (orchestrator-reported) | Claude | Anthropic | none |
| R3 | Control theory / SRE | subagent | no (orchestrator-reported; R3 states only its own Phase 1 file) | Claude | Anthropic | none |
| DA | Devil's Advocate | subagent | no (DA report: "Other seats' reports were not read") | Claude | Anthropic | none |

| Provenance axis | Status |
|---|---|
| Role-separated | true |
| Within-panel fresh context | true (orchestrator-reported, not artifact-verified) |
| Blind to peer outputs | true (orchestrator-reported, not artifact-verified) |
| Model-family distinct | false |
| Provider distinct | false |
| Human-reviewer distinct | false (no human reviewer) |

- **Independence claim**: none. All five seats ran as separate subagents of the same model family (Claude) from the same provider, each with a fresh context and no visibility of the others' output. Persona separation is role separation, not independence.
- **Correlated-error disclosure**: because every seat shares one model family, the seats can make the same mistakes and miss the same things. When several seats agree below (for example, three seats deriving a running-signal elasticity of about 2.2), that shows the same arithmetic on the same released file was reproduced. It does not show independent confirmation. A human systems reviewer, or a reviewer from another model family, would be needed to test the panel's shared blind spots.
- **Provenance artifact failure flagged**: the machine carrier is absent. These values must not be treated as a validated Schema 6 provenance block.

---

## Part 1: Editorial Decision Letter

Dear Author,

Your manuscript was reviewed by five role-separated seats: a Journal-Fit Reviewer, three peer reviewers (methodology; LLM-serving domain; control theory and SRE practice), and a Devil's Advocate. Their provenance and its limits are set out above.

### Decision: Major Revision

### Blocking Issues (immutable source order)

| Transport ref | Blocking issue | Source reviewer(s) | Evidence anchor | Resolving roadmap item |
|---|---|---|---|---|
| R1 | The full-day attainment reversal, which drives the operator recommendation, has only simulated support. The one cluster replay of trace load shows the opposite attainment order, but the abstract places it where a reader will take it as corroboration. | EIC W1, R1 W1, R3 W3/W7b, DA M4 | `text: Abstract "The full-day result is simulated; a 30-minute cluster replay matches the simulator within 0.02"` | REV-01 |
| R4 | Kind–sim agreement is shared calibration and validates the control-loop model, not the server model. The only independent server check (2×T4 static-1) differs by 0.08–0.11 with no scaling involved, which contradicts "where all three agree". | R1 W2/W3, R2 W5, DA M6 | `dataset: analysis/results/val_t4x2_compare.txt — static-1 real 0.189, kind 0.269, sim 0.297` | REV-04 |
| R5 | "Saturation signals oscillate" and "the ranking reverses" are shown at one target per signal, placed where the measured running curve is steepest. A reviewer probe suggests that the attainment half disappears at a lower target. | R1 W5, R2 W6, R3 W1, DA M3 | `absence: §8 — expected a sweep of running/kv-cal targets on the trace; checked sim/trace_study.py, trace30.py, trace_stab300.py` | REV-05 |

All ten must-fix items are listed in the roadmap. The three above are the ones on which the headline claims depend.

### Reviewer Summary

| Reviewer | Role | Recommendation | Confidence (self-reported, not a weight) |
|---|---|---|---|
| EIC | Journal-Fit Reviewer (cs.DC PC member) | Minor Revision, conditional on W1 being addressed | 4 |
| R1 | Methodology (performance evaluation, DES validation, small-n statistics) | Major Revision | 4 |
| R2 | Domain (LLM serving systems) | Major Revision | 4 |
| R3 | Perspective (control theory / SRE) | Major Revision | 4 |
| DA | Devil's Advocate | N/A, findings only (0 CRITICAL, 6 MAJOR, 7 MINOR) | per finding |

### Consensus Analysis

Counts use the four non-DA seats as the denominator. A seat that did not mention a sub-claim counts as silent, not as agreeing. The full inventory is in Part 2.

#### Points of agreement: strengths

- **[CONSENSUS-4]** The convexity mechanism rests on measured T4 data (running requests per req/s of 2.4 / 3.8 / 8.9), not only on the simulator: EIC S3, R1 S6, R2 S4, R3 S2. R1 also checked that the simulator reproduces this curve within 3% at 1–4 req/s, and about 13% steeper at 8 req/s.
- **[CONSENSUS-4]** Disclosure and traceability are strong: unfavourable results are reported, and numbers trace to `analysis/results/`. Sources: EIC S5, R1 S4/S5 and M5 EXCEEDS, R2 summary ("careful and honest about its evidence tiers"), R3 S3/S5. The DA independently checked and agreed.
- **[CONSENSUS-3]** The signal-independent burst bound is the paper's strongest analytical device: EIC S2, R1 S2, R3 S1. R2 was silent.

#### Points of agreement: weaknesses

No weakness sub-claim reached 4/4. At the bundle level, all four seats judge the trace half to be less supported than its prominence in the abstract and conclusion implies: EIC W1, R1 W1/W4/W5, R2 W4/W6, R3 W1–W4. They name different sub-claims, however.

- **[CONSENSUS-3] SC-1: the abstract and conclusion overstate what the 30-minute cluster replay confirms, and the §9 recommendation carries no tier label.** Raised or corroborated by EIC W1 (Major), R1 W1 (Major) with R1 W6 (the §10 sentence carries no label), and R3 W3 (Major) with R3 W7b (Minor). R2 was silent. The DA corroborates (M4). The facts are not in dispute: on kind, running attained 0.914 and ingress 0.848, a paired difference of −0.066 [−0.154, 0.022] with n = 2.
- **[CONSENSUS-3] SC-11: the trace result is shown at one target per signal (running 50, kv-cal 0.06, both derived at 6.4 req/s).** Raised by R1 W5 (Major), R2 W6 (Major; its check (a) asks for targets 15–20), and R3 W1 (Major; "a different target (operating point with lower e)"). EIC was silent. The DA corroborates (M3) and adds a one-seed probe, marked [DA-SIMULATED]: on the 24 h trace at peak 20, running attained 0.905 / 0.999 / 0.9995 at targets 50 / 30 / 20, against cost ratios of 1.76 / 1.54 / 1.44.
- **Corroborated (2/4)**:
  - SC-4: emulated results are called "measured" (EIC W3, R1 W6; DA M2).
  - SC-9: the 2×T4 static-1 gap points to the server model rather than startup (R1 W3, R2 W5; DA M6).
  - SC-12: the oscillation can be stated as a stability condition on elasticity (R2 W6, R3 W1; DA M3). Three seats each derived e ≈ 2.2 between 4 and 8 req/s from the same measured means (15.1 → 70.9 or 71.0 running requests), against a local stability limit of e < 2. They also derived e ≈ 1.2–1.4 below 4 req/s. See the correlated-error note: this is reproduced arithmetic, not independent confirmation.
  - SC-14: the 300 s results belong in the trace table, and the caption should name the window (EIC W8, R3 minor).
  - SC-15: the trace replay uses a stationary, calibration-matched length mix (R2 W4, R3 W3; DA M5a).
  - SC-21: Knative KPA is not "close to our running policy" (EIC W6, R2 W7).
  - SC-31: the 2×T4 claim in the abstract needs scoping: a scripted controller, three seeds, running and kv-cal swapped, and at most two replicas (R2 minor, R3 W7a; DA m7).
  - SC-36: the "replicas needed" yardstick is set at the ingress target, not at capacity (R3 W8; R1 Analysis Methods comment).
- **Single-reviewer findings retained on their evidence**:
  - R1: W2 (in-sample validation), W4 (knee misfit in the trace regime), W8, W9, W10, W11.
  - R2: W1 (KV-cap generality), W2 (TokenScale), W3 (positioning against practice), W8, W9.
  - R3: W2 (controller knobs), W3b (capacity misestimation), W4 (node-level cost), W5.
  - EIC: W2, W4, W5, W7, W9.

#### Points of disagreement and adjudication

**Disagreement 1: overall recommendation (EIC Minor; R1, R2, R3 Major).**
- *Type*: severity disagreement.
- *EIC*: Minor for an arXiv posting, "conditional on W1 being addressed, at least through the textual remedy". EIC did not assess target placement, controller knobs, the request mix, or the 2×T4 static-1 control.
- *R1/R2/R3*: Major. Each names decision-bearing items that need re-analysis or new simulator runs (R1 W1–W5, R2 W1–W6, R3 W1–W4). R3 adds that the recommendation reflects "the scope of re-analysis needed, not ... doubts about the core burst result".
- *Resolution*: **Major Revision.** With one Minor and three Major, the matrix in `editorial_decision_standards.md` §2 gives Major Revision. More important than the vote, SC-11 is a CONSENSUS-3 Major finding that bears directly on the headline "the ranking reverses", and the remedy is new simulator runs, not wording. That meets the Major criterion ("re-analyzing data ... adding robustness checks"). The EIC's Minor rests on W1 alone and does not conflict with the other seats' findings. It reflects a narrower remit.

**Disagreement 2 (SC-2): does the trace reversal need a new non-simulated test, or is rescoping enough?**
- *Type*: severity or action disagreement.
- *EIC W1*: the minimum is a text-only rescoping. A kind run that starts from the trough is "stronger", and a 2×T4 thinned trace is "optional".
- *R1 W1*: Major. R1 asks for a 2×T4 experiment that provokes scale-in undershoot, first in sim and on kind, and says "if not, the trace section must be scoped down".
- *R3*: silent on this point; R3's own requests need no GPU. *DA M4*: suggests a kind replay that starts in the trough as the remedy.
- *Resolution*: **Rescoping is required (REV-01, must-fix). A non-simulated test is should-fix (REV-11), not must-fix.** Evidence first: the paper already labels the full day SIMULATED in the abstract, the section title and the caption (DA, CRITICAL section), so the integrity failure is the corroboration framing, not missing data. For an arXiv preprint, a simulated claim that is accurately scoped is admissible under the paper's own three-tier rules. Once REV-05 is done, the size and even the existence of the attainment reversal may change, so a cluster test designed now could test the wrong claim.
- *Unresolved dissent recorded*: R1 holds that the mechanism should be validated on hardware. The author must answer R1 W1 explicitly in the response letter, either by running REV-11 or by explaining why the rescoped claim stands without it.

**Disagreement 3 (SC-6): is the burst bound met "in every trial"?**
- *Type*: existence disagreement.
- *R1 W7*: "0.16–0.25 below each bound, in every trial" holds only for policy means. Per trial, the gap runs from 0.126 (queue, trial 0) to 0.282 (kv-default, trial 2).
- *R3 S1*: quotes the sentence as correct and says "`analysis/results/burst_bound.txt` confirms this".
- *Resolution*: **R1 is upheld.** `burst_bound.txt` reports only per-policy means; its bound-minus-measured column runs 0.155–0.248. It cannot confirm a per-trial claim, so R3's check could not test the statement. The orchestrator recomputed `analysis/burst_bound.py` per trial over the 35 step trials and found 0.126–0.282 bound-minus-measured. That matches R1. The bound itself holds in every trial with no violation (R1 S2), so only the range sentence at main.tex:485 is wrong. DA m4 adds that "the same order" includes near-ties (combined vs queue). Remedy: REV-06.

**Disagreement 4 (SC-7): "startup, rather than the signal, sets the outcome".**
- *Type*: perspective or wording disagreement.
- *EIC S2*: the bound shows "the burst result is about timing, not signal choice". *R1 summary and W7*: ready lag explains 96% of step-attainment variance, which supports "timing, not signal".
- *R3 W6 (Minor)*: the 18–47 s spread in first-ready time is detection delay, which belongs to the signal. *DA M1 (Major)*: across signals attainment spans 0.06–0.32, the same size as the startup effect the paper calls dominant.
- *Resolution*: **The sentence should be reworded (REV-10, must-fix, text only).** The two camps agree on the data. R1's regressor (ready lag) is startup plus a detection lag that differs by policy, so R1's finding supports the rewording rather than contradicting it. The defensible claim is the one R3 and the DA propose: startup caps every reactive signal far below static, and within that cap signals rank by how fast they detect the burst. The claim is a headline sentence in the abstract, and as written it conflicts with the paper's own bound, so the fix is must-fix even though R3 rated it Minor.

**Disagreement 5 (SC-8): how strong is the cross-tier validation?**
- *Type*: perspective difference.
- *EIC S1*: the fidelity is "quantified, not asserted" and forms a well-designed evidence ladder.
- *R1 W2 (Major)*: γ is grid-searched on the same rates that Table II shows. Kind and sim share one T4 calibration, so their agreement validates the control-loop model, not the server model.
- *Resolution*: **Both views stand.** The ladder is a real strength, and R1's point is about which claim each rung supports. EIC did not argue that kind–sim agreement validates the server model. The abstract sentence "matches the cluster's SLO attainment within 0.05" should say what is validated. That is part of REV-04, must-fix. R1's held-out long-prompt check is REV-17, should-fix.

**Disagreement 6 (SC-17): which way does node-level GPU cost push the conclusions?**
- *Type*: direction disagreement. The DA seat is involved, so this is not a consensus count.
- *R3 W4 (Major)*: node granularity and a 10-minute scale-down hold erode ingress's savings against static and could turn the recommendation into "size statically".
- *DA m6 (Minor)*: oscillating policies would cost more than pod-seconds suggest and ingress less, which strengthens the trace conclusion.
- *Resolution*: **These are compatible, and the question is unresolved on current evidence.** Both seats agree that oscillating policies get more expensive. R3 compares ingress with static; the DA compares ingress with running. Only the post-processing R3 proposes can settle which effect dominates, and it needs no new simulation. Should-fix (REV-28). The text should state the direction of each effect.

**Tension recorded, not a seat dispute (SC-9 vs SC-10): which way is the server model wrong?**
- R1 W4: the simulator saturates about 13% earlier than the T4 between 6 and 9 req/s, so the attainment cost of oscillation may be overstated.
- R1 W3, R2 W5, DA M6: on the 2×T4 host the models are optimistic for one overloaded replica at 12 req/s.
- R1 W3 itself notes that these run in opposite directions on two different hosts.
- The panel did not resolve this, and nothing on file can. REV-04 (text) and REV-18 (simulator sensitivity in both directions) carry it.

### Devil's Advocate adjudication

- **DA CRITICAL findings: none.** Confirmed from `stage3_review_da.md`. The CRITICAL section reads "None", and its table is empty. The DA explains: "The trace reversal is the most exposed claim, but it is labelled SIMULATED in the abstract, section title, table caption and conclusion, so its weaknesses (M3, M4, M5) are major, not critical." `da_critical_adjudications: []`. Nothing on the DA side blocks Accept by rule. The decision rests on the four scoring seats' findings.
- **DA MAJOR findings**: all six correspond to scoring-seat findings and are adjudicated with them.
  - M1 maps to Disagreement 4 (REV-10).
  - M2 maps to SC-4 (REV-02).
  - M3 maps to SC-11 and SC-12 (REV-05, REV-09).
  - M4 maps to SC-1 (REV-01) and adds a point no other seat made. In `sim/results/trace_v1.csv`, every ingress miss on the 24 h replay falls in hour 0 (ingress hour-0 attainment 0.985 / 0.982 / 1.0 at peak 20). The paper's sentence "over the full day, ingress starts from the night trough and does not pay this cost" (main.tex:875) is therefore inaccurate: ingress pays the start cost, but it is amortized. EIC W1 calls the paper's explanation "plausible, but untested", and R1 W1 says the window "tests startup". Neither seat examined the hourly data. **Upheld on its evidence**, and folded into REV-01.
  - M5 maps to SC-15 and SC-29 (REV-08, REV-24, REV-21).
  - M6 maps to SC-9 (REV-04).
- **[DA-SIMULATED] probes**: the M3 target sweep is one seed per point. It is reviewer evidence that the question is decision-relevant, not evidence the paper may cite. The paper may quote target-sweep numbers only from the author's own versioned runs (REV-05).
- **Orchestrator verification**: the per-trial burst-bound range (0.126–0.282) was recomputed by the orchestrator, and it is used above only to adjudicate Disagreement 3.

### Decision Rationale

The burst half of the paper is sound. EIC, R1 and R3 all endorse the paired kind design, the signal-independent bound and the mechanisms instrumented from Prometheus. The only must-fix items in the burst half are wording: the per-trial range, the "measured" label, and the startup-versus-signal sentence. The four scoring seats also agree that tier discipline and traceability are well above the norm for the field, and R1 traced about 40 numbers without finding an error.

The decision is driven by the trace half, which produces the paper's operator recommendation. Its attainment claim rests on one tier (SC-1, CONSENSUS-3). It is shown at one operating point per saturation signal (SC-11, CONSENSUS-3, all Major). R2 W6, R3 W1 and the DA's arithmetic each show that this operating point lies where the running curve's elasticity is above the stability limit of the average-value rule. It is evaluated under a request mix that matches the ingress target's calibration by construction (SC-15). And its server model has an unexplained 0.08–0.11 gap against real vLLM even without scaling (SC-9). Each of these can be repaired with laptop-scale simulator runs, reanalysis of existing logs, or text. None is a design flaw, so Reject is not warranted. Minor Revision is also not warranted: SC-11 requires new runs whose outcome may change the headline claim from "the ranking reverses" to a narrower claim about cost and churn, and the revised paper will need a second look.

Major Revision follows from the matrix (Minor + Major + Major + Major) and from the Major criterion itself: re-analysis and robustness checks on a repairable but decision-bearing weakness. The EIC's Minor is not overruled on its own terms. Its condition, W1, is REV-01.

### Required Revisions (must fix: P0)

Full fields (sources, type, minimum and stronger remedy, cost, acceptance criteria) are in `pipeline/stage3_revision_roadmap.md`. The roadmap is in source order and implies no work order.

| Transport ref | Roadmap item | Sub-claim(s) | Transported severity | Source |
|---|---|---|---|---|
| R1 | REV-01 Rescope the trace reversal and its corroboration; correct "does not pay this cost" | SC-1, SC-3 | Major (EIC W1, R1 W1, R3 W3); Minor (R1 W6, R3 W7b) | EIC, R1, R3, DA |
| R2 | REV-02 Stop calling emulated results "measured" | SC-4 | Minor (EIC W3, R1 W6); DA Major | EIC, R1, DA |
| R3 | REV-03 Correct the KPA and TokenScale characterizations | SC-20, SC-21 | Major (R2 W2); Minor (EIC W6, R2 W7) | EIC, R2 |
| R4 | REV-04 State what each cross-tier agreement validates; lead the 2×T4 gap with the static-1 control | SC-8 (text part), SC-9 | Major (R1 W2, R1 W3, R2 W5) | R1, R2, DA |
| R5 | REV-05 Sweep running and kv-cal targets on the trace (simulated) and scope the oscillation claim | SC-11 | Major (R1 W5, R2 W6, R3 W1) | R1, R2, R3, DA |
| R6 | REV-06 Correct the per-trial burst-bound range and the order claim | SC-6 | Minor (R1 W7) | R1, DA |
| R7 | REV-07 Remove "scheduling cap before KV memory" from the mechanisms that "do not depend on these numbers"; report the KV pool and engine flags | SC-18, SC-32 | Major (R2 W1, R2 W6) | R2 |
| R8 | REV-08 State the stationary-mix assumption and its consequence for the ingress target | SC-15 (text part) | Major (R2 W4, R3 W3) | R2, R3, DA |
| R9 | REV-09 Present the oscillation as a stability condition on elasticity, not as a property of the signal family | SC-12 | Major (R2 W6, R3 W1) | R2, R3, DA |
| R10 | REV-10 Reword "startup, rather than the signal, sets the outcome" | SC-7 | Minor (R3 W6); DA Major | R3, DA |

Should-fix (P1): 18 items, REV-11 to REV-28. Optional (P2): 10 items, REV-29 to REV-38. See the roadmap.

### Journal-supplied deadline
NOT PROVIDED. No deadline or duration is inferred.

### Response letter instructions
Respond to every item, REV-01 to REV-38, using `templates/revision_response_template.md`. For each item, say whether you address it, decline it, or consider it not on point. For every new number, give the results file and its evidence tier. Answer R1's recorded dissent on REV-11 explicitly. Keep new runs in new versioned outputs (for example `trace_v2`, `trace30_v2`), as the repository rules require, and do not overwrite `trace_v1.csv`, `trace_stab300_v1.csv` or `slo_sensitivity.txt`.

### Closing
The panel was unusually consistent in praising the paper's evidence ladder, its disclosure of unfavourable results, and the measured basis of its mechanisms. We encourage you to revise the trace half along the lines above and resubmit for a second round of review (Stage 3'). The revised trace claims may turn out narrower or broader than the current ones. Either outcome is acceptable if the evidence tier and the operating point are stated with each claim.

---

## Part 2: Sub-claim inventory (Step 1b)

Severity and confidence are transported from the seat's own tag. `[SEVERITY-SOURCE: letter-fallback]` marks a seat comment that had no explicit tag. Positions: R = raised, C = corroborated, D = disputed, – = not mentioned. Disposition counts use EIC, R1, R2 and R3 only.

| SC | Sub-claim | EIC | R1 | R2 | R3 | DA | Severity (transported) | Disposition | Roadmap |
|---|---|---|---|---|---|---|---|---|---|
| SC-1 | Abstract/conclusion overstate what the 30-min cluster replay confirms; §9/§10 recommendation lacks tier label | R (W1, conf 4) | R (W1, conf 4; W6, conf 5) | – | C (W3, conf 4; W7b, conf 5) | C (M4) | Major / Minor | CONSENSUS-3 (R2 silent) | REV-01 |
| SC-2 | A non-simulated test of the attainment reversal is required | D (W1: text minimum suffices) | R (W1) | – | – | C (M4 remedy) | Major | SPLIT, adjudicated (Disagreement 2) | REV-11 |
| SC-3 | "Ingress … does not pay this cost" is contradicted by hour-0 misses in trace_v1.csv | – | – | – | – | R (M4, conf 5) | DA Major | DA-only, upheld | REV-01 |
| SC-4 | Emulated results called "measured" | R (W3, conf 5) | R (W6, conf 5) | – | – | C (M2) | Minor; DA Major | Corroborated 2/4 | REV-02 |
| SC-5 | Abstract/intro numbers lack tier labels; emulated pod-seconds called "GPU time" | R (W4, conf 5) | – | – | – | – | Minor | Single | REV-13 |
| SC-6 | Burst bound "0.16–0.25 … in every trial" is per-policy means only | – | R (W7, conf 5) | – | D (S1) | C (m4, order) | Minor | SPLIT, adjudicated for R1 (Disagreement 3) | REV-06 |
| SC-7 | "Startup, rather than the signal" understates detection latency | D (S2) | D (summary, W7) | – | R (W6, conf 4) | C (M1, conf 5) | Minor; DA Major | SPLIT, adjudicated: reword (Disagreement 4) | REV-10 |
| SC-8 | Validation is in-sample; kind–sim agreement is shared calibration | – (S1 perspective) | R (W2, conf 5) | – | – | – | Major | Single (perspective difference noted) | REV-04, REV-17 |
| SC-9 | 2×T4 static-1 gap points to server model, not startup; "where all three agree" contradicted | – | R (W3, conf 4) | R (W5, conf 4) | – | C (M6) | Major | Corroborated 2/4 | REV-04 |
| SC-10 | Knee misfit relevant to trace regime (sim ~13% low at 6–9 req/s) | – | R (W4, conf 4) | – | – | – | Major | Single (tension with SC-9) | REV-18 |
| SC-11 | Trace result rests on one target per signal | – | R (W5, conf 4) | R (W6, conf 4) | R (W1, conf 4) | C (M3, conf 4) | Major | CONSENSUS-3 (EIC silent) | REV-05 |
| SC-12 | Oscillation should be stated as an elasticity/stability condition (e ≈ 2.2 > 2 at target) | – | – | R (W6) | R (W1) | C (M3) | Major | Corroborated 2/4 | REV-09 |
| SC-13 | Controller knobs (scale-down rate policies, tolerance) not varied on the trace | – | – | – | R (W2, conf 4) | C (M3, premise) | Major | Single | REV-26 |
| SC-14 | 300 s results only in prose; caption omits window; 300 s run omits ttft/floor | R (W8, conf 5) | – | – | C (minor) | – | Minor | Corroborated 2/4 | REV-16 |
| SC-15 | Trace uses stationary, calibration-matched length mix, favouring ingress | – | – | R (W4, conf 4) | C (W3, conf 4) | C (M5a, conf 4) | Major | Corroborated 2/4 | REV-08, REV-24 |
| SC-16 | Ingress (feedforward) untested under capacity misestimation; no FF+FB trim | – | – | – | R (W3, conf 4) | – | Major | Single | REV-27 |
| SC-17 | Pod-seconds omit node granularity and node-provisioning dead time | – | – | – | R (W4, conf 4) | C (m6, conf 3; direction differs) | Major; DA Minor | Single (direction adjudicated, Disagreement 6) | REV-28 |
| SC-18 | "Scheduling cap before KV memory" claimed model-independent; contradicted by KV arithmetic and own long-prompt data | – | – | R (W1, conf 5) | – | – | Major | Single | REV-07 |
| SC-19 | Title/abstract promise generality beyond 1.5B / T4 / short prompts | R (W2, conf 4) | – | – | – | – | Minor | Single | REV-12 |
| SC-20 | TokenScale mischaracterized (its demand is input-token arrival rate) | – | – | R (W2, conf 4) | – | – | Major | Single | REV-03 |
| SC-21 | KPA "close to our running policy" is wrong/untested (KPA concurrency ≈ running + waiting; panic mode) | R (W6, conf 3) | – | R (W7, conf 4) | – | – | Minor | Corroborated 2/4 | REV-03, REV-29 |
| SC-22 | Recommendations not positioned against AIBrix, Knative rps, Ray Serve, HeteroScale practice | – | – | R (W3, conf 4) | – | – | Major | Single | REV-23 |
| SC-23 | "Closest prior comparison" without documented search | R (W5, conf 4) | – | – | – | – | Minor | Single | REV-14 |
| SC-24 | Contribution list reads as inventory; burst result is confirmatory | R (W7, conf 4) | – | – | – | – | Minor | Single | REV-15 |
| SC-25 | Abstract overloaded with numbers | R (W9, conf 4) | – | – | – | – | Minor | Single | REV-30 |
| SC-26 | No held-out server-model check; calibration uses one seed | – | R (W2 b/c, conf 5) | – | – | – | Major | Single | REV-17 |
| SC-27 | Multiplicity, "beats" on p ≈ 0.04, n = 2 interval, Wilcoxon floor; abstract "best reactive" | – | R (W8, conf 5) | – | – | C (m3) | Minor | Single | REV-19 |
| SC-28 | Floor variants at peak 40 differ from base (floor binds, or initial-condition sensitivity) | – | R (W9, conf 4) | – | – | – | Minor | Single | REV-20 |
| SC-29 | Thinning does not preserve burstiness | – | R (W10, conf 4) | – | – | C (M5b) | Minor | Single | REV-21 |
| SC-30 | Burst cost ratio 1.8× truncated by +30 s window | – | R (W11, conf 4) | – | – | – | Minor | Single | REV-22 |
| SC-31 | Abstract's 2×T4 claim needs scoping (scripted controller, 3 seeds, swap, ≤2 replicas) | – | – | R (minor) [SEVERITY-SOURCE: letter-fallback] | R (W7a, conf 5) | C (m7) | Minor | Corroborated 2/4 | REV-25 |
| SC-32 | Engine configuration unreported; "neither models … prefix caching" wording | – | – | R (W6 suggestion, minor issues) | – | – | Major (parent W6) | Single | REV-07 |
| SC-33 | Ingress counter is client-side, not a gateway | – | – | R (W8, conf 4) | – | – | Minor | Single | REV-33 |
| SC-34 | Load-aware routing is current practice; trace uses random routing | – | – | R (W9, conf 4) | – | (stakeholders) | Minor | Single | REV-34 |
| SC-35 | Draining pods likely feed the cluster signal but not the simulator's | – | – | – | R (W5, conf 3) | – | Minor | Single | REV-36 |
| SC-36 | "Replicas needed" yardstick defined at ingress target | – | C (Analysis Methods) [SEVERITY-SOURCE: letter-fallback] | – | R (W8, conf 4) | – | Minor | Corroborated 2/4 | REV-37 |
| SC-37 | Ready-lag quantization by sync phase; within-trial regression (R² = 0.96) | – | R (W7 part, conf 5) | – | – | – | Minor | Single | REV-32 |
| SC-38 | 73 s cold start not decomposed | – | – | R (minor) | – | – | Minor [letter-fallback] | Single | REV-35 |
| SC-39 | Small numeric/wording minors | R (minors) | R (minors) | – | R (minors) | – | Minor [letter-fallback] | — | REV-31 |
| SC-40 | "Handful" of misses; queue mean replicas > max; 7 policies ≈ 4 families | – | – | – | – | R (m1, m2, m5) | DA Minor | DA-only | REV-38 |

The roadmap file is authoritative for item numbering and fields.

## Part 3: Reviewer report summaries

- **EIC (Minor Revision, 4)**: The paper is more than a configuration study. The burst bound and the convexity mechanism carry it. The trace reversal behind the operator advice has no non-simulated attainment support, and the abstract implies it has (W1).
- **R1, methodology (Major Revision, 4)**: The burst half is solid: ready lag explains 96% of attainment variance. The trace reversal is simulated, tested at one target, sits in the knee regime where the simulator is known to be off, and its server-model validation is in-sample.
- **R2, domain (Major Revision, 4)**: The KV-cap mechanism is model-specific, not general. TokenScale is mischaracterized and deployed practice is not engaged. The trace's i.i.d. lengths favour ingress by construction. The static-1 control shows the server model is optimistic in overload.
- **R3, control/SRE (Major Revision, 4)**: The oscillation is a predictable property of the average-value map. Its slope is 1 − e, giving a period-2 orbit at e > 1 and instability at e > 2. The trace outcome is therefore a joint property of the signal and the controller. Ingress is a feedforward law that has not been tested against capacity error. Pod-level cost ignores nodes.
- **DA (findings only; 0 CRITICAL)**: Both headline answers are properties of the design as much as of the signals. Bursts rank by detection latency. On the trace, a lower running target removes the attainment reversal in a one-seed probe, which leaves a cost-and-churn gap. Ingress wins under a request mix calibrated to its own target.
