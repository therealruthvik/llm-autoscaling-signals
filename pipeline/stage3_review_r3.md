# Peer Review Report: R3 (Perspective)

## Manuscript Information
- **Title**: Which Signal Should LLM Inference Scale On? A Controlled Comparison of Reactive Kubernetes Autoscaling Signals Calibrated to Measured vLLM Behavior
- **Manuscript ID**: paper/main.tex at HEAD (commit 4b8667b plus working tree)
- **Review Date**: 2026-12-07
- **Review Round**: Round 1 (Stage 3)
- **Target venue**: arXiv preprint, cs.DC

## Reviewer Information

### Reviewer Role
Peer Reviewer 3 (Perspective): cross-disciplinary, control theory / SRE practice

### Reviewer Identity
Control-systems engineer turned platform SRE who has tuned Kubernetes HPA/KEDA in production and reads autoscaling as a feedback-control problem (loop gain, dead time, nonlinearity, limit cycles).

### Review Focus
(1) Whether the oscillation explanation is rigorous and consistent with feedback-control reasoning; (2) whether "the signal" or "the controller" is the right decomposition of the trace result; (3) operational realism (routing, startup, node provisioning, cost model, draining) and whether the operator guidance is actionable and correctly tier-labelled.

Phase 1 commitment (written before reading the manuscript): `pipeline/stage3_phase1_r3.md`. No sprint contract or target-criteria binding was supplied: `criteria_binding_unavailable`. No venue-alignment claim is made.

I am an outsider to LLM-serving internals. My comments on vLLM scheduling and the literature defer to R1/R2.

---

## Overall Assessment

### Recommendation
**Major Revision**. Every requested addition can run on the author's laptop in the existing simulator, or is post-processing of existing logs. None needs new GPU time.

### Confidence Score
4: control framing and HPA/KEDA operations are core expertise. LLM serving internals are adjacent.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment
The paper compares seven reactive KEDA/HPA signals for vLLM using three evidence tiers: a measured single-replica T4 profile, 80 paired trials on a kind cluster with a calibrated emulator, and a discrete-event simulator. Under 120 s bursts, the 73 s startup puts a signal-independent bound on attainment, and static provisioning wins. On a simulated 24 h Azure trace, load-proportional signals (ingress, qps) win, and saturation signals (running, KV) oscillate. Read as a control-systems paper, the burst half is sound. The dead-time bound is the right argument, and it is checked against every trial. The trace half has the right diagnosis (signal elasticity greater than 1 under a proportional rule) but leaves it qualitative. It also attributes to "the signal" an outcome that the authors' own 300 s window run shows is largely controller-dependent: at peak 20, running goes from 0.920 to 0.994. The operator recommendation (scale on gateway arrivals) is in control terms a feedforward law whose gain is a capacity estimate. Its robustness to capacity mismatch is never tested, and the trace replay replaced the trace's own prompt lengths, which removes exactly the disturbance that would test it. The cost metric (pod-seconds) also omits node-level granularity and node provisioning dead time, which decide whether reactive savings exist in practice. Tier labelling is generally careful. Two places blur it slightly (W6, W7). All fixes are cheap simulator runs or reanalysis, so I recommend Major Revision on the scope of re-analysis needed, not on doubts about the core burst result.

---

## Dimension Scores (against Phase 1 commitment)

contract_role: perspective

### D1: Control-theoretic framing
score: warn
trigger: "Mechanism is plausible but asserted without a test that isolates it"

### D2: Decomposition: signal vs. controller
score: warn
trigger: "Controller sensitivity tested only partly or only in simulation, with ranking claims not scoped to the tested settings"

### D3: Operational realism
score: warn
trigger: "Abstractions disclosed but their direction of effect on conclusions not discussed"

### D4: Actionability and labelling of guidance
score: warn
trigger: "Some guidance untested or tier label missing in places, but core recommendations correctly labelled"

---

## Review Body

### Strengths

