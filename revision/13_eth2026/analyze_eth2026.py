"""Item 13 analysis (frozen with plan_eth2026.md before the runs).

   python3 revision/13_eth2026/analyze_eth2026.py
Reads eth2026.jsonl (new), eth2026_refcheck.jsonl (RB/Random re-runs), revision/12_ethereum/eth_bfs2.jsonl (stored
references and the 6 bfs2 competitors for the merged Holm view). Writes refcheck.md, fingerprints_match.csv/.md,
completeness.md, comparisons.csv/.md, descriptive.md, per_run.csv, per_cycle.csv (all in revision/13_eth2026/)."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
E12 = os.path.join(ROOT, "revision", "12_ethereum")
sys.path.insert(0, ROOT); sys.path.insert(0, E12)
import numpy as np                                                  # noqa: E402
import analyze_eth as A                                             # noqa: E402  (frozen Ethereum analysis helpers)
from common_eth import CASES, BATCH2_METHODS                        # noqa: E402
from hdshard_v3.grid import load                                    # noqa: E402
from hdshard_v3.stats import wilcoxon_exact                         # noqa: E402

REF, RND = "Trust-Safe-CST-RB+TH", "Random"
NEW = ["HMMShard+TH", "GNN-OSS+TH"]
BFS2_COMP = [m for m in BATCH2_METHODS if m not in (REF, RND)]      # 6 competitors of the frozen bfs2 study
SEEDS = list(range(200, 220))
TIMING = {"decide_s", "train_s", "train_cpu_s", "infer_s"}
SHARED = ["phi_sha", "traffic_volume", "model_volume_B"]            # per cycle
SHARED0 = ["phi0_sha", "dish_sha", "alloc0_sha"]                    # cycle 0
MAIN = [("thr_rel", "throughput / Random", +1), ("over", "over-limit %", -1), ("moved", "moved %", -1)]
LAB = {REF: "RB", "HMMShard+TH": "HMMShard+TH", "GNN-OSS+TH": "GNN-OSS+TH", "Trust-Safe-CST+TH": "Hybrid"}


def case_of(kw):
    return A.case_of(kw["N"], kw["D"], kw["h"], kw.get("trust_noise", 0.0), kw.get("onoff_period", 0))


def records(path):
    out, fails = {}, []
    for r in load(path):
        k = (r["agent"], case_of(r["kw"]), r["kw"]["seed"])
        if r["status"] != "ok":
            fails.append((k, r["status"].splitlines()[-1])); continue
        out[k] = r
    return out, fails


def strip(rows):
    return [{k: v for k, v in x.items() if k not in TIMING} for x in rows]


def main():
    new, fail_new = records(os.path.join(HERE, "eth2026.jsonl"))
    chk, fail_chk = records(os.path.join(HERE, "eth2026_refcheck.jsonl"))
    old, _ = records(os.path.join(E12, "eth_bfs2.jsonl"))
    pairs = [(c, s) for c in CASES for s in SEEDS]

    # ---- reference reproduction (plan 3.4) ----
    repro, bad_pairs = [], set()
    for c, s in pairs:
        for m in (REF, RND):
            a, b = old.get((m, c, s)), chk.get((m, c, s))
            same = a is not None and b is not None and a["kw"] == b["kw"] and strip(a["rows"]) == strip(b["rows"])
            repro.append(dict(case=c, seed=s, method=m, identical=same))
            if not same: bad_pairs.add((c, s))
    md = ["# Item 13 — reproduction of the stored RB and Random records (refcheck)", "",
          f"Stored bfs2 records compared with the re-runs on every per-cycle field except timings: "
          f"{sum(r['identical'] for r in repro)}/{len(repro)} identical; (case, seed) pairs that fail: {len(bad_pairs)}.",
          f"Verification runs: {len(chk)} ok, {len(fail_chk)} failed.", ""]
    open(os.path.join(HERE, "refcheck.md"), "w").write("\n".join(md) + "\n")

    # ---- shared-input fingerprints (plan 3.5) ----
    fp, fp_bad = [], set()
    for c, s in pairs:
        base = old.get((RND, c, s))
        for m in NEW + [REF]:
            r = new.get((m, c, s)) if m in NEW else old.get((m, c, s))
            if r is None or base is None:
                fp.append(dict(case=c, seed=s, method=m, status="missing")); fp_bad.add((c, s)); continue
            ok_kw = r["kw"] == base["kw"]
            ok_cyc = all(x.get(f) == y.get(f) for x, y in zip(r["rows"], base["rows"]) for f in SHARED) and len(r["rows"]) == len(base["rows"])
            ok0 = all(r["rows"][0].get(f) == base["rows"][0].get(f) for f in SHARED0)
            st = "match" if ok_kw and ok_cyc and ok0 else f"MISMATCH kw={ok_kw} cycles={ok_cyc} init={ok0}"
            fp.append(dict(case=c, seed=s, method=m, status=st, trace_scale=r["kw"]["extra"]["trace_scale"],
                           phi0_sha=r["rows"][0].get("phi0_sha"), dish_sha=r["rows"][0].get("dish_sha"),
                           alloc0_sha=r["rows"][0].get("alloc0_sha"), phi_sha_cycles=";".join(str(x.get("phi_sha")) for x in r["rows"])))
            if st != "match": fp_bad.add((c, s))
    with open(os.path.join(HERE, "fingerprints_match.csv"), "w", newline="") as fh:
        keys = list(dict.fromkeys(k for r in fp for k in r)); w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(fp)
    reuse_ok = [(c, s) for c, s in pairs if (c, s) not in bad_pairs and (c, s) not in fp_bad]
    md = ["# Item 13 — shared inputs per (case, seed)", "",
          "Compared with the stored Random record of the same case and seed: kwargs (trace file, calibration factor, cycles, seed), "
          "per-cycle traffic fingerprint, volume and model volume, initial traffic, attacker set and initial allocation.", "",
          f"Rows: {len(fp)}; matching: {sum(r['status'] == 'match' for r in fp)}; (case, seed) pairs with any mismatch: {len(fp_bad)}.",
          f"Pairs where the stored RB/Random records are reused: {len(reuse_ok)}/{len(pairs)}; "
          f"pairs that would need re-run references: {len(pairs) - len(reuse_ok)} (re-run records taken from refcheck).", ""]
    open(os.path.join(HERE, "fingerprints_match.md"), "w").write("\n".join(md) + "\n")
    # references: stored records where reuse is allowed, re-runs otherwise
    R = {}
    for c, s in pairs:
        src = old if (c, s) in reuse_ok else chk
        for m in (REF, RND):
            if (m, c, s) in src: R[(m, c, s)] = A.run_means(src[(m, c, s)]["rows"])
        for m in BFS2_COMP:
            if (m, c, s) in old: R[(m, c, s)] = A.run_means(old[(m, c, s)]["rows"])
        for m in NEW:
            if (m, c, s) in new: R[(m, c, s)] = A.run_means(new[(m, c, s)]["rows"])

    # ---- completeness ----
    exp = len(NEW) * len(pairs)
    cyc_ok = sum(1 for r in new.values() if len(r["rows"]) == 12)
    md = ["# Item 13 — completeness", "", f"New runs expected {exp}, ok {len(new)}, failed {len(fail_new)}, with 12 cycles {cyc_ok}.",
          f"Reference re-runs (verification, not comparisons): {len(chk)} ok, {len(fail_chk)} failed.",
          f"Undefined throughput ratios (Random = 0): {sum(1 for c, s in pairs if (RND, c, s) in R and R[(RND, c, s)]['thr'] == 0)}.", ""]
    md += [f"- FAILED {k}: {e}" for k, e in fail_new + fail_chk] or ["No failures."]
    open(os.path.join(HERE, "completeness.md"), "w").write("\n".join(md) + "\n")

    # ---- comparisons: main family (2) and merged family (8) ----
    comp = []
    for c in CASES:
        for metric, _, _ in MAIN:
            for fam, comps in (("main", NEW), ("merged", NEW + BFS2_COMP)):
                V, undef = A.values(R, [REF] + comps, c, SEEDS, metric)
                ms = [m for m in comps if m in V]
                ps = [wilcoxon_exact(V[REF][~np.isnan(V[REF] - V[m])], V[m][~np.isnan(V[REF] - V[m])])[1] for m in ms]
                ph = A.holm(np.array(ps)) if ps else []
                for m, p, praw in zip(ms, ph, ps):
                    d = (V[REF] - V[m]); d = d[~np.isnan(d)]
                    lo, hi = A.boot(d); blo, bhi = A.boot(d, block=4)
                    comp.append(dict(family=fam, case=c, metric=metric, method=m, mean_rb=float(np.nanmean(V[REF])),
                                     mean_method=float(np.nanmean(V[m])), diff=float(d.mean()), lo=float(lo), hi=float(hi),
                                     block_lo=float(blo), block_hi=float(bhi), p_raw=float(praw), holm_p=float(p), n=len(d),
                                     undefined=undef))
    with open(os.path.join(HERE, "comparisons.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(comp[0])); w.writeheader(); w.writerows(comp)

    def get(fam, c, metric, m):
        return next(x for x in comp if x["family"] == fam and x["case"] == c and x["metric"] == metric and x["method"] == m)

    def verdict(x, sign):
        if x["holm_p"] >= 0.05: return "n.s."
        better = sign * x["diff"] > 0
        return "RB better" if better else "RB worse"
    cname = {1: "50/4", 2: "100/4", 3: "100/8", 4: "200/8", 5: "sigma 0.05", 6: "sigma 0.10", 7: "on-off 2", 8: "on-off 8", 9: "30%"}
    md = ["# Item 13 — RB vs the 2026 baselines on Ethereum traffic (connected sample, seeds 200-219)", "",
          "Run means over decisions 1-11. RB - method per seed: positive is better for RB in throughput, negative is better for RB "
          "in over-limit and moved. 95% paired bootstrap CI; Holm over the 2 new comparisons per case x metric (main family). "
          "Over-limit and moved in percentage points.", ""]
    tally = {}
    for m in NEW:
        md += [f"## RB vs {m}", "", "| case | RB thr | m thr | diff [CI] | Holm p | RB over % | m over % | diff pp [CI] | Holm p | RB moved % | m moved % | diff pp [CI] | Holm p |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for c in CASES:
            cells = [cname[c]]
            for metric, _, sign in MAIN:
                x = get("main", c, metric, m); sc = 1 if metric == "thr_rel" else 100
                tally.setdefault((m, metric), []).append(verdict(x, sign))
                cells += [f"{sc * x['mean_rb']:.3f}" if sc == 1 else f"{sc * x['mean_rb']:.2f}",
                          f"{sc * x['mean_method']:.3f}" if sc == 1 else f"{sc * x['mean_method']:.2f}",
                          f"{sc * x['diff']:+.3f} [{sc * x['lo']:+.3f}, {sc * x['hi']:+.3f}]" if sc == 1 else
                          f"{sc * x['diff']:+.2f} [{sc * x['lo']:+.2f}, {sc * x['hi']:+.2f}]", A.pfmt(x["holm_p"])]
            md.append("| " + " | ".join(cells) + " |")
        md.append("")
    md += ["## Tally (main family, Holm < 0.05): RB better / n.s. / RB worse", "", "| method | throughput | over-limit | moved |", "|---|---|---|---|"]
    for m in NEW:
        f = lambda k: "/".join(str(tally[(m, k)].count(v)) for v in ("RB better", "n.s.", "RB worse"))
        md.append(f"| {m} | {f('thr_rel')} | {f('over')} | {f('moved')} |")
    ch = [(x["case"], x["metric"], x["method"]) for x in comp if x["family"] == "main"
          if (x["holm_p"] < 0.05) != (get("merged", x["case"], x["metric"], x["method"])["holm_p"] < 0.05)]
    md += ["", f"Merged view (Holm over 8 = the 2 new + 6 bfs2 competitors): decisions that change vs the main family: {len(ch)}"
           + (": " + ", ".join(f"{cname[c]} {mt} {m}" for c, mt, m in ch) if ch else "."), ""]
    open(os.path.join(HERE, "comparisons.md"), "w").write("\n".join(md) + "\n")

    # ---- descriptive: cross-shard, density, suspects, GNN pairs, damage ----
    md = ["# Item 13 — descriptive measures (decisions 1-11, mean over runs)", "",
          "Density = share of node pairs with positive traffic in the matrix observed at the decision (each unordered pair once). "
          "Accepted pairs = GNN-OSS non-edge suspect pairs kept per training step (mean over steps), 4 decimals; "
          "'>0' = decisions with a positive value; missing = decisions without a logged value (kept apart from zero).", "",
          "| case | method | CST ratio | density | suspects | suspect pairs without edge | accepted pairs (mean; >0; max; missing) | draws | max att/shard | honest in over-limit |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    pc = []
    for c in CASES:
        for m in [REF, RND] + NEW:
            rows_all = []
            for s in SEEDS:
                src = new if m in NEW else (old if (c, s) in reuse_ok else chk)
                r = src.get((m, c, s))
                if r is None: continue
                for x in r["rows"]:
                    pc.append(dict(case=c, seed=s, method=m, **{k: x.get(k) for k in ["cycle", "triggered", "throughput", "corrupted_frac", "moved", "cst_ratio",
                                                                                        "log_density", "log_sus_total", "log_sus_nonedge", "log_sus_pairs", "log_pair_draws", "phi_sha"]}))
                rows_all += [x for x in r["rows"] if x["cycle"] >= 1]
            if not rows_all: continue
            mm = lambda k: float(np.mean([x[k] for x in rows_all if x.get(k) is not None])) if any(x.get(k) is not None for x in rows_all) else float("nan")
            if m in NEW:
                dec = [x for x in rows_all if x.get("triggered")]
                den = f"{mm('log_density'):.4f}"; sus = f"{mm('log_sus_total'):.2f}"; ne = f"{mm('log_sus_nonedge'):.2f}"
                if m == "GNN-OSS+TH":
                    v = [x.get("log_sus_pairs") for x in dec]; have = [y for y in v if y is not None]
                    acc = f"{np.mean(have):.4f}; {sum(y > 0 for y in have)}/{len(v)}; {max(have):.4f}; {len(v) - len(have)}" if have else f"missing {len(v)}"
                    dr = f"{mm('log_pair_draws'):.0f}"
                else:
                    acc, dr = "-", "-"
            else:
                den = sus = ne = acc = dr = "-"
            md.append(f"| {cname[c]} | {LAB.get(m, m)} | {mm('cst_ratio'):.3f} | {den} | {sus} | {ne} | {acc} | {dr} | {mm('max_att_shard'):.2f} | {mm('honest_in_over'):.2f} |")
    open(os.path.join(HERE, "descriptive.md"), "w").write("\n".join(md) + "\n")
    with open(os.path.join(HERE, "per_cycle.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pc[0])); w.writeheader(); w.writerows(pc)
    with open(os.path.join(HERE, "per_run.csv"), "w", newline="") as fh:
        w = csv.writer(fh); keys = ["thr", "over", "anyrun", "cst", "moved", "max_att", "excess", "hon_over", "aff_tx", "volume"]
        w.writerow(["case", "seed", "method"] + keys)
        for (m, c, s), x in sorted(R.items(), key=lambda kv: str(kv[0])):
            w.writerow([c, s, m] + [x[k] for k in keys])
    for f in ("refcheck.md", "fingerprints_match.md", "completeness.md", "comparisons.md"):
        print(open(os.path.join(HERE, f)).read())


if __name__ == "__main__":
    main()
