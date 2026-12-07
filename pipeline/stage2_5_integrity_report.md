# Stage 2.5 Integrity Report (pre-review, Mode 1)

- Draft: `paper/main.tex` (working tree, 2026-12-07, uncommitted edits included), `paper/refs.bib`, `paper/fidelity_table.tex`, `paper/routing_table.tex`
- Verifier: integrity_verification_agent role, run inline in the main session (same model family as the drafting assistant; same-source risk applies)
- Cross-model check: off (user choice)
- **Verdict: FAIL**: 4 MEDIUM issues, 0 SERIOUS. Failure-mode checklist: Mode 6 SUSPECTED (blocking).

## Phase A: references (30 of 30 registered entries)

| Method | Entries | Result |
|---|---|---|
| arXiv API (export.arxiv.org, id_list) | 11 arXiv entries | All VERIFIED: title, authors and year match |
| Crossref DOI lookup | 5 DOI entries | All VERIFIED |
| Crossref title search + WebSearch (USENIX, ICML pages) | 9 venue papers | All VERIFIED |
| WebFetch of official pages | 6 docs/software entries (GKE, HPA, KEDA, Knative, llm-d WVA, llm-d-inference-sim, Azure trace) | All VERIFIED, with one URL note (A-m3) |

A3 ghost check: 0 dangling citations, 0 orphan entries.

Metadata issues (all MINOR):
- A-m1 `kwon2023vllm`: pages missing (611–626).
- A-m2 `fu2024serverlessllm`: pages missing (135–153). `romero2021infaas`: pages missing (397–411).
- A-m3 `llmdwva`: the URL's repository `llm-d/llm-d-workload-variant-autoscaler` is now served as `llm-d/llm-d-autoscaling`. Values 0.80 and 5 confirmed in the `default` entry at tag v0.9.0. The same file says the V2 analyzer is the default from v0.9.0 and carries `scaleUpThreshold: 0.85`. The author should confirm that 0.80 and 5 are still the thresholds V2 applies by default.
- A-m4 `kabakibo2026breaking`: the arXiv record is at v3; the entry gives no version (acceptable for a misc citation).

## Phase B: citation context (11 of 30 references checked, 37%)

