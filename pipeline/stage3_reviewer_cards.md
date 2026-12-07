# Stage 3 Phase 0: Field Analysis and Reviewer Configuration Cards

Manuscript: `paper/main.tex` at commit 4b8667b. Target: arXiv preprint, cs.DC (no journal; the Journal-Fit Reviewer stays field-general). Criteria binding: `criteria_binding_unavailable`.

## Field analysis

1. **Primary discipline:** distributed systems / cloud resource management (autoscaling).
2. **Secondary disciplines:** ML systems (LLM inference serving); performance modeling (queueing, discrete-event simulation); site reliability and operations practice.
3. **Paradigm:** quantitative empirical work with three evidence tiers: measured (single T4), emulated (kind + calibrated emulator, 80 + 20 + 15 trials), simulated (DES, about 4,000 runs plus a 24 h trace replay), and a small real-GPU validation (2×T4).
4. **Method type:** controlled comparative measurement study with simulator calibration and validation; paired-seed design; sensitivity sweeps.
5. **Target tier:** arXiv preprint aimed at a systems venue, roughly workshop to mid-tier conference (e.g. SoCC, Middleware, EuroMLSys-style).
6. **Maturity:** advanced draft, already through one simulated review and a two-round integrity check.

## Reviewer Configuration Card #1

**Role**: EIC
**Display role**: Journal-Fit Reviewer
**Identity Description**: Program-committee member of systems conferences (SoCC, Middleware, EuroSys workshops) who triages cs.DC preprints on ML-serving infrastructure and has seen many "we compared knobs X, Y, Z" papers.
**Review Focus**:
  1. Is the contribution clear, and is it more than a configuration study? Is the regime-dependent answer (bursts vs. diurnal trace) the actual headline, and does the abstract say so?
  2. Novelty relative to HeteroScale, Liu & Hu (2026) and Knative/KPA practice (ADV-E5-1: "closest prior comparison" is unsupported by any systematic search).
  3. Whether operators and researchers in cs.DC would act on the recommendations, and whether the 1.5B/T4 setting limits the paper's interest.
**Will particularly care about**: Whether the title and abstract promise more generality than one small model on one old GPU supports.
**Possible blind spots**: Will not check the numbers or the simulator internals.

## Reviewer Configuration Card #2

**Role**: Peer Reviewer 1
**Display role**: Peer Reviewer 1 (Methodology)
**Identity Description**: Performance-evaluation researcher (queueing models, discrete-event simulation, experimental design for systems benchmarks) who has validated simulators against testbeds and is strict about statistical reporting with small n.
**Review Focus**:
  1. Simulator and emulator validity: calibration on one workload, 16 req/s knee mismatch, emulator TTFT definition, and whether "within 0.05" agreement is evidence of validity or of shared calibration (circularity).
  2. Statistics: n = 5 (and n = 2–3) paired trials, t intervals, multiple comparisons, Wilcoxon p floor of 0.0625, the burst-bound derivation, and the trace-replay seed count (3).
  3. Whether the measured/emulated/simulated labels hold in every sentence, table and figure, and whether the claims that are simulated only (the 24 h trace ranking reversal) are worded with matching caution.
**Will particularly care about**: Whether the trace-replay conclusion, which reverses the burst conclusion, rests on a simulated mechanism (running-request convexity) whose only cluster check is a 30-minute window with 2 seeds.
**Possible blind spots**: May undervalue practical recommendations and related-work positioning.

## Reviewer Configuration Card #3

**Role**: Peer Reviewer 2
**Display role**: Peer Reviewer 2 (Domain: LLM serving systems)
**Identity Description**: LLM inference-serving systems researcher (vLLM/SGLang schedulers, KV-cache management, disaggregated prefill/decode, cold-start optimization) who follows the 2024–2026 autoscaling literature (Llumnix, AIBrix, BlitzScale, TokenScale, DynamoLLM, HeteroScale).
**Review Focus**:
  1. Whether the vLLM behavior claims hold beyond vLLM 0.32 on a T4: the scheduling cap binding before KV memory, the KV threshold never firing, TPOT growth with batch, and the effects of chunked prefill, prefix caching and preemption (all unmodeled).
  2. Literature coverage and accuracy: the HeteroScale positioning, KServe/Knative, AIBrix autoscalers, the llm-d WVA, and production practice such as token-based signals.
  3. Whether the recommendations (scale on gateway arrivals, floor for the trough, saturation signals as alarms) are new or already practice, and whether "ingress" is fairly compared with stronger real systems.
**Will particularly care about**: Generalization of the "running requests grow faster than load" mechanism to larger models and modern GPUs, where batch limits and memory regimes differ.
**Possible blind spots**: Less attention to statistical details and Kubernetes control-loop mechanics.

## Reviewer Configuration Card #4

**Role**: Peer Reviewer 3
**Display role**: Peer Reviewer 3 (Cross-disciplinary: control theory / SRE practice)
**Identity Description**: Control-systems engineer turned platform SRE who has tuned Kubernetes HPA/KEDA in production and reads autoscaling as a feedback-control problem (loop gain, delay, nonlinearity, limit cycles).
**Review Focus**:
  1. Whether the oscillation explanation (nonlinear sensor gain under the proportional HPA rule, plus dead time) is framed rigorously, and whether classic control framing (dead time vs. burst length, describing function, hysteresis/stabilization) would sharpen it or contradict it.
  2. Operational realism: Service random routing vs. real gateways, image pull, node provisioning, GPU cost model (pod-seconds), and scale-down draining.
  3. Practical guidance: is it actionable for an operator choosing KEDA triggers today? Are the untested suggestions (alarms rather than targets) clearly marked?
**Will particularly care about**: Whether "the signal, not the controller" is the right decomposition, or whether controller settings (stabilization, tolerance, rate limits) dominate the trace result. The 300 s window result already points that way.
**Possible blind spots**: May not engage with LLM-specific internals or the literature.

## Fixed fifth seat

**Devil's Advocate** (fixed, no card): attacks the core claims, especially "the ranking reverses on production traffic" (simulated only), "startup, not the signal, sets the outcome", and the overgeneralization from one 1.5B model on a T4.
