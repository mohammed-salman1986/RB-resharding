# Plan: RB with Ethereum transaction traffic (expert spec "RB / V15.1 - Ethereum", Dec 2026)

Written before any method was run on trace traffic. Frozen (plan_freeze.json: SHA-256 of this file, of the v3 code
and of the analysis script, with a UTC time) after the pilot checks pass and before the two batches.

## Question
Do the differences between RB and the other methods in over-limit shards, throughput and cross-shard transactions
persist when the synthetic community traffic is replaced by time-ordered recorded interactions? The test counts as
done whatever the outcome, including a reversed ranking or vanishing differences.

## Fixed (not changed)
Event order, voting, trust update, attacks, evaluation, objective, constraints, training, tuning, size policy, number
of nodes and cycles. Constants checked by the existing tests: rho_t = 0.67, trust window 6 episodes (+TH methods only),
noise added after the history minimum, feasibility-aware margin, repair and balancing limits N per phase, candidate set
6x6, search up to 2N with the top 40 pairs, IST cost 1, CST cost 1.5 in each shard involved. The synthetic path is the
default (traffic_source = "synthetic") and reproduces the stored v2 runs exactly (reference_check.md, 42/42 runs).

## Source and sample
Kondor, Bulatovic, Steger, Ethereum Transaction Network, Zenodo 4543269 (CC BY 4.0), edges_ts_*.dat.gz
(addr_id1, addr_id2, timestamp, block_num, block_ix). Files used and their MD5/SHA-256: eth_files.csv; cleaning counts
per window: cleaning.csv. Rows are sorted by (block_num, block_ix); missing addresses and self transfers are removed
and counted; repeated contacts are kept; a row is dropped as a duplicate only if all five fields repeat an earlier row
of the same (block_num, block_ix) event.

Time bounds (segments.json, fixed before exploration): last whole day 2020-02-01 UTC. 45 consecutive, non-overlapping
segments of 14 windows (1 selection window + 13 traffic windows). The first 5 (from 2018-05-13) are the exploration
period (development seeds 10-14); then seeds 100-119 (batch 1) and 200-219 (batch 2) in time order.
One segment per seed, shared by all methods and cases of that seed.

Addresses: in the selection window, rank by incoming + outgoing transfers, ties by address id; take the first N
(50, 100, 200 from the same ranking); keep them for the whole run; map to simulator nodes by a fixed random permutation
drawn from its own stream ([seed, 4543269, N]), independent of node numbers and of attacker status.

Window length: chosen on the exploration period only, from coverage, before any method is run on trace traffic.
Start with 1 day. Accept the shortest length in {1, 2, 3} days for which, at every N, the mean number of idle nodes per
window is at most 10% of N and no window has zero volume. Report the share of transfers with both ends in the sample,
idle nodes, link density and the share of the most active address. Weak periods are never removed after results.

## Exploration result and the connected-sample sensitivity (added before freezing, before any batch run)
With 1-day windows the top-N selection leaves on average 63% / 61% / 57% of the nodes idle (N = 50 / 100 / 200;
exploration.md); 2-, 3- and 7-day windows gave the same 41-59%. The most active addresses trade mostly with addresses
outside the sample, so the window rule above cannot be met by any tested length. Decision: keep 1 day (shortest
tested) and the spec's top-N selection as the main test, report the idle share as a limitation, and add a
pre-specified sensitivity sample "connected": from the top 10N active addresses of the selection window, repeatedly
remove the address with the fewest transfers to the remaining pool (ties: less active first) until N remain
(hdshard_v3/trace.select_connected; idle 47% / 42% / 36%, exploration_conn.md), with its own calibration factor.
The author was asked whether the connected sample should instead be the main test; the main/sensitivity labels follow
his answer, the analysis is identical for both.

## Traffic model
A = directed record counts in the half-open window [t0, t1) between selected addresses (counts, not ether value);
B = A + A^T, zero diagonal. Calibrated (main): mean = scale x B (+12 between attacker pairs where the v2 rule adds spam),
then the v2 order: normal draw with cv 0.3, clip at 0, upper triangle mirrored. No synthetic base traffic and no
community drift on top. All transactions between attacker pairs stay invalid; attackers are not revealed.
scale = mean synthetic base volume / mean trace volume (upper-triangle sum, before the attack, same definition),
synthetic from separate streams (seeds 9000-9009, spam off), trace from the exploration segments. The synthetic volume
depends on N and on the shard count D (share of same-community pairs), so one fixed factor per size configuration
(50/4, 100/4, 100/8, 200/8) is used: a documented refinement of "one factor per N". If a trace volume is zero the
calibration stops. Sensitivity (raw2): phi = B + 12 for attacker pairs, no draw, no scaling (this also changes the
variance); batch-2 seeds, the six non-learning methods.

Timing: decision t reads only the completed previous window (window t); it is evaluated on window t+1. 12 decisions
(0-11); decision 0 is excluded from performance and kept in the feasibility count. Initialisation as in v2
(3 warm-up trust episodes plus one update).

## Runs
Connected-sample sensitivity (conn2): batch-2 seeds and methods, 9 cases (1,440 runs); conn1 (batch 1) only if the
connected sample becomes the main test.
Pilot: development seeds 10-14, cases 3, 6, 9, RB, Hybrid, Random (45 runs) - checks only, not reported as results.
Batch 1: seeds 100-119, 17 methods (RB, 15 competitors and Random; with and without trust history as in the original
lists), 9 cases: 3,060 runs. Batch 2: seeds 200-219, RB, Hybrid, Trust-based, TBSD-GA+TH, SDE+TH, HD-Shard-Full,
PN-DQN-Full, Random, 9 cases: 1,440 runs. The batches are never pooled. Synthetic results: the stored v2 records of
the same case, seed and method (verified reproducible). Failed runs are re-run with the same key; failures are logged.
Re-used seeds are not evidence of independence from the earlier study.

## Analysis (analyze_eth.py)
Unit: run mean over decisions 1-11. Throughput / Random of the same source, case and seed (undefined if Random is 0,
counted). Within each source: RB - method, exact two-sided paired Wilcoxon, Holm over methods per (metric, case,
batch), paired bootstrap 95% CI (20,000, seed 20261217) and a moving-block bootstrap CI (blocks of 4 adjacent segments).
Change between sources: (RB - m)_trace - (RB - m)_synthetic per seed, separate Holm family. Run-level breach indicator:
Wilson CI, exact McNemar (orientation). Lag-1 correlation of consecutive segments is reported; if it is large the
block CI is the one to read. Reported: over-limit share, runs with at least one breach, CST, moved nodes, decision and
training time, damage measures, infeasible decisions, model throughput before normalisation and the load volume
(not transactions per second). A difference in significance between sources is not read as a change of ranking.

## Claim
The supported claim concerns the effect of Ethereum interaction patterns inside the simulator. The addresses are not
verified validators or IoT devices; trust, collusion, voting and network latency are not measured on a real network.
Case 9 (30 attackers, near-equal sizes, capacity 28) exceeds the limit by construction and is not a code error.