### S1: The burst result is argued as a dead-time limit, with a signal-independent bound
Lines 473–488 derive an upper bound on attainment from the batch fill time (21 s), the drain rate (7.85 req/s) and each policy's first-ready time. They show that measured attainment lies 0.16–0.25 below the bound, in the same order, in every trial (`analysis/results/burst_bound.txt` confirms this). In control terms this is the correct framing: no feedback law can reject a disturbance whose duration is comparable to the loop's dead time, and only feedforward (static provisioning) can. Few systems papers make this argument this cleanly.
**Evidence Anchor**: `text: §5 "A bound that holds for any signal." ... "bounds attainment at 0.52 for kv-cal, 0.50 for running"`

### S2: The oscillation mechanism is grounded in a measured nonlinearity, not asserted
Lines 830–849 tie the oscillation to Little's law and to measured T4 data: running requests per req/s are 2.4, 3.8 and 8.9 at 1, 4 and 8 req/s. The same data appear identically across three sessions in `analysis/results/trace_mechanism.txt`. This is the right observable: the sensor's static gain curve.
**Evidence Anchor**: `text: §8 "the mean number of running requests per request/s of offered load was 2.4 at 1 request/s, 3.8 at 4 and 8.9 at 8 (measured)"`

### S3: The simulated controller is faithful to the real HPA, and the authors test the default they deviated from
I checked `sim/autoscale_sim.py` `hpa_sync()` (lines 230–262). It implements the AverageValue rule `ceil(cur*ratio)`, the 10% tolerance, the `max(4, 100%)` scale-up limit, scale-down as max-hold over the stabilization window, and newest-first victim selection. These match upstream HPA semantics. The authors also reran the trace at the Kubernetes default 300 s window (`trace_stab300_summary.txt`) and reported a result that weakens their headline, rather than leaving the 60 s choice unexamined.
**Evidence Anchor**: `text: §8 "With the default 300 s window the gap narrows but remains."`

### S4: The cost accounting counts what an SRE would be billed for at pod level
Starting, ready and draining pods all count toward pod-seconds, and the scale-down tail is reported separately. Many autoscaling papers count only ready replicas and so understate the cost of oscillating policies.
**Evidence Anchor**: `text: §3.4 "counting every pod that exists, whether starting, ready or draining, since each would hold a GPU"`

### S5: The untested guidance is explicitly flagged
The alarm-not-target suggestion is marked as untested at its point of use, and the trace sections carry "(Simulated)" in their headings and "SIMULATED" in their captions.
**Evidence Anchor**: `text: §9 "treating saturation signals as alarms rather than as the quantity to divide by a per-replica target; we have not tested the last suggestion"`

### Weaknesses

