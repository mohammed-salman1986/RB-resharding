"""Item 03 analysis.   python3 revision/03_ablation/analyze_ablation.py
Per setting and method (cycles 1-11; onoff8_long: decisions 13-44): over-limit shard rate, runs with >=1 breach,
throughput relative to Random (same seed and setting), % nodes moved per decision, migration-cap conflicts.
Paired RB (RBv-exp+TH) minus each variant per seed: mean diff, seed-bootstrap 95% CI (unadjusted), exact Wilcoxon,
Holm within (setting, metric) over all variants. Shuffled weights: each of 10 independent paths, and their mean.
Attackers by distance above rho_t (units of robust spread), RB runs on seeds 500-539 (not used for any tuning)."""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import numpy as np                                   # noqa: E402
from report_tables import holm                       # noqa: E402
from hdshard_v3.stats import wilcoxon_exact          # noqa: E402
from hdshard_v3.sim3 import DIST_EDGES               # noqa: E402


def pfmt(p, nd=3):
    """p-value for tables: below 0.001 shown as <0.001 (never as 0.000)."""
    return "<0.001" if p < 0.001 else f"{p:.{nd}f}"


NAMES = {"RBv-exp+TH": "RB (exp, balance+cap)", "RBv-linear+TH": "linear weights", "RBv-rank+TH": "rank weights",
         "RBv-binary+TH": "binary weights", "RBv-none+TH": "no balance, no cap (=Hybrid)",
         "RBv-balonly+TH": "balance only", "RBv-caponly+TH": "cap only"}
for v, t in (("both", "RB"), ("none", "Hybrid")):
    for c in (10, 15, 20, 30):
        NAMES[f"RBv-{v}-mig{c}+TH"] = f"{t}, migration cap {c}%"
SETS = ["base", "sigma0.05", "sigma0.10", "onoff2", "onoff8", "onoff8_long", "h30"]


def window(tag, T):
    return list(range(13, T)) if tag == "onoff8_long" else list(range(1, 12))


def load(fn):
    return [json.loads(l) for l in open(os.path.join(HERE, fn)).read().splitlines() if l.strip()]


