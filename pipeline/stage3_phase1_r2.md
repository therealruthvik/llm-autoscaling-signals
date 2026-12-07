# Stage 3 Phase 1 commitment: R2 (Peer Reviewer 2, Domain: LLM serving systems)

Written before reading the manuscript. Binding: `criteria_binding_unavailable` (no sprint contract, no target-criteria brief). Calibration status: `NOT_CALIBRATED`.

## Criteria I will judge against

**C1. vLLM behavior claims are scoped to what was measured.**
Look for: claims about vLLM scheduling (max_num_seqs cap binding before KV memory, KV-usage threshold never firing, TPOT growth with batch size, prefill/decode interference) tied to the exact vLLM version, model, GPU, and engine flags used; explicit treatment of chunked prefill, prefix caching, preemption/recompute, and CUDA-graph settings.
Fatal (Critical) if: a headline conclusion (signal ranking or mechanism) is stated as general to vLLM serving while it depends on a regime (small model, small KV pool, T4 compute-bound decode) that is known to change on larger models or modern GPUs, and the paper offers no scoping or check.
Major if: the scoping exists but is buried or contradicted elsewhere (abstract, conclusion).

**C2. Literature coverage and accuracy for LLM-serving autoscaling (2023-2026).**
Look for: correct positioning against autoscaling/serverless LLM work (e.g. Llumnix, AIBrix autoscalers, BlitzScale, ServerlessLLM, DynamoLLM, HeteroScale, TokenScale, llm-d workload variant autoscaler, KServe/Knative KPA concurrency autoscaling, production signals such as tokens/s or KV-based) and accurate characterization of what each does.
Fatal if: the paper claims a novelty that a cited or well-known system already demonstrates, or mischaracterizes a cited work in a way that props up the gap.
Major if: important directly comparable systems or practice are missing so the gap argument is unconvincing.

**C3. Recommendations are new or explicitly framed as confirming practice.**
Look for: whether "scale on arrivals/QPS at the gateway", "keep a floor for the trough", "use saturation signals as alarms" are differentiated from Knative concurrency/RPS autoscaling and existing KEDA/HPA practice; whether the "ingress" baseline is compared fairly with stronger real systems (predictive, SLO-aware, token-based).
Fatal if: the main contribution is a recommendation already standard practice and presented as a finding without acknowledging it.
Major if: fairness of the comparison is undermined (e.g. strawman baselines, missing token-rate signal).

**C4. Mechanism generalization ("running requests grow faster than load").**
Look for: whether the convexity of running requests vs. arrival rate is derived (Little's law with latency growth) and whether its dependence on batch limit, TPOT slope, and memory regime is discussed for larger models/GPUs.
Fatal if: the trace-replay reversal depends on this mechanism and the paper presents it as a general property without any analysis of when it holds.

**C5. Evidence tiers are not blurred in domain claims.**
Look for: every vLLM-behaviour statement labelled measured (T4), emulated (kind), or simulated; emulator TTFT definition mismatch disclosed where the TTFT policy is discussed; 2xT4 validation scoped.
Fatal if: an emulated or simulated result is presented as a vLLM measurement in a headline claim.

**C6. Terminology precision in serving terms.**
Look for: TTFT (with or without queueing), TPOT/ITL, "running" vs "waiting" requests, KV-cache usage (gpu_cache_usage_perc semantics), QPS vs token throughput.
Fatal: never alone; Minor or Major depending on whether a conclusion turns on the imprecision.
