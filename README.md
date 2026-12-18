# RB: Risk-Balanced Incremental Resharding for Trust-Aware IoT Blockchains

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25398839.svg)](https://doi.org/10.5281/zenodo.25398839)

Code, analysis scripts and summary outputs for the paper
*Risk-Balanced Incremental Resharding for Trust-Aware IoT Blockchains* (manuscript version v15.3).

The simulator is pure Python + NumPy (no GPU, no deep-learning framework). The DRL baselines use a small NumPy MLP.

## Quick start

    python3 -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    unzip RB_v15_3_raw_records.zip                 # raw records, see below (the tests read some of them)
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python3 tests/run_tests.py                     # original (v2) regression tests
    python3 -m unittest discover -s tests_v3 -v    # revision (v3) tests

Results were produced on Linux with Python 3.13.18 and NumPy 2.5.3 (`ENVIRONMENT_v3.txt`).

## Raw records

The raw per-run records (`*.jsonl`, about 210 MB) are not stored in git. They are published as a separate archive,
`RB_v15_3_raw_records.zip`, attached to the [v15.3 release](https://github.com/mohammed-salman1986/RB-resharding/releases/tag/v15.3)
(and included in the Zenodo archive of that release; it contains every record of v15.1 plus those of Sections 6.14–6.15 and Appendix D). Unzip it in the repository root; it restores every `.jsonl` at its original path
(`results_v1/`, `results_v2/raw/`, `revision/NN_*/`). The analysis scripts need these files; the simulation runners
recreate them if they are missing (see `REPRODUCE_v3.md`). Per-seed summary tables and CSVs are in git.

## Layout

| path | content |
|---|---|
| `hdshard/`, `run_experiments.py`, `tests/`, `results_v1/`, `results_v2/`, table scripts | audited v2 package used for Sections 6.1–6.8 (unchanged; code SHA-256 `af42b119…`) |
| `hdshard_v3/` | revision package: cycle loop that reproduces every v2 record when no new switch is set, RB ablation variants, extra baselines, exact over-limit condition, exact Wilcoxon, resumable runner |
| `tests_v3/` | regression and unit tests for the revision package |
| `revision/NN_*/` | one folder per revision experiment (Sections 6.9–6.13): frozen plan, runner, analysis script, outputs, README |
| `revision/figures/` | Figure 4 with its data and script |
| `revision/11_baselines2026/`, `11b_gnn_sensitivity/`, `11c_hmm_sizes/` | baselines published in 2026 (HMMShard, GNN-OSS; FT-DPP implemented and excluded), GNN-OSS sensitivity, HMMShard size diagnostic (Section 6.15, Appendix D, Tables S21–S22); code in `hdshard_v3/baselines2026.py` and `baselines2026_diag.py` |
| `revision/12_ethereum/` | recorded Ethereum traffic (Section 6.14, Tables S24–S29): trace preparation (`prepare_trace.py`, `hdshard_v3/trace.py`), frozen plans, runners, analysis |
| `revision/13_eth2026/` | the 2026 baselines on Ethereum traffic (Section 6.15, Table S23) |
| `revision/10_delivery/` | supplementary-table builder, manifest, failure log, clean-folder check, `CHANGES_v15_1.md` |
| `reports/RB_supplementary_tables_v4.md` | input of the supplementary builder (Tables S1–S10) |

How to reproduce each table and figure: `REPRODUCE.md` (v2, Sections 6.1–6.8) and `REPRODUCE_v3.md` (revision, Sections 6.9–6.13).
Seeds: `SEEDS_v3.md`. History: `CHANGELOG.md`. File status (original / new / modified): `MANIFEST_v3.csv`.

## Ethereum traffic data

The Ethereum runs use the Ethereum transaction network release of Kondor et al. (Zenodo record 4543269,
https://doi.org/10.5281/zenodo.4543269, CC BY 4.0). The raw files are not redistributed here. `revision/12_ethereum/eth_files.csv`
lists every file with its size, MD5 and URL; download them into a folder, set `ETH_RAW` to it and rebuild the trace windows
(`revision/12_ethereum/prepare_trace.py`, `ETH_SELECTOR=bfs` for the connected sample; `revision/13_eth2026/build_inputs.py`
for seeds 200–219 with a coverage check against the stored values). The synthetic default (`traffic_source="synthetic"`)
reproduces every earlier record exactly.

## Branches

- `main`: the code behind manuscript v15.3 (release v15.3; v15.1 is the tag `v15.1`).
- `rb-adaptive-memory`: an experimental, switch-off-by-default decaying suspicion memory for RB, with its own frozen
  plan, tests and results (`revision/11_memory/`). Its pre-specified benefit criterion was **not** met, so it is not part
  of the paper's method. It is kept as a recorded negative result.

## Notes for this repository copy

- `README.md` (this file) is new. The original v2 README is kept unchanged as `README_v2.md`.
- The internal `reports/` folder of the delivery package is not included, apart from the supplementary input above,
  so `MANIFEST_v3.csv` lists some files that are absent here.

## Citation and license

Author: Mohammed Falah Abbood.

Citation: see `CITATION.cff` (GitHub shows it under "Cite this repository"). The v15.3 release is archived on Zenodo (the earlier v15.1 release: https://doi.org/10.5281/zenodo.25332746):
https://doi.org/10.5281/zenodo.25398839

    Abbood, M. F. (2026). RB: Risk-Balanced Incremental Resharding for Trust-Aware IoT Blockchains
    (code and data, manuscript v15.3) (Version 15.3). Zenodo. https://doi.org/10.5281/zenodo.25398839

License: MIT (see `LICENSE`).
