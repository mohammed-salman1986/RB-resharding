"""Turn results/*.jsonl into tables (results/summary.md, CSVs) and figures (figures/*.png).

    python analyze.py
"""
from __future__ import annotations

import json
import os
from collections import defaultdict

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
RES, FIG = os.path.join(ROOT, "results"), os.path.join(ROOT, "figures")

# fixed colour per agent family (colour follows the entity, never its rank)
BLUE, ORANGE, AQUA, GRAY, DARK = "#257de0", "#f47230", "#00b894", "#9a9a9a", "#191919"
COLOR = {"Random": GRAY, "Trust-based": GRAY, "Community": GRAY, "Greedy-R": "#666666",
         "TbDd-DQN": BLUE, "TbDd-PPO": BLUE, "PN-DQN": AQUA, "HD-Shard": ORANGE, "HD-Shard-Fed": ORANGE,
         "SmartChain-PPO": "#7b4fd6", "SmartChain-PPO-R": "#7b4fd6", "HydraChain-MAPPO": "#c0398a"}
HATCH = {"TbDd-DQN": "", "TbDd-PPO": "////", "HD-Shard": "", "HD-Shard-Fed": "////",
         "SmartChain-PPO": "", "SmartChain-PPO-R": "////", "HydraChain-MAPPO": ""}
# "+TH" = same agent fed the trust-history (min over last W episodes) trust: same colour, cross-hatched
for _a in list(COLOR):
    COLOR[_a + "+TH"] = COLOR[_a]
    HATCH[_a + "+TH"] = "xxxx"
ORDER = ["Random", "Trust-based", "Community", "Greedy-R", "TbDd-DQN", "TbDd-PPO", "SmartChain-PPO",
         "SmartChain-PPO-R", "HydraChain-MAPPO", "PN-DQN", "HD-Shard", "HD-Shard-Fed"]
NEWBASE = ("SmartChain-PPO", "SmartChain-PPO-R", "HydraChain-MAPPO")

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "axes.edgecolor": "#888888", "figure.dpi": 150,
                     "savefig.bbox": "tight"})


def load(stage):
    p = os.path.join(RES, f"{stage}.jsonl")
    if not os.path.exists(p):
        return []
    with open(p) as f:
        rows = [json.loads(l) for l in f if l.strip()]
    seen, out = set(), []
    for r in rows:                      # a job may be logged twice if two runners overlapped
        if r["key"] not in seen:
            seen.add(r["key"])
            out.append(r)
    return out


def run_metrics(r, skip_first=True):
    rows = r["rows"][1:] if skip_first and len(r["rows"]) > 1 else r["rows"]
    trig = [x for x in r["rows"] if x["triggered"]]
    m = {k: float(np.mean([x[k] for x in rows])) for k in
         ("throughput", "cst_ratio", "corrupted_frac", "reward", "moved")}
    m["any_corrupted"] = float(np.mean([x["any_corrupted"] for x in rows]))
    m["train_s"] = float(np.mean([x["train_s"] for x in trig])) if trig else 0.0
    m["train_cpu_s"] = float(np.mean([x["train_cpu_s"] for x in trig])) if trig else 0.0
    m["infer_ms"] = 1000 * float(np.mean([x["infer_s"] for x in trig])) if trig else 0.0
    m["model_mb"] = r.get("model_bytes", 0) / 2 ** 20
    m["rss_mb"] = r.get("maxrss_mb", 0)
    m["comm_kb"] = r.get("comm_bytes", 0) / 1024
    return m


def ci95(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        return 0.0
    t = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36, 9: 2.31, 10: 2.26}.get(len(x), 2.0)
    return float(t * x.std(ddof=1) / np.sqrt(len(x)))


def group(results, cfgkeys):
    """-> {(cfg tuple, agent): {metric: [per-seed values]}} with throughput relative to Random."""
    ok = [r for r in results if r.get("status") == "ok"]
    rand = {}
    for r in ok:
        if r["agent"] == "Random":
            rand[tuple(r["kw"].get(k) for k in cfgkeys + ["seed"])] = run_metrics(r)["throughput"]
    G = defaultdict(lambda: defaultdict(list))
    ok = sorted(ok, key=lambda r: r["kw"].get("seed", 0))
    for r in ok:
        cfg = tuple(r["kw"].get(k) for k in cfgkeys)
        m = run_metrics(r)
        base = rand.get(cfg + (r["kw"].get("seed"),))
        m["thr_rel"] = m["throughput"] / base if base else np.nan
        for k, v in m.items():
            G[(cfg, r["agent"])][k].append(v)
    return G


