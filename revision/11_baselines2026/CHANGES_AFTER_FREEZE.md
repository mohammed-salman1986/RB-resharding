# Changes after freezing (item 11)

1. 2026-12-18, after the first complete run: FT-DPP greedy MAP overflowed when the kernel became numerically singular
   (the log-det gain of every remaining node ~0, division by ~0 in the incremental Cholesky). NumPy then picked nodes
   from NaN/inf values, i.e. arbitrarily. Fix in `greedy_map`: when the best remaining gain d^2 <= 1e-9, the committee is
   filled with the highest-quality unused nodes (largest L_ii). Only FT-DPP+TH (N_k = N/K) was affected (FT-DPP-half: 0
   cases on 10 seeds x 4 sizes). Its 360 runs were moved to `ftdpp_before_fix.jsonl` and re-run with the fix; all other
   methods' records are unchanged. No other method, parameter or analysis choice was changed.

2. 2026-12-18 (~14:30 UTC), after the frozen plan AND after the results were seen: **FT-DPP+TH and FT-DPP-half+TH are
   excluded from item 11** (expert's item-11 revision, RB_Item11_Revision_AR.pdf, 18 Dec 2026).
   - Reason: our local adaptation replaced FT-DPP's geographic distance by a traffic distance D_ij = 1 - phi_ij / max(phi).
     That substitution does not guarantee that the symmetric kernel L = Q S* Q is positive semi-definite, which the DPP
     model requires. The fallback completion added in change 1 (fill a committee when the Cholesky update stalls) does not
     repair the kernel. The defect belongs to our distance formulation, NOT to the published FT-DPP algorithm.
   - Test: `kernel_psd_check.py` -> `kernel_psd_check.csv/.md` (seeds 1200-1204, 9 settings, 12 cycles, every decision;
     violating = smallest eigenvalue < -1e-8): FT-DPP+TH 531/540 kernels (98.33 %), min eigenvalue -1.7853;
     FT-DPP-half+TH 523/540 (96.85 %), min -1.8016. Same numbers as the expert's independent check. These shares
     describe the checked sample only.
   - Fingerprints at this change: frozen plan text 8e0d0667... (unchanged), frozen v3 code b45e1e9f... (runs),
     v3 code after this change 4c8571b1... (adds methods2026.py, runner list, kernel check; no algorithm changed),
     hdshard_v3/baselines2026.py 13defc4c... (= frozen file + change 1 only).
   - What changed: the method lists in run_baselines2026.py (METHODS = 8 active methods; METHODS_AS_FROZEN kept),
     fig_baselines2026.py and the new analysis analyze_baselines2026_v2.py now come from methods2026.py. Records are filtered
     before any table. New outputs go to out_v2/; the frozen analysis and its outputs stay as they were.
   - What did NOT change: RB, every remaining method, their 2,880 records, the frozen plan and its fingerprint. No new
     runs of the FT-DPP versions; the 720 excluded runs stay in baselines2026.jsonl for audit only, and
     ftdpp_before_fix.jsonl (360 superseded runs) is neither counted nor used.
   - Multiple-comparison family: Holm over the 6 remaining competitors per setting x metric (27 families, 162
     comparisons); the frozen 8-competitor correction is kept as a sensitivity analysis (out_v2/sensitivity_holm.*):
     0 of 162 significance decisions differ.

3. 2026-12-18 (~15:00 UTC), for the expert's GNN-OSS sensitivity study (item 11b, separate seeds 1300-1319):
   hdshard_v3/baselines2026.py (now 30e69097d8befb42...) logs, per GNN-OSS decision, the number of suspects and the mean number of
   accepted non-edge suspect pairs per training step, and has an optional graph-sparsification argument knn (default None =
   unchanged). Neither changes any computation or random draw of the item-11 runs: tests_v3/test_baselines2026.py re-runs
   six stored item-11 records (incl. GNN-OSS+TH) and reproduces them exactly.
