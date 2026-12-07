# Peer Review Report: Stage 3, Seat R2

## Manuscript Information
- **Title**: Which Signal Should LLM Inference Scale On? A Controlled Comparison of Reactive Kubernetes Autoscaling Signals Calibrated to Measured vLLM Behavior
- **Manuscript ID**: `paper/main.tex` at commit 4b8667b (with `fidelity_table.tex`, `routing_table.tex`, `refs.bib`)
- **Review Date**: 2026-12-07
- **Review Round**: Round 1 (Stage 3, full mode)
- **Target venue**: arXiv preprint, cs.DC
- **Criteria binding**: `criteria_binding_unavailable` (no sprint contract and no target-criteria brief). The sprint-contract checker scripts were not run. The Phase 1 commitment, written before I read the manuscript, is in `pipeline/stage3_phase1_r2.md`; its criteria C1 to C6 are used below.

---

## Domain Review Report (Peer Reviewer 2)

### Reviewer Identity
Peer Reviewer 2, Domain: LLM serving systems (Card #3). I review as a researcher who works on inference serving: vLLM and SGLang schedulers, KV-cache management, disaggregated prefill and decode, and cold-start work. I follow the 2024 to 2026 autoscaling literature (Llumnix, AIBrix, BlitzScale, TokenScale, DynamoLLM, HeteroScale).

### Overall Recommendation
**Major Revision**

### Confidence Score
4. My confidence is high on vLLM engine behavior and on the serving and autoscaling literature. It is moderate on the HPA control-loop details, which are R3's remit.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

### Criterion-Bound Judgements
Source of criteria: my Phase 1 commitment (C1 to C6) and Card #3 focus items 1 to 3. No target criteria are bound.

| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| C1 vLLM behavior claims are scoped to what was measured | Phase 1 C1; Card #3 focus 1 | PARTLY_MEETS | `text: §Limitations "The qualitative mechanisms we report (a scheduling cap reached before KV-cache memory, ...) do not depend on these numbers"`; `absence: Table II (tab:env) — expected engine flags (V1, chunked prefill, prefix caching, attention backend); checked §3.1, Table II, §8` | The numbers are carefully scoped. One mechanism, however, is asserted to be general when it depends on the KV bytes per token of this model, and the engine configuration that shapes the TPOT slope is not reported. | The KV arithmetic for other models is my own back-of-envelope (see W1). | yes. W1 contradicts a stated generalization. |
| C2 Literature coverage and accuracy | Phase 1 C2; Card #3 focus 2 | PARTLY_MEETS | `text: §8 "like qps, they measure served work, so we expect them to share its lag"`; `text: §2 "AIBrix provides a Kubernetes control plane for vLLM with LLM-specific autoscalers"` | Coverage is broad for an independent preprint. However, TokenScale's signal is mischaracterized, and AIBrix's stated position against QPS-based scaling is not engaged. | I verified TokenScale and AIBrix against arXiv HTML on 2026-12-07. | yes. W2 and W3 bear on how novel the main recommendation is. |
| C3 Recommendations are new or framed as confirming practice | Phase 1 C3; Card #3 focus 3 | PARTLY_MEETS | `text: §9 "we suggest scaling on requests arriving at the gateway, keeping a floor sized for the daily trough"` | Scaling on offered load is already available as Knative's `rps` metric and is the demand side of TokenScale. Running-request targets at about 75% of profiled concurrency are what the Ray Serve LLM docs suggest. The paper does not frame its recommendations against this practice. | Documentation pages, not peer-reviewed sources (URLs in W3). | yes, for positioning. It is repairable in the text. |
| C4 Mechanism generalization (running requests grow faster than load) | Phase 1 C4; Card #3 "will particularly care about" | PARTLY_MEETS | `text: §7 "the mean number of running requests per request/s of offered load was 2.4 at 1 request/s, 3.8 at 4 and 8.9 at 8 (measured)"` | The mechanism is measured and explained. But its strength depends on the TPOT-versus-batch slope, which is regime-specific (T4, TRITON_ATTN, chunked prefill). The paper gives no criterion for when it causes oscillation. | — | yes. The trace reversal rests on it. |
| C5 Evidence tiers not blurred in domain claims | Phase 1 C5 | MEETS (one exception) | `text: §5 "Part of the gap is startup"`; `table: val_t4x2_compare.txt static-1 real 0.189 vs kind 0.269 vs sim 0.297` | Tier labels are consistent throughout. The one exception is that the explanation of the 2×T4 gap ignores the paper's own static-1 control (W5). | — | partly. W5 bears on how far simulated absolute attainment transfers. |
| C6 Terminology precision | Phase 1 C6 | PARTLY_MEETS | `text: §2 "scales on in-flight requests per replica, a signal close to our running policy"` | TTFT semantics are handled carefully. Knative concurrency is equated with vLLM running requests, but it also counts requests that vLLM holds as waiting (W7). | — | no |
| Trace replay realism for the headline recommendation | Card #3 focus 3 | DOES_NOT_MEET | `text: §7 "Prompt and output lengths are drawn from our lognormal mix, not from the trace"` | The replay assigns i.i.d. lengths, which makes request rate proportional to work by construction. That favors exactly the per-request-rate signals the paper recommends (W4). | The severity would fall if the trace's hourly length mix proves flat. | yes |

### Summary Assessment
The paper profiles vLLM 0.32.0 serving Qwen2.5-1.5B on a T4 (measured). It then compares seven reactive KEDA/HPA signals and static provisioning on a kind cluster with a calibrated emulator (emulated), and in a discrete-event simulator, including a 24 h Azure-trace replay (simulated). A 2×T4 run with real vLLM provides a small hardware check. The main findings are that startup delay, not the signal, decides burst outcomes, and that on diurnal traffic the load-proportional signals (ingress, qps) beat saturation signals (running, KV), which oscillate because running requests grow faster than load.

From a serving-systems perspective the work is careful and honest about its evidence tiers. The measured T4 profile and the TTFT-semantics finding about the emulator are useful. Three domain problems weaken the headline.
- **W1.** The Limitations section states that "scheduling cap before KV memory" does not depend on model or hardware. It does: it follows from Qwen2.5-1.5B's very small KV footprint per token (2 KV heads), and the paper's own long-prompt run contradicts the generality claim.
- **W4.** The trace replay draws request lengths i.i.d., which makes request rate a perfect proxy for work. The recommendation to scale on arrivals is therefore partly built into the experiment.
- **W2 and W3.** The positioning mischaracterizes TokenScale, whose scaling demand is the arrival rate of input tokens. It also does not engage AIBrix's explicit position against QPS-based scaling or existing rps-based practice.

Each of these can be repaired at low cost: one Kaggle T4 profile, an analysis of the trace's length mix, and text changes. Hence Major rather than Reject.

### Strengths
1. **S1. vLLM TTFT semantics versus a public emulator.** The paper documents that llm-d-inference-sim records TTFT without queueing time while vLLM v1 measures it from arrival, and it quantifies the effect on the ttft policy. This is a concrete, checkable finding that matters to anyone using emulators for autoscaling research.
   - Evidence Anchor: `text: §5 "it records TTFT without time spent in the waiting queue, whereas vLLM measures TTFT from request arrival"`
2. **S2. Measured explanation of why default KV thresholds do not fire, tested against a second regime.** The 256-token profile shows KV usage at 34–35% while running requests hit `max_num_seqs`. The long-prompt session then shows the threshold becoming reachable but firing about 80 s after the queue signal. This is the right experiment for the claim, and it is reported with timing.
   - Evidence Anchor: `text: §4 "the waiting count reached 5 after 33 s (KV usage then 0.44), whereas KV usage reached 0.8 only after 113 s"`
3. **S3. Backlog pinning, tied to the right related system.** The paper shows that waiting requests stay on the original replica and correctly identifies request migration (Llumnix) as the system-level remedy. It also shows in simulation that moving the backlog does not recover attainment, which separates tail latency from SLO attainment.
   - Evidence Anchor: `table: Table IV (tab:routing) — central queue cuts step TTFT p99 125→49 s for running while SLO falls 0.31→0.26`
4. **S4. The convexity mechanism is grounded in measured data, not only in simulation.** Running requests per req/s rise from 2.4 to 8.9 between 1 and 8 req/s on the T4. This gives the oscillation argument a measured basis that the paper links to Little's law.
   - Evidence Anchor: `dataset: analysis/results/trace_mechanism.txt — MEASURED running per req/s 2.4/2.8/3.8/8.9 across three sessions`

### Weaknesses

**W1. "Scheduling cap before KV memory" is asserted as model- and hardware-independent; it is a property of this model's KV footprint.**
- **Problem**: The Limitations section lists "a scheduling cap reached before KV-cache memory" among mechanisms that "do not depend on these numbers". Whether `max_num_seqs` or KV memory binds first depends on KV bytes per token × context length × concurrency versus free HBM.
  - Qwen2.5-1.5B has 28 layers, 2 KV heads and head dimension 128 (HF config.json). That gives 2 × 28 × 2 × 128 × 2 B = 28 KiB per token, so the T4 holds about 325k tokens (`data/PROVENANCE.md`) and 256 sequences of about 450 tokens fill only about 35%.
  - Reviewer's back-of-envelope, for illustration: a Llama-3.1-8B-class model (32 layers, 8 KV heads, head dimension 128) needs about 128 KiB per token. On a 24 GB GPU it would have roughly 5 GB of KV pool, or about 40k tokens. That is KV-bound at around 90 sequences, well before 256, with preemption becoming possible.
  - The paper's own long-prompt session already reaches 0.94 KV usage, so the claim also conflicts with its own data.
- **Why it matters**: Three things follow from this regime: the "KV threshold never fires" result, the boundedness of the running signal at 256 (which the paper credits for running's smaller overshoot than queue, §6), and the kv-cal target of 0.06. In the KV-bound regime that most production deployments of larger models occupy, the running signal is capped by KV admission and preemption instead, and KV usage saturates near 1.0. The ranking of running, kv-cal and queue could change.
- **Suggestion**:
  - Remove this mechanism from the "do not depend" list and state the condition under which it holds: KV pool tokens > `max_num_seqs` × typical in-flight context.
  - Report the KV pool size and per-token footprint in Table II.
  - Low-cost check on one free T4: rerun `profile_vllm.py` (256-token mix, 1 to 16 req/s) with a model that has a large KV footprint and fits in fp16 on a T4, for example a 3B-class model without aggressive GQA. The reviewer has not verified exact configs; pick one whose KV per token is at least 4× Qwen2.5-1.5B's. Report what binds first, whether preemptions occur, and running requests per req/s. One session is enough to show the regime change.
- **Severity**: Major | **Evidence Anchor**: `text: §8 Limitations "The qualitative mechanisms we report (a scheduling cap reached before KV-cache memory, backlog pinned to existing replicas ...) do not depend on these numbers"` | **Confidence**: 5 (core expertise: vLLM memory management)

**W2. TokenScale is mischaracterized, and the main recommendation is closer to it than the paper says.**
- **Problem**: The Limitations section says token-rate signals "like qps ... measure served work, so we expect them to share its lag". TokenScale computes the required instances from λ, "the input token arrival rate" (§4.3.1), divided by an offline-profiled per-instance velocity (§3.2) (verified at https://arxiv.org/html/2512.03416). Its demand signal is therefore offered load measured in tokens, which is the paper's ingress policy weighted by tokens, not a served-work signal like qps.
- **Why it matters**: The paper's headline recommendation is to scale on gateway arrivals, sized by profiled capacity. That is the approach TokenScale already takes for disaggregated serving. Misdescribing TokenScale both understates the prior art for the recommendation and gives a wrong prediction (lag) for an untested signal.
- **Suggestion**:
  - Correct the description in §2 and §8.
  - Position ingress as the per-request, colocated, reactive-HPA analogue of TokenScale's arrival-rate demand.
  - Argue why request count rather than token count suffices here. It suffices only because lengths are i.i.d. in all workloads (see W4).
- **Severity**: Major | **Evidence Anchor**: `text: §8 "We do not evaluate token-rate signals; like qps, they measure served work, so we expect them to share its lag"` | **Confidence**: 4 (core expertise: LLM autoscaling literature; verified against arXiv HTML)

**W3. The paper does not engage contrary or overlapping practice on its recommendations.**
- **Problem**: The recommendations are presented as findings without relating them to what serving stacks already do or argue.
  - **AIBrix** (arXiv 2504.03648, verified) argues against "traditional indicators like QPS or concurrency" and builds its autoscaler on "KV cache utilization and inference-aware metrics". That is the opposite of the paper's trace result. The paper cites AIBrix only as providing "LLM-specific autoscalers" and never confronts the disagreement.
  - **Knative** already offers an `rps` metric beside concurrency (https://knative.dev/docs/serving/autoscaling/rps-target). Scaling on arrivals is therefore an available default, not a new design.
  - **Ray Serve LLM** suggests setting `target_ongoing_requests` to about 75% of profiled vLLM maximum concurrency (https://docs.ray.io/en/latest/serve/llm/architecture/overview.html). That is essentially the paper's running policy, and a widely deployed one. It is the strongest practical reason the running-policy oscillation result matters, but it is not mentioned.
  - **HeteroScale's** production choice, decode throughput, is a load-proportional throughput signal. That agrees with the trace result, and the paper could say so.
- **Why it matters**: For cs.DC readers, the value of the trace result is that it adjudicates between these camps: AIBrix and GKE favor saturation and KV signals, while Knative `rps`, HeteroScale and TokenScale favor load-proportional signals. Without that framing, the contribution reads as a configuration study, and readers cannot tell whether the result overturns practice or confirms it.
- **Suggestion**:
  - Add a short paragraph in §2 or §9 that maps each policy to the deployed systems that use it (Ray Serve to running, Knative KPA concurrency/rps to running+waiting and ingress, AIBrix and llm-d WVA to KV and queue, HeteroScale and TokenScale to load-proportional throughput and arrivals).
  - State which positions the results support and contradict, and under what regime (W1, W4).
- **Severity**: Major | **Evidence Anchor**: `text: §2 "AIBrix provides a Kubernetes control plane for vLLM with LLM-specific autoscalers and load-aware routing"` | **Confidence**: 4 (core expertise; the Ray and Knative pages are documentation, checked 2026-12-07)

**W4. The trace replay removes the time-varying request mix, which favors per-request-rate signals by construction.**
- **Problem**: The trace replay keeps the Azure arrival times but draws every prompt and output length i.i.d. from the T4 lognormal mix. With i.i.d. lengths, expected work per request is constant over the day, so request rate is an unbiased, proportional proxy for GPU work. In production, the length mix varies with time of day and tenant, and this is the stated reason TokenScale and HeteroScale scale on tokens rather than requests.
- **Why it matters**: The headline reversal, in which ingress and qps reach ≥0.995 at 0.83–0.94× cost, is the paper's main practical recommendation. Part of ingress's advantage may come from the stationary mix, not from the signal. Saturation signals such as running and KV respond to work, not requests, and would gain relative to ingress if the mix shifts.
- **Suggestion**: Two low-cost steps on a laptop.
  1. From the Azure CSV already downloaded, report the hourly mean and p90 of ContextTokens and GeneratedTokens for 2024-05-13. If the mix is flat, say so and the concern largely goes away.
  2. If it varies, rerun `sim/trace_study.py` with per-request lengths taken from the trace and rescaled by a single constant so that the daily mean matches the calibrated range. This preserves temporal variation in the mix and avoids extrapolating the calibration. Report ingress versus running and kv-cal again.

  Either way, add one sentence to §7 and §8 stating that the trace result assumes a stationary length mix.
- **Severity**: Major | **Evidence Anchor**: `text: §7 "Prompt and output lengths are drawn from our lognormal mix, not from the trace"` | **Confidence**: 4 (core expertise: serving workloads; the hourly variation of the Azure mix is untested by me)

**W5. The 2×T4 gap is partly attributed to startup, but the paper's own static-1 control shows that the server model is optimistic under overload.**
- **Problem**: The paper writes "Part of the gap is startup". In `analysis/results/val_t4x2_compare.txt`, static-1, which never scales, attains 0.189 on real vLLM against 0.269 on kind and 0.297 in the simulator. That is a 0.08–0.11 gap with no startup involved. The emulator and simulator therefore overestimate how many requests a real overloaded vLLM replica serves within the SLO at 12 req/s. That rate lies between the 8 and 16 req/s calibration points, where Table I shows the largest model departures.
- **Why it matters**: Startup does not explain this gap; the knee-region server model does. The ranking still holds. But the absolute attainments quoted in the abstract (0.32, 0.68–0.70) are emulated, and they may be optimistic by a similar margin.
- **Suggestion**:
  - Rewrite the explanation to lead with the static-1 control: "a single overloaded replica already attains 0.08–0.11 less on real vLLM than in either model".
  - State that the emulated and simulated absolute attainment is likely optimistic near the knee.
  - Cheap check: use the existing T4 profiler logs, or one more session at 10, 12 and 14 req/s, to add calibration points around the knee.
- **Severity**: Major | **Evidence Anchor**: `dataset: analysis/results/val_t4x2_compare.txt — static-1 slo_attainment real 0.189, kind 0.269, sim 0.297` | **Confidence**: 4 (analysis of the released results file)

**W6. The convexity and oscillation mechanism has no stated condition for when it holds, and its driver (TPOT slope) is regime-specific.**
- **Problem**: The trace reversal rests on running requests growing faster than load. The paper explains this with Little's law but gives no criterion for when it causes oscillation, so readers cannot tell whether it carries over to H100-class GPUs or to larger models.
  - The measured T4 TPOT rises from 25 ms at 4 req/s to 76 ms at 8 req/s (Table I). The server log shows the V1 engine with chunked prefill and prefix caching enabled (hit rate 0%), the TRITON_ATTN backend (FlashAttention is not offered on Turing) and piecewise CUDA graphs (`data/results_run2/server_coldstart_1.log`). Much of that slope is plausibly prefill interference under chunked prefill (cf. Sarathi-Serve) and Turing kernel efficiency, which differ on newer GPUs.
  - A simple criterion follows from the paper's own measurements. Under the average-value rule, the delay-free fixed-point map N′ = N·f(L/N)/f(r*) has local gain 1 − e, where e is the elasticity of running requests with respect to per-replica load. It is stable only for e < 2. From the measured means (15.1 running at 4 req/s, 70.9 at 8), e ≈ 2.2 around the 6.4 req/s target, whereas e ≈ 1.2–1.4 between 1 and 4 req/s.
  - This is the reviewer's back-of-envelope. It ignores the HPA's tolerance and delays, which R3 is better placed to judge.
- **Why it matters**: If the criterion holds, the oscillation comes from setting the running target at 80% of capacity on a steep TPOT curve. It would then not be a property of the running signal in general. A running target set lower on the curve, or on hardware with a flatter TPOT(b), could be stable. That would change the recommendation from "do not divide saturation signals by a target" to "keep the target where elasticity is below 2".
- **Suggestion**:
  - Report the engine configuration in Table II: V1 engine, chunked prefill on, the `max_num_batched_tokens` value, prefix caching on with 0% hits, attention backend, CUDA graph mode.
  - Correct "Neither models preemption or prefix caching" to note that prefix caching was on in the measured server but had no hits with these prompts.
  - Add the elasticity analysis, or an equivalent, to §7.
  - Run two cheap simulator checks on the trace: (a) running targets of 15–20, at the low-elasticity part of the curve; (b) a flattened `TPOT_TABLE`, for example halving the slope, as a stand-in for faster hardware.
- **Severity**: Major | **Evidence Anchor**: `text: §7 "and that time grows with the batch, so the signal grows faster than the load"` | **Confidence**: 4 (core expertise on the vLLM scheduler; the control-stability argument is adjacent-field)

**W7. Knative concurrency is not "close to our running policy".**
- **Problem**: Knative's queue-proxy counts in-flight HTTP requests. Against vLLM, those include requests that vLLM holds as waiting, so the KPA concurrency signal corresponds to running + waiting. That is closer to the paper's queue-plus-running behavior, including its backlog overshoot, than to running alone.
- **Why it matters**: KServe users will read the running results as applying to them, but under backlog KPA concurrency behaves differently.
- **Suggestion**: Reword the sentence to say that KPA concurrency equals running plus waiting under vLLM, and note that KPA's `rps` mode corresponds to ingress.
- **Severity**: Minor | **Evidence Anchor**: `text: §2 "scales on in-flight requests per replica, a signal close to our running policy"` | **Confidence**: 4 (core expertise; Knative semantics from its documentation)

**W8. On the cluster, the "ingress" signal comes from the load generator, not from a gateway.**
- **Problem**: On kind, the load generator exports the arrival counter. Real gateway counters (Envoy, or the Gateway API Inference Extension endpoint picker) add their own scrape and aggregation paths. The paper uses "gateway" throughout, including in the recommendation.
- **Why it matters**: This is a small difference in timing, but the recommendation is phrased as deployable.
- **Suggestion**: State in §3.3 that the counter is client-side, and name a deployable equivalent, such as an Envoy or GIE request counter or Knative `rps`.
- **Severity**: Minor | **Evidence Anchor**: `text: §3.3 "On the cluster the load generator exports this counter and Prometheus scrapes it like any other target"` | **Confidence**: 4 (core expertise)

**W9. Load-aware routing is now the default in LLM gateways; random Service routing is the weaker baseline.**
- **Problem**: All cluster results use a Kubernetes Service with random routing. Current LLM-on-Kubernetes stacks route on queue and KV state: the Gateway API Inference Extension endpoint picker, the llm-d scheduler and AIBrix (CNCF overview: https://www.cncf.io/blog/2025/04/21/deep-dive-into-the-gateway-api-inference-extension/). The paper evaluates least-request routing only in simulation. The limitation is stated, but it is not tied to current practice.
- **Why it matters**: It matters little for the burst conclusion; the simulated least-request routing changes attainment by only 0.02–0.08. For the trace oscillation, however, load-aware routing changes how quickly the remaining replicas saturate after a scale-in.
- **Suggestion**: Cite GIE and llm-d routing in §2 and §8. Optionally, add the existing least-request option to `trace30.py` for running and ingress; this is laptop-only.
- **Severity**: Minor | **Evidence Anchor**: `text: §8 "load-aware routing is evaluated only in simulation"` | **Confidence**: 4 (core expertise)

### Detailed Comments

#### Literature Review
- **Coverage**: Good breadth for an independent preprint: Liu & Hu, HeteroScale, TokenScale, AIBrix, Llumnix, the cold-start line (ServerlessLLM, BlitzScale, Foundry), and pre-LLM inference autoscaling. Missing are practice-level comparators that make the results actionable: Ray Serve LLM's `target_ongoing_requests`, Knative `rps`, and GIE/llm-d routing. Also missing is Sarathi-Serve, needed to explain TPOT growth under chunked prefill.
- **Integration quality**: The literature is synthesized rather than listed, especially around HeteroScale. However, the paper does not use the literature to say which existing positions its results support or refute (W3).
- **Research gap argument**: The gap ("common reactive signals compared head-to-head under one control loop") is real. Its practical relevance would be stronger if framed as adjudicating AIBrix/GKE-style saturation signals against Knative-rps/TokenScale-style load-proportional signals.

#### Theoretical Framework
- **Appropriateness**: Little's law plus the HPA proportional rule is the right lens for the trace mechanism.
- **Application depth**: The lens is used qualitatively. It stops short of a condition, such as elasticity < 2 or a comparable criterion, that would let a reader predict whether a given model and GPU will oscillate (W6).
- **Alternative frameworks**: Queueing-based capacity models (Ramani & Tantawi; Nie et al. on KV-constrained stability) are cited. They could be used to predict which regime (scheduling cap or KV-bound) a deployment is in, which is exactly the W1 gap.

#### Academic Argument Quality
- **Factual accuracy**: Two factual problems. The generality claim in W1 is contradicted by KV arithmetic and by the paper's own long-prompt data. The TokenScale characterization (W2) is wrong. The vLLM TTFT semantics and the `max_num_seqs` default are stated correctly.
- **Argument logic**: The 2×T4 gap explanation skips the static-1 control (W5). The trace argument does not acknowledge that i.i.d. lengths make request rate proportional to work (W4).
- **Terminology precision**: Generally precise: TTFT is defined with queueing, and "served versus offered load" is used carefully. Knative concurrency is conflated with running requests (W7).

#### Contribution to the Field
- **Incremental contribution**: This is an empirical, reproducible comparison of reactive signals for colocated vLLM, released with all logs. It contributes three findings: the TTFT-semantics discrepancy in a public emulator, the measured explanation of why default KV thresholds do not fire for short prompts, and a mechanism (convexity of running requests) for why saturation signals oscillate on diurnal traffic.
- **Positioning**: Relative to HeteroScale the positioning is fair. Relative to TokenScale, AIBrix and deployed defaults (Knative rps, Ray Serve) it is incomplete or inaccurate (W2, W3).
- **Overclaiming**: The abstract and conclusion are well hedged about simulated results. The Limitations sentence in W1 is the clearest overclaim. The recommendation to scale on gateway arrivals needs the stationary-mix caveat (W4).

#### Missing Key References
- Agrawal et al., "Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve", OSDI 2024 (https://www.usenix.org/conference/osdi24/presentation/agrawal; arXiv 2403.02310). Explains TPOT growth under chunked prefill, which the measured server had enabled.
- Ray Serve LLM architecture documentation on `target_ongoing_requests` (https://docs.ray.io/en/latest/serve/llm/architecture/overview.html). A deployed running-request policy.
- Knative "Configuring the requests per second (RPS) target" (https://knative.dev/docs/serving/autoscaling/rps-target). Existing offered-load scaling.
- Gateway API Inference Extension, CNCF deep dive (https://www.cncf.io/blog/2025/04/21/deep-dive-into-the-gateway-api-inference-extension/). Current load-aware routing for vLLM on Kubernetes.

~~~yaml suggested-references
- title: "Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve"
  authors: ["Agrawal, A."]
  year: "2024"
  doi: null
  arxiv_id: "2403.02310"
- title: "Ray Serve LLM: Architecture overview (Autoscaling coordination, target_ongoing_requests)"
  authors: ["Ray Project"]
  year: null
  doi: null
  arxiv_id: null
- title: "Configuring the requests per second (RPS) target (Knative Serving documentation)"
  authors: ["The Knative Authors"]
  year: null
  doi: null
  arxiv_id: null
- title: "Deep Dive into the Gateway API Inference Extension"
  authors: ["CNCF"]
  year: "2025"
  doi: null
  arxiv_id: null
~~~

### Questions for Authors
1. What was `max_num_batched_tokens` in the measured server? How much of the TPOT rise from 25 to 76 ms between 4 and 8 req/s is prefill interference (chunked prefill) rather than decode batch size? The profiler's per-second prompt and generation throughput log lines should show this.
2. Over 2024-05-13, does the Azure conversation trace's mean context and output length vary by hour? If it does, does ingress still beat running and kv-cal when the replay keeps that variation (W4)?
3. In the simulator, does the running policy on the trace still oscillate with a target of 15–20, where the measured elasticity is about 1.2–1.4, or with a flattened TPOT table (W6)?
4. Static-1 attains 0.08–0.11 less on real vLLM than in either model at 12 req/s. Which part of the request lifecycle differs: admission, prefill time, or TPOT at the full batch? Could two or three profiler points between 8 and 16 req/s close the gap (W5)?

### Minor Issues
- Table II: add the KV pool size (324,704 tokens), the KV bytes per token, and the engine flags (V1, chunked prefill, prefix caching, attention backend, CUDA graphs).
- §3.4 (Simulator) and §8: "Neither models preemption or prefix caching". Clarify that this refers to the emulator and the simulator, and that the measured server had prefix caching on with 0% hits and no preemptions.
- §4 Cold start: `coldstart.json` already splits warm restarts into weight load (about 2 s), model load (about 8 s) and graph capture (5–10 s). Saying where the remaining roughly 50 s of the 73 s goes (process start, torch.compile cache load, API server start) would show how much of the 73 s is reducible on this stack, which matters given the conclusion that startup dominates.
- Abstract: "real vLLM on two T4 GPUs preserves the burst ranking" should add "(three seeds; running and kv-cal swapped)".
