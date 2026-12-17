"""Item 07: training budget actually spent by every learner in the v2 paper runs (no new runs).
   python3 revision/07_budget/budget_table.py
Per method and setting (stage6_final / stage7_drl / stage9_confirm, scored cycles 1-11, cycle 0 separately):
activations (triggered cycles), nominal interactions per activation, interactions actually spent, training CPU
seconds, decision (inference) time. Nominal budget per activation: epochs (30) x N node decisions; HydraChain:
max(4, round(30 N / NG)) episodes x NG subgraph decisions, NG = min(30, max(2D, N // 2))."""
import csv, json, os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
import numpy as np

LEARN = ["HD-Shard-Full+TH", "PN-DQN-Full+TH", "TbDd-PPO", "TbDd-PPO+TH", "SmartChain-PPO+TH", "HydraChain-MAPPO+TH"]


def nominal(agent, kw):
    N, D = kw["N"], kw["D"]
    if agent.startswith("HydraChain"):
        ng = min(30, max(2 * D, N // 2))
        return max(4, round(30 * N / ng)) * ng
    return 30 * N


def setting(kw):
    s = f"{kw['N']}/{kw['D']} h={kw.get('h')}"
    for k, lab in (("trust_noise", "sigma"), ("onoff_period", "on-off")):
        if kw.get(k):
            s += f" {lab}={kw[k]}"
    return s


def main():
    A = defaultdict(lambda: defaultdict(list))
    for st in ["stage6_final", "stage7_drl", "stage9_confirm", "stage7_smart200", "stage8_budget"]:
        fn = os.path.join(ROOT, "results_v2", "raw", f"{st}.jsonl")
        for l in open(fn):
            r = json.loads(l)
            if r["agent"] not in LEARN:
                continue
            kw = r["kw"]
            mult = kw.get("epochs", 30) / 30 if st == "stage8_budget" else 1
            g = A[(st, r["agent"], setting(kw) + (f" x{kw.get('epochs', 30) // 30}" if st == "stage8_budget" else ""))]
            rows = r["rows"]
            sc = rows[1:]
            act = sum(x["triggered"] for x in sc)
            nom = nominal(r["agent"], kw) * mult
            g["act"].append(act)
            g["inter"].append(act * nom)
            g["nom"].append(nom)
            g["cpu"].append(sum(x["train_cpu_s"] for x in sc))
            g["cpu0"].append(rows[0]["train_cpu_s"])
            g["inf"].append(np.mean([x["infer_s"] for x in sc if x["triggered"]]) if act else np.nan)
            g["seed"].append(kw["seed"])
    out = [["stage", "method", "setting", "runs", "eval_cycles", "activations", "activation_pct", "runs_with_skips",
            "nominal_per_activation", "interactions_mean_per_run", "interactions_min", "interactions_max",
            "train_cpu_s_per_run_1to11", "train_cpu_s_cycle0", "decision_s_mean"]]
    for (st, a, s), g in sorted(A.items()):
        n = len(g["act"])
        out.append([st, a, s, n, 11 * n, sum(g["act"]), round(100 * sum(g["act"]) / (11 * n), 1),
                    sum(x < 11 for x in g["act"]), g["nom"][0], round(np.mean(g["inter"])), min(g["inter"]), max(g["inter"]),
                    round(np.mean(g["cpu"]), 2), round(np.mean(g["cpu0"]), 2), round(float(np.nanmean(g["inf"])), 4)])
    with open(os.path.join(HERE, "training_budget.csv"), "w", newline="") as fh:
        csv.writer(fh).writerows(out)
    md = ["# Item 07 — training budget actually spent (v2 paper runs, cycles 1-11; cycle 0 reported separately)", "",
          "Training runs only when the risk evaluator triggers a resharding. Nominal budget per activation: 30 epochs × N node "
          "decisions (HydraChain: episodes × NG subgraph decisions with the same total). Interactions = activations × nominal.", "",
          "| stage | method | setting | runs | activations / eval cycles | runs with skipped cycles | nominal / activation | "
          "interactions per run (mean, min–max) | train CPU s per run (1-11) | train CPU s at cycle 0 | decision s |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in out[1:]:
        md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[5]}/{r[4]} ({r[6]}%) | {r[7]} | {r[8]:,} | {r[9]:,} ({r[10]:,}–{r[11]:,}) "
                  f"| {r[12]} | {r[13]} | {r[14]} |")
    open(os.path.join(HERE, "training_budget.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