def main():
    R = load("ablation.jsonl") + load("ablation_rb_diag.jsonl")
    bad = [r for r in R if r["status"] != "ok"]
    R = [r for r in R if r["status"] == "ok"]
    rnd = {}
    for r in R:
        if r["agent"] == "Random":
            w = window(r["tag"], len(r["rows"]))
            rnd[r["tag"], r["seed"]] = np.mean([r["rows"][i]["throughput"] for i in w])
    M = {}
    for r in R:
        if r["agent"] == "Random":
            continue
        w = window(r["tag"], len(r["rows"]))
        x = [r["rows"][i] for i in w]
        c = np.array([y["corrupted"] for y in x])
        M.setdefault((r["tag"], r["agent"]), {})[r["seed"]] = dict(
            over=100 * c.mean() / r["kw"]["D"], events=int(c.sum()), any=int(c.sum() > 0),
            thr=np.mean([y["throughput"] for y in x]) / rnd[r["tag"], r["seed"]],
            moved=100 * np.mean([y["moved"] for y in x]),
            conflicts=int(sum(y.get("log_cap_conflict", 0) or 0 for y in x)))
    variants = sorted({a for _, a in M if a != "RBv-exp+TH"}, key=lambda a: (a.startswith("RBv-shuffled"), a))
    md = ["# Item 03 — isolating residual-risk balancing (seeds 500-539, 40 per cell)", "",
          f"Records ok: {len(R)}, failed: {len(bad)}. Window: decisions 1-11 (onoff8_long: 13-44). "
          "Throughput relative to Random on the same seed and setting.", ""]
    rows = [["setting", "method", "over_pct", "shard_events", "runs_affected", "thr_rel", "moved_pct", "cap_conflicts",
             "diff_over_vs_RB", "ci_low", "ci_high", "p", "p_holm", "diff_moved_vs_RB", "diff_thr_vs_RB"]]
    rng = np.random.default_rng(20261217)
    for st in SETS:
        ref = M[st, "RBv-exp+TH"]
        seeds = sorted(ref)
        md += [f"## {st}", "", "| method | over-limit % | events | runs affected | thr / Random | moved % | cap conflicts "
               "| RB − method: over-limit pp [95% CI] | p (Holm) |", "|---|---|---|---|---|---|---|---|---|"]
        res = {}
        for a in variants:
            d = np.array([ref[s]["over"] - M[st, a][s]["over"] for s in seeds])
            idx = rng.integers(0, len(d), (20000, len(d)))
            res[a] = (d.mean(), *np.quantile(d[idx].mean(1), [.025, .975]),
                      wilcoxon_exact([ref[s]["over"] for s in seeds], [M[st, a][s]["over"] for s in seeds])[1])
        ph = dict(zip(variants, holm(np.array([res[a][3] for a in variants]))))

        def line(a, name, rd=None):
            v = M[st, a]
            agg = lambda k: np.mean([v[s][k] for s in seeds])
            tail = "| – | – |" if rd is None else f"| {rd[0]:+.2f} [{rd[1]:+.2f}, {rd[2]:+.2f}] | {pfmt(ph[a], 4)} |"
            md.append(f"| {name} | {agg('over'):.2f} | {sum(v[s]['events'] for s in seeds)} | {sum(v[s]['any'] for s in seeds)}/40 "
                      f"| {agg('thr'):.3f} | {agg('moved'):.1f} | {sum(v[s]['conflicts'] for s in seeds)} " + tail)
            rows.append([st, name, agg('over'), sum(v[s]['events'] for s in seeds), sum(v[s]['any'] for s in seeds), agg('thr'),
                         agg('moved'), sum(v[s]['conflicts'] for s in seeds)] + ([*rd, ph[a]] if rd else ["", "", "", "", ""])
                        + [agg('moved') - np.mean([ref[s]['moved'] for s in seeds]), agg('thr') - np.mean([ref[s]['thr'] for s in seeds])])

        line("RBv-exp+TH", NAMES["RBv-exp+TH"])
        for a in variants:
            if not a.startswith("RBv-shuffled"):
                line(a, NAMES[a], res[a])
        sh = [a for a in variants if a.startswith("RBv-shuffled")]
        ov = [np.mean([M[st, a][s]["over"] for s in seeds]) for a in sh]
        ev = [sum(M[st, a][s]["events"] for s in seeds) for a in sh]
        nsig = sum(ph[a] < 0.05 and res[a][0] < 0 for a in sh)
        md.append(f"| shuffled weights, 10 paths | {np.mean(ov):.2f} (range {min(ov):.2f}–{max(ov):.2f}) | {min(ev)}–{max(ev)} | "
                  f"| | | | mean {np.mean([res[a][0] for a in sh]):+.2f}; RB significantly lower in {nsig}/10 paths | |")
        for a in sh:
            rows.append([st, a, np.mean([M[st, a][s]["over"] for s in seeds]), sum(M[st, a][s]["events"] for s in seeds),
                         sum(M[st, a][s]["any"] for s in seeds), np.mean([M[st, a][s]["thr"] for s in seeds]),
                         np.mean([M[st, a][s]["moved"] for s in seeds]), 0, *res[a], ph[a], "", ""])
        md.append("")
    # attackers by distance from the threshold
    md += ["## Attackers among non-suspects by distance above ρt (RB runs, seeds 500-539, scored decisions)", "",
           "Distance in units of the robust spread s of non-suspect trust (the unit of the RB weight). "
           "exp(−z) is the RB weight at the bin's lower edge; it is not a probability.", "",
           "| setting | " + " | ".join(f"z∈[{a},{b})" for a, b in zip(DIST_EDGES, DIST_EDGES[1:] + [np.inf])) + " |",
           "|---|" + "---|" * len(DIST_EDGES)]
    pooled_n = np.zeros(len(DIST_EDGES)); pooled_a = np.zeros(len(DIST_EDGES))
    drows = [["setting", "bin_low", "bin_high", "nodes", "attackers", "attacker_share"]]
    for st in SETS:
        n = np.zeros(len(DIST_EDGES)); at = np.zeros(len(DIST_EDGES))
        for r in R:
            if r["agent"] == "RBv-exp+TH" and r["tag"] == st:
                for i in window(st, len(r["rows"])):
                    y = r["rows"][i]
                    if "dist_n" in y:
                        n += y["dist_n"]; at += y["dist_att"]
        pooled_n += n; pooled_a += at
        md.append(f"| {st} | " + " | ".join(f"{100 * a / m:.2f}% ({int(a)}/{int(m)})" if m else "–" for a, m in zip(at, n)) + " |")
        for (lo, hi), m, a in zip(zip(DIST_EDGES, DIST_EDGES[1:] + [np.inf]), n, at):
            drows.append([st, lo, hi, int(m), int(a), a / m if m else ""])
    md.append("| **pooled** | " + " | ".join(f"{100 * a / m:.2f}% ({int(a)}/{int(m)})" if m else "–" for a, m in zip(pooled_a, pooled_n)) + " |")
    if bad:
        md += ["", "## Failed runs"] + [f"- {r['key']}: {r['status'][:200]}" for r in bad]
    with open(os.path.join(HERE, "out_ablation.csv"), "w", newline="") as fh:
        csv.writer(fh).writerows(rows)
    with open(os.path.join(HERE, "out_attackers_by_distance.csv"), "w", newline="") as fh:
        csv.writer(fh).writerows(drows)
    open(os.path.join(HERE, "out_ablation.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
