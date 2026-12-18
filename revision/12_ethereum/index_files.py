"""Document every raw file used: URL, size, MD5 (from Zenodo, verified on download), SHA-256, block and time range,
row count and corrupt lines.  -> eth_files.csv"""
import csv, datetime as dt, os
from common_eth import HERE
from hdshard_v3 import trace as T
RAW = os.environ.get("ETH_RAW", "/home/user/work/eth/raw")
rows = list(csv.DictReader(open(os.path.join(HERE, "eth_files.csv"))))
utc = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
for r in rows:
    p = os.path.join(RAW, r["file"])
    a, nc = T.load_file(p)
    r.update(sha256=T.sha256_file(p), rows=len(a), corrupt_lines=nc, first_block=int(a[:, 3].min()), last_block=int(a[:, 3].max()),
             first_ts=int(a[:, 2].min()), last_ts=int(a[:, 2].max()), first_utc=utc(int(a[:, 2].min())), last_utc=utc(int(a[:, 2].max())))
    print(r["file"], r["rows"], r["first_utc"], r["last_utc"], flush=True)
rows.sort(key=lambda r: int(r["first_block"]))
gaps = [(x["file"], y["file"], int(y["first_block"]) - int(x["last_block"]) - 1) for x, y in zip(rows, rows[1:])
        if int(y["first_block"]) - int(x["last_block"]) > 1]
with open(os.path.join(HERE, "eth_files.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("block gaps between consecutive files:", gaps or "none")
