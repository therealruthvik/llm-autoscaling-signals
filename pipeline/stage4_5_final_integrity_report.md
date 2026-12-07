# Stage 4.5 Final Integrity Report (final check)

- Draft: working-tree `paper/main.tex` and `paper/refs.bib` against HEAD 4b8667b (2026-12-07). Scope: every added or changed line in `git diff HEAD -- paper/main.tex paper/refs.bib` (main.tex: 512 insertions / 244 deletions across both files; refs.bib: 6 new entries).
- Verifier: integrity_verification_agent role (same model family as the drafting assistant; same-source risk applies). Sources were read directly; CSV aggregates were recomputed with `.venv/bin/python`; new bibliography entries were checked online (doi.org / Crossref API / USENIX / Knative / Ray / GitHub).
- **Verdict: FAIL**, with 2 required fixes (1 MISMATCH, 1 internal inconsistency). Both are one-line wording fixes. No number in the diff is invented or untraceable. Tier labels, citations and the build are clean. 6 advisory items are listed separately.

## Check 1: Reported data

Denominator: 96 cells of the new Table `tab:targets` plus 112 numeric claims in changed text lines (pure numbering, years and citation counts are excluded; a number repeated in the abstract, intro and conclusion is counted once per location).

| Class | Count |
|---|---|
| VERIFIED | 199 (96 table cells + 103 text) |
| ROUNDING-OK | 8 |
| MISMATCH | 1 |
| UNTRACEABLE | 0 |

### Table tab:targets (row by row, against `analysis/results/trace_variants_summary.txt`, recomputed from `sim/results/trace_variants_v1.csv`)

All 8 rows x 12 cells match: ingress 6.4, running 20/30/50/70 and kv-cal 0.03/0.06/0.1 (attainment, ratio and changes, 60 s / 300 s, peaks 20 and 40). Edge cases: kv-cal 0.06 at peak 20, 300 s = 0.9948, so 0.99 is correct; running 30 at peak 40, 60 s = 0.996, so 1.00. Caption "at most 0.08 across seeds (running 70, peak 40, 60 s)": 0.697 to 0.775 = 0.078, the largest spread in the study. Every cell is a 3-seed mean (the only cell with 2 seeds is kv-cal-0.06-flat, which the text does not quote). VERIFIED.

### Text claims by section (source → status)

