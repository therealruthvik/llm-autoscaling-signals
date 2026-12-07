#!/usr/bin/env python3
"""
calibration_check.py - revision round 1 checks of the simulator's server model.
Every simulated number here is SIMULATED; measured numbers are MEASURED (T4).

1. Multi-seed calibration (REV-17): rerun sim/calibrate.py's two-step fit
   (TPOT_SCALE from the saturated rate at 32 req/s, then G by log error over
   rates 1-32) with five arrival seeds instead of one.
2. Held-out check (REV-17): single simulated replica with the long-prompt mix
   (median 1,024 prompt tokens, cap 1,536; data/results_longctx_run1, which was
   NOT used in calibration) at 0.5-16 req/s, against the measured profile.
   The simulator has no KV-capacity limit and no preemption, so it is expected
   to miss once the real KV pool fills.
3. Alternative TPOT_SCALE values (REV-18), to bracket the server-model error:
   - "fit16": the scale at which simulated goodput at 16 req/s matches the
     measured 8.89 req/s (simulated replica faster than calibrated);
   - "fit2x": the scale at which simulated static-1 attainment on the step12
     load matches the real 2xT4 static-1 mean 0.189 (replica slower).

Usage: python sim/calibration_check.py > sim/results/calibration_check_v1.txt
"""
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autoscale_sim as S  # noqa: E402
import calibrate as C  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = [42, 43, 44, 45, 46]


def fit(seed):
    S.G = 2.5
    scale = min(np.arange(0.80, 1.01, 0.02), key=lambda sc: abs(
        (setattr(S, "TPOT_SCALE", sc) or C.saturated_rate(seed)) - 7.85))
    S.TPOT_SCALE = scale
    meas = C.measured()

    def loss(g):
        S.G = g
        err = []
        for rate in C.RATES:
            err += list((np.log(C.simulate(rate, seed)) - np.log(meas[rate])) ** 2)
        return float(np.mean(err))
    g = min(np.arange(1, 8.5, 0.5), key=loss)
    return scale, g


def longctx(rate, seed=42):
    reqs = S.make_arrivals([f"{rate}:60"], seed, in_mean=1024, out_mean=128,
                           max_in=1536, max_out=512)
    sim = S.Sim({"static": 1}, dict(S.DEFAULT_CFG), reqs, seed)
    kv = []
    orig = sim.on_scrape

    def scrape(rid):  # record KV usage at every scrape
        orig(rid)
        kv.append(sim.reps[0].kv())
    sim.on_scrape = scrape
    sim.run()
    ok = [r for r in sim.reqs if r.t_first and r.t_done]
    ttft = np.array([r.t_first - r.t_arr for r in ok])
    tpot = np.array([(r.t_done - r.t_first) / (r.pout - 1) for r in ok if r.pout > 1])
    wall = max(r.t_done for r in ok) - min(r.t_arr for r in sim.reqs)
    return (np.median(ttft), np.percentile(ttft, 99), np.median(tpot), len(ok) / wall,
            max(kv) if kv else 0.0)


def step12_static1(seeds=(1000, 1001, 1002)):
    att = []
    sched = sum(float(x.split(":")[1]) for x in S.LOADS["step12"])
    for seed in seeds:
        sim = S.Sim({"static": 1}, dict(S.DEFAULT_CFG, max_replicas=2),
                    S.make_arrivals(S.LOADS["step12"], seed), seed).run()
        att.append(S.summarize(sim, window=sched + 30)["slo_attainment"])
    return float(np.mean(att))


def main():
    base_scale, base_g = S.TPOT_SCALE, S.G
    print("== 1. Multi-seed calibration (SIMULATED fit to MEASURED T4 sweep)")
    print(f"calibrated constants in sim/autoscale_sim.py: TPOT_SCALE={base_scale} G={base_g}")
    for seed in SEEDS:
        sc, g = fit(seed)
        print(f"arrival seed {seed}: TPOT_SCALE={sc:.2f} G={g}")
    S.TPOT_SCALE, S.G = base_scale, base_g

    print("\n== 2. Held-out long-prompt profile (median 1,024 prompt tokens)")
    print("rate | MEASURED ttft_p50 ttft_p99 tpot_p50 goodput peak_kv | "
          "SIMULATED ttft_p50 ttft_p99 tpot_p50 goodput peak_kv")
    d = os.path.join(ROOT, "data", "results_longctx_run1")
    for r in csv.DictReader(open(os.path.join(d, "summary.csv"))):
        rate = float(r["rate_rps"])
        rows = [json.loads(x) for x in open(os.path.join(d, f"metrics_rate{rate:g}.jsonl"))]
        mkv = max(x["kv_cache"] for x in rows)
        s = longctx(rate)
        print(f"{rate:4g} | {float(r['ttft_p50']):8.3f} {float(r['ttft_p99']):8.2f} "
              f"{float(r['tpot_p50']):8.3f} {float(r['goodput_req_s']):7.2f} {mkv:7.2f} | "
              f"{s[0]:8.3f} {s[1]:8.2f} {s[2]:8.3f} {s[3]:7.2f} {s[4]:7.2f}")

    print("\n== 3. Alternative TPOT_SCALE values (REV-18)")
    grid = np.round(np.arange(0.60, 1.31, 0.02), 2)
    S.G = base_g
    g16 = {}
    for sc in grid:
        S.TPOT_SCALE = sc
        g16[sc] = C.simulate(16)[2]
    fit16 = min(grid, key=lambda sc: abs(g16[sc] - 8.89))
    s1 = {}
    for sc in grid:
        S.TPOT_SCALE = sc
        s1[sc] = step12_static1()
    fit2x = min(grid, key=lambda sc: abs(s1[sc] - 0.189))
    S.TPOT_SCALE = base_scale
    print(f"fit16: TPOT_SCALE={fit16:.2f} (goodput at 16 req/s {g16[fit16]:.2f} vs MEASURED 8.89; "
          f"calibrated {base_scale}: {g16[round(base_scale, 2)]:.2f})")
    print(f"fit2x: TPOT_SCALE={fit2x:.2f} (step12 static-1 attainment {s1[fit2x]:.3f} vs MEASURED "
          f"2xT4 0.189; calibrated {base_scale}: {s1[round(base_scale, 2)]:.3f})")
    for name, sc in (("fit16", fit16), ("fit2x", fit2x)):
        S.TPOT_SCALE = sc
        print(f"{name}: saturated rate at 32 req/s {C.saturated_rate():.2f}/s (MEASURED 7.85)")
    S.TPOT_SCALE = base_scale
    print(json.dumps({"fit16": float(fit16), "fit2x": float(fit2x)}))


if __name__ == "__main__":
    main()
