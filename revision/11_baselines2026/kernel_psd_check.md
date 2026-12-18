# FT-DPP kernel PSD check (our adaptation; seeds 1200-1204, 9 settings, 12 cycles)

Violating = smallest eigenvalue < -1e-08.

| version | kernels | violating | share | smallest eigenvalue |
|---|---|---|---|---|
| FT-DPP+TH | 540 | 531 | 98.33% | -1.7853 |
| FT-DPP-half+TH | 540 | 523 | 96.85% | -1.8016 |

| version | setting | kernels | violating |
|---|---|---|---|
| FT-DPP+TH | 50/4 h=10 | 60 | 57 |
| FT-DPP+TH | 100/4 h=20 | 60 | 60 |
| FT-DPP+TH | 200/8 h=40 | 60 | 60 |
| FT-DPP+TH | 100/8 h=20 | 60 | 60 |
| FT-DPP+TH | sigma=0.05 | 60 | 58 |
| FT-DPP+TH | sigma=0.10 | 60 | 58 |
| FT-DPP+TH | on-off 2 | 60 | 58 |
| FT-DPP+TH | on-off 8 | 60 | 60 |
| FT-DPP+TH | 30% | 60 | 60 |
| FT-DPP-half+TH | 50/4 h=10 | 60 | 56 |
| FT-DPP-half+TH | 100/4 h=20 | 60 | 60 |
| FT-DPP-half+TH | 200/8 h=40 | 60 | 60 |
| FT-DPP-half+TH | 100/8 h=20 | 60 | 57 |
| FT-DPP-half+TH | sigma=0.05 | 60 | 58 |
| FT-DPP-half+TH | sigma=0.10 | 60 | 57 |
| FT-DPP-half+TH | on-off 2 | 60 | 58 |
| FT-DPP-half+TH | on-off 8 | 60 | 57 |
| FT-DPP-half+TH | 30% | 60 | 60 |