- **Abstract.** Median prompt 256 (round-2 report); 0.05 / 0.093 (`kind_vs_sim.txt`, `followup_kind_vs_sim.txt`); 18–47 s, 35 trials (`burst_bound_v2.txt`); ≥99.8%, 0.84–0.94, 9–89 changes (`trace_variants_summary.txt`, `trace_v1.csv`); 0.85–0.95 at default targets; 0.996–1.000, 1.19–1.99, 173–1,849; 0.08–0.14 lower attainment, mostly already present at static-1 (0.08) (`val_t4x2_compare.txt`). All VERIFIED.
- **Intro.** 1.8× pod-seconds (emulated); 1.2–2.0× (rounds 1.19–1.99); 0.91 vs 0.85 at about 2× pod-seconds (`kind_trace30_kind_v1_summary.txt`: 0.914/0.848, 11,433/5,396). VERIFIED. The phrase "where every policy starts below the load" overlaps with fix 1.
- **Profile / methods.** Prefix-cache hits 0%, 11–42%, 30–69%, 2–45%, 0–2% (`engine_config.txt` §2); KV pool 324,704 tokens, 8.67 GiB, 28.7 kB/token (28,670 B), capture 512, TRITON_ATTN, FULL_AND_PIECEWISE (§1); cold start 17–23 s, 9–22 s, 18–48 s, 2 s (§3, warm restarts). VERIFIED. "14–16 s outside the log": the source gives 13.8–16.0, so ROUNDING-OK. Calibration window "60 s after start to 30 s before the last, mean of three sessions" matches `sim/calibrate.py:53–67`. VERIFIED.
- **Emulated cluster / paired stats.** Holm p 0.0795 → "0.08"; Wilcoxon floor 0.0625; ramp CIs; no step difference survives Holm (0.66 / 0.268 / 0.892) (`paired_stats_v2.txt`). VERIFIED. The +120 s ratios 1.78–1.84 and 1.69–1.71 match `burst_cost_tail.txt` (simulated, labelled). VERIFIED.
- **Burst bound** (`burst_bound_v2.txt`). Bounds 0.52/0.50/0.43/0.41/0.36/0.31: VERIFIED. Gap in policy means 0.155–0.248 → "0.16–0.25": ROUNDING-OK. Per-trial gap 0.126–0.282 → "0.13–0.28", 35/35, combined − queue = 0.019 → "0.02", 25 trials, R² 0.96, −0.0055/s, lag clusters 85/100/115, detection lags 18/21/30/33/39/≥47: VERIFIED.
- **2×T4** (`val_t4x2_compare.txt`, `val_t4x2_paired.txt`). Static-1 0.19 / 0.27 / 0.30; 0.27/0.26/0.22 at 676–694; kv-cal − static-1 0.063–0.105 → "0.06–0.11" (ROUNDING-OK); running 0.01–0.10; queue −0.004 to 0.045; kv-cal − queue 0.04–0.07; kv-cal − running +0.053/−0.016/+0.007; TTFT p99 47–54 vs 34–45; median 82 s (81–83); 9 of 28,830. VERIFIED. See advisory A1 for the wording.
- **Sensitivity** (`calibration_check_v1.txt`, `followup3_v1.csv`). α 0.92–0.94, γ 2.0–2.5; long-prompt 1.81/1.64, 3.84/2.54, 6.24/2.98, TPOT 24/82 vs 134/318 ms; KPA step 0.390/0.407 vs running 0.305 and queue 0.272 at 2,590–2,625; KPA timings 2/60/6/60 s match `sim/autoscale_sim.py:45–48, 255–271`. VERIFIED.
- **Trace setup** (`trace_mix.txt`). Dispersion 19.0, 5.3–5.4 (p = 0.24), 9.6–9.7; context 1,631 and 1,511–1,802; output 93–115; r −0.52 / −0.36; "about 20%" (+19% / +23%). VERIFIED.
- **Trace results.** Ingress missed 0–676 requests (≤0.061% → "at most 0.06%", ROUNDING-OK) and 3,338–3,910 (0.15–0.18%), all in hour 0; static one size below the reference 0.72 (0.717 / 0.715); node-seconds 0.87–0.95, 0.79–1.00, 1.43–3.06 and 1.18–2.09 (recomputed from the summary columns). VERIFIED.
- **Elasticity** (`trace_mechanism_v2.txt`). T4 e = 1.2 / 1.4 / 2.2 (KV 1.16 / 1.37 / 2.18); simulator 2.1–2.3, 3.0, 4.3; 58–69%; 7% / 50% / 3%. VERIFIED. "78% on the simulator's curve": 6.16 / 7.85 = 78.5%, ROUNDING-OK. "87% on the T4's": matches the source but conflicts with the paper's 80% target definition (fix 2).
- **TPOT / startup variants.** Flat TPOT: running 50 and 30 at 0.999, 0.82 / 0.94, 605–810 changes. Scale factors 1.12 / 0.94 = +19% and 0.80 / 0.94 = −15%. Within 0.02 of ingress (0.892 vs 0.897). Startup 82 s: at most 0.024 (kv-cal 0.867 → 0.843). VERIFIED.
- **Controller settings** (`followup3_v1.csv`). Scale-down rate limit: 0.879 → 0.917 at 11.7–14.6% fewer pod-seconds → "12–15%" (ROUNDING-OK). KPA: 0.92–0.94 at 11,889–12,764 pod-seconds with 46–81 changes. Least-request routing: 0.929 / 0.926. Draining scraped for up to 134 s (`draining_check.txt`). Mis-set targets: 0.90 / 0.92 at 1.29–1.74× → "1.3–1.7" (ROUNDING-OK), and 0.74 / 0.44 when set too high. The alarm at 150 never fired (identical to ingress). VERIFIED. See advisory A4 on the draining sentence.
- **Trace30** (`trace30_v1.csv`, `followup3_v1.csv`, `paired_stats_v2.txt`). Sim seeds 1000/1001: 0.87 / 0.91 / 0.57; running 20/30 at 0.93, 10,458–12,933; per-seed −0.059 / −0.073 and −5,695 / −6,378. VERIFIED. **MISMATCH: "Every policy starts this window with one replica"** (fix 1).
- **Limitations.** 256 × (303 + 150) = 115,968, so "about 116,000" and "about 450" hold; KV 0.94 at 16 req/s on long prompts (`calibration_check_v1.txt`). VERIFIED.
- **Conclusion.** Spearman 0.97; 0.06; startup 30 s doubles running from 0.31 to 0.56 (`sweep_summary.txt`). VERIFIED. KPA "0.09–0.10 over running": 0.085–0.102 unrounded, ROUNDING-OK (see advisory A3).

