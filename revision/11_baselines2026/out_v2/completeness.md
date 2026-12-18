# Item 11 v2 — completeness

- records in baselines2026.jsonl: 3600 (active 2880, excluded FT-DPP versions 720, other 0)
- ftdpp_before_fix.jsonl: not read (superseded runs; not counted)
- unique active keys: 2880 (expected 2,880 = 8 x 9 x 40); duplicates: 0
- status not ok: 0; runs without exactly cycles 0-11: 0
- missing (setting, method, seed): 0; unexpected: 0
- invalid denominators (Random throughput <= 0): 0
- incomplete pairs (RB, competitor, Random) before the seed intersection: 0
- means use cycles 1-11 (cycle 0 excluded)

| setting | Random | RB | HMMShard | HMMShard-high | GNN-OSS | NCSA-NP-a | SDE | Trust-based |
|---|---|---|---|---|---|---|---|---|
| 50/4 h=10 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| 100/4 h=20 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| 200/8 h=40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| 100/8 h=20 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| sigma=0.05 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| sigma=0.10 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| on-off 2 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| on-off 8 | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| 30% | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
