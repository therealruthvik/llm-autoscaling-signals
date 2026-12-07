#!/usr/bin/env python3
"""trace_mix.py - request mix and burstiness of the Azure conversation trace,
2024-05-13 (revision round 1: REV-08, REV-21). Trace data, not simulation.

1. Per UTC hour: requests, mean and p90 of ContextTokens and GeneratedTokens.
   The replay (sim/trace_study.py) does NOT use these lengths; it draws lengths
   i.i.d. from the T4 profile mix. This shows how far the real mix moves.
2. Dispersion index (variance / mean) of request counts in 10 s bins, for the
   original arrivals and for arrivals thinned to peak 20 and 40 (3 seeds), over
   the whole day and within the TRACE30 window. A Poisson process gives 1.

Needs data/traces/azure2024/conv_2024-05-13_lengths.npz
(python sim/trace.py extract-lengths 2024-05-13).
Output: analysis/results/trace_mix.txt (stdout).
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import trace as T  # noqa: E402

DAY = "2024-05-13"
z = np.load(T.lengths_path(DAY))
t, ctx, gen = z["t"], z["ctx"], z["gen"]
h = (t // 3600).astype(int)

print(f"== TRACE {DAY}: {len(t)} requests; day mean context {ctx.mean():.0f}, "
      f"generated {gen.mean():.0f} tokens")
print(f"{'hour':>4} {'requests':>9} {'ctx_mean':>8} {'ctx_p90':>7} {'gen_mean':>8} {'gen_p90':>7} "
      f"{'ctx+gen mean':>12}")
cm, gm, tot = [], [], []
for k in range(24):
    s = h == k
    cm.append(ctx[s].mean()); gm.append(gen[s].mean()); tot.append(s.sum())
    print(f"{k:4d} {s.sum():9d} {ctx[s].mean():8.0f} {np.percentile(ctx[s], 90):7.0f} "
          f"{gen[s].mean():8.1f} {np.percentile(gen[s], 90):7.0f} {(ctx[s] + gen[s]).mean():12.0f}")
cm, gm, tot = map(np.array, (cm, gm, tot))
print(f"hourly mean context range {cm.min():.0f}-{cm.max():.0f} "
      f"({cm.max() / cm.min() - 1:+.0%} max/min); generated {gm.min():.1f}-{gm.max():.1f} "
      f"({gm.max() / gm.min() - 1:+.0%})")
print(f"Pearson r(hourly requests, hourly mean context) = {np.corrcoef(tot, cm)[0, 1]:.2f}; "
      f"r(hourly requests, hourly mean generated) = {np.corrcoef(tot, gm)[0, 1]:.2f}")


def dispersion(times, lo, hi, w=10.0):
    c = np.bincount(((times[(times >= lo) & (times < hi)] - lo) // w).astype(int),
                    minlength=int((hi - lo) // w))
    return c.var() / c.mean()


print("\n== Dispersion index of 10 s counts (1 = Poisson)")
lo30 = T.TRACE30["start_h"] * 3600
hi30 = lo30 + T.TRACE30["hours"] * 3600
print(f"{'arrivals':>22} {'whole day':>9} {'TRACE30 window':>14}")
print(f"{'original':>22} {dispersion(t, 0, 86400):9.2f} {dispersion(t, lo30, hi30):14.2f}")
for peak in (20.0, 40.0):
    k = T.thin_factor(t, peak)
    for seed in (1000, 1001, 1002):
        keep = np.random.default_rng(seed).random(len(t)) < k
        tt = t[keep]
        print(f"{f'thinned peak {peak:g} s{seed}':>22} {dispersion(tt, 0, 86400):9.2f} "
              f"{dispersion(tt, lo30, hi30):14.2f}   (keep p = {k:.4f})")
print("Independent thinning with keep probability p maps dispersion D to 1 + p (D - 1).")