## Check 2: Tier labels

About 60 result sentences in changed lines were checked. Mislabels: 0. The revision fixed two earlier mislabels: "Measured attainment" → "Emulated attainment" in the burst bound, and the SLO-sensitivity source changed from "measured" to "emulated". Section titles "Sensitivity (Simulated)" and "Production Trace Replay (Simulated)" carry the simulated label. The kind trace30 paragraph is labelled emulated, the 2×T4 results are called real, and the T4 elasticities and long-prompt values are called measured. Advisory A5 covers the 30-minute-window paragraphs.

## Check 3: References

- Cite keys: 36 used, 36 resolve in refs.bib, 0 unresolved. BibTeX reported no warnings.
- New entries (6):
  - agrawal2024sarathi: authors, title, OSDI '24 and pp. 117–134 confirmed on the USENIX page. It is used for chunked prefill and TPOT growing with the batch, which matches the paper's content. OK.
  - hellerstein2004feedback: Crossref confirms the title, the 4 authors, Wiley and 2004. DOI 10.1002/047166880X resolves. It is used for the stability of a linearized discrete map, which fits this feedback-control textbook. OK.
  - astrom2008feedback: Crossref confirms the title, Åström and Murray, Princeton UP and 2008. DOI 10.1515/9781400828739 resolves. Same use as above. OK.
  - rayserveautoscaling: the URL loads and `target_ongoing_requests` is the "average number of ongoing requests per replica". The fetched page does not say whether "ongoing" includes queued requests (A6).
  - knativemetrics: the URL loads and states that KPA supports `concurrency` and `rps`. This matches the use. OK.
  - gaie: the URL loads and the README calls the extension "kv-cache and request cost aware". The README does not mention queue length (A6).
- knativekpa use in the changed lines: the KPA documentation page confirms the 60 s stable window, the 10% (6 s) panic window, the 200% panic threshold, and no scale-down while in panic. The "every 2 s" read interval is not on that page (A6). The simulator uses 2 s.

## Check 4: Internal consistency

About 25 quantities that appear in two or more places were compared: 0.05/0.093, 1.8×, 73 s, 18–47 s, 35 trials, 0.84–0.94, 9–89, 0.85–0.95, 0.996–1.000, 1.19–1.99 (abstract) / 1.2–2.0 (intro and conclusion), 173–1,849 / "hundreds to thousands", 0.08–0.14, 0.91 vs 0.85, Spearman 0.97, about 20% mix shift, elasticity above 2, 82 s, and others. All agree.

Contradictions: 2.
1. The trace30 start state: "every policy starts with one replica" contradicts the static-2 and static-3 results in the same paragraph (fix 1).
2. The target derivation: "targets set at 80% of capacity" (abstract l.39, l.283, l.902, l.963) against "target 50 sits at … 87% on the T4's" (l.1019) (fix 2).

## Check 5: Build

`cd paper && tectonic main.tex` exits 0. There are 0 undefined references, 0 undefined citations and 0 errors. One overfull hbox (3.5 pt, lines 311–327) is cosmetic. The font-shape substitution warnings (TU/ptm) predate this revision. The log files made during this check were deleted.

## Required fixes

1. **main.tex l.1068–1069 (MISMATCH).** Current: "Every policy starts this window with one replica at 15 requests/s, so all of them miss requests while the first added replicas start". Correct: "Every reactive policy starts this window with one replica at 15 requests/s, so all of them miss requests while the first added replicas start". Source: `sim/results/trace30_v1.csv`, where static-3 used 5,490 pod-seconds = 3 × 1,830 s, so it ran three replicas from t = 0. Static-2 likewise used 3,660 = 2 × 1,830. The same correction applies at **l.99**: "where every policy starts below the load" → "where every reactive policy starts below the load".
2. **main.tex l.1018–1019 (inconsistency).** Current: "target 50 sits at 78\% of capacity on the simulator's curve and 87\% on the T4's". The targets are defined as the mean signal at 6.4 req/s by linear interpolation (l.282–283; this gives 48.6, rounded to 50). Inverting 50 on the same linear interpolation gives 6.50 req/s (83%). The 87% comes from the log-log chord interpolation in `trace_mechanism_v2.txt`. Suggested text: "target 50 sits at 78\% of capacity on the simulator's curve and 83--87\% on the T4's (the default targets were set at 80\% and rounded up)". If the author prefers to keep the existing wording, at minimum the paper should say that 87% uses log-log interpolation.

