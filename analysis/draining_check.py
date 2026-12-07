#!/usr/bin/env python3
"""draining_check.py - do terminating pods keep feeding the scaling signal on kind?
(revision round 1, REV-36). EMULATED data from runs/trace30_kind_v1.

For each trial and each pod, finds the first pods.jsonl poll at which the pod is
marked deleting, then counts the Prometheus samples of its `running` and
`waiting` series (as saved in prometheus.json) with timestamps after that, and
their values. The simulator by default drops a removed pod from the signal at
once (sim/autoscale_sim.py, cfg count_draining=False).

Usage: python analysis/draining_check.py [runs/trace30_kind_v1] \
           > analysis/results/draining_check.txt
"""
import glob
import json
import os
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "runs/trace30_kind_v1"
print(f"EMULATED (kind): {root}")
print(f"{'trial':>28} {'deleted pods':>12} {'with samples after delete':>25} "
      f"{'samples':>7} {'nonzero running':>15} {'max s after':>11}")
for d in sorted(glob.glob(os.path.join(root, "*", "*", "trial*"))):
    pods = [json.loads(l) for l in open(os.path.join(d, "pods.jsonl"))]
    t_del = {}
    for snap in pods:
        for p in snap["pods"]:
            if p["deleting"] and p["name"] not in t_del:
                t_del[p["name"]] = snap["t"]
    prom = json.load(open(os.path.join(d, "prometheus.json")))
    after, nz, n, tmax = set(), 0, 0, 0.0
    for key in ("running", "waiting"):
        for s in prom.get(key, []):
            pod = s["metric"].get("pod") or s["metric"].get("kubernetes_pod_name")
            if pod not in t_del:
                continue
            for ts, v in s["values"]:
                if float(ts) > t_del[pod]:
                    after.add(pod)
                    n += 1
                    tmax = max(tmax, float(ts) - t_del[pod])
                    if key == "running" and float(v) > 0:
                        nz += 1
    print(f"{os.path.relpath(d, root):>28} {len(t_del):12d} {len(after):25d} "
          f"{n:7d} {nz:15d} {tmax:11.0f}")
print("pods.jsonl is polled about every 2 s, so 'after delete' can include up to "
      "one poll interval of samples from before the delete; the Prometheus range "
      "query step is 5 s.")
