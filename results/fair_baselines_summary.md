# Fair baseline comparison (8-seed means)

Capacity-matched baselines under the same splits and feature policy. No test-set tuning.

| Dataset | Task | Model | macro-F1 | Size MB | Infer ms/sample | Pareto |
|---|---|---|---:|---:|---:|---|
| Edge-IIoTset | binary | RandomForest | 0.9132 | 96.9 | 0.0068 | YES |
| Edge-IIoTset | binary | RandomForest-pruned | 0.9055 | 1.3 | 0.0051 | no |
| Edge-IIoTset | binary | ExtraTrees | 0.6572 | 2.9 | 0.0058 | no |
| Edge-IIoTset | binary | LightGBM | 0.9032 | 2.0 | 0.0114 | no |
| Edge-IIoTset | binary | XGBoost | 0.9075 | 0.7 | 0.0032 | YES |
| Edge-IIoTset | multiclass | RandomForest | 0.8092 | 1026.7 | 0.0174 | no |
| Edge-IIoTset | multiclass | RandomForest-pruned | 0.7085 | 4.7 | 0.0128 | YES |
| Edge-IIoTset | multiclass | ExtraTrees | 0.5701 | 18.2 | 0.0138 | no |
| Edge-IIoTset | multiclass | LightGBM | 0.8156 | 36.1 | 0.2612 | no |
| Edge-IIoTset | multiclass | XGBoost | 0.8204 | 12.2 | 0.0520 | YES |
| ToN-IoT | binary | RandomForest | 0.9967 | 16.2 | 0.0062 | YES |
| ToN-IoT | binary | RandomForest-pruned | 0.9882 | 2.5 | 0.0059 | no |
| ToN-IoT | binary | ExtraTrees | 0.7339 | 2.1 | 0.0050 | no |
| ToN-IoT | binary | LightGBM | 0.9955 | 2.0 | 0.0178 | no |
| ToN-IoT | binary | XGBoost | 0.9960 | 0.8 | 0.0033 | YES |
| ToN-IoT | multiclass | RandomForest | 0.9284 | 146.2 | 0.0115 | no |
| ToN-IoT | multiclass | RandomForest-pruned | 0.9042 | 7.9 | 0.0102 | YES |
| ToN-IoT | multiclass | ExtraTrees | 0.4581 | 6.1 | 0.0120 | YES |
| ToN-IoT | multiclass | LightGBM | 0.9457 | 25.5 | 0.2362 | YES |
| ToN-IoT | multiclass | XGBoost | 0.9450 | 9.6 | 0.0432 | YES |
| UNSW-NB15 | binary | RandomForest | 0.9406 | 272.3 | 0.0130 | no |
| UNSW-NB15 | binary | RandomForest-pruned | 0.9156 | 3.4 | 0.0062 | no |
| UNSW-NB15 | binary | ExtraTrees | 0.9090 | 8.9 | 0.0089 | no |
| UNSW-NB15 | binary | LightGBM | 0.9407 | 2.0 | 0.0154 | YES |
| UNSW-NB15 | binary | XGBoost | 0.9365 | 0.8 | 0.0044 | YES |
| UNSW-NB15 | multiclass | RandomForest | 0.6089 | 1073.3 | 0.0351 | no |
| UNSW-NB15 | multiclass | RandomForest-pruned | 0.4779 | 9.3 | 0.0155 | YES |
| UNSW-NB15 | multiclass | ExtraTrees | 0.4052 | 33.1 | 0.0176 | no |
| UNSW-NB15 | multiclass | LightGBM | 0.6279 | 26.4 | 0.2899 | YES |
| UNSW-NB15 | multiclass | XGBoost | 0.5997 | 11.9 | 0.0499 | YES |

Pareto: non-dominated on eight-seed mean macro-F1 versus serialized size among these five methods.
