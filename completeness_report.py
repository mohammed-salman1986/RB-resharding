"""Completeness audit of the v2 raw results (expected vs present runs, duplicates, versions, values).
Writes results_v2/completeness_report.md and .json. Exit code 1 if any paper stage is incomplete."""
from __future__ import annotations

import json
import sys

import numpy as np

import resultsio as rio
from hdshard.version import CODE_VERSION, code_sha256

STAGES = ["stage6_final", "stage7_prior", "stage8_sde", "stage7_drl", "stage7_smart200", "stage8_budget", "stage6_qsearch"]


def random_check(stage="stage6_final"):
    """Random present for every setting/seed of the final grid, with positive default throughput."""
    rnd, need = {}, set()
    for r in rio._read(stage):
        kw = dict(r["kw"]); s = kw.pop("seed")
        k = json.dumps(kw, sort_keys=True)
        need.add((k, s))
        if r["agent"] == "Random" and r["status"] == "ok":
            rnd[(k, s)] = float(np.mean([x["throughput"] for x in r["rows"][1:]]))
    miss = sorted(need - set(rnd))
    return dict(settings_seeds=len(need), random_present=len(rnd), missing=miss,
                min_random_thr=min(rnd.values()) if rnd else None)


def main():
    rep = dict(code_version=CODE_VERSION, code_sha256=code_sha256(), stages=[rio.check(s) for s in STAGES],
               random=random_check())
    ok = True
    md = [f"# Completeness report, raw results {CODE_VERSION}", "",
          f"Code SHA-256 now (hdshard/*.py + run_experiments.py): `{rep['code_sha256']}`. The paper stages were run with "
          "52662a25a51e469cd608da8af7179c5f52c7629905062bab405510344305b0b4; the current hash differs only by the added "
          "stage9_confirm definition (results_v2/confirm_plan.md).", "",
          "Per-run statistics use cycles 1-11 (cycle 0 is decided before any trust history); the RB feasibility count uses all 12 cycles.", "",
          "| stage | expected | records | ok (unique, expected) | missing | duplicates | conflicting | wrong version | legacy_v1 | rows != 12 | non-finite |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    tot_e = tot_ok = 0
    for c in rep["stages"]:
        if "error" in c:
            md.append(f"| {c['stage']} | {c['expected']} | ERROR: {c['error']} |"); ok = False; continue
        tot_e += c["expected"]; tot_ok += c["ok_unique"]
        bad = any(c[f] for f in ("missing", "conflicting", "wrong_version", "legacy", "bad_rows", "nonfinite", "unexpected"))
        ok &= not bad
        md.append(f"| {c['stage']} | {c['expected']} | {c['records']} | {c['ok_unique']} | {len(c['missing'])} | {len(c['duplicates'])} | "
                  f"{len(c['conflicting'])} | {len(c['wrong_version'])} | {len(c['legacy'])} | {len(c['bad_rows'])} | {len(c['nonfinite'])} |")
    md += ["", f"Total: {tot_ok} of {tot_e} expected runs present and ok.", ""]
    rc = rep["random"]
    md += [f"Random reference (stage6_final): {rc['random_present']} of {rc['settings_seeds']} setting/seed pairs present; "
           f"minimum default throughput {rc['min_random_thr']:.4f} (must be > 0); missing: {len(rc['missing'])}.", ""]
    ok &= not rc["missing"] and rc["min_random_thr"] > 0
    for c in rep["stages"]:
        for f in ("missing", "duplicates", "conflicting"):
            if c.get(f):
                md.append(f"- {c['stage']} {f}: " + "; ".join(c[f][:20]))
    md.append("")
    md.append("Verdict: COMPLETE" if ok else "Verdict: INCOMPLETE (see above)")
    import os
    if os.path.exists(os.path.join(rio.RAW, "stage9_confirm.jsonl")):     # reported separately, never pooled
        c, r9 = rio.check("stage9_confirm"), random_check("stage9_confirm")
        rep["confirm"] = dict(stage=c, random=r9)
        bad = any(c[f] for f in ("missing", "conflicting", "wrong_version", "legacy", "bad_rows", "nonfinite", "unexpected"))
        md += ["", "## Independent confirmation (stage9_confirm, seeds 200-219; reported separately)", "",
               f"Expected {c['expected']}, records {c['records']}, ok unique {c['ok_unique']}, missing {len(c['missing'])}, "
               f"duplicates {len(c['duplicates'])}, conflicting {len(c['conflicting'])}, wrong version {len(c['wrong_version'])}, "
               f"legacy {len(c['legacy'])}, rows != 12 {len(c['bad_rows'])}, non-finite {len(c['nonfinite'])}.",
               f"Random reference: {r9['random_present']} of {r9['settings_seeds']} present; minimum default throughput "
               f"{(r9['min_random_thr'] or 0):.4f}.", "",
               "Confirmation verdict: " + ("COMPLETE" if not bad and not r9["missing"] else "INCOMPLETE")]
    open(rio.ROOT + "/results_v2/completeness_report.md", "w").write("\n".join(md) + "\n")
    json.dump(rep, open(rio.ROOT + "/results_v2/completeness_report.json", "w"), indent=1)
    print("\n".join(md))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
