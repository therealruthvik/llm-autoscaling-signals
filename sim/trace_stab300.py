#!/usr/bin/env python3
"""
trace_stab300.py - SIMULATED robustness check for the 24 h trace study.
Reruns sim/trace_study.py's reactive policies with the HPA scale-down
stabilization window at the Kubernetes default (300 s) instead of the 60 s
used everywhere else, to test whether the trace reversal depends on the window.
Static sizes do not depend on the window, so they are not rerun
(compare with sim/results/trace_v1.csv).

Usage: python sim/trace_stab300.py --out sim/results/trace_stab300_v1.csv [--workers 4]
"""
import argparse, csv, itertools, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autoscale_sim as S  # noqa: E402
S.DEFAULT_CFG["stabilization"] = 300.0
import trace_study as TS  # noqa: E402

POLICIES = ["queue", "running", "kv-cal", "qps", "ingress"]

def one(job):
    row = TS.one(job)
    row["stabilization"] = 300.0
    return row

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seeds", type=int, default=3)
    a = ap.parse_args()
    jobs = [(p, pol, 1000 + k) for p, pol, k in itertools.product(TS.PEAKS, POLICIES, range(a.seeds))]
    done, fields = set(), None
    if os.path.exists(a.out):
        with open(a.out) as f:
            rd = csv.DictReader(f); fields = rd.fieldnames
            done = {(float(r["peak"]), r["policy"], int(r["seed"])) for r in rd}
    jobs = [j for j in jobs if j not in done]
    print(f"{len(jobs)} runs ({len(done)} done)", flush=True)
    with Pool(a.workers) as pool, open(a.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields) if fields else None
        for i, row in enumerate(pool.imap_unordered(one, jobs)):
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader()
            w.writerow(row); f.flush()
            print(f"{i+1}/{len(jobs)} {row['peak']} {row['policy']} {row['seed']}", flush=True)
    print("done", a.out)

if __name__ == "__main__":
    main()
