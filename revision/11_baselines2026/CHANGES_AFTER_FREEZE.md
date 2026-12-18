# Changes after freezing (item 11)

1. 2026-12-18, after the first complete run: FT-DPP greedy MAP overflowed when the kernel became numerically singular
   (the log-det gain of every remaining node ~0, division by ~0 in the incremental Cholesky). NumPy then picked nodes
   from NaN/inf values, i.e. arbitrarily. Fix in `greedy_map`: when the best remaining gain d^2 <= 1e-9, the committee is
   filled with the highest-quality unused nodes (largest L_ii). Only FT-DPP+TH (N_k = N/K) was affected (FT-DPP-half: 0
   cases on 10 seeds x 4 sizes). Its 360 runs were moved to `ftdpp_before_fix.jsonl` and re-run with the fix; all other
   methods' records are unchanged. No other method, parameter or analysis choice was changed.