def wilcoxon_exact(a, b):
    """Two-sided exact Wilcoxon signed-rank test for paired samples (no scipy needed).
    Returns (n_nonzero, p_value). Zero differences are dropped; ties get average ranks."""
    d = np.asarray(a, float) - np.asarray(b, float)
    d = d[np.abs(d) > 1e-12]
    n = len(d)
    if n == 0:
        return 0, 1.0
    order = np.argsort(np.abs(d))
    ranks = np.empty(n)
    absd = np.abs(d)[order]
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(absd[j + 1] - absd[i]) < 1e-12:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    w_plus = ranks[d > 0].sum()
    total = ranks.sum()
    signs = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(bool)
    dist = (signs * ranks).sum(1)
    obs = min(w_plus, total - w_plus)
    p = np.mean((dist <= obs + 1e-9) | (dist >= total - obs - 1e-9))
    return n, float(min(1.0, p))


def sig_table(G, cfg, md, ours="HD-Shard", others=("TbDd-DQN", "TbDd-PPO") + NEWBASE + ("PN-DQN", "Trust-based", "Greedy-R"),
              metrics=(("thr_rel", "throughput"), ("corrupted_frac", "corrupted"))):
    """Paired (same seed) comparison of `ours` with each other agent."""
    if (cfg, ours) not in G:
        return
    md.append(f"Paired Wilcoxon signed-rank test, {ours} vs each agent (same seeds; two-sided, exact):\n")
    md.append("| vs | " + " | ".join(f"{lab}: mean diff (p)" for _, lab in metrics) + " | seeds |")
    md.append("|---|" + "---|" * len(metrics) + "---|")
    for o in others:
        if (cfg, o) not in G:
            continue
        cells = []
        for k, _ in metrics:
            a, b = np.array(G[(cfg, ours)][k]), np.array(G[(cfg, o)][k])
            m = min(len(a), len(b))
            n, p = wilcoxon_exact(a[:m], b[:m])
            cells.append(f"{np.mean(a[:m] - b[:m]):+.3f} (p={p:.3f})")
        md.append(f"| {o} | " + " | ".join(cells) + f" | {m} |")
    md.append("")


def fmt(v, ci, p=3):
    return f"{v:.{p}f} ± {ci:.{p}f}" if ci else f"{v:.{p}f}"


def table(G, cfg, agents, cols, md):
    head = "| Agent | " + " | ".join(c[1] for c in cols) + " |"
    md.append(head)
    md.append("|" + "---|" * (len(cols) + 1))
    for a in agents:
        if (cfg, a) not in G:
            continue
        d = G[(cfg, a)]
        cells = []
        for k, _, p in cols:
            vals = d[k]
            cells.append(fmt(np.mean(vals), ci95(vals), p))
        md.append(f"| {a} | " + " | ".join(cells) + " |")
    md.append("")


def bar_panel(ax, G, cfg, agents, metric, title, scale=1.0, log=False):
    agents = [a for a in agents if (cfg, a) in G]
    xs = np.arange(len(agents))
    means = [np.mean(G[(cfg, a)][metric]) * scale for a in agents]
    errs = [ci95(np.array(G[(cfg, a)][metric]) * scale) for a in agents]
    lo = [min(e, m) if not log else min(e, 0.9 * m) for e, m in zip(errs, means)]   # no bars below 0
    ax.bar(xs, means, width=0.7, color=[COLOR[a] for a in agents], edgecolor="white", linewidth=1.5,
           yerr=[lo, errs], error_kw=dict(ecolor=DARK, lw=0.8, capsize=2))
    for x, a in zip(xs, agents):
        if HATCH.get(a):
            ax.patches[list(agents).index(a)].set_hatch(HATCH[a])
    ax.set_xticks(xs, agents, rotation=40, ha="right")
    ax.set_title(title, loc="left", fontsize=9)
    if log:
        ax.set_yscale("log")
    ax.grid(axis="x", visible=False)


