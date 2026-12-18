# Item 11b — GNN-OSS sensitivity (expert's item-11 revision, page 3, point 3). Written before running.

Purpose: check whether the GNN-OSS conclusion of item 11 depends on the hyper-parameters that the paper does not state.
Not part of the item-11 confirmatory result; separate development seeds 1300-1319 (never used before).

Reference configuration (= item 11): dim 16, lambda (repulsion) 1, eta 1, mu (anti-collapse) 1, 100 Adam steps per
decision (lr 0.01), features = trust + volume + per-shard shares, 4N sampled suspect pairs per step.
One factor at a time:
- training budget (steps per decision): 30, 300
- repulsion coefficient lambda: 0.1, 10, 100
- anti-collapse term mu: 0 (none), 0.1, 10
Settings: 100/8 h=20 (paper's main setting) and 50/4 h=10; 12 cycles, cycles 1-11; plus RB and Random for reference.
Logged: accepted non-edge suspect pairs per step (of the 4N draws), number of suspects.
Analysis: mean throughput / Random and over-limit % per variant with seed-bootstrap 95% CI; paired difference variant -
reference (exact Wilcoxon, Holm over the 8 variants per setting x metric); RB vs best variant.
Decision rule stated in advance: the item-11 conclusion on GNN-OSS is called robust if no variant reaches RB's mean
throughput or RB's over-limit rate in either setting.

## Addendum (after the first analysis, same day)
The log showed 0 accepted non-edge suspect pairs of the 4N draws in every decision: the simulator's transaction graph is
complete (every pair of nodes exchanges at least one transaction; density 1.000 at 100/8 and 50/4), so GNN-OSS's sampled
negative-pair term (eq. 9-10) is empty by construction and the repulsion works only through the edge term (eq. 8).
Exploratory addition, same seeds and settings: graph sparsified to each node's k strongest edges (k = 5, 10, symmetrised),
which makes non-edge suspect pairs exist. Reported separately as exploratory; the pre-stated robustness rule is applied to it too.
