"""Over-limit shards over time, condition B_p8 (confirmation seeds 1100-1139): RB original / fixed 0.5 / adaptive and
Hybrid original. Input out/confirm_by_decision.csv. Output out/fig_memory_B.png/.pdf and out/fig_memory_B_data.csv."""
import csv, os, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "out")
S = [(("RB", "orig"), "RB (v15)", "#257de0", "o"), (("RB", "fixed"), "RB + memory, fixed α=0.5", "#f47230", "s"),
     (("RB", "adaptive"), "RB + adaptive memory", "#00b894", "^"), (("Hybrid", "orig"), "Hybrid (v15)", "#f2a600", "D")]
acc = collections.defaultdict(list); phase = {}
for r in csv.DictReader(open(os.path.join(O, "confirm_by_decision.csv"))):
    if r["condition"] != "B_p8":
        continue
    d = int(r["cycle"]); acc[((r["method"], r["memory"]), d)].append(int(r["corrupted"])); phase[d] = r["phase_on"] == "True"
dec = sorted(phase)
fig, ax = plt.subplots(figsize=(7.2, 3.3))
for d in dec:
    if phase[d]:
        ax.axvspan(d - .5, d + .5, color="#eeeeee", lw=0, zorder=0)
ax.axvline(12.5, color="#555555", lw=.8, ls=":")
ax.text(12.7, 23.5, "late window →", fontsize=7.5, color="#333333", va="top")
series = {}
for key, lab, col, mk in S:
    y = [100 * sum(acc[(key, d)]) / (8 * len(acc[(key, d)])) for d in dec]
    series[lab] = y
    ax.plot(dec, y, color=col, lw=2, marker=mk, ms=3.5, mec="white", mew=.5, label=lab, zorder=3)
ends = sorted((series[l][-1], l) for _, l, _, _ in S); pos = []
for v, l in ends:
    pos.append(max(v, pos[-1] + 1.7) if pos else v)
for (v, l), yl in zip(ends, pos):
    ax.annotate(l.split(" (")[0].replace("RB + memory, fixed α=0.5", "fixed α").replace("RB + adaptive memory", "adaptive"),
                (dec[-1], v), xytext=(dec[-1] + .9, yl), fontsize=7, color="#222222", va="center")
ax.set_xlabel("decision (cycle)"); ax.set_ylabel("over-limit shards (%)")
ax.set_xlim(-.7, dec[-1] + 6); ax.set_ylim(-.5, 24)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color="#e5e5e5", lw=.6); ax.tick_params(labelsize=8)
ax.legend(fontsize=7, ncol=2, frameon=False, loc="upper left", bbox_to_anchor=(0, 1.2))
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(os.path.join(O, "fig_memory_B." + ext), dpi=200)
with open(os.path.join(O, "fig_memory_B_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["decision", "colluding"] + [l for _, l, _, _ in S])
    for i, d in enumerate(dec):
        w.writerow([d, int(phase[d])] + [f"{series[l][i]:.3f}" for _, l, _, _ in S])
print("ok")