# ---------------------------------------------------------------------------- stages
def stage1(md):
    G = group(load("stage1"), ["N", "D", "h"])
    if not G:
        return
    cfg = (16, 2, 4)
    md.append("## Stage 1 — TbDd setting (N=16, D=2, h=4; 20 cycles; 10 seeds; mean ± 95% CI)\n")
    table(G, cfg, ORDER, [("thr_rel", "Throughput vs Random", 2), ("corrupted_frac", "Corrupted shard ratio", 3),
                          ("cst_ratio", "CST ratio", 3), ("moved", "Node movement ratio", 3),
                          ("reward", "TbDd reward R", 2), ("train_s", "Train s/cycle", 3),
                          ("infer_ms", "Inference ms", 2), ("model_mb", "Model MB", 2)], md)
    sig_table(G, cfg, md)
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.2))
    bar_panel(axs[0], G, cfg, ORDER, "thr_rel", "Throughput ÷ Random (↑)")
    bar_panel(axs[1], G, cfg, ORDER, "corrupted_frac", "Corrupted shards, % (↓)", 100)
    bar_panel(axs[2], G, cfg, ORDER, "cst_ratio", "Cross-shard tx, % (↓)", 100)
    learners = [a for a in ORDER if a in ("Greedy-R", "TbDd-DQN", "TbDd-PPO", "PN-DQN", "HD-Shard", "HD-Shard-Fed") + NEWBASE]
    bar_panel(axs[3], G, cfg, learners, "train_s", "Train s / cycle (log)", log=True)
    fig.subplots_adjust(wspace=0.3)
    fig.suptitle("Stage 1: TbDd's own setting, N=16, D=2, h=4 (mean ± 95% CI, 10 seeds)", x=0.01, y=1.03, ha="left", fontsize=10)
    fig.savefig(os.path.join(FIG, "fig1_stage1.png"))
    plt.close(fig)


def stage1_h(md):
    G = group(load("stage1_h"), ["N", "D", "h"])
    if not G:
        return
    hs = sorted({c[0][2] for c in G})
    agents = ["Random", "Trust-based", "Community", "TbDd-PPO", "SmartChain-PPO", "HydraChain-MAPPO", "PN-DQN", "HD-Shard"]
    md.append("## Stage 1b — dishonest nodes h = 0..5 (N=16, D=2; 10 seeds)\n")
    md.append("| Agent | " + " | ".join(f"h={h} thr / corr" for h in hs) + " |")
    md.append("|" + "---|" * (len(hs) + 1))
    for a in agents:
        cells = []
        for h in hs:
            d = G.get(((16, 2, h), a))
            cells.append(f"{np.mean(d['throughput']):.3f} / {np.mean(d['corrupted_frac']):.2f}" if d else "-")
        md.append(f"| {a} | " + " | ".join(cells) + " |")
    md.append("")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
    styles = {"Random": ":", "Trust-based": "--", "Community": "-.", "TbDd-PPO": "-", "PN-DQN": "-", "HD-Shard": "-",
              "SmartChain-PPO": "-", "HydraChain-MAPPO": "-"}
    for a in agents:
        for ax, k, s in ((axs[0], "throughput", 1), (axs[1], "corrupted_frac", 100)):
            y = [np.mean(G[((16, 2, h), a)][k]) * s for h in hs]
            ax.plot(hs, y, styles[a], color=COLOR[a], lw=2, marker="o", ms=4, label=a)
    axs[0].set_title("Normalised throughput", loc="left")
    axs[1].set_title("Corrupted shards, %", loc="left")
    for ax in axs:
        ax.set_xlabel("dishonest nodes h")
    axs[1].legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, "fig3_dishonest_sweep.png"))
    plt.close(fig)


