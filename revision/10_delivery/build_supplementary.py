"""Build Supplementary material v5 (markdown) = v4 tables S1-S10 unchanged + new tables S2b, S11-S20.
Inputs are the generated outputs of each revision item; nothing is typed by hand except the short headers.
Usage: python3 revision/10_delivery/build_supplementary.py <v4.md> <out.md>"""
import os, sys, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(R)
v4, out = sys.argv[1], sys.argv[2]

def body(path, drop_title=True, shift=1):
    """Read a generated markdown file, drop its first '# ' title and shift headings down by `shift` levels."""
    p = os.path.join(R, path) if not os.path.isabs(path) else path
    if not os.path.exists(p):
        return "_Not yet available: %s_\n" % path
    lines = open(p, encoding="utf-8").read().splitlines()
    if drop_title and lines and lines[0].startswith("# "):
        lines = lines[1:]
    res = []
    for l in lines:
        m = re.match(r"^(#+) ", l)
        res.append(("#" * (len(m.group(1)) + shift) + l[len(m.group(1)):]) if m else l)
    return "\n".join(res).strip() + "\n"

NEW = [
 ("Table S2b. Honest nodes in over-limit shards with 30% attackers: paired tests (seeds 100–119)",
  "Moved here from the main text (reviewer item 09). Code version v2-audited.", os.path.join(ROOT, "results_v2/tables/hon_over_30.md")),
 ("Table S11. Exact over-limit condition and repair floor (item 04)",
  "Checks the corrected condition H−FP+FN > f and the floor Vmin = max(0, H−C) on all stored RB decisions.", "04_proof/condition_check.md"),
 ("Table S12. Training budget, activations and decision time of the DRL baselines (item 07)",
  "From the v2 raw records. Activations = cycles in which the risk evaluator triggered training.", "07_budget/training_budget.md"),
 ("Table S13. Isolating residual-risk balancing (item 03; new seeds 500–539, plan frozen before the runs)",
  "", "03_ablation/out_ablation.md"),
 ("Table S14. Closest incremental baselines (item 05b; new seeds 700–739)", "", "05b_baselines/out_baselines.md"),
 ("Table S15. Long on-off attacks, 45 decisions (item 02; new seeds 400–439, plan frozen before the runs)",
  "", "02_onoff/out/confirm_tables.md"),
 ("Table S15b. Factor effects in the long on-off test (item 02)", "", "02_onoff/out/confirm_factors.md"),
 ("Table S16. Shard-size policy (item 05; new seeds 600–639)", "", "05_sizes/out_sizes_methods.md"),
 ("Table S17. TbDd-PPO with only the security penalty changed (item 05; new seeds 750–769)", "", "05b_baselines/out_tbdd_penalty.md"),
 ("Table S18. DRL baselines on the confirmation seeds, original vs forced triggering (item 07; seeds 200–219)", "", "07_budget/out_drl_confirm.md"),
 ("Table S19. Validity checks: second trust model, spam discarding vs extra load, migration cost (item 09)", "", "09_validity/out_validity.md"),
 ("Table S20. Scale beyond 200 nodes / 8 shards (item 09; seeds 900–904)", "", "09_validity/out_scale.md"),
]
src = open(v4, encoding="utf-8").read()
src = src.replace("# Supplementary material: RB resharding", "# Supplementary material v5: RB resharding (revision after the expert report of 17 Dec 2026)", 1)
old_s8 = "(cycle 0 is decided before any trust history)"
assert old_s8 in src, "S8 cycle-0 sentence not found"
src = src.replace(old_s8, "(cycle 0 is decided after three warm-up episodes and one trust update, so its trust history is short; "
                  "corrected in v5, reviewer item 09)")
parts = [src.rstrip() + "\n"]
parts.append("\n# Part 2. Revision experiments (code package v3-revision; v2 package unchanged)\n\n"
             "All Part 2 tables: seed = unit of analysis; exact paired Wilcoxon (dynamic-programming computation of the same exact test); "
             "Holm correction inside each setting × metric family; seed-bootstrap 95% CIs (20,000 resamples, seed 20261217). "
             "Significance is reported separately from the size of the difference. Plans, their SHA-256 fingerprints and UTC times "
             "are in the code package (revision/*/plan_*.md, plan_freeze.json, CHANGES_AFTER_FREEZE.md).\n")
for title, note, path in NEW:
    parts.append("\n## %s\n\n%s%s" % (title, (note + "\n\n") if note else "", body(path, shift=1)))
open(out, "w", encoding="utf-8").write("\n".join(parts))
print("written", out)
