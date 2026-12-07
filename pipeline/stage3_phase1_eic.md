# Stage 3 Phase 1: EIC (Journal-Fit Reviewer) pre-commitment

Written before reading the manuscript. No sprint contract JSON was supplied, so the dimensions below are my own, derived from Card #1's review focus. Paper metadata only: autoscaling-signal comparison for vLLM inference on Kubernetes; target arXiv cs.DC.

## Contract Paraphrase

D1 (Contribution clarity): a reader of the abstract and introduction should be able to state, in one sentence, what the paper adds beyond running a few configurations, and the headline claim should be the one the evidence most strongly supports.

D2 (Originality and positioning): the paper should place itself against the nearest prior work on LLM-serving autoscaling and on general request-based autoscalers (Knative KPA, KEDA practice), and any "closest prior" or "first" claim should be backed by a described search or softened.

D3 (Significance and actionability): cs.DC operators and researchers should be able to act on the recommendations, and the paper should be honest about how far a small model on one older GPU generalises.

D4 (Structural coherence and scope honesty): title, abstract, RQs, results and conclusion should line up; the three evidence tiers (measured, emulated, simulated) must stay separately labelled; the title and abstract must not promise more generality than the setting supports.

D5 (Venue fit): suitable for an arXiv cs.DC preprint in length, style, and referencing.

## Scoring Plan

### D1: Contribution clarity
dimension_id: D1
what_to_look_for: one-sentence contribution statement; headline matches strongest evidence; regime-dependent answer stated if that is the finding
what_triggers_block: no identifiable contribution beyond a configuration table
what_triggers_warn: contribution present but buried, or headline differs from what the results support most strongly
what_triggers_fatal: the stated headline contradicts the paper's own results

### D2: Originality and positioning
dimension_id: D2
what_to_look_for: related work covering LLM-serving autoscalers and generic request-based autoscalers; novelty claims supported by a search description or hedged
what_triggers_block: an essentially identical prior study is omitted, making the contribution redundant
what_triggers_warn: superlative or "closest prior" claims without a documented search; thin positioning against practitioner defaults

### D3: Significance and actionability
dimension_id: D3
what_to_look_for: concrete operator guidance; explicit scope limits for model size, GPU, and replica count
what_triggers_block: recommendations rest on settings that cannot transfer and the paper does not say so
what_triggers_warn: generality limits disclosed only in a limitations section, not near the claims

### D4: Structural coherence and scope honesty
dimension_id: D4
what_to_look_for: title/abstract/conclusion consistency; every number tier-labelled; no blurring of measured vs emulated vs simulated
what_triggers_block: a simulated or emulated result presented as measured in the abstract, conclusion, or a headline table
what_triggers_warn: isolated places where tier labels are missing or ambiguous, or the title implies broader scope than tested
what_triggers_fatal: the core recommendation depends on a tier mix-up that, corrected, reverses it

### D5: Venue fit
dimension_id: D5
what_to_look_for: cs.DC scope, reasonable length, systems-community references
what_triggers_block: out of cs.DC scope
what_triggers_warn: length, style, or reference base poorly matched to systems readers

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