def timing(md):
    res = load("timing")
    if not res:
        return
    agents = ["TbDd-DQN", "TbDd-PPO", "PN-DQN", "HD-Shard", "HD-Shard-Fed"] + list(NEWBASE)
    T = defaultdict(dict)
    status = {}
    for r in res:
        N = r["kw"]["N"]
        if r["status"] == "ok":
            T[r["agent"]][N] = run_metrics(r, skip_first=False)
        status[(r["agent"], N)] = r["status"]
    Ns = sorted({r["kw"]["N"] for r in res})
    md.append("## Training cost per resharding cycle vs N (D=2, TbDd Table 3 settings; 30 epochs x N decisions)\n")
    md.append("Wall-clock seconds per cycle on this machine (CPU, numpy). TbDd's own Table 3 values (Xeon, PyTorch) "
              "for reference: DQN 2092 s (N=10) … 11592 s (N=20); PPO 1369 s … 49466 s.\n")
    md.append("| Agent | " + " | ".join(f"N={n}" for n in Ns) + " |")
    md.append("|" + "---|" * (len(Ns) + 1))
    for a in agents:
        md.append(f"| {a} train s | " + " | ".join(f"{T[a][n]['train_s']:.3f}" if n in T[a] else
                                                  status.get((a, n), "-")[:12] for n in Ns) + " |")
    for a in agents:
        md.append(f"| {a} model MB | " + " | ".join(f"{T[a][n]['model_mb']:.2f}" if n in T[a] else "-" for n in Ns) + " |")
    for a in agents:
        md.append(f"| {a} peak RSS MB | " + " | ".join(f"{T[a][n]['rss_mb']:.0f}" if n in T[a] else "-" for n in Ns) + " |")
    md.append("")
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.3))
    for a in agents:
        ns = sorted(T[a])
        ls = "--" if a.endswith("Fed") or a in ("TbDd-PPO", "SmartChain-PPO-R") else "-"
        for ax, k in ((axs[0], "train_s"), (axs[1], "model_mb")):
            ax.plot(ns, [T[a][n][k] for n in ns], ls, color=COLOR[a], lw=2, marker="o", ms=4, label=a)
    oom = [n for (a, n), st in status.items() if a == "TbDd-DQN" and st.startswith("OOM")]
    for n in oom:
        for ax in axs:
            ax.axvline(n, color=BLUE, lw=0.8, ls=":")
            ax.annotate("TbDd-DQN:\nout of memory", (n, 0.5), xycoords=("data", "axes fraction"),
                        ha="right", fontsize=7.5, color=DARK, xytext=(-3, 0), textcoords="offset points")
    axs[0].set_title("Training time per cycle, s (log)", loc="left")
    axs[1].set_title("Model + optimiser memory, MB (log)", loc="left")
    for ax in axs:
        ax.set_yscale("log")
        ax.set_xlabel("nodes N (D = 2)")
    axs[1].legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, "fig2_cost_vs_N.png"))
    plt.close(fig)