### W1: The oscillation is a predictable property of the HPA map, but the paper leaves it qualitative and attributes it to the signal alone
**Problem**: The paper says saturation signals "grow faster than load, so they oscillate" (lines 830–849). This can be made exact in a few lines, and doing so changes what the paper should claim. Write the per-replica signal as s(x) for per-replica load x = λ/N. For one sync without delay, the AverageValue rule is D(N) = ceil(N·s(λ/N)/T). Linearized around the fixed point s(x\*) = T, the map has slope 1 − e, where e = x·s'(x)/s(x) is the signal's elasticity. A load-proportional signal (e = 1) gives slope 0: one-step, deadbeat convergence. That is why ingress and qps settle. For e > 1 the slope is negative, so the map alternates between over- and under-shoot. For e > 2 it is locally unstable. From the paper's own measured data, e between 4 and 8 req/s is ln(71.0/15.1)/ln 2 ≈ 2.2. The running target of 50 (6.4 req/s) sits in that unstable band. With integer replicas the instability shows up even in the static map. At λ = 15 req/s (the trace30 window), linear interpolation of the measured curve gives D(3) = ceil(3·29.1/50) = 2 and D(2) = ceil(2·64.0/50) = 3: a period-2 orbit 2↔3 before any dead time is added. The 73 s scale-up dead time and the 256-cap saturation then amplify it into the observed 2↔6 cycle (`trace_mechanism.txt`, t = 342–792 s). Ingress gives ceil(15/6.4) = 3 for every N. This analysis predicts the paper's 300 s result: max-hold on scale-down with a window longer than the cycle period pins the orbit at its upper value. Attainment recovers and cost stays high (running: 0.994 at 1.20×). So the trace outcome is a joint property of signal elasticity and the scale-down law, not of the signal alone.
**Evidence Anchor**: `text: §8 "When replicas are added, the per-replica signal falls faster than the per-replica load, the HPA computes too few replicas"`
**Why it matters**: Without the stability condition, a reader cannot tell which other signals or targets will oscillate, or whether a different target (operating point with lower e) or a scale-down rate policy would fix it. The paper's contribution list (lines 107–110) presents this as a failure mechanism, so it should be stated as a testable condition.
**Suggestion**: Add a short paragraph (or an appendix equation) giving D(N), the slope 1 − e, and the measured e at each target used (running 50, kv-cal 0.06). State the period-2 example. Cite a standard treatment of computing-system feedback (Hellerstein et al. 2004; Åström and Murray 2008) rather than coining the analysis. This is text only, with no new runs.
**Severity**: Major
**Confidence**: 4 — core expertise: discrete-time feedback and HPA semantics. The interpolated s(5) and s(7.5) values are illustrative, since the measured curve is sparse.

### W2: "The ranking reverses" is reported as a property of the signals, but controller settings change it, and only one controller knob was varied on the trace
**Problem**: The abstract and §8 frame the trace result as signal-driven. The authors' own 300 s run shows the scale-down law moves running from 0.920 to 0.994 attainment and from 1.70× to 1.20× cost at peak 20. That is most of the gap to ingress (1.000, 0.86×). The HPA exposes other standard knobs that act directly on the undershoot in W1, and none were tried on the trace: `behavior.scaleDown.policies` (for example, at most one pod or 10% per 60–120 s), per-HPA tolerance (`behavior.scaleDown.tolerance`, Kubernetes 1.33+ via KEP-4951), and the scale-up stabilization window. A scale-down rate limit is the textbook remedy for an anti-monotone map, and it is the setting a production SRE would reach for first. The Card #4 concern holds: the evidence so far does not separate "signal" from "controller".
**Evidence Anchor**: `table: Table V (tab:trace) running 0.920 / 1.70× at 60 s vs. trace_stab300_summary.txt running 0.994 / 1.20× at 300 s, peak 20`
**Why it matters**: An operator who reads "saturation signals oscillate" may abandon a running-request trigger that would work well with a one-line `scaleDown.policies` change. The headline "ranking reverses" may also hold only for controllers without scale-down rate limits.
**Suggestion**: Two cheap simulated runs. (a) On `sim/trace30.py`, which takes minutes: add a scale-down rate limit (1 pod per 60 s and 1 pod per 120 s) for running, kv-cal and ingress. (b) If it changes the picture, repeat on the 24 h replay with 3 seeds, using the resumable `trace_study.py` pattern already used for `trace_stab300.py`. Then scope the abstract sentence: "with the HPA's default scale-down behavior (no rate limit), saturation signals oscillate". Label all of it SIMULATED.
**Severity**: Major
**Confidence**: 4 — core expertise: HPA behavior tuning in production.

