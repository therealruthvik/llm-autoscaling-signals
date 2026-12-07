# Stage 3 Phase 1 commitment: R1 (Peer Reviewer 1, Methodology)

Written before reading the manuscript. No sprint contract JSON was supplied, so dimensions below are my own, derived from Configuration Card #2 and the methodology reviewer role definition. No sprint-contract checker scripts were run.

criteria_binding_unavailable

## Contract Paraphrase

The task is a methodology review of a quantitative systems paper that compares reactive autoscaling signals using three evidence tiers (measured, emulated, simulated). I judge whether the design can answer the stated questions, whether the simulator and emulator are valid for the uses made of them, whether the statistics support the claimed rankings at the reported sample sizes, whether the evidence tiers are kept apart, and whether a third party could reproduce the results.

## Scoring Plan

### M1: Research design fit
dimension_id: M1
what_to_look_for: Each research question maps to an experiment whose controls, load shapes, and metrics can actually discriminate between the signals compared.
what_triggers_block: A headline claim has no experiment that isolates the factor it attributes the result to.
what_triggers_warn: Design covers the claim but with confounds (e.g. threshold choice vs signal choice) that are acknowledged but not separated.
what_triggers_fatal: The central ranking of signals is an artefact of per-policy threshold tuning or of a mechanism that is never tested.

### M2: Simulator and emulator validity
dimension_id: M2
what_to_look_for: Calibration data separate from validation data; agreement measured on outcomes not used to fit; known mismatches (knee, TTFT definition) bounded in their effect on conclusions.
what_triggers_block: Validity evidence is circular (validated only on the data it was fit to) for a conclusion that rests on the simulator alone.
what_triggers_warn: Validation exists but on a narrow regime, or a known mismatch is disclosed but its effect on the ranking is not quantified.
what_triggers_fatal: A simulated-only conclusion is presented as established while its driving mechanism is contradicted or untested by any non-simulated tier.

### M3: Statistical inference
dimension_id: M3
what_to_look_for: Sample sizes, paired design, interval method, multiple-comparison handling, test power floors, and whether "differences" are claimed where intervals overlap.
what_triggers_block: Rankings or significance claims made where the stated test cannot reach significance at the given n, or intervals are miscomputed.
what_triggers_warn: Small n acknowledged but language overstates certainty; no correction for many comparisons; seed counts low for heavy-tailed outputs.

### M4: Evidence-tier labelling
dimension_id: M4
what_to_look_for: Every number, table, figure and claim carries the correct tier label; simulated-only claims use correspondingly cautious wording.
what_triggers_block: A simulated or emulated number is presented as measured, or a tier-mixed comparison is drawn without saying so, in a headline claim.
what_triggers_warn: Isolated sentences or captions where tier is ambiguous, or caution in wording does not match tier.

### M5: Reproducibility and traceability
dimension_id: M5
what_to_look_for: Numbers in the paper trace to scripts and result files; configs, seeds, and data provenance stated; code and data available.
what_triggers_block: Key reported numbers cannot be reproduced from the repository artefacts.
what_triggers_warn: Numbers trace, but some parameters, seeds, or derivations are only recoverable from code rather than the text.

[CONTRACT-ACKNOWLEDGED]
