#!/usr/bin/env python3
"""
trace_variants.py - SIMULATED revision-round-1 studies on the 24 h Azure trace
replay (same day, peaks, seeds and summary as sim/trace_study.py). Every number
this writes is SIMULATED.

Studies (column "study"), each a set of variants run at peaks 20 and 40 with
thinning seeds 1000-1002:
  targets     REV-05  running at 20/30/50/70, kv-cal at 0.03/0.06/0.1, ingress at
                      6.4; scale-down window 60 s and 300 s
  startup82   REV-05  running, kv-cal, ingress with the 82 s startup measured for
                      autoscaler scale-ups on the 2xT4 testbed
  tpotflat    REV-05  TPOT_TABLE slope halved (stand-in for faster hardware)
  tpotscale   REV-18  TPOT_SCALE 0.80 (fit16) and 1.12 (fit2x), see
                      sim/results/calibration_check_v1.txt
  sdrate      REV-26  HPA scaleDown policy 1 pod per 60 s and per 120 s
  missset     REV-27  ingress target misset by -50/-25/+25/+50 %, and ingress
                      plus a running "alarm" trigger at 150 (max of the two)
  startup     REV-28  startup 180 s and 300 s
  kpa         REV-29  Knative KPA rule on in-flight requests, target 50 and 30
  draining    REV-36  draining pods keep reporting their metrics
  lengths     REV-24  per-request lengths from the trace, one constant scale per
                      dimension into the calibrated mix (means 303 / 150)
  mixshift    REV-24  i.i.d. lengths with medians 0.7x and 1.3x the calibrated
                      mix, targets NOT re-derived
  floor       REV-20  floor-2 variants, with the share of syncs at which the
                      floor binds (unclamped desired count < 2)
  init3       REV-20  start with 3 replicas instead of 1 (perturbation)
  stab300x    REV-16  ttft and floor variants at the 300 s window

Extra columns: node_seconds_k1 / node_seconds_k4 = node-seconds when each node
holds 1 or 4 replicas and an idle node is released 600 s after it stops being
needed (REV-28); floor_bind_share; hourly_attainment; scale_events.

Output: one CSV row per run, resumable (finished (study, variant, peak, seed)
rows are kept).
Usage: python sim/trace_variants.py --out sim/results/trace_variants_v1.csv
           [--workers 5] [--studies targets,kpa]
"""
import argparse
import csv
import itertools
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autoscale_sim as S  # noqa: E402
import trace as T  # noqa: E402

DAY = "2024-05-13"
HOURS = 24.0
PEAKS = [20.0, 40.0]
SEEDS = [1000, 1001, 1002]
NODE_IDLE = 600.0
LEN_SCALE = (303 / 1631, 150 / 103)  # calibrated means / trace day means


def P(name, **kw):
    return json.loads(json.dumps(S.POLICIES[name])) | kw


def variants():
    v = []  # (study, variant, policy, cfg overrides, extra)
    for stab in (60.0, 300.0):
        for tg in (20, 30, 50, 70):
            v.append(("targets", f"running-{tg}-w{stab:g}", P("running", target=tg),
                      {"stabilization": stab}, {}))
        for tg in (0.03, 0.06, 0.1):
            v.append(("targets", f"kv-cal-{tg}-w{stab:g}", P("kv-cal", target=tg),
                      {"stabilization": stab}, {}))
        v.append(("targets", f"ingress-6.4-w{stab:g}", P("ingress"), {"stabilization": stab}, {}))
    for pol in ("running", "kv-cal", "ingress"):
        v.append(("startup82", f"{pol}-s82", P(pol), {"startup": 82.0}, {}))
    for pol, tg in (("running", 30), ("running", 50), ("kv-cal", 0.06), ("ingress", 6.4)):
        v.append(("tpotflat", f"{pol}-{tg}-flat", P(pol, target=tg), {}, {"tpot_flat": 0.5}))
    for sc in (0.80, 1.12):
        for pol in ("running", "kv-cal", "ingress"):
            v.append(("tpotscale", f"{pol}-scale{sc:.2f}", P(pol), {}, {"tpot_scale": sc}))
        for n in (2, 3, 4):
            v.append(("tpotscale", f"static-{n}-scale{sc:.2f}", {"static": n}, {},
                      {"tpot_scale": sc}))
    for per in (60.0, 120.0):
        for pol in ("running", "kv-cal", "ingress"):
            v.append(("sdrate", f"{pol}-1per{per:g}", P(pol), {"scaledown_rate": [1, per]}, {}))
    for f in (0.5, 0.75, 1.25, 1.5):
        v.append(("missset", f"ingress-{6.4 * f:g}", P("ingress", target=round(6.4 * f, 2)), {}, {}))
    alarm = {"signal": "ingress", "type": "AverageValue", "target": 6.4,
             "triggers": [P("ingress"), P("running", target=150)]}
    v.append(("missset", "ingress+running150", alarm, {}, {}))
    for st in (180.0, 300.0):
        for pol in ("ingress", "running", "running-floor2"):
            v.append(("startup", f"{pol}-s{st:g}", P(pol), {"startup": st}, {}))
    for tg in (50, 30):
        v.append(("kpa", f"kpa-{tg}", {"kpa": True, "target": tg}, {}, {}))
    for pol in ("queue", "running", "kv-cal"):
        v.append(("draining", f"{pol}-draining", P(pol), {"count_draining": True}, {}))
    for pol in ("running", "kv-cal", "ingress"):
        v.append(("lengths", f"{pol}-tracelen", P(pol), {}, {"lengths": "trace"}))
    for mult in (0.7, 1.3):
        for pol in ("running", "ingress"):
            v.append(("mixshift", f"{pol}-mix{mult:g}", P(pol), {}, {"mix": mult}))
    for pol in ("running-floor2", "ingress-floor2", "queue-floor2"):
        v.append(("floor", pol, P(pol), {}, {}))
    for pol in ("running", "kv-cal"):
        v.append(("init3", f"{pol}-init3", P(pol), {"init_replicas": 3}, {}))
    for pol in ("ttft", "running-floor2", "ingress-floor2", "queue-floor2"):
        v.append(("stab300x", f"{pol}-w300", P(pol), {"stabilization": 300.0}, {}))
    return v


