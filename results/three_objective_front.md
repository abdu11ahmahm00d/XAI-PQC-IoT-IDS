# Three-objective Pareto front (8-seed means, seed-independent)

Objectives: maximise macro-F1, minimise serialized size (MB), minimise inference (ms/sample). '2-obj' is the published macro-F1 vs size front; '3-obj' adds latency.

| Dataset / task | 2-obj front | 3-obj front | dropped by latency |
|---|---|---|---|
| Edge-IIoTset binary | LightGBM, RandomForest, XGBoost | LightGBM, RandomForest, XGBoost | none |
| Edge-IIoTset multi-class | RandomForest, RandomForest-pruned, XGBoost | RandomForest, RandomForest-pruned, XGBoost | none |
| ToN-IoT binary | LightGBM, XGBoost | LightGBM, RandomForest, XGBoost | none |
| ToN-IoT multi-class | ExtraTrees, RandomForest, RandomForest-pruned, XGBoost | ExtraTrees, RandomForest, RandomForest-pruned, XGBoost | none |
| UNSW-NB15 binary | LightGBM, XGBoost | LightGBM, RandomForest, XGBoost | none |
| UNSW-NB15 multi-class | LightGBM, RandomForest-pruned, XGBoost | LightGBM, RandomForest, RandomForest-pruned, XGBoost | none |