### W3: The recommended ingress signal is feedforward on an assumed capacity, and its robustness to capacity mismatch is untested
**Problem**: Scaling on gateway arrivals with a 6.4 req/s per-replica target is an open-loop (feedforward) law, N = λ/Ĉ. Its correctness depends entirely on the capacity estimate Ĉ, which the paper derives from the 256-token mix. Saturation signals are closed-loop: they observe the plant and self-correct when service time changes. The paper's own long-prompt profile shows capacity falling from 7.85 to about 3 req/s when median prompts grow 4× (lines 405–406). Under such a shift, ingress at 6.4 would provision about 2.6× too few replicas, and nothing in the loop would detect it. The trace replay also removes this disturbance by design: it "draws prompt and output lengths from our lognormal mix, not from the trace, whose mean context of 1,631 tokens" lies outside calibration (lines 755–757). That is a defensible calibration choice. But it means the recommendation was evaluated only under a perfectly known capacity. On the one emulated trace window, ingress attained less than running (0.85 vs. 0.91, interval [−0.154, 0.022], two pairs).
**Evidence Anchor**: `text: §9 "For operators, we suggest scaling on requests arriving at the gateway, keeping a floor sized for the daily trough"`
**Why it matters**: The feedforward/feedback trade-off (efficiency under a known model vs. robustness to model error) is the central design question for an operator choosing a trigger. Mix drift (new tenants, longer RAG prompts, output-length changes) is routine in production. As written, the recommendation could be followed into silent under-provisioning.
**Suggestion**: (a) Simulated, cheap: rerun ingress on trace30 and the 24 h replay with its target misset by ±25% and ±50%. This emulates capacity misestimation without needing a long-prompt calibration. (b) Test the paper's own untested suggestion, which is the standard control answer: feedforward plus feedback trim. A KEDA ScaledObject with two triggers, ingress at 6.4 and running at a high target such as 150 as the "alarm", takes the max of the two. That is a trivial edit in `POLICIES` and in `cluster/policies/generate.py`. (c) In the conclusion, state that the ingress target must be re-derived whenever the request mix changes.
**Severity**: Major
**Confidence**: 4 — core expertise: feedforward vs. feedback robustness. The magnitude of the capacity shift for other mixes is outside my expertise.

### W4: Pod-seconds and a fixed 73 s startup omit node granularity and node-provisioning dead time, which decide whether trace savings exist
**Problem**: The trace claim "0.83–0.94 times the cost of the smallest sufficient static size" (abstract) prices capacity at pod granularity, with GPUs released instantly on scale-in. On a real GPU node pool, a scale-in saves money only after the node is removed. The cluster autoscaler waits for `scale-down-unneeded-time`, 10 min by default, and GPU nodes often carry several replicas. A scale-out that needs a new node also adds node provisioning and image pull to the 73 s dead time. vLLM images run to several GB, which §7 acknowledges only for the first start on a node. The limitations section mentions image pull but never says which way these effects push each conclusion. In control terms, they lengthen dead time on scale-out and add a hold on scale-in. That helps oscillating policies' attainment, hurts their cost further, and erodes ingress's savings.
**Evidence Anchor**: `text: Abstract "met the SLO for at least 99.5% of requests at 0.83--0.94 times the cost of the smallest sufficient static size"`
**Why it matters**: "Reactive scaling saves GPU time on production traffic" is the half of the paper an operator will act on. If the savings shrink to a few percent once node granularity and the 10-min hold are included, the practical recommendation changes from "scale on ingress" to "size statically to the daily peak plus a floor". The paper's own startup sweep shows attainment falls steeply with longer startup under bursts. The trace was run only at 73 s.
**Suggestion**: (a) Post-process the existing 24 h replica timelines (`sim/results/trace_v1.csv` runs, or rerun with trace output) under a node model: k replicas per node, with a node released 10 min after its last pod. This needs no new simulation. (b) Run ingress, running and running-floor2 on the trace at startup 180 s and 300 s, about 18 runs, to bracket node provisioning plus image pull. (c) Add one sentence per effect in §7 giving its direction.
**Severity**: Major
**Confidence**: 4 — core expertise: GPU node-pool autoscaling and cluster-autoscaler behavior. The 10-min default is per third-party docs. Operators commonly tune it.