| Ref | Claim in paper | Verdict |
|---|---|---|
| gke2026autoscaling | queue size for throughput, batch size for latency-sensitive workloads | VERIFIED |
| gke2026autoscaling | "warns that GPU utilization is misleading" (Intro) | MINOR_DISTORTION: the page lists a limitation ("does not measure how much work is being done while the GPU is active"). The Limitations section's wording is accurate. |
| llmdwva | saturated at KV 0.8 or 5 queued by default | VERIFIED (see A-m3) |
| k8shpa | 15 s sync, 300 s default scale-down window, 10% tolerance, scale-up rate limit, average-value rule | VERIFIED |
| knativekpa | in-flight requests per replica, panic at 2× target, no scale-in during panic | VERIFIED |
| azuretrace2024 | conversation trace, May 2024, CC-BY, tied to DynamoLLM | VERIFIED (trace spans 10–19 May; the paper uses 13 May) |
| liu2026decomposing | lookahead is the largest factor; QPS-HPA and queue-KEDA baselines; KEDA threshold 5; KV pressure dominates TTFT at long context | VERIFIED |
| liu2026decomposing | "their hardware validation is a single run" | MINOR_DISTORTION: their paper says "intentionally small-scale", one row per controller, and does not validate multi-seed statistics. Suggested wording: "a single small-scale hardware run per controller". |
| li2025heteroscale | eight signals, adopts decode TPS, decode GPU utilization stays high as load falls, no queue or KV signal | VERIFIED (the last item rests partly on the fetch tool's summary of the unread portion) |
| li2025heteroscale | "TTFT and time-between-token signals react late, overshoot and oscillate" (Related Work); "latency signals" (Trace section) | **MEDIUM (B-M1)**: HeteroScale reports TBT as the clearer signal and attributes the overshoot and oscillation to TTFT-driven scaling. The paper should attribute them to TTFT only. |
| liu2026foundry | up to 99% | VERIFIED |
| huang2026inferscale | queue-depth HPA baseline, ResNet-50 workload | VERIFIED |
| ramani2026queueing | queueing model of TTFT/ITL used in an SLO-driven autoscaler | VERIFIED |
| llmdsim | v1.0.0 exists; its TTFT omits queueing | VERIFIED as far as the docs allow: the docs model queueing only through a load factor. The paper's claim rests on its own measurement (`data/PROVENANCE.md`). |

## Phase C: data (all quantitative claims in the body, abstract and tables)

About 230 numbers were traced to `analysis/results/*.txt`, `sim/results/*.csv`, `sim/calibration_result.txt` or raw `data/results_run*/`. Two numbers were recomputed (burst bound, Spearman). Everything not listed below matched within rounding.

MEDIUM:
- **C-M1 (Trace section, stabilization paragraph):** "remained 25 to 70 times those of ingress". Source `trace_stab300_summary.txt`: running and kv-cal give 441/9 = 49, 461/9 = 51, 1121/16 = 70, 1063/16 = 66; queue gives 569/9 = 63 and 589/16 = 37. The range is 37–70 (49–70 without queue). No ratio of 25 exists.
- **C-M2 (Abstract, C2 consistency):** "a discrete-event simulator that matches the cluster's SLO attainment within 0.05". The body supports 0.05 only for the main 80-trial campaign. In the follow-up campaigns, running-floor2 differs by 0.07 (step) and 0.09 (ramp). The abstract should scope the figure (for example "within 0.05 in the main campaign and 0.09 in all").
- **C-M3 (Methods, profile):** "Prompt and output lengths are lognormal (means 256 and 128 tokens, σ=0.6)". In `profile_vllm.py:198` 256 and 128 are the lognormal **medians** (`lognormal(log(mu), 0.6)`). Realized means in `data/results_run1` are 303 prompt and 150 max_tokens tokens; the medians are 257 and 125. The Limitations section repeats "mean 256 tokens". The workload is the same everywhere (emulator and simulator reuse the generator), so no result changes; only the description is wrong. This is also failure-mode 6.

MINOR:
- C-m1: Sensitivity says the running policy's ramp attainment falls "to 0.13" at 300 s startup or more, but the sweep gives 0.14 at 300 s and 0.13 at 600 s. The floor paragraph says 0.14.
- C-m2: "mean 9.1% at 8 requests/s". Raw data gives 8.9% over all 1 Hz samples, or 9.0–9.1% over samples with running > 0. The trace mechanism section uses all samples for the running mean, so "about 9%" would be consistent.
- C-m3: "Their replica changes fell by about half". At a peak of 20, running and kv-cal fell about 70% (1,546 → 441, 1,409 → 461). Across all cases the fall is 35–71%.
- C-m4: The Conclusion says targets, rate windows and routing "moved attainment by at most 0.07 from the defaults". Upward moves are at most 0.06 (least-request kv-cal). Downward moves are larger (kv-cal target 0.2: −0.10). Say "raised".
- C-m5: The Routing paragraph's "lowers it by up to 0.11" holds for the policies in Table `tab:routing`. qps, which is not in the table, drops 0.17 (ramp, central). The scope is implicit.
- C-m6: Long-prompt "mean 1,024 input tokens". 1,024 is the lognormal median, capped at 1,536. The realized mean is 1,052 and the median 1,058.
- C-m7: The Spearman 0.97 (step and ramp) is reproducible from `kind_vs_sim.txt` but is not written to any `analysis/results/*.txt`, which goes against the CLAUDE.md traceability rule.
- C-m8: "a widely used vLLM emulator" (Abstract, Intro) has no supporting evidence.

C3 (figure/table trace) and C4 (experiment provenance passport): no ARS Figure Package or Material Passport exists for this project, so these are legacy notes rather than FAILs. The figures are generated by `analysis/plots.py`. The figure images were not inspected in this pass.

## Phase D: originality (sampled)

Four characteristic sentences (Intro, Related Work, Mechanisms, Trace) were each searched as an exact quote. All are ORIGINAL (no match). Coverage is about 6% of paragraphs, below the 30% target. Recorded as a coverage shortfall, not as a pass. D2 (self-plagiarism) was skipped because no prior author publications were provided.

## Phase E: claims

Cited claims: see Phase B. Own-data claims: see Phase C. Novelty assertions: "The closest prior comparison of scaling signals is HeteroScale" is ADV-E5-1, UNRESOLVED (no documented systematic search). Advisory only.

## AI research failure-mode checklist

| Mode | Outcome | Evidence |
|---|---|---|
| 1 Implementation bug | CLEAR | Every result traces to logs in `runs/` and `data/` and CSVs in `sim/results/`. `burst_bound.py` was re-run and reproduced its saved output with no "BOUND VIOLATED". Confidence intervals vary across conditions. |
| 2 Hallucinated citation | CLEAR | 30 of 30 references verified (Phase A). |
| 3 Hallucinated result | CLEAR | All counts match the files: 80 + 20 + 15 kind trials, 2,415/795/720/81/30 sim runs, 28,830 real requests. The two numeric errors (C-M1, C-m1) are arithmetic or rounding slips, not invented results. |
| 4 Shortcut reliance | CLEAR (flag-only mode) | Comparative measurement study, not a learned model. Calibration dependence is disclosed in Limitations. |
| 5 Bug reframed as insight | CLEAR | The surprising findings (emulator TTFT excludes queueing; ingress stops at 3, not 4; oscillation of saturation signals) each have a mechanism and independent evidence: PROVENANCE, the HPA tolerance, trace_mechanism and the kind replay. |
| 6 Methodology fabrication | **SUSPECTED** | C-M3: the Methods section reports "means 256/128" where the code uses medians 256/128 (realized means 303/150). This is a description error, not fabrication. Other settings checked against code and configs: vLLM 0.32.0, max_model_len 2048, gpu util 0.85, σ = 0.6, 120 s drain, KEDA 2.21.0, step/step12 schedules. |
| 7 Frame-lock | CLEAR | No sign of it: the paper already reframed its own conclusion after the trace study (regime-dependent answer). |

## Notes (non-blocking)

- N1: `sim/trace_stab300.py`, `sim/results/trace_stab300_v1.csv` and `analysis/results/trace_stab300_summary.txt` are untracked. The paper cites them, and the Artifact section says everything is released. Commit them before arXiv submission.
- N2: The Acknowledgment says the AI assistant was used "to edit prose and generate figures". The author should confirm that this statement covers all AI use in the project (code, simulator, analysis scripts, the earlier simulated review). arXiv holds authors responsible for the accuracy of such statements.
- N3: Some HeteroScale and Foundry verdicts rely partly on the fetch tool's summary of page sections not read verbatim.
- N4: Related-work observation for Stage 3, not an issue: Liu & Hu report that no dynamic method beat a hindsight-tuned static baseline. This parallels this paper's burst result and could be cited as agreement.

## Correction list (ordered by severity)

1. C-M3 / Mode 6: change "means 256 and 128" to "medians 256 and 128 (means about 300 and 150)". Fix Limitations "mean 256 tokens" and the long-prompt "mean 1,024" the same way.
2. C-M1: change "25 to 70 times" to "37 to 70 times" (or "about 50 to 70 times" for running and kv-cal).
3. C-M2: scope the abstract's "within 0.05".
4. B-M1: attribute late reaction, overshoot and oscillation to TTFT in HeteroScale; note that TBT was the clearer latency signal there.
5. MINOR: C-m1, C-m2, C-m3, C-m4, C-m8, the two Phase B MINOR_DISTORTIONs, and the bib pages (A-m1, A-m2). Optionally C-m5, C-m6, C-m7 and A-m3.
