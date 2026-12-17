"""Items 05b/07 analysis: DRL baselines on the confirmation seeds 200-219, original vs forced triggering.
RB and Random come from the stored v2 confirmation runs (results_v2/raw/stage9_confirm.jsonl), same seeds and settings
(sim3 reproduces v2 exactly, tests_v3).   python3 revision/07_budget/analyze_drl_confirm.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np                                                    # noqa: E402
from common_analysis import load, per_run, compare_md, boot, pfmt           # noqa: E402
from hdshard_v3.stats import wilcoxon_exact                           # noqa: E402

TAGS = {"50/4 h=10": dict(N=50, D=4, h=10), "100/4 h=20": dict(N=100, D=4, h=20), "200/8 h=40": dict(N=200, D=8, h=40),
        "100/8 h=20": dict(N=100, D=8, h=20), "sigma=0.05": dict(N=100, D=8, h=20, trust_noise=0.05),
        "sigma=0.10": dict(N=100, D=8, h=20, trust_noise=0.10), "on-off 2": dict(N=100, D=8, h=20, onoff_period=2),
        "on-off 8": dict(N=100, D=8, h=20, onoff_period=8), "30%": dict(N=100, D=8, h=30)}


def tag_of(kw):
    for t, k in TAGS.items():
        if all(kw.get(a) == b for a, b in k.items()) and all(kw.get(a) in (None, 0, 0.0) for a in ("trust_noise", "onoff_period") if a not in k):
            return t


R, bad = load(os.path.join(HERE, "drl_confirm.jsonl"))
M = {}
for l in open(os.path.join(ROOT, "results_v2", "raw", "stage9_confirm.jsonl")):
    r = json.loads(l)
    if r["agent"] in ("Trust-Safe-CST-RB+TH", "Random"):
        t = tag_of(r["kw"])
        for mode in ("orig", "forced"):
            M.setdefault(f"{t} {mode}", {}).setdefault(r["agent"], {})[r["kw"]["seed"]] = per_run(r)
for r in R:
    M.setdefault(r["tag"], {}).setdefault(r["agent"], {})[r["seed"]] = per_run(r)
for tag, d in M.items():
    for a, ss in d.items():
        for s, v in ss.items():
            v["thr_rel"] = v["thr"] / d["Random"][s]["thr"]
md = compare_md(M, "Trust-Safe-CST-RB+TH", "Items 05b/07 — adapted DRL baselines on the confirmation seeds 200-219",
                os.path.join(HERE, "out_drl_confirm"), order=["Trust-Safe-CST-RB+TH", "TbDd-PPO+TH", "SmartChain-PPO+TH", "HydraChain-MAPPO+TH"])
out = ["", "## Forced (train and reshard every cycle) minus original (risk-triggered), paired by seed", "",
       "| setting | method | activations orig / forced | Δ thr / Random [95% CI] (p) | Δ over-limit pp [95% CI] (p) | train CPU s per run orig / forced |",
       "|---|---|---|---|---|---|"]
for t in TAGS:
    for a in ["TbDd-PPO+TH", "SmartChain-PPO+TH", "HydraChain-MAPPO+TH"]:
        o, f = M.get(f"{t} orig", {}).get(a), M.get(f"{t} forced", {}).get(a)
        if not o or not f:
            continue
        s = sorted(set(o) & set(f))
        cells = []
        for k, p in (("thr_rel", 3), ("over", 2)):
            x = np.array([f[i][k] for i in s]); y = np.array([o[i][k] for i in s])
            mu, lo, hi = boot(x - y)
            cells.append(f"{mu:+.{p}f} [{lo:+.{p}f}, {hi:+.{p}f}] ({pfmt(wilcoxon_exact(x, y)[1])})")
        out.append(f"| {t} | {a} | {sum(o[i]['act'] for i in s)} / {sum(f[i]['act'] for i in s)} | {cells[0]} | {cells[1]} | "
                   f"{np.mean([o[i]['train_cpu'] for i in s]):.1f} / {np.mean([f[i]['train_cpu'] for i in s]):.1f} |")
out.append("\np: exact Wilcoxon, uncorrected (descriptive).")
open(os.path.join(HERE, "out_drl_confirm.md"), "a").write("\n".join(out) + "\n")
print("\n".join(md + out))
