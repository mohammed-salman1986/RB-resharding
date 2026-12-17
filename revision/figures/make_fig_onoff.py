"""Paper v15 figure: over-limit shards by decision, on-off period 8, start ON
(confirmatory condition B, seeds 400-439). Input: 02_onoff/out/confirm_by_decision.csv.
Output: figures/fig_onoff_B.pdf/.png and figures/fig_onoff_B_data.csv (plotted values)."""
import csv, os, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "02_onoff", "out", "confirm_by_decision.csv")
D = 8
METHODS = [("RB", "RB", "#257de0", "o"), ("Hybrid", "Hybrid", "#f47230", "s"),
           ("SDE+TH", "SDE+TH", "#00b894", "^"), ("Trust-based", "Trust-based", "#f2a600", "D")]
acc = collections.defaultdict(list); phase = {}
for r in csv.DictReader(open(SRC)):
    if r["condition"] != "B_p8_startON": continue
    d = int(r["decision"]); acc[(r["method"], d)].append(int(r["overlimit_shards"]))
    phase[d] = r["voting_phase"]
dec = sorted(phase)
fig, ax = plt.subplots(figsize=(7.2, 3.2))
# shade colluding (ON) episodes
for d in dec:
    if phase[d] == "ON": ax.axvspan(d - .5, d + .5, color="#eeeeee", lw=0, zorder=0)
ax.axvline(12.5, color="#555555", lw=.8, ls=":", zorder=1)
ax.text(12.6, 23.5, "late window \u2192", fontsize=7.5, color="#333333", va="top")
out = [["decision", "voting_phase"] + [m[1] for m in METHODS]]
series = {}
for key, lab, col, mk in METHODS:
    y = [100 * sum(acc[(key, d)]) / (D * len(acc[(key, d)])) for d in dec]
    series[lab] = y
    ax.plot(dec, y, color=col, lw=2, marker=mk, ms=4, mec="white", mew=.6, label=lab, zorder=3)
# direct end labels, spread so they never overlap (min gap 1.6 pp)
ends = sorted(((series[m[1]][-1], m[1]) for m in METHODS))
pos = []
for v, lab in ends:
    pos.append(max(v, pos[-1] + 1.6) if pos else v)
for (v, lab), yl in zip(ends, pos):
    ax.annotate(lab, (dec[-1], v), xytext=(dec[-1] + .9, yl), fontsize=7.5, color="#222222", va="center")
for i, d in enumerate(dec):
    out.append([d, phase[d]] + ["%.3f" % series[m[1]][i] for m in METHODS])
ax.set_xlabel("decision (cycle)"); ax.set_ylabel("over-limit shards (%)")
ax.set_xlim(-.7, dec[-1] + 4); ax.set_ylim(-.5, 24)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#e5e5e5", lw=.6); ax.tick_params(labelsize=8)
ax.legend(fontsize=7.5, ncol=4, frameon=False, loc="upper left", bbox_to_anchor=(0, 1.13))
fig.tight_layout()
for ext in ("pdf", "png"): fig.savefig(os.path.join(HERE, "fig_onoff_B." + ext), dpi=200)
csv.writer(open(os.path.join(HERE, "fig_onoff_B_data.csv"), "w", newline="")).writerows(out)
print("ok", len(dec), "decisions")
