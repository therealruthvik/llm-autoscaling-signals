#!/usr/bin/env python3
"""
trace.py - arrival times from the Azure LLM inference trace 2024 (conversation,
one week, CC-BY; Stojkovic et al., DynamoLLM, HPCA 2025) for SIMULATED replay.

The raw CSV (1.1 GB, not in git) is in data/traces/azure2024/; its URL and
SHA-256 are in data/PROVENANCE.md. `extract` writes one day's arrival offsets
(seconds since midnight UTC) to a small .npy that is kept in git.

Replay keeps the trace's arrival timestamps and thins them: each request is kept
with probability k, chosen so that the busiest minute of the day offers
`peak_rps` requests/s. Thinning keeps the trace's burst and diurnal structure.
Prompt and output lengths are NOT taken from the trace (context mean 1,631
tokens, beyond the calibrated range and the 2,048-token max_model_len); they are
drawn from the same lognormal mix as the T4 profile (mean 256 / 128 tokens).

The kind trace trials replay a 30-minute window (TRACE30) through
cluster/loadgen.py --arrivals; `arrivals` writes those files, and `read_arrivals`
loads the same file into the simulator so both see identical requests.

Usage: python sim/trace.py extract 2024-05-13
       python sim/trace.py extract-lengths 2024-05-13
       python sim/trace.py arrivals 2024-05-13 --seeds 1000 1001 1002 [--window trough30]
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACE_DIR = os.path.join(ROOT, "data", "traces", "azure2024")
RAW = os.path.join(TRACE_DIR, "AzureLLMInferenceTrace_conv_1week.csv")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autoscale_sim as S  # noqa: E402


def day_path(day):
    return os.path.join(TRACE_DIR, f"conv_{day}.npy")


def extract(day):
    """Arrival offsets in seconds since 00:00 UTC of `day`, sorted."""
    out = []
    with open(RAW) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            ts = row[0]
            if not ts.startswith(day):
                continue
            h, m, sec = ts[11:].split("+")[0].split(":")
            out.append(int(h) * 3600 + int(m) * 60 + float(sec))
    a = np.sort(np.array(out))
    np.save(day_path(day), a)
    return a


def lengths_path(day):
    return os.path.join(TRACE_DIR, f"conv_{day}_lengths.npz")


def extract_lengths(day):
    """Arrival offsets plus ContextTokens and GeneratedTokens for `day`, sorted by
    time (added in revision round 1 for the time-varying-mix replay)."""
    t, c, g = [], [], []
    with open(RAW) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            ts = row[0]
            if not ts.startswith(day):
                continue
            h, m, sec = ts[11:].split("+")[0].split(":")
            t.append(int(h) * 3600 + int(m) * 60 + float(sec))
            c.append(int(row[1]))
            g.append(int(row[2]))
    t, c, g = np.array(t), np.array(c), np.array(g)
    o = np.argsort(t, kind="stable")
    np.savez_compressed(lengths_path(day), t=t[o], ctx=c[o], gen=g[o])
    return t[o], c[o], g[o]


def make_arrivals_lengths(day, peak_rps, seed, scale, start_h=0.0, hours=24.0,
                          max_in=1024, max_out=512, min_len=8):
    """Like make_arrivals, but each kept request takes its own ContextTokens and
    GeneratedTokens from the trace, multiplied by `scale` (one constant per
    dimension, a (ctx, gen) pair) and clipped to the calibrated range."""
    z = np.load(lengths_path(day))
    times, ctx, gen = z["t"], z["ctx"], z["gen"]
    k = thin_factor(load_day(day), peak_rps)
    lo, hi = start_h * 3600, (start_h + hours) * 3600
    sel = (times >= lo) & (times < hi)
    times, ctx, gen = times[sel] - lo, ctx[sel], gen[sel]
    rng = np.random.default_rng(seed)
    keep = rng.random(len(times)) < k
    reqs = []
    for t, c, g in zip(times[keep], ctx[keep], gen[keep]):
        pin = int(np.clip(round(c * scale[0]), min_len, max_in))
        pout = int(np.clip(round(g * scale[1]), min_len, max_out))
        reqs.append(S.Req(len(reqs), float(t), pin, pout))
    return reqs, k


def load_day(day):
    return np.load(day_path(day))


def thin_factor(times, peak_rps):
    per_min = np.bincount((times // 60).astype(int))
    return min(1.0, peak_rps / (per_min.max() / 60.0))


def make_arrivals(day, peak_rps, seed, start_h=0.0, hours=24.0,
                  in_mean=256, out_mean=128, max_in=1024, max_out=512):
    """Thinned trace arrivals in [start_h, start_h + hours), times from 0."""
    times = load_day(day)
    k = thin_factor(times, peak_rps)  # from the whole day, so windows share one scale
    lo, hi = start_h * 3600, (start_h + hours) * 3600
    times = times[(times >= lo) & (times < hi)] - lo
    rng = np.random.default_rng(seed)
    keep = rng.random(len(times)) < k
    reqs = []
    for t in times[keep]:
        pin = int(np.clip(rng.lognormal(np.log(in_mean), 0.6), 8, max_in))
        pout = int(np.clip(rng.lognormal(np.log(out_mean), 0.6), 8, max_out))
        reqs.append(S.Req(len(reqs), float(t), pin, pout))
    return reqs, k


# 30-minute window with the widest per-minute rate range of the day at peak 20
# (15:50-16:20 UTC on 2024-05-13: 11.6-18.1 req/s per minute, mean 15.0).
TRACE30 = {"day": "2024-05-13", "start_h": 15 + 50 / 60, "hours": 0.5, "peak": 20.0}
# Revision round 1 (REV-11): a 30-minute window that starts in the night trough
# (04:00-04:30 UTC, about 10 req/s at peak 20), chosen by a simulated screen of
# trough windows in which the running policy (target 50) undershoots.
TROUGH30 = {"day": "2024-05-13", "start_h": 4.0, "hours": 0.5, "peak": 20.0}
WINDOWS = {"trace30": TRACE30, "trough30": TROUGH30}


def arrivals_path(seed, window="trace30"):
    return os.path.join(TRACE_DIR, window, f"seed{seed}.arrivals.jsonl")


def write_arrivals(seed, window="trace30"):
    w = WINDOWS[window]
    reqs, _ = make_arrivals(w["day"], w["peak"], seed, start_h=w["start_h"], hours=w["hours"])
    os.makedirs(os.path.dirname(arrivals_path(seed, window)), exist_ok=True)
    with open(arrivals_path(seed, window), "w") as f:
        for r in reqs:
            f.write(json.dumps({"t": round(r.t_arr, 6), "pin": r.pin, "pout": r.pout}) + "\n")
    return len(reqs)


def read_arrivals(path):
    return [S.Req(i, a["t"], a["pin"], a["pout"])
            for i, a in enumerate(map(json.loads, open(path)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["extract", "extract-lengths", "arrivals"])
    ap.add_argument("day")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1000, 1001, 1002])
    ap.add_argument("--window", default="trace30", choices=sorted(WINDOWS))
    args = ap.parse_args()
    if args.cmd == "extract-lengths":
        t, _, _ = extract_lengths(args.day)
        print(f"{args.day}: {len(t)} requests with lengths -> {lengths_path(args.day)}")
    elif args.cmd == "extract":
        a = extract(args.day)
        print(f"{args.day}: {len(a)} arrivals -> {day_path(args.day)}")
    else:
        for seed in args.seeds:
            print(f"seed {seed}: {write_arrivals(seed, args.window)} requests -> "
                  f"{arrivals_path(seed, args.window)}")


if __name__ == "__main__":
    main()
