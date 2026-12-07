# Stage 3 Phase 1 commitment: Devil's Advocate seat

Written before reading `paper/main.tex`. Input so far: the DA role definition and the Phase 0 reviewer cards (which name the headline claims but contain no manuscript text).

## Contract Paraphrase

No sprint contract JSON was supplied for this run, so there are no `acceptance_dimensions` to paraphrase or score. The seat runs in standard full mode with the DA's own report format (Strongest Counter-Argument, Issue List, Ignored Alternatives, Missing Stakeholders, Observations). No dimension scores will be emitted.

## Scoring Plan

No contract dimensions are eligible for `da`; no scores are planned.

criteria_binding_unavailable

## Claims I will attack

1. **Burst-regime ranking** ("which signal wins under a step/burst"): is the winner decided by the signal, or by startup delay, scrape interval and stabilization? If the paper's own burst bound says all signals hit the same ceiling, any claimed ranking among them is noise or a controller artifact.
2. **"Startup, not the signal, sets the outcome"**: does this undercut the paper's own title question? If true, the signal comparison is second-order; if the paper still ranks signals, the two claims must be reconciled.
3. **Trace-replay reversal** (24 h Azure trace, simulated): whether a conclusion that reverses the burst result rests only on the simulator, with weak kind/real cross-checks (30-minute window, few seeds), and whether the wording carries matching caution. Also whether the reversal is a signal effect or a controller-setting effect (scale-down window, floor).
4. **Tier blurring**: any sentence, table, figure caption, abstract claim or conclusion that states a simulated or emulated result as if measured, or merges tiers in one comparison without labels.
5. **Simulator/emulator validity and circularity**: calibration and validation on the same T4 data; emulator TTFT excluding queueing; agreement statistics that only show shared calibration.
6. **Overgeneralization**: one 1.5B model, one T4, one vLLM version, one request mix, random Service routing, to "vLLM on Kubernetes" in general; KV-cache signal "never fires" as a property of the setting, not of the signal.
7. **Statistics**: n = 5 or fewer paired trials, intervals, multiple comparisons, p-value floors, few trace seeds.
8. **Mechanism claims** (running-request convexity, nonlinear sensor gain): whether they are shown or asserted.

## What would make a finding CRITICAL

Only a single defect that, unaddressed, invalidates a headline claim:
- A headline claim (abstract, title, conclusion) whose only support is a simulated result but which is stated as measured or as established fact about real systems.
- The paper's own data contradicting a stated conclusion (e.g., a table where the claimed winner is not better, or CIs that include zero for a claimed ranking stated as a ranking).
- A mechanism that the conclusion depends on being shown to be an artifact of the simulator or of a controller setting rather than of the signal.
- A computational error in the repo that changes a headline number's sign or ranking.

Everything else (scope limits, small n disclosed honestly, missing related work, unmodeled vLLM features already listed as limitations) is MAJOR or MINOR. Disclosed limitations reduce severity. Remedies will be restricted to laptop + free T4 resources.

[CONTRACT-ACKNOWLEDGED]