VARIANTS = {(s, n): (p, c, e) for s, n, p, c, e in variants()}


def node_seconds(sim, end, k):
    """Nodes needed at t = ceil(pods existing at t / k); a node is released
    NODE_IDLE s after it stops being needed (max over the trailing window)."""
    grid = np.zeros(int(end) + 1)
    for rep in sim.reps:
        t1 = rep.removed_at + S.PRESTOP if rep.removed_at is not None else end
        if rep.dead and rep.removed_at is None:
            t1 = end
        a, b = int(rep.t_created), int(min(end, t1))
        if b > a:
            grid[a:b] += 1
    need = np.ceil(grid / k)
    # trailing max over NODE_IDLE s via a sliding-window maximum
    from collections import deque
    dq, out = deque(), np.empty_like(need)
    w = int(NODE_IDLE)
    for i, x in enumerate(need):
        while dq and need[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - w - 1:
            dq.popleft()
        out[i] = need[dq[0]]
    return float(out[:int(end)].sum())


def one(job):
    study, name, peak, seed = job
    pol, over, extra = VARIANTS[(study, name)]
    pol = json.loads(json.dumps(pol))
    cfg = dict(S.DEFAULT_CFG, **over)
    if peak > 20:
        cfg["max_replicas"] = 16
    if "tpot_scale" in extra:
        S.TPOT_SCALE = extra["tpot_scale"]
    if "tpot_flat" in extra:
        f = extra["tpot_flat"]
        S._TT = S._TT[0] + f * (S._TT - S._TT[0])
    try:
        if extra.get("lengths") == "trace":
            reqs, k = T.make_arrivals_lengths(DAY, peak, seed, LEN_SCALE, hours=HOURS)
        elif "mix" in extra:
            m = extra["mix"]
            reqs, k = T.make_arrivals(DAY, peak, seed, hours=HOURS,
                                      in_mean=256 * m, out_mean=128 * m)
        else:
            reqs, k = T.make_arrivals(DAY, peak, seed, hours=HOURS)
        sim = S.Sim(pol, cfg, reqs, seed).run()
    finally:
        S.TPOT_SCALE = 0.94
        S._TT = np.array([t for _, t in S.TPOT_TABLE])
    end = HOURS * 3600
    row = {"study": study, "variant": name, "day": DAY, "peak": peak, "thin": k,
           "seed": seed, "stabilization": cfg["stabilization"], "startup": cfg["startup"],
           "max_replicas": cfg["max_replicas"], **S.summarize(sim, window=end)}
    row["mean_replicas"] = row["pod_seconds"] / end
    row["node_seconds_k1"] = node_seconds(sim, end, 1)
    row["node_seconds_k4"] = node_seconds(sim, end, 4)
    hours = np.array([r.t_arr // 3600 for r in reqs]).astype(int)
    meet = np.array([(not r.failed and r.t_first is not None
                      and r.t_first - r.t_arr <= 1.0
                      and (r.pout <= 1 or (r.t_done - r.t_first) / (r.pout - 1) <= 0.15))
                     for r in reqs])
    row["hourly_attainment"] = json.dumps(
        [round(float(meet[hours == h].mean()), 4) if (hours == h).any() else None
         for h in range(int(HOURS))])
    row["scale_events"] = sum(1 for a, b in zip(sim.trace, sim.trace[1:]) if a[1] != b[1])
    fl = pol.get("min", 1)
    rd = [d for t, d in sim.raw_desired if t <= end]
    row["floor_bind_share"] = (sum(d < fl for d in rd) / len(rd)) if (rd and fl > 1) else None
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--studies", default=None)
    args = ap.parse_args()
    want = set(args.studies.split(",")) if args.studies else None
    jobs = [(s, n, p, seed) for (s, n), p, seed in
            itertools.product(VARIANTS, PEAKS, SEEDS) if not want or s in want]
    # heavy runs first so the pool drains evenly
    jobs.sort(key=lambda j: -j[2])
    done, fields = set(), None
    if os.path.exists(args.out):
        with open(args.out) as f:
            rd = csv.DictReader(f)
            fields = rd.fieldnames
            done = {(r["study"], r["variant"], float(r["peak"]), int(r["seed"])) for r in rd}
    jobs = [j for j in jobs if j not in done]
    print(f"{len(jobs)} simulation runs ({len(done)} already done)", flush=True)
    with Pool(args.workers, maxtasksperchild=4) as pool, open(args.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields) if fields else None
        for i, row in enumerate(pool.imap_unordered(one, jobs)):
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(row))
                w.writeheader()
            w.writerow(row)
            f.flush()
            print(f"{i + 1}/{len(jobs)} {row['study']} {row['variant']} {row['peak']} "
                  f"{row['seed']} att={row['slo_attainment']:.3f}", flush=True)
    print("done", args.out)


if __name__ == "__main__":
    main()
