#!/usr/bin/env python3
"""
followup3.py - SIMULATED revision-round-1 studies on short loads. Every number
this writes is SIMULATED.

trace30 (the 30-minute Azure window replayed on kind, sim/trace.py TRACE30;
seeds 1000-1002, summarized over the window + 30 s as on kind):
  targets    REV-05  running 20/30/50/70, kv-cal 0.03/0.06/0.1, ingress; 60 s / 300 s
  tpotscale  REV-18  TPOT_SCALE 0.80 and 1.12 for running, kv-cal, ingress, static-3
  sdrate     REV-26  scaleDown policy 1 pod per 60 s / per 120 s
  missset    REV-27  ingress target misset by +-25/50 %, ingress + running-150 alarm
  routing    REV-34  least-request routing for running and ingress
  draining   REV-36  draining pods keep reporting metrics (queue, running, kv-cal)
  kpa        REV-29  Knative KPA rule, targets 50 and 30
step (the main burst load; seeds 1000-1004, window = schedule + 30 s):
  kpa        REV-29  KPA rule, targets 50 and 30, and queue / running for reference

Output: sim/results/followup3_v1.csv
Usage: python sim/followup3.py --out sim/results/followup3_v1.csv [--workers 6]
"""
import argparse
import csv
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autoscale_sim as S  # noqa: E402
import trace as T  # noqa: E402


def P(name, **kw):
    return json.loads(json.dumps(S.POLICIES[name])) | kw


def variants():
    v = []  # (load, study, variant, policy, cfg overrides, tpot_scale)
    for stab in (60.0, 300.0):
        for tg in (20, 30, 50, 70):
            v.append(("trace30", "targets", f"running-{tg}-w{stab:g}", P("running", target=tg),
                      {"stabilization": stab}, None))
        for tg in (0.03, 0.06, 0.1):
            v.append(("trace30", "targets", f"kv-cal-{tg}-w{stab:g}", P("kv-cal", target=tg),
                      {"stabilization": stab}, None))
        v.append(("trace30", "targets", f"ingress-6.4-w{stab:g}", P("ingress"),
                  {"stabilization": stab}, None))
        v.append(("trace30", "targets", f"static-3-w{stab:g}", {"static": 3},
                  {"stabilization": stab}, None))
    for sc in (0.80, 1.12):
        for pol in ("running", "kv-cal", "ingress"):
            v.append(("trace30", "tpotscale", f"{pol}-scale{sc:.2f}", P(pol), {}, sc))
        for n in (2, 3, 4):
            v.append(("trace30", "tpotscale", f"static-{n}-scale{sc:.2f}", {"static": n}, {}, sc))
    for per in (60.0, 120.0):
        for pol in ("running", "kv-cal", "ingress"):
            v.append(("trace30", "sdrate", f"{pol}-1per{per:g}", P(pol),
                      {"scaledown_rate": [1, per]}, None))
    for f in (0.5, 0.75, 1.25, 1.5):
        v.append(("trace30", "missset", f"ingress-{6.4 * f:g}",
                  P("ingress", target=round(6.4 * f, 2)), {}, None))
    v.append(("trace30", "missset", "ingress+running150",
              {"signal": "ingress", "type": "AverageValue", "target": 6.4,
               "triggers": [P("ingress"), P("running", target=150)]}, {}, None))
    for pol in ("running", "ingress"):
        v.append(("trace30", "routing", f"{pol}-least", P(pol), {"routing": "least"}, None))
    for pol in ("queue", "running", "kv-cal"):
        v.append(("trace30", "draining", f"{pol}-draining", P(pol), {"count_draining": True}, None))
    for tg in (50, 30):
        v.append(("trace30", "kpa", f"kpa-{tg}", {"kpa": True, "target": tg}, {}, None))
        v.append(("step", "kpa", f"kpa-{tg}", {"kpa": True, "target": tg}, {}, None))
    for pol in ("queue", "running", "ingress"):
        v.append(("step", "kpa", pol, P(pol), {}, None))
    return v


VARIANTS = {(l, s, n): (p, c, sc) for l, s, n, p, c, sc in variants()}


def one(job):
    load, study, name, seed = job
    pol, over, sc = VARIANTS[(load, study, name)]
    cfg = dict(S.DEFAULT_CFG, **over)
    if load == "trace30":
        reqs = T.read_arrivals(T.arrivals_path(seed))
        window = T.TRACE30["hours"] * 3600 + 30
    else:
        reqs = S.make_arrivals(S.LOADS[load], seed)
        window = sum(float(x.split(":")[1]) for x in S.LOADS[load]) + 30
    if sc is not None:
        S.TPOT_SCALE = sc
    try:
        sim = S.Sim(json.loads(json.dumps(pol)), cfg, reqs, seed).run()
    finally:
        S.TPOT_SCALE = 0.94
    row = {"load": load, "study": study, "variant": name, "seed": seed,
           **S.summarize(sim, window=window),
           "pod_seconds_tail120": S.summarize(sim, window=window + 90)["pod_seconds"],
           "scale_events": sum(1 for a, b in zip(sim.trace, sim.trace[1:]) if a[1] != b[1])}
    ready = [r.t_ready for r in sim.reps if r.t_created > 0]
    row["first_ready_s"] = min(ready) if ready else None
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    jobs = []
    for (load, study, name) in VARIANTS:
        seeds = [1000, 1001, 1002] if load == "trace30" else [1000 + k for k in range(5)]
        jobs += [(load, study, name, s) for s in seeds]
    with Pool(args.workers) as pool:
        rows = pool.map(one, jobs)
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
