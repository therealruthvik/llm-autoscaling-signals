#!/usr/bin/env python3
"""trace_variants_summary.py - summary of the SIMULATED revision-round-1 trace
studies: sim/results/trace_variants_v1.csv (24 h replay, sim/trace_variants.py)
and sim/results/trace_v1.csv (pre-revision runs, for static sizes and ingress
hour-0 misses). Every number printed here is SIMULATED.

Per study, variant and peak: mean SLO attainment over three seeds with the
per-seed range, worst hour, mean replicas and their ratio to the reference
static size (3 at peak 20, 5 at peak 40), replica changes per day, node-seconds
ratios (1 and 4 replicas per node, 600 s idle release) against the same
reference static size, and the floor-binding share for floor variants.

Usage: python analysis/trace_variants_summary.py > analysis/results/trace_variants_summary.txt
"""
import collections
import csv
import json
import math
import sys

import numpy as np

V = sys.argv[1] if len(sys.argv) > 1 else "sim/results/trace_variants_v1.csv"
BASE = "sim/results/trace_v1.csv"
REF = {20.0: 3, 40.0: 5}
DAY = 86400.0

rows = list(csv.DictReader(open(V)))
groups = collections.defaultdict(list)
for r in rows:
    groups[(r["study"], r["variant"], float(r["peak"]))].append(r)


def f(rs, k):
    return np.array([float(r[k]) for r in rs])


print("SIMULATED. Mean of 3 thinning seeds [min-max]. ratio = mean replicas / reference "
      "static size (3 at peak 20, 5 at peak 40); node k1/k4 = node-seconds with 1 or 4 "
      "replicas per node, idle node released after 600 s, / reference static node-seconds.")
print(f"{'study':>9} {'variant':>22} {'peak':>4} {'attain':>6} {'[min-max]':>13} {'worst_h':>7} "
      f"{'replicas':>8} {'ratio':>5} {'events':>6} {'node_k1':>7} {'node_k4':>7} {'floor_bind':>10}")
order = []
for k in groups:
    if k[0] not in order:
        order.append(k[0])
for study in order:
    for (s, v, p), rs in sorted(((k, x) for k, x in groups.items() if k[0] == study),
                                key=lambda kv: (kv[0][2], kv[0][1])):
        a = f(rs, "slo_attainment")
        worst = np.mean([min(x for x in json.loads(r["hourly_attainment"]) if x is not None)
                         for r in rs])
        rep = f(rs, "mean_replicas").mean()
        ref = REF[p]
        k1 = f(rs, "node_seconds_k1").mean() / (ref * DAY)
        k4 = f(rs, "node_seconds_k4").mean() / (math.ceil(ref / 4) * DAY)
        fb = [float(r["floor_bind_share"]) for r in rs if r["floor_bind_share"] not in ("", "None")]
        print(f"{s:>9} {v:>22} {p:4.0f} {a.mean():6.3f} [{a.min():.3f}-{a.max():.3f}] "
              f"{worst:7.3f} {rep:8.2f} {rep / ref:5.2f} {f(rs, 'scale_events').mean():6.0f} "
              f"{k1:7.2f} {k4:7.2f} " + (f"{np.mean(fb):10.2f}" if fb else f"{'':>10}"))
    print()

print(f"{'reps' if len(rows) else ''}{len(rows)} runs in {V}; "
      f"{sum(len(x) != 3 for x in groups.values())} variant-peak cells with != 3 seeds")

print("\n== Pre-revision runs (sim/results/trace_v1.csv): ingress misses by hour")
base = list(csv.DictReader(open(BASE)))
for r in base:
    if r["policy"] != "ingress":
        continue
    h = json.loads(r["hourly_attainment"])
    n = int(r["n"])
    miss = round((1 - float(r["slo_attainment"])) * n)
    other = [round(x, 4) for x in h[1:] if x is not None and x < 1.0]
    print(f"peak {float(r['peak']):.0f} seed {r['seed']}: {miss} of {n} requests missed "
          f"({miss / n:.3%}); hour-0 attainment {h[0]:.3f}; hours 1-23 below 1.0: "
          f"{other if other else 'none'}")

print("\n== Static sizes (trace_v1.csv): node-seconds equal pod-seconds for k=1; for k=4 "
      "a static size n needs ceil(n/4) nodes all day")
for p in (20.0, 40.0):
    ref = REF[p]
    for n in (2, 3, 4, 5, 6):
        rs = [r for r in base if float(r["peak"]) == p and r["policy"] == f"static-{n}"]
        if rs:
            print(f"peak {p:.0f} static-{n}: attain {f(rs, 'slo_attainment').mean():.3f}, "
                  f"node k1 ratio {n / ref:.2f}, node k4 ratio "
                  f"{math.ceil(n / 4) / math.ceil(ref / 4):.2f}")
