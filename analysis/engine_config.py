#!/usr/bin/env python3
"""engine_config.py - vLLM engine settings, prefix-cache hits and cold-start
breakdown from the MEASURED T4 server logs (revision round 1: REV-07, REV-35).

1. Engine settings read from the "Initializing a V1 LLM engine" line and other
   startup lines of data/results_run2/server_coldstart_1.log.
2. Prefix-cache hit rate logged by vLLM (every 10 s) during each rate level of
   the sweep server (server_coldstart_2.log of each run), aligned with the
   metrics_rate*.jsonl windows (log times are UTC). Every rate level reuses the
   same request seed, so prompts repeat across levels.
3. Cold start: for every server_coldstart_k.log, seconds from the first
   timestamped log line to (a) engine init, (b) model loaded, (c) "init engine
   ... took", (d) API server start; the remainder of spawn_to_ready_s
   (coldstart.json) is process start before the first log line plus the
   readiness poll after it.

Usage: python analysis/engine_config.py > analysis/results/engine_config.txt
"""
import datetime as dt
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TS = re.compile(r"(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d)")


def ts(line, year):
    m = TS.search(line)
    if not m or "INFO" not in line and "WARNING" not in line:
        return None
    mo, d, h, mi, s = map(int, m.groups())
    return dt.datetime(year, mo, d, h, mi, s, tzinfo=dt.timezone.utc).timestamp()


def main():
    log = open(os.path.join(ROOT, "data/results_run2/server_coldstart_1.log")).read()
    print("== 1. Engine settings (MEASURED T4 server, vLLM 0.32.0)")
    for key in ("V1 LLM engine", "dtype", "max_seq_len", "enable_prefix_caching",
                "enable_chunked_prefill", "kv_cache_dtype", "enforce_eager", "cudagraph_mode",
                "max_cudagraph_capture_size"):
        m = re.search(rf"({re.escape(key)}[^,]*)", log)
        print(f"  {m.group(1) if m else key + ': not logged'}")
    for pat in (r"Using (\S+) attention backend", r"GPU KV cache size: ([\d,]+) tokens",
                r"Available KV cache memory: ([\d.]+ GiB)", r"Model loading took ([\d.]+ GiB)"):
        m = re.search(pat, log)
        print(f"  {pat.split('(')[0].strip()} {m.group(1) if m else 'not logged'}")
    m = re.search(r"Available KV cache memory: ([\d.]+) GiB", log)
    k = re.search(r"GPU KV cache size: ([\d,]+) tokens", log)
    if m and k:
        print(f"  KV bytes per token = {float(m.group(1)) * 2**30 / int(k.group(1).replace(',', '')):,.0f}"
              " (available KV memory / pool tokens)")
    print("  max_num_seqs / max_num_batched_tokens: not printed in the log (vLLM defaults; "
          "max_num_seqs 256 is confirmed by the running-request cap in the metrics)")

    print("\n== 2. Logged prefix-cache hit rate during each rate level (sweep server)")
    for run in (1, 2, 3):
        d = os.path.join(ROOT, f"data/results_run{run}")
        lines = open(os.path.join(d, "server_coldstart_2.log")).read().splitlines()
        year = dt.datetime.fromtimestamp(
            json.loads(open(os.path.join(d, "metrics_rate1.jsonl")).readline())["t"],
            dt.timezone.utc).year
        hits = []
        for ln in lines:
            m = re.search(r"Prefix cache hit rate: ([\d.]+)%", ln)
            t = ts(ln, year)
            if m and t:
                hits.append((t, float(m.group(1))))
        out = []
        for f in sorted(glob.glob(os.path.join(d, "metrics_rate*.jsonl")),
                        key=lambda x: float(x.split("rate")[-1][:-6])):
            rows = [json.loads(l) for l in open(f)]
            a, b = rows[0]["t"], rows[-1]["t"]
            v = [h for t, h in hits if a <= t <= b + 10]
            rate = f.split("rate")[-1][:-6]
            out.append(f"{rate}:" + (f"{min(v):.0f}-{max(v):.0f}%" if v else "n/a"))
        print(f"  run{run}: " + "  ".join(out))

    print("\n== 3. Cold start breakdown, seconds after the first timestamped log line")
    print(f"  {'log':>34} {'engine_init':>11} {'model_loaded':>12} {'engine_ready':>12} "
          f"{'api_start':>9} {'spawn_to_ready':>14} {'outside_log':>11}")
    for d in sorted(glob.glob(os.path.join(ROOT, "data/results_*run*"))):
        cs = json.load(open(os.path.join(d, "coldstart.json")))
        year = dt.datetime.fromtimestamp(
            json.loads(open(sorted(glob.glob(os.path.join(d, "metrics_rate*.jsonl")))[0]).readline())["t"],
            dt.timezone.utc).year
        for c in cs:
            p = os.path.join(d, f"server_coldstart_{c['trial']}.log")
            if not os.path.exists(p):
                continue
            t0 = marks = None
            marks = {}
            for ln in open(p):
                t = ts(ln, year)
                if t is None:
                    continue
                t0 = t0 or t
                for name, pat in (("engine_init", "Initializing a V1 LLM engine"),
                                  ("model_loaded", "Model loading took"),
                                  ("engine_ready", "init engine (profile"),
                                  ("api_start", "Starting vLLM server")):
                    if pat in ln and name not in marks:
                        marks[name] = t - t0
            api = marks.get("api_start")
            print(f"  {os.path.relpath(p, ROOT):>34} "
                  + " ".join(f"{marks.get(k, float('nan')):{w}.0f}" for k, w in
                             (("engine_init", 11), ("model_loaded", 12), ("engine_ready", 12),
                              ("api_start", 9)))
                  + f" {c['spawn_to_ready_s']:14.1f} "
                  + (f"{c['spawn_to_ready_s'] - api:11.1f}" if api is not None else f"{'n/a':>11}"))
    print("  Log timestamps have 1 s resolution. 'outside_log' = spawn_to_ready - api_start:"
          " process start and imports before the first log line, plus the time from server"
          " start to the first successful readiness poll.")


if __name__ == "__main__":
    main()
