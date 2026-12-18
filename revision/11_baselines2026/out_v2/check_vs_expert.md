# Automatic check against the expert's values

| item | method | metric | expected | ours | match |
|---|---|---|---|---|---|
| rb_better_count | HMMShard+TH | thr_rel | 9 | 9 | yes |
| rb_better_count | HMMShard-high+TH | thr_rel | 9 | 9 | yes |
| rb_better_count | GNN-OSS+TH | thr_rel | 9 | 9 | yes |
| rb_better_count | HMMShard+TH | over | 8 | 8 | yes |
| rb_better_count | HMMShard-high+TH | over | 9 | 9 | yes |
| rb_better_count | GNN-OSS+TH | over | 9 | 9 | yes |
| ns_count | HMMShard+TH | over | 1 | 1 | yes |
| ns_count | HMMShard-high+TH | over | 0 | 0 | yes |
| ns_count | GNN-OSS+TH | over | 0 | 0 | yes |
| ns_setting | HMMShard+TH | over | 30% | 30% | yes |
| mean_over_rb | HMMShard+TH | 30% | 20.09 | 20.09 | yes |
| mean_over_method | HMMShard+TH | 30% | 20.20 | 20.20 | yes |
| families | all | all | 27 | 27 | yes |
| comparisons | all | all | 162 | 162 | yes |
| decisions_changed_vs_holm8 | all | all | 0 | 0 | yes |
| psd_violating | FT-DPP+TH | kernels | 531/540 | 531/540 | yes |
| psd_violating | FT-DPP-half+TH | kernels | 523/540 | 523/540 | yes |
| psd_min_eig | FT-DPP+TH | kernels | -1.7853 | -1.7853 | yes |
| psd_min_eig | FT-DPP-half+TH | kernels | -1.8016 | -1.8016 | yes |

Mismatches: 0
