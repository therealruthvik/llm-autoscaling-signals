#!/usr/bin/env python3
"""burst_cost_tail.py - SIMULATED pod-seconds of running and kv-cal relative to
static-3 under the step and ramp loads, over the schedule + 30 s (the window
used on the cluster) and + 120 s (which includes more of the reactive
policies' scale-down tail). Base configuration of sim/results/sweep_v2.csv,
five seeds. Revision round 1, REV-22.

Usage: python analysis/burst_cost_tail.py > analysis/results/burst_cost_tail.txt
"""
import csv
import numpy as np

rows = [r for r in csv.DictReader(open("sim/results/sweep_v2.csv")) if r["sweep"] == "base"]
print("SIMULATED, base configuration, mean of 5 seeds: pod-seconds and ratio to static-3")
for load in ("step", "ramp"):
    s = [r for r in rows if r["load"] == load and r["policy"] == "static-3"]
    s30 = np.mean([float(r["pod_seconds"]) for r in s])
    s120 = np.mean([float(r["pod_seconds_tail120"]) for r in s])
    for pol in ("running", "kv-cal", "queue"):
        p = [r for r in rows if r["load"] == load and r["policy"] == pol]
        p30 = np.mean([float(r["pod_seconds"]) for r in p])
        p120 = np.mean([float(r["pod_seconds_tail120"]) for r in p])
        print(f"{load:4} {pol:8} +30 s: {p30:6.0f} / {s30:5.0f} = {p30 / s30:4.2f}   "
              f"+120 s: {p120:6.0f} / {s120:5.0f} = {p120 / s120:4.2f}")