def stage2(md):
    res = load("stage2")
    G = group(res, ["N", "D", "h"])
    if not G:
        return
    cfgs = sorted({c[0] for c in G})
    agents = [a for a in ORDER if a not in ("TbDd-DQN", "SmartChain-PPO-R")]   # -R not run when scaling
    md.append("## Stage 2 — scaling (h = 0.2N; 12 cycles; 10 seeds)\n")
    inf = {r["kw"]["N"]: r["status"] for r in res if r["agent"] == "TbDd-DQN" and r["status"] != "ok"}
    if inf:
        md.append("TbDd-DQN: " + "; ".join(f"N={n}: {s}" for n, s in sorted(inf.items())) + "\n")
    for cfg in cfgs:
        md.append(f"### N={cfg[0]}, D={cfg[1]}, h={cfg[2]}\n")
        table(G, cfg, agents, [("thr_rel", "Throughput vs Random", 2), ("corrupted_frac", "Corrupted", 3),
                               ("cst_ratio", "CST ratio", 3), ("moved", "Moved", 3), ("reward", "R", 2),
                               ("train_s", "Train s/cycle", 2), ("model_mb", "Model MB", 2),
                               ("comm_kb", "FedHDC KB/member", 1)], md)
        sig_table(G, cfg, md, others=("TbDd-PPO", "SmartChain-PPO", "HydraChain-MAPPO", "PN-DQN", "Trust-based", "Greedy-R"))
    fig, axs = plt.subplots(1, len(cfgs), figsize=(3.3 * len(cfgs), 3.3), sharey=True)
    axs = np.atleast_1d(axs)
    for ax, cfg in zip(axs, cfgs):
        bar_panel(ax, G, cfg, agents, "thr_rel", f"N={cfg[0]}, D={cfg[1]}")
        ax.axhline(1, color=DARK, lw=0.8)
    axs[0].set_ylabel("throughput relative to Random")
    fig.suptitle("Stage 2: throughput ÷ Random when scaling beyond TbDd (TbDd-DQN infeasible: D^N actions)", x=0.01, y=1.03, ha="left", fontsize=10)
    fig.savefig(os.path.join(FIG, "fig4_scaling_throughput.png"))
    plt.close(fig)
    fig, axs = plt.subplots(1, len(cfgs), figsize=(3.3 * len(cfgs), 3.3), sharey=True)
    axs = np.atleast_1d(axs)
    for ax, cfg in zip(axs, cfgs):
        bar_panel(ax, G, cfg, agents, "corrupted_frac", f"N={cfg[0]}, D={cfg[1]}", 100)
    axs[0].set_ylabel("corrupted shards, %")
    fig.savefig(os.path.join(FIG, "fig5_scaling_corruption.png"))
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(5, 3.3))
    for a in ["Greedy-R", "TbDd-PPO", "SmartChain-PPO", "HydraChain-MAPPO", "PN-DQN", "HD-Shard", "HD-Shard-Fed"]:
        xs = [c[0] * 10 + c[1] for c in cfgs if (c, a) in G]
        lab = [f"{c[0]}/{c[1]}" for c in cfgs if (c, a) in G]
        y = [np.mean(G[(c, a)]["train_s"]) for c in cfgs if (c, a) in G]
        ax.plot(range(len(y)), y, "--" if a in ("TbDd-PPO", "HD-Shard-Fed") else "-", color=COLOR[a],
                lw=2, marker="o", ms=4, label=a)
    ax.set_xticks(range(len(cfgs)), [f"N={c[0]}\nD={c[1]}" for c in cfgs])
    ax.set_yscale("log")
    ax.set_title("Training time per cycle, s (log)", loc="left")
    ax.legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, "fig6_scaling_time.png"))
    plt.close(fig)


def stage3(md):
    res = [r for r in load("stage3") if r["status"] == "ok"]
    if not res:
        return
    D = defaultdict(list)
    for r in res:
        k = r["kw"]
        D[(k["aggregator"], k["attack"], k["malicious_members"])].append(run_metrics(r))
    attacks = ["signflip", "noise", "collude"]
    md.append("## Stage 3 — poisoning inside a 10-member committee (N=100, D=4, h=20; 10 seeds)\n")
    md.append("Corrupted-shard ratio / normalised throughput.\n")
    md.append("| Attack | Aggregator | b=0 | b=1 | b=2 | b=3 |")
    md.append("|---|---|---|---|---|---|")
    for att in attacks:
        for agg in ["mean", "robust"]:
            cells = []
            for b in range(4):
                v = D.get((agg, att, b))
                cells.append(f"{np.mean([x['corrupted_frac'] for x in v]):.3f} / "
                             f"{np.mean([x['throughput'] for x in v]):.3f}" if v else "-")
            md.append(f"| {att} | {agg} | " + " | ".join(cells) + " |")
    md.append("")
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True)
    for ax, att in zip(axs, attacks):
        for agg, col, ls in (("mean", BLUE, "--"), ("robust", ORANGE, "-")):
            bs = [b for b in range(4) if (agg, att, b) in D]
            y = [100 * np.mean([x["corrupted_frac"] for x in D[(agg, att, b)]]) for b in bs]
            e = [100 * ci95([x["corrupted_frac"] for x in D[(agg, att, b)]]) for b in bs]
            e = [[min(a, b) for a, b in zip(e, y)], e]            # clip the lower whisker at 0 %
            ax.errorbar(bs, y, yerr=e, fmt=ls, color=col, lw=2, marker="o", ms=4, capsize=2,
                        label=f"FedHDC {agg}")
        ax.set_title(f"attack: {att}", loc="left")
        ax.set_xlabel("malicious committee members (of 10)")
        ax.set_xticks(range(4))
    axs[0].set_ylabel("corrupted shards, %")
    axs[-1].legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, "fig7_committee_attacks.png"))
    plt.close(fig)


