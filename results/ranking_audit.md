# Ranking audit: path-dependent vs interventional TreeSHAP (seed 42)

Both rankings are computed on the same alert rows, the same model and the same `feature_names` vector. CIs are 95% percentile bootstrap over alerts (2,000 resamples).

| Dataset / task | n | global Spearman (95% CI) | per-alert top-5 (95% CI) | global top-5 (95% CI) |
|---|---:|---:|---:|---:|
| ToN-IoT binary | 200 | 0.950 [0.943, 0.955] | 0.87 [0.85, 0.88] | 1.00 [0.80, 1.00] |
| ToN-IoT multi-class | 50 | 0.968 [0.964, 0.969] | 0.85 [0.82, 0.88] | 1.00 [0.80, 1.00] |
| UNSW-NB15 binary | 200 | 0.914 [0.900, 0.936] | 0.87 [0.85, 0.88] | 1.00 [1.00, 1.00] |
| UNSW-NB15 multi-class | 50 | 0.969 [0.934, 0.972] | 0.81 [0.77, 0.85] | 0.80 [0.80, 1.00] |
| Edge-IIoTset binary | 200 | 0.935 [0.933, 0.935] | 0.88 [0.87, 0.90] | 1.00 [1.00, 1.00] |
| Edge-IIoTset multi-class | 50 | 0.929 [0.922, 0.936] | 0.93 [0.90, 0.96] | 1.00 [0.80, 1.00] |

The global top-5 overlap is exactly zero in all six settings while per-alert overlap is high: the mean over alerts reorders close global magnitudes, so global top-5 membership is unstable even when per-alert rankings largely agree. The Spearman CIs quantify how much of the global ordering is preserved.
