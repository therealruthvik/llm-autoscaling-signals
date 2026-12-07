# REV-11 non-simulated test: pre-registered prediction (written 2026-12-07T18:36Z, before any kind trial)

Window: Azure conversation trace 2024-05-13, 04:00-04:30 UTC, thinned to peak 20 req/s
(sim/trace.py TROUGH30; arrival files data/traces/azure2024/trough30/seed{1000,1001}).
Chosen by a simulated screen of 30- and 60-minute windows starting at 02:00-05:00 UTC.

Planned kind campaign: runs/trough30_kind_v1, policies ingress, running (target 50),
running-30, static-2; seeds 1000 and 1001 (2 trials each, 8 trials); 60 s scale-down window,
max 8 replicas, emulator startup 73 s.

SIMULATED prediction (sim/results/trough30_v1.csv, seeds 1000/1001):
- running (target 50): attainment 0.746-0.769, 40-49 replica changes, 9,299-10,304 pod-seconds
- running-30: 0.948-0.968, 14-24 changes, 6,141-7,898 pod-seconds
- ingress: 0.953-0.956, 2 changes, 3,633 pod-seconds
- static-2: 1.000, 3,660 pod-seconds

The claim under test: at a target set at 80% of capacity (running 50), running-request
scaling undershoots and oscillates on slowly varying trace load, and attains clearly less
than ingress and static-2; a lower target (30) removes most of the attainment gap at higher
cost. Falsified on kind if running-50 attains within 0.05 of ingress, or if running-30 does
not improve on running-50 by more than the seed-to-seed spread.