### W5: Draining pods probably feed the signal on the cluster but not in the simulator, a feedback-path mismatch that matters for oscillation
**Problem**: In the simulator, `metric_value()` sums scrapes only over `live()` replicas, which excludes pods removed and draining (`sim/autoscale_sim.py` lines 146–147, 204). On the cluster, a terminating pod stays in phase Running during its 120 s preStop. The prometheus-community chart's pod-scrape job, as far as I know, drops only Pending/Succeeded/Failed pods, so `sum(vllm:num_requests_running)` likely still includes draining pods. After a scale-in, the cluster signal would then decay more slowly than the simulator's. That acts as a natural hysteresis that damps the undershoot in W1. This may explain the unexplained cluster/simulator gaps on exactly the oscillating cases: running pod-seconds 14% higher on the trace window, and running-floor2 0.07–0.09 lower attainment (lines 549–554).
**Evidence Anchor**: `text: §5 "Pod-seconds agreed within 4% except for running on the trace window, where the cluster used 14% more."`
**Why it matters**: The oscillation result is simulated over 24 h. If the real feedback path includes draining pods, the simulator may overstate oscillation for the real stack. That cuts against the paper's headline in a direction the paper should know about.
**Suggestion**: Check `runs/trace30_kind_v1/*/prometheus.json` for series from pods after their removal timestamp in `pods.jsonl`. If present, add a `count_draining` option to the simulator and rerun trace30, or document the difference in §3.5.
**Severity**: Minor
**Confidence**: 3 — I have not inspected the installed chart version's relabel rules. This needs the author's check.

### W6: "Startup, rather than the signal, sets the outcome" understates the signal's role in detection delay
**Problem**: The paper's own bound ranks policies by first-ready time: 91 s (kv-cal) to 120 s or more (qps, kv-default), against a fixed 73 s startup. The 18–47 s difference is detection delay, which is a property of the signal (how fast it crosses its threshold) and of its rate window. The bound itself shows the signal moves attainment from 0.31 to 0.52. The more precise statement is that total dead time sets the outcome, and the signal sets the part of it the operator controls.
**Evidence Anchor**: `text: Abstract "the 73 s replica startup, rather than the signal, sets the outcome"`
**Why it matters**: Taken literally, an operator would conclude that signal choice is irrelevant under bursts. The data say it is second-order but not negligible.
**Suggestion**: Rephrase as "the replica startup dominates the outcome; the signal matters only through how quickly it detects the burst (18–47 s here)".
**Severity**: Minor
**Confidence**: 4 — core expertise: dead-time decomposition.

### W7: Two places blur the evidence tiers
**Problem**: (a) The abstract says "real vLLM on two T4 GPUs preserves the burst ranking" without saying that the control plane was a script, not Kubernetes/Prometheus/KEDA. That makes it a fourth configuration (real server, scripted controller), which §5 and §7 describe honestly. (b) The operator recommendation in §9 does not restate that its support is simulated, and that on the one emulated window ingress attained less than running.
**Evidence Anchor**: `text: Abstract "real vLLM on two T4 GPUs preserves the burst ranking at 0.08--0.14 lower attainment"`
**Why it matters**: Readers of the abstract will assume Kubernetes was in the loop on real hardware.
**Suggestion**: Write "real vLLM on two T4 GPUs, with a scripted HPA in place of Kubernetes, preserves..." in the abstract. Add "(simulated; on a 30-minute emulated window ingress attained 0.85 against running's 0.91)" to the recommendation sentence.
**Severity**: Minor
**Confidence**: 5 — direct textual check.

### W8: The "replicas the load needs" yardstick is defined at the ingress target, which favors ingress by construction
**Problem**: The mechanism evidence counts syncs at which a policy had fewer ready replicas than λ/6.4. That is the ingress policy's own sizing rule, and it includes 18% headroom below measured capacity (7.85). Running with two replicas at 7.5 req/s each is under capacity but counts as "below need".
**Evidence Anchor**: `text: §8 "had fewer ready replicas than the offered load needs at the 6.4 requests/s target (ingress: 3%)"`
**Why it matters**: It modestly inflates the contrast, although attainment and cost are reported independently.
**Suggestion**: Also report the fraction relative to λ/7.85 (capacity) in `trace_mechanism.txt` and in the text.
**Severity**: Minor
**Confidence**: 4 — direct check of the definition.