def onoff(md):
    G = group(load("stage3_onoff"), ["N", "D", "h", "onoff_period"])
    if not G:
        return
    agents = ["Random", "Trust-based", "TbDd-PPO", "TbDd-PPO+TH", "SmartChain-PPO", "SmartChain-PPO+TH",
              "HydraChain-MAPPO", "HydraChain-MAPPO+TH", "PN-DQN", "PN-DQN+TH", "HD-Shard", "HD-Shard+TH"]
    periods = sorted({k[0][3] for k in G})
    md.append("## Stage 3b — on-off attack on trust (N=100, D=4, h=20; 10 seeds)\n")
    md.append("'+TH' = trust history: the committee passes min(G) over the last 6 GTT episodes instead of the "
              "current G (same agent, same reward).\n")
    for p in periods:
        md.append(f"### on-off period = {p} ({'no attack' if p == 0 else f'dishonest nodes alternate honest/colluding every {p} episode(s)'})\n")
        table(G, (100, 4, 20, p), agents, [("thr_rel", "Throughput vs Random", 3), ("throughput", "Throughput", 3),
                                           ("corrupted_frac", "Corrupted", 3), ("cst_ratio", "CST", 3)], md)
        sig_table(G, (100, 4, 20, p), md, ours="HD-Shard+TH",
                  others=("HD-Shard", "Trust-based", "TbDd-PPO", "TbDd-PPO+TH", "SmartChain-PPO+TH",
                          "HydraChain-MAPPO+TH", "PN-DQN+TH"))
    fig, axs = plt.subplots(2, len(periods), figsize=(3.0 * len(periods), 6.4), sharey="row")
    for j, p in enumerate(periods):
        lab = "no on-off attack" if p == 0 else f"on-off, period {p}"
        bar_panel(axs[0, j], G, (100, 4, 20, p), agents, "corrupted_frac", lab, 100)
        bar_panel(axs[1, j], G, (100, 4, 20, p), agents, "thr_rel", "", 1)
        axs[0, j].set_xticklabels([])
    axs[0, 0].set_ylabel("corrupted shards, %")
    axs[1, 0].set_ylabel("throughput vs Random")
    fig.savefig(os.path.join(FIG, "fig8_onoff.png"))
    plt.close(fig)


def sens(md):
    res = [r for r in load("sens_dim") if r["status"] == "ok"]
    if not res:
        return
    D = defaultdict(list)
    for r in res:
        D[r["kw"]["hd_dim"]].append(run_metrics(r))
    ds = sorted(D)
    md.append("## Sensitivity — hypervector dimension d (N=100, D=4, h=20; 10 seeds)\n")
    md.append("| d | Throughput | Corrupted | CST | Train s/cycle | Model MB |")
    md.append("|---|---|---|---|---|---|")
    for d in ds:
        v = D[d]
        md.append(f"| {d} | {np.mean([x['throughput'] for x in v]):.3f} | {np.mean([x['corrupted_frac'] for x in v]):.3f} | "
                  f"{np.mean([x['cst_ratio'] for x in v]):.3f} | {np.mean([x['train_s'] for x in v]):.2f} | "
                  f"{np.mean([x['model_mb'] for x in v]):.2f} |")
    md.append("")
    fig, axs = plt.subplots(1, 2, figsize=(8, 3))
    axs[0].plot(ds, [np.mean([x["throughput"] for x in D[d]]) for d in ds], "-o", color=ORANGE, lw=2, ms=4)
    axs[0].set_title("Normalised throughput", loc="left")
    axs[1].plot(ds, [np.mean([x["train_s"] for x in D[d]]) for d in ds], "-o", color=ORANGE, lw=2, ms=4)
    axs[1].set_title("Training time per cycle, s", loc="left")
    for ax in axs:
        ax.set_xscale("log")
        ax.set_xlabel("hypervector dimension d")
    fig.savefig(os.path.join(FIG, "fig9_dimension.png"))
    plt.close(fig)


