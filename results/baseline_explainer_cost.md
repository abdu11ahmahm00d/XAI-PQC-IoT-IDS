# Baseline TreeSHAP cost (seed 42, paired session)

All-class attribution on the same alert rows selected by the LightGBM detector; explainer order alternated across 3 repeats. ms/alert is per-repeat mean +/- SD.

| Dataset / task | LightGBM | RandomForest | RF-pruned | XGBoost | RF / LGBM |
|---|---:|---:|---:|---:|---:|
| ToN-IoT binary | 3.14 | 70.2 | 5.2 | 0.8 | 22.3x |
| ToN-IoT multi-class | 22.56 | 398.3 | 12.2 | 11.2 | 17.7x |
| UNSW-NB15 binary | 3.44 | 2771.1 | 7.7 | 0.9 | 805.6x |
| UNSW-NB15 multi-class | 38.93 | 6575.1 | 14.1 | 15.0 | 168.9x |
| Edge-IIoTset binary | 1.79 | 321.5 | 2.3 | 0.4 | 179.4x |
| Edge-IIoTset multi-class | 23.22 | 2592.2 | 5.8 | 10.3 | 111.6x |
