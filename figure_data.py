"""Data behind the paper's figures, from results_v2/tables/tables_paper.csv (itself from results_v2/raw).
fig2_throughput.csv: throughput/Random per setting and method (Figure 2 plots RB and selected comparators).
fig3_honest_exposure.csv: honest nodes per cycle in over-limit shards, 100/8, h=30 (Figure 3)."""
import csv
import resultsio as rio

rows = list(csv.DictReader(open(rio.table_path("tables_paper.csv"))))
with open(rio.table_path("fig2_throughput.csv"), "w") as fh:
    fh.write("setting,method,thr_over_random,ci_lo_of_RB_minus_method,ci_hi_of_RB_minus_method,holm_p\n")
    for r in rows:
        fh.write(f"\"{r['setting']}\",{r['method']},{r['thr']},{r['thr_lo']},{r['thr_hi']},{r['thr_p']}\n")
with open(rio.table_path("fig3_honest_exposure.csv"), "w") as fh:
    fh.write("method,honest_nodes_in_over_limit_shards,over_limit_rate\n")
    for r in rows:
        if r["setting"] == "100/8, h=30":
            fh.write(f"{r['method']},{r['hon_over']},{r['over']}\n")
print("figure data written")
