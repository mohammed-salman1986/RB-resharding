"""Analysis of the memory experiments (V15 action plan, section 6).
   python3 revision/11_memory/analyze_memory.py <records.jsonl> <out_prefix> [--label TEXT]
Unit = seed. Per run: over-limit rate = % of (shard, decision) pairs whose TRUE attackers exceed f, late window
13..end (primary) and 1-11 (shown separately); decision 0 excluded. Paired differences (variant - original RB, same
seed): exact two-sided Wilcoxon (hdshard_v3.stats), seed-bootstrap 95% CI (20,000 resamples of seed pairs, seed
20261217). Primary contrast: B_p8, adaptive - original, late over-limit (not corrected). All other contrasts of a
metric form one Holm family. Merge rule: see plan_memory_confirm.md (applied by decide())."""
import argparse, csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "revision", "02_onoff")); sys.path.insert(0, HERE)
import numpy as np                                              # noqa: E402
from hdshard_v3.stats import wilcoxon_exact                     # noqa: E402
from onoff_metrics import run_metrics, boot_ci                  # noqa: E402
from common_mem import RB, HY                                   # noqa: E402

D = 8
SHORT = {RB: "RB", HY: "Hybrid"}


def pfmt(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def holm(ps):
    ps = np.asarray(ps, float); m = len(ps); o = np.argsort(ps); out = np.empty(m); run = 0.0
    for i, j in enumerate(o):
        run = max(run, (m - i) * ps[j]); out[j] = min(1.0, run)
    return out


def per_run(r):
    rows = r["rows"]; T = len(rows); N = r["kw"]["N"]; h = r["kw"].get("h", 20)
    m = run_metrics(rows, D) if any("phase_on" in x for x in rows) else {}
    late = range(13, T)
    fp = sum(rows[t]["false_pos"] for t in late) / ((N - h) * len(late))
    fpS = (sum(rows[t]["false_pos_S"] for t in late) / ((N - h) * len(late))) if "false_pos_S" in rows[1] else fp
    en = sum(x.get("hon_spell_end_n", 0) for x in rows[1:]); es = sum(x.get("hon_spell_end_sum", 0) for x in rows[1:])
    trig = [x for x in rows[1:] if x["triggered"] and "log_feasible" in x]
    return dict(late=m["late_rate"], early=m["early_rate"], moved=m["moved"], thr=m["throughput"],
                recovery=m["recovery"], n_cens=m["n_censored"], n_ret=m["n_returns"], longest=m["longest"],
                fp=100 * fp, fp_S=100 * fpS, spell=es / en if en else np.nan, spells=en,
                spell_open=rows[-1].get("hon_spell_open_n", 0),
                infeasible=sum(1 for x in trig if not x["log_feasible"]), decisions=len(trig),
                extra_susp=float(np.mean([x.get("mem_extra_susp", 0) for x in rows[13:]])),
                missed=float(np.mean([x["missed"] for x in rows[13:]])))


METRICS = [("late", "over-limit % (13-end)", 2), ("early", "over-limit % (1-11)", 2), ("thr_rel", "throughput change % vs original", 2),
           ("moved", "moved %", 2), ("fp", "false-suspect rate % (honest obs.)", 2), ("missed", "missed attackers / decision", 2),
           ("recovery", "recovery after return (decisions)", 2), ("spell", "honest false-suspicion spell (decisions)", 2),
           ("infeasible", "infeasible decisions / run", 2)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("records"); ap.add_argument("out"); ap.add_argument("--label", default="")
    a = ap.parse_args()
    R = [json.loads(l) for l in open(a.records) if l.strip()]
    bad = [r for r in R if r["status"] != "ok"]; R = [r for r in R if r["status"] == "ok"]
    P = {}
    for r in R:
        cond, mem = r["tag"].split()
        P.setdefault(cond, {}).setdefault((SHORT[r["agent"]], mem), {})[r["seed"]] = per_run(r)
    # throughput change relative to the same method's original run on the same seed (%)
    for cond, d in P.items():
        for (meth, mem), ss in d.items():
            ref = d.get((meth, "orig"), {})
            for s, v in ss.items():
                v["thr_rel"] = 100 * (v["thr"] / ref[s]["thr"] - 1) if s in ref else np.nan
    # per seed x decision CSV and per run CSV
    with open(a.out + "_by_decision.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        cols = ["cycle", "episode", "phase_on", "spam_on", "triggered", "corrupted", "throughput", "moved", "susp", "missed",
                "false_pos", "susp_S", "false_pos_S", "missed_S", "mem_alpha_mean", "mem_extra_susp", "log_m", "log_feasible"]
        w.writerow(["condition", "method", "memory", "seed"] + cols)
        for r in sorted(R, key=lambda r: (r["tag"], r["agent"], r["seed"])):
            cond, mem = r["tag"].split()
            for x in r["rows"]:
                w.writerow([cond, SHORT[r["agent"]], mem, r["seed"]] + [x.get(c, "") for c in cols])
    with open(a.out + "_by_run.csv", "w", newline="") as fh:
        w = csv.writer(fh); keys = ["late", "early", "thr", "thr_rel", "moved", "fp", "fp_S", "missed", "recovery", "n_cens", "n_ret",
                                    "longest", "spell", "spells", "spell_open", "infeasible", "decisions", "extra_susp"]
        w.writerow(["condition", "method", "memory", "seed"] + keys)
        for cond, d in sorted(P.items()):
            for (meth, mem), ss in sorted(d.items()):
                for s, v in sorted(ss.items()):
                    w.writerow([cond, meth, mem, s] + [v[k] for k in keys])
    # paired contrasts
    C = []      # (cond, meth, contrast, metric, mean, lo, hi, p, n)
    for cond, d in P.items():
        for meth in ("RB", "Hybrid"):
            for x, y in (("adaptive", "orig"), ("fixed", "orig"), ("adaptive", "fixed")):
                if (meth, x) not in d or (meth, y) not in d:
                    continue
                A, B_ = d[(meth, x)], d[(meth, y)]
                seeds = sorted(set(A) & set(B_))
                for k, _, _ in METRICS:
                    if k == "thr_rel":
                        dv = [100 * (A[s]["thr"] / B_[s]["thr"] - 1) for s in seeds]
                    else:
                        dv = [A[s][k] - B_[s][k] for s in seeds]
                    ok = [i for i, v in enumerate(dv) if np.isfinite(v)]
                    if len(ok) < 5:
                        continue
                    dv = np.array([dv[i] for i in ok])
                    mu, lo, hi = boot_ci(dv)
                    p = wilcoxon_exact(dv, np.zeros_like(dv))[1] if np.any(dv != 0) else 1.0
                    C.append([cond, meth, f"{x} − {y}", k, mu, lo, hi, p, len(dv)])
    prim = [c for c in C if c[0] == "B_p8" and c[1] == "RB" and c[2] == "adaptive − orig" and c[3] == "late"]
    for k, _, _ in METRICS:
        fam = [c for c in C if c[3] == k and c not in prim]
        if fam:
            for c, q in zip(fam, holm([c[7] for c in fam])):
                c.append(q)
    for c in prim:
        c.append(c[7])
    with open(a.out + "_paired.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["condition", "method", "contrast", "metric", "mean_diff", "ci_low", "ci_high", "p_exact", "p_holm", "n_seeds"])
        for c in C:
            w.writerow(c[:8] + [c[9], c[8]])
    # markdown
    md = [f"# Adaptive trust memory {a.label}".rstrip(), "",
          f"Records: {len(R)} ok, {len(bad)} failed. Unit = seed. Late window = decisions 13..end; early = 1-11; decision 0 excluded.", ""]
    for cond in sorted(P, key=lambda c: list(P).index(c)):
        d = P[cond]
        md += [f"## {cond}", "", "| method | memory | n | over-limit % late | over-limit % 1-11 | thr (raw) | moved % | false-suspect % | missed / dec. | recovery (cens./returns) | honest spell | infeasible / run |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for (meth, mem), ss in sorted(d.items(), key=lambda kv: (kv[0][0] != "RB", ["orig", "fixed", "adaptive"].index(kv[0][1]))):
            v = list(ss.values()); f = lambda k: np.nanmean([x[k] for x in v])
            rec = f"{f('recovery'):.2f} ({sum(x['n_cens'] for x in v)}/{sum(x['n_ret'] for x in v)})" if any(x["n_ret"] for x in v) else "–"
            md.append(f"| {meth} | {mem} | {len(v)} | {f('late'):.2f} | {f('early'):.2f} | {f('thr'):.4f} | {f('moved'):.2f} | {f('fp'):.2f} | "
                      f"{f('missed'):.2f} | {rec} | {f('spell'):.2f} | {f('infeasible'):.2f} |")
        md += ["", "| method | contrast | metric | mean diff [95% CI] | p | p (Holm) |", "|---|---|---|---|---|---|"]
        for c in C:
            if c[0] == cond:
                name = dict((k, h) for k, h, _ in METRICS)[c[3]]
                md.append(f"| {c[1]} | {c[2]} | {name} | {c[4]:+.2f} [{c[5]:+.2f}, {c[6]:+.2f}] (n={c[8]}) | {pfmt(c[7])} | {pfmt(c[9])} |")
        md.append("")
    md += decide(C)
    md += ["", "### Same rule applied to the fixed weight (secondary, pre-specified; never merged on this basis)", ""]
    md += decide(C, variant="fixed")[2:]
    if bad:
        md += ["", "## Failed runs (kept in the raw file, excluded)", ""] + [f"- {r['tag']} / {r['agent']} / seed {r['seed']}" for r in bad]
    open(a.out + "_tables.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md[-25:]))


def get(C, cond, contrast, metric, meth="RB"):
    for c in C:
        if c[0] == cond and c[1] == meth and c[2] == contrast and c[3] == metric:
            return c
    return None


def decide(C, variant="adaptive"):
    """Merge rule frozen in plan_memory_confirm.md before the confirmation runs."""
    out = ["## Decision rule (frozen before the confirmation)", ""]
    con = f"{variant} − orig"
    pr = get(C, "B_p8", con, "late")
    if pr is None:
        return out + ["Primary contrast missing."]
    pv = pr[7] if variant == "adaptive" else pr[9]          # secondary contrasts use the Holm p
    benefit = pr[4] <= -1.0 and pr[6] < 0 and pr[7 if variant == "adaptive" else 9] < 0.05
    out.append(f"- Primary (B_p8, {variant} − original, late over-limit): {pr[4]:+.2f} pp [{pr[5]:+.2f}, {pr[6]:+.2f}], p = {pfmt(pv)}{'' if variant == 'adaptive' else ' (Holm)'} "
               f"→ benefit criterion (≤ −1 pp, CI below 0, p < 0.05) {'MET' if benefit else 'NOT met'}.")
    cost_fail = cost_unsure = False
    for cond in ("B_p8", "base"):
        for k, lim, sign, name in (("thr_rel", -2.0, -1, "throughput change %"), ("moved", 2.0, 1, "moved pp"), ("fp", 1.0, 1, "false-suspect pp")):
            c = get(C, cond, con, k)
            if c is None:
                out.append(f"- {cond} {name}: missing"); cost_unsure = True; continue
            mu, lo, hi = c[4], c[5], c[6]
            worst = lo if sign < 0 else hi
            point_bad = mu < lim if sign < 0 else mu > lim
            ci_bad = worst < lim if sign < 0 else worst > lim
            cost_fail |= point_bad; cost_unsure |= (ci_bad and not point_bad)
            out.append(f"- {cond} {name}: {mu:+.2f} [{lo:+.2f}, {hi:+.2f}] (limit {lim:+.1f}) → "
                       f"{'EXCEEDS' if point_bad else ('CI allows more harm than the limit' if ci_bad else 'within limit')}")
    fx = get(C, "B_p8", "adaptive − fixed", "late")
    fxo = get(C, "B_p8", "fixed − orig", "late")
    if variant == "adaptive" and fx is not None and fxo is not None:
        adapt_adds = fx[6] < 0 and fx[9] < 0.05
        out.append(f"- Fixed weight 0.5 vs original (late): {fxo[4]:+.2f} [{fxo[5]:+.2f}, {fxo[6]:+.2f}]; adaptive − fixed: "
                   f"{fx[4]:+.2f} [{fx[5]:+.2f}, {fx[6]:+.2f}] (Holm p = {pfmt(fx[9])}) → "
                   f"{'adaptation adds a significant gain over the fixed weight' if adapt_adds else 'no evidence that the adaptation itself adds to a fixed weight'}.")
    if not benefit:
        verdict = "KEEP v15 (no clear benefit); record the negative result."
    elif cost_fail:
        verdict = "KEEP v15: the benefit comes with a cost above the limits."
    elif cost_unsure:
        verdict = "UNDECIDED: benefit met, but the cost CIs allow harm above the limits."
    else:
        verdict = "MERGE recommended (benefit met, costs within limits)."
    return out + ["", f"**Verdict: {verdict}**"]


if __name__ == "__main__":
    main()