---

## Detailed Comments

### Assumption Audit
- **Explicit assumptions**: The HPA AverageValue rule assumes the per-replica signal is proportional to per-replica load. The paper states this correctly (line 831). It is the key assumption, and W1 makes its consequence quantitative.
- **Implicit assumptions**: (i) Capacity is stationary and known, which the ingress recommendation depends on (W3). (ii) Cost is linear in pod-seconds, with no node granularity or hold (W4). (iii) The 60 s scale-down window with no scale-down rate policy is a representative controller (W2). (iv) The control plane observes only ready, non-draining pods (W5).
- **Paradigmatic assumptions**: The study fixes the controller and varies the sensor, a "sensor selection" paradigm. Control practice treats sensor, nonlinearity compensation and controller law as one design. The paper's ingress result is itself an instance of nonlinearity compensation: Little's law turns running requests into throughput. Saying so would unify the qps/ingress/running findings.

### Cross-Disciplinary Connections
- **Parallel research**: Feedback control of computing systems (Hellerstein et al. 2004) covers proportional controllers on queue-like sensors, dead time, and sensor nonlinearity. Its vocabulary (loop gain, deadbeat response, limit cycle) would replace about two paragraphs of informal explanation. Gandhi et al. (already cited) studied the setup-time trade-off. The paper's burst bound is the LLM instance of it.
- **Borrowing opportunities**: (1) The elasticity-based stability condition (W1). (2) Feedforward plus feedback trim (W3), which is implementable today as a two-trigger ScaledObject (max of triggers), or with KEDA `scalingModifiers` formulas. (3) Linearizing the sensor: apply the inverse of the measured s(x) in PromQL or a `scalingModifiers` formula, so a running-request signal becomes load-proportional while keeping its closed-loop character.
- **Methodological borrowing**: A one-page analysis of the static map D(N), together with a small table of e at each target, would let readers predict behavior for their own models from a single-replica profile. That makes the measured profile directly reusable.

### Practical Impact
- **Real-world application**: Valuable and directly actionable for burst sizing: provision statically for expected bursts until cold start falls well below burst length. The trace recommendation is promising but needs W2–W4 before an SRE should adopt it as stated.
- **Implementation feasibility**: The ingress signal needs a gateway request counter (Envoy/Istio/Gateway API metrics), which most stacks already export. A floor sized to the daily trough is a one-field change. Both are easy. The KEDA YAMLs in `cluster/policies/` are a useful operator artifact.
- **Stakeholders**: Cost owners (FinOps) price at node level (W4). On-call SREs care about churn: 1,546 replica changes a day means 1,546 cold starts, pressure on the image registry, and log noise. The paper reports the counts but could note the operational cost.

### Broader Implications
- **Ethical dimensions**: None material. The AI-assistance disclosure in the acknowledgment is thorough.
- **Social impact**: Not applicable beyond GPU efficiency. The energy angle (idle GPUs held by static provisioning) could be mentioned in one sentence.
- **Future directions**: Delay-compensated reactive control (a Smith-predictor-style correction for the known 73 s dead time) sits between the reactive policies studied and the predictive controllers cited (Liu and Hu). It is a natural follow-up that keeps the "default stack" framing.

---

## Questions for Authors
1. Does `prometheus.json` from the trace30 cluster runs contain `vllm:num_requests_running` series from pods after their removal time (W5)? If so, does the simulator's oscillation shrink when draining pods are counted?
2. With a `scaleDown.policies` limit of one pod per 60–120 s and the 60 s window, does running still oscillate on trace30 (W2)?
3. How much does ingress's 24 h attainment fall when its target is misset by +25% and +50% (W3)? Does adding a high-target running trigger as an alarm recover it?
4. Under a node model with a 10-min release hold, what are ingress's and running's cost ratios (W4)?

