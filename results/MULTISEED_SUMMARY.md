# Multi-seed findings

n=8 seeds: mean +/- sd (min-max). Cross-dataset macro-F1 is descriptive, not a head-to-head test.

## edge_iiot

Seeds: 7, 13, 19, 42, 123, 2024, 2025, 2026

| task/model | macro-F1 (mean±sd) | F1 | size MB | infer ms | SHAP ms/alert |
|---|---|---|---|---|---|
| binary/LightGBM | 0.9032±0.0100 | 0.9648±0.0046 | 2.0 | 0.0250 | 3.93±1.94 |
| binary/RandomForest | 0.9132±0.0124 | 0.9716±0.0055 | 96.9 | 0.0150 | n/a |
| multiclass/LightGBM | 0.8156±0.0032 | 0.8156±0.0032 | 36.1 | 0.6120 | 41.32±12.05 |
| multiclass/RandomForest | 0.8092±0.0032 | 0.8092±0.0032 | 1026.7 | 0.0380 | n/a |

## ton_iot

Seeds: 7, 13, 19, 42, 123, 2024, 2025, 2026

| task/model | macro-F1 (mean±sd) | F1 | size MB | infer ms | SHAP ms/alert |
|---|---|---|---|---|---|
| binary/LightGBM | 0.9954±0.0038 | 0.9979±0.0017 | 2.0 | 0.0203 | 3.16±0.45 |
| binary/RandomForest | 0.9967±0.0014 | 0.9985±0.0006 | 16.2 | 0.0072 | n/a |
| multiclass/LightGBM | 0.9457±0.0052 | 0.9457±0.0052 | 25.5 | 0.2381 | 26.75±8.18 |
| multiclass/RandomForest | 0.9284±0.0100 | 0.9284±0.0100 | 146.2 | 0.0118 | n/a |

## unsw_nb15

Seeds: 7, 13, 19, 42, 123, 2024, 2025, 2026

| task/model | macro-F1 (mean±sd) | F1 | size MB | infer ms | SHAP ms/alert |
|---|---|---|---|---|---|
| binary/LightGBM | 0.9407±0.0015 | 0.9553±0.0011 | 2.0 | 0.0157 | 7.31±6.56 |
| binary/RandomForest | 0.9406±0.0012 | 0.9570±0.0008 | 272.3 | 0.0143 | n/a |
| multiclass/LightGBM | 0.6279±0.0088 | 0.6279±0.0088 | 26.4 | 0.3975 | 65.48±29.17 |
| multiclass/RandomForest | 0.6089±0.0076 | 0.6089±0.0076 | 1073.3 | 0.0328 | n/a |