# ---------------------------------------------------------------- HDC-specific advantages
def _jl(name):
    path = os.path.join(RES, name)
    return [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []


def hdc_faults(md):
    R = _jl("robust_faults.jsonl")
    if not R:
        return
    by = defaultdict(dict)
    for r in R:
        by[r["agent"]][r["seed"]] = r
    A, B = "HD-Shard+TH", "PN-DQN+TH"
    seeds = sorted(set(by[A]) & set(by[B]))
    conds = list(by[A][seeds[0]]["res"])

    def vals(a, c, m):
        return np.array([by[a][s]["res"][c][m] for s in seeds])

    def rel(a, c):
        return vals(a, c, "throughput") / vals(a, "clean:0", "throughput")
    md.append(f"## HDC-specific advantage 1 — faults at deployment (N=100, D=4, h=20, on-off; {len(seeds)} seeds)\n")
    md.append(f"Stored parameters: {A} {by[A][seeds[0]]['n_params']:,} (of which learned M = 4,096; "
              f"encoder P,b regenerable from the seed), {B} {by[B][seeds[0]]['n_params']:,}. "
              "Throughput kept = faulty / clean throughput of the same model, same states.\n")
    md.append("| fault | rate | HD kept | MLP kept | diff (p) | HD corrupted | MLP corrupted |")
    md.append("|---|---|---|---|---|---|---|")
    for c in conds:
        if c == "clean:0":
            continue
        k, r = c.split(":")
        a, b = rel(A, c), rel(B, c)
        _, p = wilcoxon_exact(a, b)
        md.append(f"| {k} | {r} | {a.mean():.3f} | {b.mean():.3f} | {a.mean() - b.mean():+.3f} (p={p:.3f}) | "
                  f"{vals(A, c, 'corrupted_frac').mean():.3f} | {vals(B, c, 'corrupted_frac').mean():.3f} |")
    md.append("")
    panels = [("int8_learned", "bit flips, learned params (int8)", "bit-flip rate", True),
              ("int8", "bit flips, all stored params (int8)", "bit-flip rate", True),
              ("f32", "bit flips, all params (float32)", "bit-flip rate", True),
              ("input", "Gaussian noise on input features", "noise std", False)]
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.3), sharey=True)
    for ax, (k, title, xl, logx) in zip(axs, panels):
        cs = [c for c in conds if c.split(":")[0] == k]
        xs = [float(c.split(":")[1]) for c in cs]
        for a, col, lab in ((A, ORANGE, "HD-Shard+TH (QHD)"), (B, AQUA, "PN-DQN+TH (MLP)")):
            y = [100 * rel(a, c).mean() for c in cs]
            e = [100 * ci95(rel(a, c)) for c in cs]
            ax.errorbar(xs, y, yerr=e, color=col, lw=2, marker="o", ms=4, capsize=2, label=lab)
        if logx:
            ax.set_xscale("log")
        ax.set_title(title, loc="left", fontsize=9)
        ax.set_xlabel(xl)
    axs[0].set_ylabel("throughput kept, %")
    axs[0].legend(frameon=False, fontsize=8, loc="lower left")
    fig.savefig(os.path.join(FIG, "fig10_faults.png"))
    plt.close(fig)


def hdc_budget(md):
    R = _jl("robust_budget.jsonl")
    if not R:
        return
    D = defaultdict(dict)
    for r in R:
        D[(r["agent"], r["epochs"])][r["seed"]] = r
    agents = ["TbDd-PPO+TH", "PN-DQN+TH", "HD-Shard+TH"]
    eps = sorted({r["epochs"] for r in R})
    md.append("## HDC-specific advantage 2 — sample efficiency (N=100, D=4, h=20, on-off; 10 seeds)\n")
    md.append("Training budget per resharding = epochs × N decisions. Mean throughput / corrupted / training CPU s.\n")
    md.append("| epochs | " + " | ".join(agents) + " | HD vs MLP throughput (p) |")
    md.append("|---|" + "---|" * len(agents) + "---|")
    for e in eps:
        cells = []
        for a in agents:
            v = list(D[(a, e)].values())
            cells.append(f"{np.mean([x['throughput'] for x in v]):.3f} / {np.mean([x['corrupted_frac'] for x in v]):.3f}"
                         f" / {np.mean([x['train_cpu_s'] for x in v]):.2f}s")
        h, m = D[("HD-Shard+TH", e)], D[("PN-DQN+TH", e)]
        s = sorted(set(h) & set(m))
        a, b = [h[x]["throughput"] for x in s], [m[x]["throughput"] for x in s]
        _, p = wilcoxon_exact(a, b)
        md.append(f"| {e} | " + " | ".join(cells) + f" | {np.mean(a) - np.mean(b):+.3f} (p={p:.3f}) |")
    md.append("")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.3), sharey=True)
    for a in agents:
        col = COLOR[a]
        ls = "--" if "PPO" in a else "-"
        y = [np.mean([x["throughput"] for x in D[(a, e)].values()]) for e in eps]
        ci = [ci95([x["throughput"] for x in D[(a, e)].values()]) for e in eps]
        cpu = [np.mean([x["train_cpu_s"] for x in D[(a, e)].values()]) for e in eps]
        axs[0].errorbar(eps, y, yerr=ci, color=col, ls=ls, lw=2, marker="o", ms=4, capsize=2, label=a)
        axs[1].plot(cpu, y, color=col, ls=ls, lw=2, marker="o", ms=4, label=a)
    axs[0].set_xscale("log"); axs[1].set_xscale("log")
    axs[0].set_xlabel("training epochs per resharding (× N decisions)")
    axs[1].set_xlabel("training CPU seconds per resharding (host)")
    axs[0].set_ylabel("throughput")
    axs[0].legend(frameon=False, fontsize=8)
    fig.savefig(os.path.join(FIG, "fig11_sample_efficiency.png"))
    plt.close(fig)


