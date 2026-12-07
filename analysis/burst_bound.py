#!/usr/bin/env python3
"""
burst_bound.py - an upper bound on SLO attainment under the step load that
holds for any scaling signal, next to the attainment measured on the kind
cluster (runs/main via analysis/results/kind_trials.csv).

Until the first added replica is ready, every request goes to the original
replica. It admits up to CAP requests into the running batch and completes at
most MU requests/s (measured saturated capacity). With LAMBDA requests/s
arriving, the batch is full after t_fill = CAP / (LAMBDA - MU) s at the latest
(fewer completions only fill it sooner). From then on arrivals wait in a FIFO
queue that grows at LAMBDA - MU per s; once it holds MU requests (one second of
service), every later arrival waits more than 1 s and misses the TTFT limit.
So arrivals in [t_fill + MU / (LAMBDA - MU), ready_lag] all miss, and

    attainment <= 1 - LAMBDA * (ready_lag - t_miss) / n

with ready_lag capped at the burst length (no added replica in time).

Revision round 1 (REV-06, REV-10, REV-32) added per-trial values, the
detection lag (ready lag minus the 73 s emulator startup delay), and
the across-trial regression of attainment on ready lag. Attainment here is
EMULATED (kind), not measured on a GPU.

Usage: python analysis/burst_bound.py [analysis/results/kind_trials.csv] \
           > analysis/results/burst_bound_v2.txt
"""
import collections
import csv
import sys

import numpy as np

LAMBDA = 20.0   # step burst rate, requests/s
BURST = 120.0   # burst length, s
MU = 7.85       # measured saturated single-replica completion rate, requests/s
CAP = 256       # max_num_seqs
SLO_TTFT = 1.0
STARTUP = 73.0  # emulator startup delay, s (pod scheduling counts as detection)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "analysis/results/kind_trials.csv"
    t_fill = CAP / (LAMBDA - MU)
    t_miss = t_fill + MU * SLO_TTFT / (LAMBDA - MU)
    rows = collections.defaultdict(list)
    for r in csv.DictReader(open(path)):
        if r["load"] != "step" or r["policy"].startswith("static"):
            continue
        lag = float(r["ready_lag_s"]) if r["ready_lag_s"] not in ("", "nan") else BURST
        lag = min(lag, BURST)
        bound = 1 - LAMBDA * max(0.0, lag - t_miss) / int(r["n"])
        rows[r["policy"]].append((lag, bound, float(r["slo_attainment"]),
                                  r["ready_lag_s"] not in ("", "nan")
                                  and float(r["ready_lag_s"]) <= BURST, r["trial"]))
    print("step load, kind cluster (emulated), 5 trials per policy")
    print(f"t_fill <= {t_fill:.1f} s, arrivals miss from {t_miss:.1f} s after burst start "
          f"until an added replica is ready")
    print(f"{'policy':>11}  {'ready_lag_s':>11}  {'bound':>6}  {'emulated':>8}  {'bound-emulated':>14}")
    order = sorted(rows, key=lambda p: -np.mean([x[2] for x in rows[p]]))
    for p in order:
        lag, b, m = (np.mean([x[i] for x in rows[p]]) for i in range(3))
        ok = all(x[2] <= x[1] + 1e-9 for x in rows[p])
        print(f"{p:>11}  {lag:11.1f}  {b:6.3f}  {m:8.3f}  {b - m:14.3f}"
              + ("" if ok else "  BOUND VIOLATED"))
    print("\nper trial (lag capped at the 120 s burst; * = no added replica ready "
          "during the burst)")
    print(f"{'policy':>11} {'trial':>5} {'ready_lag_s':>11} {'detect_s':>8} {'bound':>6} "
          f"{'emulated':>8} {'gap':>6}")
    gaps = []
    for p in order:
        for lag, b, m, real, tr in rows[p]:
            gaps.append(b - m)
            print(f"{p:>11} {tr:>5} {lag:10.1f}{' ' if real else '*'} "
                  f"{lag - STARTUP:8.1f} {b:6.3f} {m:8.3f} {b - m:6.3f}")
    means = [np.mean([x[1] - x[2] for x in rows[p]]) for p in order]
    print(f"gap (bound - emulated): policy means {min(means):.3f}-{max(means):.3f}, "
          f"individual trials {min(gaps):.3f}-{max(gaps):.3f}; bound holds in "
          f"{sum(g >= -1e-9 for g in gaps)} of {len(gaps)} trials")
    print("\ndetection lag per policy (mean ready lag - 73 s; policies with no replica "
          "ready during the burst give a lower bound)")
    for p in order:
        lags = [x[0] for x in rows[p]]
        cens = sum(not x[3] for x in rows[p])
        print(f"{p:>11}: {np.mean(lags) - STARTUP:5.1f} s"
              + (f"  ({cens} of {len(lags)} trials censored at 120 s: >= value)" if cens else ""))
    pts = [(x[0], x[2]) for p in order for x in rows[p] if x[3]]
    x, y = np.array(pts).T
    slope, icpt = np.polyfit(x, y, 1)
    r2 = np.corrcoef(x, y)[0, 1] ** 2
    print(f"\nacross {len(pts)} trials with a replica ready during the burst: "
          f"attainment = {icpt:.3f} {slope:+.4f} * ready_lag, R^2 = {r2:.2f}")
    print("ready lags (s), sorted: " + " ".join(f"{v:.0f}" for v in sorted(x)))


if __name__ == "__main__":
    main()