## Advisory (non-blocking)

- A1. l.625: in "kv-cal exceeded queue in all three seeds (0.04–0.07) and running in two of three", the phrase "running in two of three" can be read as "running exceeded queue in two of three", which is false (running − queue was positive in 3/3: +0.014/+0.053/+0.062). Suggested: "and exceeded running in two of three".
- A2. l.1190: "with tens of replica changes a day". The range is 9–89, and 9 is not "tens". Suggested: "with 9–89 replica changes a day".
- A3. l.1182: the paper prints 0.39/0.41 for KPA and 0.31 for running, so readers will compute 0.08–0.10, not 0.09–0.10. Suggested: "by 0.08--0.10".
- A4. l.1044–1046: "changed no result by more than 0.001" holds for attainment. Pod-seconds changed by up to 0.6% (running 10,255 → 10,196). Suggested: "changed no attainment by more than 0.001".
- A5. l.1021, l.1036 and l.1047–1051: these 30-minute-window results are simulated. The section title says so, but the same window also ran on kind. A "(simulated)" tag would remove the ambiguity.
- A6. External-documentation details not confirmed on the fetched pages:
  - Knative reads metrics "every 2 s".
  - Ray's ongoing requests include queued requests.
  - The Gateway API Inference Extension routes on queue length.
  All three are plausible from the projects' wider documentation. To close them, cite the exact page or the config default (`tick-interval`).

## Failure-mode checklist

| Mode | Outcome |
|---|---|
| 1 Implementation bug | CLEAR (KPA rule in the simulator matches the description) |
| 2 Hallucinated citation | CLEAR (all 6 new entries confirmed) |
| 3 Hallucinated result | CLEAR (0 untraceable) |
| 4 Shortcut reliance | CLEAR |
| 5 Bug reframed as insight | CLEAR |
| 6 Methodology fabrication | SUSPECTED, minor: fix 1 (start state misstated for the static baselines) |
| 7 Frame-lock | CLEAR (the revision narrowed the claims: title, regime scoping, held-out failure of the simulator) |

## Round 2 (re-verification after fixes)

- Scope: the 2 required fixes, the 6 advisories, and the softened documentation claims. Each one was checked against its source, not against the coordinator's summary.
- **Verdict: FAIL**: 1 MISMATCH remains (fix 1 is only partly resolved). Everything else passes.

| Item | Current text | Check | Status |
|---|---|---|---|
| Fix 1, l.99 (intro) | "where every reactive policy starts below the load" | The kind trace30 campaign ran ingress, running, queue and static-3. All three reactive policies start at 1 replica, which is below the 15 req/s load | RESOLVED |
| Fix 1, l.1069 (trace30, sim) | "Every reactive policy starts this window with one replica at 15 requests/s" | The simulated trace30 set includes running-floor2 (`sim/trace30.py:23`), which is quoted in the same paragraph (0.98 at 10,494). `sim/autoscale_sim.py:137–138` sets `spec = max(spec, floor)` with `min: 2` (l.480), so running-floor2 starts with **two** replicas | **MISMATCH (open)** |
| Fix 2, l.1018–1020 | "78% … on the simulator's curve and 83–87% on the T4's (the defaults were set at 80% on a linear interpolation and rounded up)" | Linear interpolation of the 3-session mean running count (15.1 at 4, 70.9 at 8 req/s): at 6.4 req/s the value is 48.6, which rounds to 50. Inverting 50 gives 6.50 req/s = 83%. Log-log interpolation gives 87% (`trace_mechanism_v2.txt`). The simulator's 6.16/7.85 = 78% | RESOLVED (A7 below) |
| A1, l.625 | "and exceeded running in two of three" | kv-cal − running: +0.053, −0.016, +0.007 | RESOLVED |
| A2, l.1191 | "9–89 replica changes" | ingress 9/16/65/89 | RESOLVED |
| A3, l.1181 | "0.08–0.10" | 0.085–0.102; printed 0.39/0.41 − 0.31 | RESOLVED |
| A4, l.1045 | "changed no attainment by more than 0.001" | Attainment differences are 0.0000 for running, kv-cal and queue | RESOLVED |
| A5, l.1021/1037/1050 | "(simulated)" added | Sources are `trace_mechanism_v2.txt` (SIMULATED) and `followup3_v1.csv` | RESOLVED |
| A6 Knative | "every 2 s" removed from Related Work and from Sensitivity | The remaining claims (60 s stable window, 6 s panic window, 2× threshold, no scale-in during panic) are on the KPA documentation page | RESOLVED |
| A6 Ray | "the in-flight requests per replica, close to our running signal" | Matches the documentation's definition ("average number of ongoing requests per replica") | RESOLVED |
| A6 GAIE | unchanged ("queue length and KV usage") | The README confirms only "kv-cache and request cost aware" | ADVISORY (carried) |

