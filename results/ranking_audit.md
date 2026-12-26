# Ranking audit: path-dependent vs interventional TreeSHAP (seed 42)

Both rankings are computed on the same alert rows, the same model and the same `feature_names` vector. CIs are 95% percentile bootstrap over alerts (2,000 resamples).

| Dataset / task | n | global Spearman (95% CI) | per-alert top-5 (95% CI) | global top-5 (95% CI) |
|---|---:|---:|---:|---:|
| ToN-IoT binary | 200 | 0.950 [0.944, 0.954] | 0.91 [0.89, 0.92] | 1.00 [0.80, 1.00] |
| ToN-IoT multi-class | 50 | 0.962 [0.945, 0.966] | 0.82 [0.81, 0.84] | 1.00 [0.80, 1.00] |
| UNSW-NB15 binary | 200 | 0.951 [0.936, 0.956] | 0.82 [0.81, 0.84] | 0.80 [0.80, 1.00] |
| UNSW-NB15 multi-class | 50 | 0.927 [0.908, 0.948] | 0.87 [0.84, 0.90] | 1.00 [0.80, 1.00] |
| Edge-IIoTset binary | 200 | 0.930 [0.929, 0.931] | 0.93 [0.92, 0.94] | 1.00 [1.00, 1.00] |
| Edge-IIoTset multi-class | 50 | 0.933 [0.927, 0.942] | 0.94 [0.91, 0.96] | 1.00 [0.80, 1.00] |

The global top-5 overlap is 0.80 to 1.00 and the global Spearman correlation is 0.914 to 0.969: the two estimators largely agree globally as well as per alert. The earlier 0.00 global figure in `interventional_shap.json` came from intersecting feature indices with feature-name strings in `32_interventional_shap.py`; that indexing error is fixed and both rankings use the same feature_names vector.
