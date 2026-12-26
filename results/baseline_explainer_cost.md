# Baseline TreeSHAP cost (seed 42, paired session)

All-class attribution on the same alert rows selected by the LightGBM detector; explainer order alternated across 3 repeats. ms/alert is per-repeat mean +/- SD.

| Dataset / task | LightGBM | RandomForest | RF-pruned | XGBoost | RF / LGBM |
|---|---:|---:|---:|---:|---:|
| ToN-IoT binary | 2.47 | 68.0 | 5.3 | 0.8 | 27.5x |
| ToN-IoT multi-class | 21.49 | 326.0 | 10.7 | 10.1 | 15.2x |
| UNSW-NB15 binary | 3.18 | 2729.2 | 7.7 | 0.9 | 859.5x |
| UNSW-NB15 multi-class | 37.12 | 6378.1 | 14.3 | 15.3 | 171.8x |
| Edge-IIoTset binary | 1.94 | 307.7 | 2.3 | 0.5 | 158.8x |
| Edge-IIoTset multi-class | 24.24 | 2993.8 | 6.0 | 16.4 | 123.5x |
