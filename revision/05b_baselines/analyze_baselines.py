"""Item 05b analysis (closest baselines + TbDd penalty).   python3 revision/05b_baselines/analyze_baselines.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np                                                    # noqa: E402
from common_analysis import load, table, compare_md                  # noqa: E402

order = ["Trust-Safe-CST-RB+TH", "Trust-Safe-CST+TH", "NCSA-NP-a+TH", "NCSA-NP-a-Shield+TH", "MeanTrust-Bal+TH",
         "SDE+TH", "TBSD-GA+TH", "Trust-based"]
if os.path.exists(os.path.join(HERE, "baselines.jsonl")):
    R, bad = load(os.path.join(HERE, "baselines.jsonl"))
    md = compare_md(table(R), "Trust-Safe-CST-RB+TH", "Item 05b — closest incremental baselines (seeds 700-739, cycles 1-11)",
                    os.path.join(HERE, "out_baselines"), order=order)
    print("\n".join(md[:30]))
if os.path.exists(os.path.join(HERE, "tbdd_penalty.jsonl")):
    R, bad = load(os.path.join(HERE, "tbdd_penalty.jsonl"))
    M = table(R)
    md = compare_md(M, "TbDd-PPO+TH", "Item 05b — TbDd binary vs graded security penalty, with and without spam (seeds 750-769)",
                    os.path.join(HERE, "out_tbdd_penalty"), order=["TbDd-PPO+TH", "TbDd-PPO-graded+TH", "Trust-Safe-CST-RB+TH"],
                    metrics=(("thr_rel", "thr / Random", 3), ("over", "over-limit %", 2), ("maxatt", "max attackers / shard", 2)))
    out = ["", "## Over-limit shard-cycles in which the detected attackers alone exceed f (TP_k = H_k − FP_k > f_k)", "",
           "| group | method | over-limit shard-cycles | detected alone exceed f | all attackers detected (FN_k = 0) |", "|---|---|---|---|---|"]
    for g in sorted({r["tag"] for r in R}):
        for a in ["TbDd-PPO+TH", "TbDd-PPO-graded+TH", "Trust-Safe-CST-RB+TH"]:
            ov = tp = full = 0
            for r in R:
                if r["tag"] != g or r["agent"] != a:
                    continue
                for y in r["rows"][1:]:
                    H, A, FP, FN, f = (np.array(y[f"shard_{k}"]) for k in ("H", "A", "FP", "FN", "f"))
                    o = A > f
                    ov += int(o.sum()); tp += int((o & (H - FP > f)).sum()); full += int((o & (FN == 0)).sum())
            out.append(f"| {g} | {a} | {ov} | {tp} | {full} |")
    open(os.path.join(HERE, "out_tbdd_penalty.md"), "a").write("\n".join(out) + "\n")
    print("\n".join(md + out))
