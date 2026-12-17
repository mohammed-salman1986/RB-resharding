# v15 -> v15.1 (17 Dec 2026, action plan RB_V15_Action_Plan_AR §7)

No simulator, method, metric, seed or result changed. Only presentation:

1. p-values below 0.001 are printed as `<0.001` (common_analysis.pfmt) in all revision analyses
   (02_onoff, 03_ablation, 05_sizes, 05b, 07_budget, 09_validity). Metric values that are true zeros stay 0.
2. 09_validity: the scale table is written to out_scale.md and is now Supplementary Table S20
   (was "Not yet available"); removed from out_validity.md.
3. Reviewer-window headers corrected to "seeds 200-219 / 300-319".
4. Fig. 4 (make_fig_onoff.py): late-window marker moved from 11.5 to 12.5 (window = decisions 13-44).
5. Paper: conclusion states equal nominal training budget per activation with differing numbers of
   activations (ref. Sec. 6.12 forced training); sacrificial-shard pattern stated for the tested reward
   formulation and as persisting under the graded penalty.
Declarations still contain placeholders pending author-confirmed details.
