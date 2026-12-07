#!/usr/bin/env python3
"""val_t4x2_paired.py - per-seed paired differences in SLO attainment on the
real 2xT4 testbed (MEASURED, analysis/results/val_t4x2_v1.csv), step12 load.
Revision round 1, REV-31.

Usage: python analysis/val_t4x2_paired.py > analysis/results/val_t4x2_paired.txt
"""
import csv
rows = list(csv.DictReader(open("analysis/results/val_t4x2_v1.csv")))
att = {(r["policy"], int(r["trial"])): float(r["slo_attainment"]) for r in rows}
trials = sorted({t for _, t in att})
print("MEASURED (2xT4, real vLLM, scripted HPA), step12: per-seed attainment differences")
for a, b in (("kv-cal", "running"), ("running", "queue"), ("kv-cal", "queue"),
             ("running", "static-1"), ("kv-cal", "static-1"), ("queue", "static-1")):
    d = [att[(a, t)] - att[(b, t)] for t in trials]
    print(f"{a:>8} - {b:<8}: " + ", ".join(f"{x:+.3f}" for x in d)
          + f"   (mean {sum(d) / len(d):+.3f})")
