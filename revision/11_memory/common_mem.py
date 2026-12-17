"""Shared definitions of the memory experiments (exploration and confirmation)."""
from hdshard_v3.grid import FIELDS as _F

FIELDS = _F + ["mem_alpha_mean", "mem_extra_susp", "susp_S", "false_pos_S", "missed_S",
               "hon_spell_end_n", "hon_spell_end_sum", "hon_spell_open_n", "hon_spell_open_sum"]
MEM = {"orig": None, "fixed": {"mode": "fixed"}, "adaptive": {"mode": "adaptive"}}
RB, HY = "Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH"
# one factor changed per condition relative to its reference (B for the on-off family, base otherwise)
CONDITIONS = {
    "B_p8":      dict(onoff_period=8, cycles=45),
    "P2":        dict(onoff_period=2, cycles=45),
    "P4":        dict(onoff_period=4, cycles=45),
    "P16":       dict(onoff_period=16, cycles=77),
    "Q_p8_nospam_quiet": dict(onoff_period=8, cycles=45, extra=dict(spam_off=True)),
    "base":      dict(cycles=45),
    "sigma0.05": dict(trust_noise=0.05, cycles=45),
    "sigma0.10": dict(trust_noise=0.10, cycles=45),
    "h30":       dict(h=30, cycles=45),
    "beta_B_p8": dict(onoff_period=8, cycles=45, extra=dict(trust_model="beta")),
}


def job(cond, seed, agent, mem):
    kw = dict(N=100, D=8, h=20, seed=seed)
    c = dict(CONDITIONS[cond])
    extra = dict(c.pop("extra", {}))
    kw.update(c)
    if MEM[mem]:
        extra["trust_memory"] = MEM[mem]
    if extra:
        kw["extra"] = extra
    return (f"{cond} {mem}", kw, agent)
