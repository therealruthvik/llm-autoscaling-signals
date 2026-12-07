# Stage 3 Phase 1 commitment: R3 (Peer Reviewer 3, control theory / SRE practice)

Written before reading the manuscript. No sprint contract JSON was supplied, so dimensions below are my own, derived from Card #4. No manuscript content is referenced.

## Contract Paraphrase

D1 Control-theoretic framing. If the paper explains autoscaler behaviour (oscillation, lag, overshoot), the explanation should be consistent with standard feedback-control reasoning: plant gain, sensor nonlinearity, dead time relative to disturbance duration, and the role of hysteresis/stabilization. A loose analogy is acceptable for a preprint if it is labelled as such; a claim that contradicts basic control reasoning is not.

D2 Decomposition: signal vs. controller. A paper that ranks scaling signals must show that the ranking is a property of the signal and not an artefact of one fixed controller setting (stabilization window, tolerance, rate limits, scrape interval, startup delay). Sensitivity of the ranking to controller knobs must be measured or explicitly bounded.

D3 Operational realism. The testbed abstractions (load balancing, pod startup, image pull, node provisioning, cost metric, scale-down draining) should be stated, and their effect on conclusions acknowledged. Unrealistic abstractions are fine if disclosed and if the conclusions are scoped accordingly.

D4 Actionability and labelling of guidance. Recommendations to operators should be implementable with current KEDA/HPA primitives, and anything not tested should be marked as untested. Evidence tier (measured T4 / emulated kind / simulated) must be attached to every recommendation's supporting number.

## Scoring Plan

### D1: Control-theoretic framing
dimension_id: D1
what_to_look_for: Oscillation/lag explanation names gain, dead time, nonlinearity, and checks it against data or simulation
what_triggers_block: The mechanism claimed contradicts the paper's own data or basic feedback reasoning and is load-bearing for a headline claim
what_triggers_warn: Mechanism is plausible but asserted without a test that isolates it, or ignores HPA tolerance/stabilization
what_triggers_fatal: Headline conclusion rests entirely on a mechanism shown to be wrong by the paper's own evidence

### D2: Decomposition: signal vs. controller
dimension_id: D2
what_to_look_for: Ranking stability across stabilization window, tolerance, scrape interval, startup delay, max replicas
what_triggers_block: Evidence shows controller settings reverse or erase the ranking while the paper still presents a signal ranking as the main finding
what_triggers_warn: Controller sensitivity tested only partly or only in simulation, with ranking claims not scoped to the tested settings
what_triggers_fatal: The signal ranking is entirely an artefact of one controller setting and the paper offers no evidence otherwise

### D3: Operational realism
dimension_id: D3
what_to_look_for: Disclosure of routing, startup, provisioning, cost metric, draining assumptions and their likely effect
what_triggers_block: An undisclosed abstraction plausibly reverses a headline result
what_triggers_warn: Abstractions disclosed but their direction of effect on conclusions not discussed

### D4: Actionability and labelling of guidance
dimension_id: D4
what_to_look_for: Guidance maps to KEDA/HPA config, untested advice flagged, evidence tier stated per claim
what_triggers_block: Recommendations rest on simulated-only evidence presented as measured or emulated
what_triggers_warn: Some guidance untested or tier label missing in places, but core recommendations correctly labelled

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
