#!/usr/bin/env python3
"""trace_mechanism.py - why saturation signals oscillate on the trace.

1. MEASURED (T4): mean running requests per offered req/s at each rate level.
   Running grows faster than load, so it is not proportional to load.
2. SIMULATED: the 30-minute trace window (sim/trace.py TRACE30, seed 1000) per
   policy: scale-ups, scale-downs, and the share of HPA syncs at which the
   ready replica count is below the count the offered load needs
   (ceil(arrivals over the last minute / 6.4 req/s, the 80% target)).
   The per-sync trace is printed for the first 15 minutes of running.

Revision round 1 (REV-09, REV-37) added:
3. MEASURED (T4): the elasticity e = dln(signal)/dln(rate) of mean running
   requests and mean KV usage between adjacent rate levels. The HPA AverageValue
   map D(N) = ceil(N s(lambda/N) / T) has slope 1 - e at its fixed point: e < 1
   converges monotonically, 1 < e < 2 overshoots but converges, e > 2 is
   locally unstable (period-2 oscillation).
4. The under-provisioned share against need = ceil(lambda / 7.85 req/s, the
   measured saturated capacity) as well as against lambda / 6.4.

Output: analysis/results/trace_mechanism_v2.txt (stdout); trace_mechanism.txt
is the pre-revision output.
"""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import autoscale_sim as S  # noqa: E402
import trace as T  # noqa: E402

TARGET = 6.4  # 80% of measured capacity, req/s per replica

CAP = 7.85    # measured saturated capacity, req/s per replica
print("== MEASURED (T4): mean running requests at each offered rate, per session")
means = {}
for rate in (1, 2, 4, 8, 16):
    vals, kvs = [], []
    for run in (1, 2, 3):
        rs = [json.loads(line) for line in
              open(os.path.join(ROOT, f"data/results_run{run}/metrics_rate{rate}.jsonl"))]
        vals.append(np.mean([r["running"] for r in rs]))
        kvs.append(np.mean([r["kv_cache"] for r in rs]))
    means[rate] = (np.mean(vals), np.mean(kvs))
    print(f"rate {rate:2d}: running {' '.join(f'{v:5.1f}' for v in vals)}"
          f"   per req/s {np.mean(vals) / rate:4.1f}   mean KV {np.mean(kvs):.4f}")

print("\n== MEASURED (T4): elasticity e = dln(signal)/dln(rate) between rate levels")
print("(HPA AverageValue map slope at its fixed point = 1 - e; e > 2 is locally unstable;"
      " 16 req/s is past the 7.85 req/s capacity, so running is capped there)")
rates = sorted(means)
for a, b in zip(rates, rates[1:]):
    er = np.log(means[b][0] / means[a][0]) / np.log(b / a)
    ek = np.log(means[b][1] / means[a][1]) / np.log(b / a)
    print(f"{a:2d} -> {b:2d} req/s: e(running) = {er:4.2f}   e(KV) = {ek:4.2f}")
for name, tgt, idx in (("running", 20, 0), ("running", 30, 0), ("running", 50, 0),
                       ("running", 70, 0), ("kv-cal", 0.03, 1), ("kv-cal", 0.06, 1),
                       ("kv-cal", 0.1, 1)):
    xs = np.array(rates[:4], float)
    ys = np.array([means[r][idx] for r in rates[:4]])
    # per-replica load at which the per-replica signal equals the target (log-linear interp)
    lam = float(np.exp(np.interp(np.log(tgt), np.log(ys), np.log(xs))))
    seg = next((f"{a}-{b}" for a, b in zip(rates, rates[1:]) if a <= lam <= b), "?")
    print(f"{name} target {tgt}: the signal reaches its target at {lam:.1f} req/s per replica "
          f"({lam / CAP:.0%} of capacity; chord elasticity of the {seg} req/s segment applies)")

print("\n== SIMULATED: TRACE30 window, seed 1000")
print(f"{'policy':>15} {'ups':>4} {'downs':>5} {'below need@6.4':>14} {'below need@7.85':>15}")
detail = None
for pol in ("queue", "running", "kv-cal", "ingress", "running-floor2"):
    reqs = T.read_arrivals(T.arrivals_path(1000))
    arr = np.array([r.t_arr for r in reqs])
    sim = S.Sim(json.loads(json.dumps(S.POLICIES[pol])), dict(S.DEFAULT_CFG), reqs, 1000).run()
    tr = [x for x in sim.trace if x[0] <= T.TRACE30["hours"] * 3600]
    ups = sum(1 for a, b in zip(tr, tr[1:]) if b[1] > a[1])
    downs = sum(1 for a, b in zip(tr, tr[1:]) if b[1] < a[1])
    need = [math.ceil(((arr > t - 60) & (arr <= t)).sum() / 60 / TARGET) for t, *_ in tr]
    below = np.mean([x[2] < n for x, n in zip(tr, need) if x[0] >= 60])
    need2 = [math.ceil(((arr > t - 60) & (arr <= t)).sum() / 60 / CAP) for t, *_ in tr]
    below2 = np.mean([x[2] < n for x, n in zip(tr, need2) if x[0] >= 60])
    print(f"{pol:>15} {ups:4d} {downs:5d} {below:14.2f} {below2:15.2f}")
    if pol == "running":
        detail = list(zip(tr, need))

print("\n== SIMULATED: running, first 15 min (every second sync)")
print(f"{'t':>5} {'need':>4} {'spec':>4} {'ready':>5} {'signal':>7}")
for (t, spec, ready, _, m), n in detail[::2]:
    if t > 900:
        break
    print(f"{t:5.0f} {n:4d} {spec:4d} {ready:5d} {m:7.0f}")

print("\n== SIMULATED: local elasticity of the simulator's own running-request curve")
print("(one replica, Poisson load for 900 s, 3 seeds, mean of scraped running counts after"
      " 120 s; the trace results are simulated, so this curve is what they depend on)")
grid = [2.0, 3.0, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5]
curve = {}
for lam in grid:
    vals = []
    for seed in (1, 2, 3):
        sim = S.Sim({"static": 1}, dict(S.DEFAULT_CFG), S.make_arrivals([f"{lam}:900"], seed), seed)
        obs = []
        orig = sim.on_scrape

        def scrape(rid, sim=sim, obs=obs, orig=orig):
            orig(rid)
            if 120 <= sim.t <= 900:
                obs.append(sim.scraped[rid][1]["running"])
        sim.on_scrape = scrape
        sim.run()
        vals.append(np.mean(obs))
    curve[lam] = np.mean(vals)
for a, b in zip(grid, grid[1:]):
    e = np.log(curve[b] / curve[a]) / np.log(b / a)
    print(f"{a:3.1f} -> {b:3.1f} req/s: running {curve[a]:6.1f} -> {curve[b]:6.1f}, e = {e:4.2f}")
for tgt in (20, 30, 50, 70):
    xs = np.array(grid)
    ys = np.array([curve[x] for x in grid])
    if tgt <= ys.max():
        lam = float(np.exp(np.interp(np.log(tgt), np.log(ys), np.log(xs))))
        print(f"simulated running target {tgt}: operating point {lam:.2f} req/s per replica")
    else:
        print(f"simulated running target {tgt}: above the curve up to {grid[-1]} req/s")
