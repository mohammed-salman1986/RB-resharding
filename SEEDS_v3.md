# Seeds

| seeds | use | code |
|---|---|---|
| 0–19 | development of RB and its variants (v1/v2) | v2 |
| 100–119 | final test (paper Sections 6.1–6.7) | v2 |
| 200–219 | independent confirmation (Section 6.8); item 07 DRL confirmation re-uses them on request of the reviewer | v2 / v3 |
| 300–319 | reviewer's exploratory extension (reproduced in revision/02_onoff, exploratory only) | v3 |
| 400–439 | item 02, long on-off confirmatory test | v3 |
| 500–539 | item 03, ablation of residual-risk balancing | v3 |
| 600–639 | item 05, shard-size policy | v3 |
| 700–739 | item 05b, closest incremental baselines | v3 |
| 750–769 | item 05b, TbDd binary vs graded penalty | v3 |
| 800–839 | item 09, second trust model (Beta reputation) | v3 |
| 850–889 | item 09, spam load vs discard, cross-shard cost | v3 |
| 900–904 | item 09, scale (time and memory) | v3 |
| 1000–1002 | item 11, development of the 2026 baselines (exploration only) | v3 |
| 1200–1239 | item 11, baselines published in 2026 | v3 |
| 1300–1319 | item 11b, GNN-OSS sensitivity (development seeds, separate from the test) | v3 |
| 1400–1439 | item 11c, HMMShard shard-size diagnostic | v3 |
| 100–119, 200–219 (Ethereum) | sections 6.14 and item 13: trace segments of the recorded Ethereum traffic (`revision/12_ethereum/`, `revision/13_eth2026/`) | v3 |

A seed fixes the dishonest set, the communities and the initial allocation; traffic/drift and voting use separate
streams (`[seed, 2026, 1]`, `[seed, 2026, 2]`). New random streams of v3: shuffled weights `[seed, 10101, path]`
(the reviewer's own path `[seed, 10101]`), shard-size shuffle uses the same draws as v2. Bootstrap: 20,000 resamples, seed 20261217.
None of the seeds ≥ 400 was used for development or tuning.
