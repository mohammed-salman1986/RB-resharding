# HD-Shard vs TbDd — trust-aware IoT blockchain sharding with hyperdimensional RL

> Paper reproduction (RB, code v2-audited): see REPRODUCE.md and CHANGELOG.md. Paper data are in results_v2/; results_v1/ is the archived v1 data. The table below describes the earlier HD-Shard study.

Simulation code for comparing **HD-Shard** (a QHD-based hyperdimensional
Q-learning agent with per-node decisions and robust FedHDC inside the committee)
against **TbDd** (Zhang et al., *Computer Networks* 244 (2024) 110343, DQN/PPO
agent whose action is a complete node-to-shard allocation).

TbDd released no code, so its environment and agents are re-implemented from
the paper. HD-Shard uses TbDd's trust tables and reward **unchanged**; the
agent is the only difference.

## Requirements

Python ≥ 3.8 and `numpy`. `matplotlib` only for `analyze.py`.
No PyTorch: the neural baselines use a small numpy MLP (`hdshard/nn.py`) so that
every agent runs unchanged on a Raspberry Pi or another edge device.

## Layout

| File | Content |
|---|---|
| `hdshard/config.py` | every constant, tagged [TbDd] (from the paper) or [ours] (unpublished in TbDd, chosen by us) |
| `hdshard/env.py` | transactions, voting & collusion (eqs. 2-6), BVT→LTT→GTT trust (eqs. 7-12), risk evaluator (Alg. 1), TbDd reward (eqs. 15-21), ground-truth metrics |
| `hdshard/agents/tbdd.py` | TbDd-DQN (D^N Q outputs, as in the paper) and TbDd-PPO (multi-discrete policy) |
| `hdshard/agents/pernode.py` | HD-Shard (QHD) and PN-DQN (same per-node decomposition, MLP instead of HDC) |
| `hdshard/agents/heuristics.py` | Random (Elastico), Community, Trust-based (TBSD), Greedy-R (hill-climbing on R) |
| `hdshard/fed.py` | FedHDC in the committee: mean vs robust aggregation; sign-flip / noise / collusion attacks |
| `hdshard/sim.py` | cycle loop: trust episode → trigger → reshard → evaluate on the next cycle's traffic |
| `run_experiments.py` | all stages; one JSON line per run in `results/` (resumable) |
| `analyze.py` | tables (`results/summary.md`) and figures (`figures/`) |
| `energy.py` | **estimated** Pi 4 / Pi 5 energy per resharding (host CPU time × published slowdown × published board power) → `results/energy_estimate.md` |
| `robustness.py` | HDC-specific tests vs PN-DQN: bit flips (int8 / float32) and input noise at deployment, sample efficiency |
| `measure_pi.py` | **real** time/energy on a Pi: Pi 5 PMIC, INA219, or a USB meter → `results/pi_measurements.jsonl` |

## Running

```bash
python run_experiments.py --stage all --procs 4
python analyze.py
python energy.py              # analytical energy estimate (no Pi needed)
python robustness.py --exp faults && python robustness.py --exp budget
# on a Raspberry Pi:
python measure_pi.py --power pmic          # Pi 5 (built-in power monitor)
python measure_pi.py --power ina219        # any Pi + INA219 sensor
python measure_pi.py --power none --skip TbDd-DQN   # time only (1-2 GB boards)
```

Agent names ending in `+TH` use **trust history**: the committee passes
min(G) over the last `trust_window` (=6) GTT episodes instead of the current G.
This is the defence against on-off attackers, who behave honestly every other
episode to restore their trust.

## Deviations from the TbDd paper (all forced by missing details)

1. Reward constants E_a, E_b, λ_a, λ_b, λ_c are unpublished: we use 1, 2, 2, 2, 3.
   "Balanced" = max−min shard size ≤ max(2, 0.1·N/D).
2. Eq. 1 min-max normalisation of global trust flagged ~50% of honest nodes as
   high-risk when h = 0 (raw cosine scores differ only in the 3rd decimal). We use a
   median/MAD z-score squashed by a logistic, smoothed across episodes.
3. Eq. 9 (indirect feedback) is simplified; LTT row i holds node i's own scoring of
   every j so the cosine step compares scoring behaviour, as the text describes.
4. Algorithm 1 compares |h_x|/N_x with f_intra; we compare the count |h_x| with f_intra.
5. Transactions: two latent communities per shard count, normal tx counts
   (mean 10 intra-community, 2 otherwise, CV 0.3), +12 spam between dishonest pairs
   (TbDd's "positive noise"), 10% community drift per cycle.
6. Throughput model (TbDd gives none): an IST costs 1 unit, a CST 1.5 units in each of
   its two shards; shards run in parallel, so makespan = most loaded shard; corrupted
   shards commit nothing, spam between dishonest nodes is not counted.
7. All learning agents get the same interaction budget: `epochs` × N decisions per
   resharding cycle, one update every 4 decisions, warm-started across cycles.
8. TbDd-PPO uses a factorised (per-node categorical) policy over the same D^N space.

## Honest caveats

* All numbers come from our re-implementation, not TbDd's code; absolute values
  (e.g. TbDd's "+10% over random") are not expected to match.
* Timing is CPU/numpy single-thread; TbDd used PyTorch on 2×Xeon + GPU.
* Raspberry Pi energy in `energy_estimate.md` is a model, not a measurement
  (no Pi was available); `measure_pi.py` replaces it with real numbers.
* Greedy-R is included because TbDd's reward can be evaluated directly; a reviewer
  will ask whether RL beats simple local search on it.
