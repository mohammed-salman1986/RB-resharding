# Item 11c — diagnostic: does HMMShard lose because its single-node moves change shard sizes? (plan, frozen before the runs)

Source: the expert's second review of item 11 (RB_Item11_Second_Review_AR, 18 Dec 2026), new experiment, priority 2.
Diagnostic only: reported in an appendix, separate from the 162 approved item-11 comparisons; it does not replace
HMMShard+TH in any main comparison.

## 1. Versions

- HMMShard+TH: the item-11 re-implementation, unchanged (hdshard_v3/baselines2026.py).
- HMMShard-swap+TH (hdshard_v3/baselines2026_diag.py): identical ranking (entropy-weight TOPSIS on trust and
  cross-shard share), identical candidate list (bottom 30% by closeness, ascending), identical target-shard score;
  each single move is replaced by a pairwise swap.
- Swap-partner rule (fixed here, before implementation): candidate i in shard k, target j; the partner p is the node
  of shard j not yet moved in this decision (as candidate or partner) with the largest traffic gain of moving to k,
  g_p = T[p,k] - T[p,j] (T = traffic of each node with each shard, updated after every swap). Ties: higher TOPSIS
  closeness C_p, then smaller node id. A candidate already moved as a partner is skipped; no eligible partner ->
  the candidate stays and is counted as skipped. The minimum-size rule of HMMShard is kept unchanged.
- Size check: after every swap the shard sizes must equal the sizes before the decision (assertion in the code; a
  violation would fail the run). Because the shared initial allocation is random_balanced (the same sizes RB starts
  from), the swap version keeps those sizes for the whole run.
- References: RB (Trust-Safe-CST-RB+TH) and Random (throughput normaliser).

## 2. Design

| item | value |
|---|---|
| settings | the 9 paper settings of item 11 (50/4, 100/4, 200/8, 100/8, sigma 0.05, sigma 0.10, on-off 2, on-off 8, 30%) |
| seeds | 1400-1439 (new, unused; shared by all four methods: same traffic, initial trust, attackers, initial allocation) |
| runs | 4 methods x 9 settings x 40 seeds = 1,440 |
| cycles | 12; performance over cycles 1-11, run mean per seed = unit of analysis |
| logging | diag mode: per-shard sizes n_k and Byzantine tolerance f(n_k) after each decision |

## 3. Measures

Size gap (max - min shard size), Byzantine capacity sum_k f(n_k) (f(n) = floor((n-1)/3)), moved %, throughput /
Random, over-limit %, max attackers per shard; swaps and skipped candidates per decision (swap version).

## 4. Statistics (pre-specified)

Per setting x metric a Holm family of 3 paired comparisons: HMMShard-swap+TH vs HMMShard+TH (the diagnostic
contrast), RB vs HMMShard-swap+TH, RB vs HMMShard+TH. Exact two-sided Wilcoxon signed-rank on the seed means, paired
bootstrap 95% CI (20,000 resamples, seed 20261217). Metrics tested: throughput / Random, over-limit %, moved %;
size gap and capacity are descriptive. Non-significance is not read as equivalence.

## 5. Reading rule (fixed now)

If HMMShard-swap+TH closes most of the gap to RB (throughput and over-limit), the size change is the main cause of
HMMShard's loss. If the swap version stays significantly below RB, the loss is not explained by size changes alone.

## 6. Failures and changes

Every failed run stays in the JSONL with its error and is listed; changes after the freeze go to CHANGES_AFTER_FREEZE.md.

Commands (repository root): `python3 revision/11c_hmm_sizes/run_hmm_sizes.py` then `python3 revision/11c_hmm_sizes/analyze_hmm_sizes.py`.