## Minor Issues
- Line 686: the ingress-at-three explanation via the 10% tolerance is correct and well observed. Note that the default `--horizontal-pod-autoscaler-tolerance` is now configurable per HPA (Kubernetes 1.33+), so the result depends on a setting.
- Table V caption: add "60 s scale-down window" to the caption, since the 300 s results are only in prose.
- Line 960: "cutting startup from 73 s to 30 s nearly doubled it" refers to running step attainment 0.31→0.56. Name the policy.

---

## Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | quality_rubrics, perspective remit | MEETS | text: §5 burst bound | First controlled same-loop comparison of queue/running/KV reactive signals for colocated vLLM | Literature completeness is R2's remit | no |
| Methodological Rigor | not my remit | NOT_ASSESSED | — | R1's remit | — | no |
| Evidence Sufficiency | Phase 1 D2/D3 | PARTLY_MEETS | table: Table V; trace_stab300_summary.txt | Trace claims rest on one controller configuration family and pod-level cost | All fixes are simulator-only | yes: W2–W4 |
| Argument Coherence | Phase 1 D1 | PARTLY_MEETS | text: §8 oscillation paragraph | Mechanism is correct but qualitative; signal/controller attribution is not separated | — | yes: W1 |
| Writing Quality | general | MEETS | — | Clear, concrete, numbers traced to files | — | no |
| Literature Integration | perspective only | PARTLY_MEETS | absence: §2 — expected control-of-computing-systems framing; checked §2, §8, refs.bib | No feedback-control references, though the paper's mechanism is a control result | R2 owns coverage | no |
| Significance & Impact | Phase 1 D4 | MEETS | text: §9 recommendation | Directly actionable for operators; burst guidance solid | Trace guidance conditional on W2–W4 | yes |

The recommendation follows from the unresolved decision-bearing items W1–W4. Each is repairable with text, post-processing or laptop-scale simulation, so none is fatal.

## Cross-Disciplinary Reading Recommendations
- Hellerstein, Diao, Parekh, Tilbury, *Feedback Control of Computing Systems*, Wiley-IEEE Press, 2004. It gives proportional control, dead time and sensor modeling for computing systems in systems vocabulary. Verified: https://gov.wiley.com/WileyCDA/WileyTitle/productCd-047126637X.html
- Åström and Murray, *Feedback Systems: An Introduction for Scientists and Engineers*, Princeton University Press, 2008 (2nd ed. 2021). It covers time delay, describing functions and limit cycles, and feedforward vs. feedback. Verified: https://www.degruyterbrill.com/document/doi/10.1515/9781400828739/html
- Kubernetes blog, "Kubernetes v1.33: HorizontalPodAutoscaler Configurable Tolerance" (KEP-4951), relevant to W2. Verified: https://kubernetes.io/blog/2025/04/28/kubernetes-v1-33-hpa-configurable-tolerance
- KEDA documentation, scaling modifiers (`scalingModifiers.formula`), for the composite or linearized trigger in W3 and the sensor-linearization point. Verified: https://keda.sh/docs/concepts/scaling-deployments/
- Kubernetes cluster-autoscaler FAQ, on `scale-down-unneeded-time`, for W4. Verified: https://github.com/kubernetes/autoscaler/blob/2933517a99c22eb2d8ebff7056f2a491f3a58885/cluster-autoscaler/FAQ.md (the 10-min default is confirmed by third-party docs, not the snippet retrieved)

~~~yaml suggested-references
- title: "Feedback Control of Computing Systems"
  authors: ["Hellerstein, J. L.", "Diao, Y.", "Parekh, S.", "Tilbury, D. M."]
  year: "2004"
  doi: null
  arxiv_id: null
- title: "Feedback Systems: An Introduction for Scientists and Engineers"
  authors: ["Åström, K. J.", "Murray, R. M."]
  year: "2008"
  doi: "10.1515/9781400828739"
  arxiv_id: null
~~~