Round 2 counts:
- Data: 10 changed claims re-checked. 9 are VERIFIED/RESOLVED and 1 is a MISMATCH. There are 0 untraceable claims.
- Tier labels: 0 mislabels. Three "(simulated)" tags were added.
- Citations: 36 of 36 keys resolve, and refs.bib is unchanged since round 1.
- Consistency: the 80% versus 87% contradiction is resolved. The "starts with one replica" claim still does not match running-floor2.
- Build: `tectonic main.tex` exits 0, with 0 errors and 0 undefined references or citations. The same cosmetic 3.5 pt overfull hbox remains at lines 311–327.

### Remaining required fix

1. **main.tex l.1069–1070.**
   - Current: "Every reactive policy starts this window with one replica at 15 requests/s, so all of them miss requests while the first added replicas start".
   - Correct: "Every reactive policy starts this window below the load, with one replica (two for running-floor2) at 15 requests/s, so all of them miss requests while the first added replicas start".
   - Source: `sim/trace30.py:23` (the policy list), `sim/autoscale_sim.py:137–138, 480` (the floor sets the initial spec), and `cluster/policies/generate.py:73` (minReplicaCount 2).

### Advisory (new)

- A7. l.1020: "the defaults were set … and rounded up" is true for running (48.6 → 50). The kv-cal default was rounded **down** (0.0615 → 0.06, from the mean KV at 4 and 8 req/s in `trace_mechanism_v2.txt`). Suggested wording: "(the running target was set at 80\% on a linear interpolation and rounded up)".

## Round 3 (re-verification of the remaining fix)

- Scope: the open round-2 mismatch (l.1069–1071), A7 (l.1019–1020) and the GAIE sentence (l.201–202). Each was re-checked against its source, and the simulator was re-run where needed.
- **Verdict: PASS.** No mismatches, untraceable numbers, tier mislabels or unresolved citations remain, and the build is clean. One advisory (A8) is non-blocking.

| Item | Current text | Check | Status |
|---|---|---|---|
| Round-2 fix, l.1069–1071 | "Every reactive policy starts this window below the load, with one replica (two for running-floor2) at 15 requests/s, so all of them miss requests while the first added replicas start" | `autoscale_sim.py:137–138` with `min: 2` gives running-floor2 an initial spec of 2. Re-running seed 1000 shows the trace beginning `(9.6 s, spec 2, ready 2)`. Two replicas (15.7 req/s at the measured 7.85 each) sit below the first-minute arrival rate of 17.0–18.1 req/s (seeds 1000–1002), and the signal climbs to 139 and then 232 within 40 s. All misses fall in the first 5 minutes (54, 824 and 392 for seeds 1000–1002), and the re-run attainment of 0.998 / 0.969 / 0.985 equals `trace30_v1.csv` | RESOLVED |
| A7, l.1019–1020 | "(the running target was set at 80% on a linear interpolation and rounded up)" | 48.6 → 50 (the kv-cal case no longer applies) | RESOLVED |
| GAIE, l.201–202 | "pick a replica from server metrics such as KV-cache usage" | The README calls the scheduler "kv-cache and request cost aware" | RESOLVED |

Round 3 counts:
- Data: 3 changed claims checked, all VERIFIED; 0 mismatch and 0 untraceable.
- Tier labels: 0 mislabels. The sentence sits in the simulated section, and the simulated runs are stated directly ("In simulation…").
- Citations: 36 of 36 keys resolve.
- Consistency: 0 contradictions.
- Build: `tectonic main.tex` exits 0 with 0 errors and 0 undefined references or citations. The same cosmetic 3.5 pt overfull hbox remains at lines 311–327.

Cumulative across rounds 1–3: every required fix is resolved. The remaining advisories are A8 below and the cosmetic overfull hbox.

### Advisory (new, non-blocking)

- A8. l.1071: in "at 15 requests/s", 15.0 is the window **mean** (`sim/trace.py:135`). The thinned arrivals in the first minute run at 17.0–18.1 req/s. The text is not wrong, because the sentence describes the window, and the higher start rate strengthens "below the load". It would read more precisely as "in a window averaging 15 requests/s". This wording was already in HEAD; round 1 did not flag it.
