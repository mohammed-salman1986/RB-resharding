"""All simulation constants in one place.

Values marked [TbDd] come from Table 2 / Section 5 of Zhang et al., Computer
Networks 244 (2024) 110343. Values marked [ours] are not published by TbDd and
were chosen by us; they are logged with every run so results are reproducible.
"""
from __future__ import annotations

import dataclasses
import json
from dataclasses import dataclass, field


@dataclass
class Config:
    # ---- network size -------------------------------------------------
    N: int = 16                 # nodes [TbDd main setting]
    D: int = 2                  # shards [TbDd]
    h: int = 4                  # dishonest nodes [TbDd]
    cycles: int = 20            # resharding cycles ("days") simulated [ours]

    # ---- voting / attack model (TbDd Sec. 3.3) -------------------------
    F: float = 0.20             # vote loss probability [TbDd]
    tau: float = 0.10           # hide-if-fraction-below threshold [TbDd]
    kappa: float = 0.5          # prob. a colluder votes against an honest leader [ours]
    p_bad_block: float = 0.3    # prob. a colluding leader's block is invalid [ours]
    w_G: float = 0.3            # weight of proposer trust in honest vote (eq.5) [ours]
    w_U: float = 0.7            # weight of block verification in honest vote [ours]
    rounds: int = 3             # times each node leads per episode (>=1) [ours]
    trust_window: int = 6       # [ours] '+TH' agents use min trust over the last W episodes (trust history)
    trust_noise: float = 0.0    # [expert review v2] std of Gaussian error added to the trust the committee sees
    onoff_period: int = 0       # >0: dishonest nodes behave honestly every other period (on-off attack)

    # ---- trust tables (TbDd Sec. 4.1) ----------------------------------
    gamma_tr: float = 0.9       # discount in indirect feedback [TbDd]
    alpha: float = 0.3          # indirect feedback weight [ours]
    beta: float = 0.5           # direct feedback weight [ours]
    mu: float = 0.2             # previous global trust weight [ours]  (alpha+beta+mu=1)
    warmup_episodes: int = 3    # trust episodes before the first resharding [ours]
    legacy_v1: bool = False     # True = code before the Dec 7 audit fixes (shared env RNG, _balance loss bug); only to reproduce results_v1/
    trust_ema: float = 0.5      # smoothing of normalised global trust across episodes [ours]
    rho_t: float = 0.67         # high-risk trust threshold [TbDd]
    rho_cr: float = 0.40        # CST-ratio trigger threshold [TbDd]
    N_min: int = 4              # min nodes per shard [TbDd]

    # ---- transactions [ours; TbDd only says "normal distribution"] -----
    tx_intra_mean: float = 10.0  # mean tx between two nodes of the same latent community
    tx_inter_mean: float = 2.0   # mean tx between nodes of different communities
    tx_cv: float = 0.3           # coefficient of variation of the normal draw
    tx_spam_mean: float = 12.0   # positive noise added between dishonest pairs [TbDd: "positive noise"]
    drift: float = 0.10          # fraction of nodes changing community each cycle
    cst_cost: float = 1.5        # cost units a CST consumes in EACH of its two shards (IST costs 1)

    # ---- reward constants (TbDd eq.15-21; values unpublished) [ours] ----
    E_a: float = 1.0
    E_b: float = 2.0
    lam_a: float = 2.0
    lam_b: float = 2.0
    lam_c: float = 3.0
    balance_tol: float = 0.10    # "balanced" if max-min shard size <= max(2, tol*N/D)
    infeasible_penalty: float = -6.0  # reward of an allocation violating N_min

    # ---- learning budget (same for every learning agent) ---------------
    epochs: int = 30            # virtual-resharding epochs per cycle [TbDd: 30-100]
    steps_per_epoch: int = 0    # 0 -> N decisions per epoch (equal interaction budget)

    # ---- HD-Shard / QHD -------------------------------------------------
    hd_dim: int = 2048
    hd_lr: float = 0.3
    hd_bw: float = 3.0          # std of the random projection (kernel bandwidth)
    rl_gamma: float = 0.3
    eps_start: float = 0.5
    eps_end: float = 0.05
    committee: int = 5          # members training in parallel (FedHDC)
    fed_rounds: int = 3
    aggregator: str = "robust"  # "mean" | "robust"
    malicious_members: int = 0
    attack: str = "none"        # "none" | "signflip" | "noise" | "collude"
    attack_boost: float = 5.0

    # ---- neural baselines -------------------------------------------------
    nn_hidden: int = 256
    nn_lr: float = 1e-3
    train_freq: int = 4          # one gradient/HD update every k decisions (all learners)
    batch: int = 32

    seed: int = 0
    extra: dict = field(default_factory=dict)

    @property
    def T(self) -> int:
        return self.steps_per_epoch or self.N

    def replace(self, **kw) -> "Config":
        return dataclasses.replace(self, **kw)

    def to_json(self) -> str:
        return json.dumps(dataclasses.asdict(self), sort_keys=True)