def stage2_th(md):
    G = group(load("stage2_th"), ["N", "D", "h"])
    if not G:
        return
    agents = ["Random", "Trust-based", "PN-DQN+TH", "HD-Shard", "HD-Shard+TH"]
    md.append("## Stage 2 (D=8) rerun with trust history, no attack (10 seeds)\n")
    for cfg in [(100, 8, 20), (200, 8, 40)]:
        md.append(f"### N={cfg[0]}, D={cfg[1]}, h={cfg[2]}\n")
        table(G, cfg, agents, [("thr_rel", "Throughput vs Random", 3), ("corrupted_frac", "Corrupted", 3),
                               ("cst_ratio", "CST", 3), ("train_s", "Train s/cycle", 2)], md)
        sig_table(G, cfg, md, ours="HD-Shard+TH", others=("Trust-based", "HD-Shard", "PN-DQN+TH"))


def fedmlp(md):
    mlp = [r for r in load("stage3_fedmlp") if r["status"] == "ok"]
    hd = [r for r in load("stage3") if r["status"] == "ok"]
    if not mlp:
        return
    def idx(res):
        D = defaultdict(dict)
        for r in res:
            k = r["kw"]
            att = "none" if k["malicious_members"] == 0 else k["attack"]
            D[(k["aggregator"], att, k["malicious_members"])][k["seed"]] = run_metrics(r)
        return D
    H, M = idx(hd), idx(mlp)
    md.append("## HDC-specific advantage 3? — committee poisoning: FedHDC vs FedAvg of the MLP (10 seeds)\n")
    md.append("Same protocol, aggregators and attacks (attack boost ×5); 10-member committee.\n")
    md.append("| aggregator | attack | malicious | FedHDC corrupted | MLP corrupted | diff (p) | FedHDC thr | MLP thr | diff (p) |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    for key in sorted(M):
        if key not in H:
            continue
        s = sorted(set(H[key]) & set(M[key]))
        row = []
        for m in ("corrupted_frac", "throughput"):
            a, b = [H[key][x][m] for x in s], [M[key][x][m] for x in s]
            _, p = wilcoxon_exact(a, b)
            row += [f"{np.mean(a):.3f}", f"{np.mean(b):.3f}", f"{np.mean(a) - np.mean(b):+.3f} (p={p:.3f})"]
        md.append(f"| {key[0]} | {key[1]} | {key[2]} | " + " | ".join(row) + " |")
    md.append("")


def main():
    os.makedirs(FIG, exist_ok=True)
    md = ["# HD-Shard vs TbDd — results\n",
          "Generated by analyze.py from results/*.jsonl. Throughput is the simulator's normalised "
          "valid-transaction throughput (see env.evaluate); 'vs Random' divides by the Random agent on the "
          "same seed. Cycle 0 (from a random start) is excluded from averages.\n"]
    for f in (timing, stage1, stage1_h, stage2, stage3, onoff, sens, hdc_faults, hdc_budget, stage2_th, fedmlp):
        f(md)
    with open(os.path.join(RES, "summary.md"), "w") as fh:
        fh.write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
