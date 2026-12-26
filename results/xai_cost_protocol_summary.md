# Explanation cost: all classes vs the predicted class

TreeSHAP returns one attribution per class. The all-class column is what a single `shap_values` call costs on a K-class booster; the predicted column is the cost of the one attribution an alert actually needs, measured with a one-output slice of the same trees.

| Dataset / task | K | Inference (ms) | SHAP all classes (ms) | SHAP predicted (ms) | x inference (all) | x inference (pred) |
|---|---:|---:|---:|---:|---:|---:|
| edge_iiot / binary | 1 | 0.0167 | 3.62 +/- 1.97 | 3.62 +/- 1.97 | 226.1 | 226.1 |
| edge_iiot / multiclass | 15 | 0.4757 | 35.13 +/- 6.80 | 2.57 +/- 0.53 | 76.0 | 5.5 |
| ton_iot / binary | 1 | 0.0206 | 3.26 +/- 0.13 | 3.26 +/- 0.13 | 158.3 | 158.3 |
| ton_iot / multiclass | 10 | 0.2857 | 25.82 +/- 0.30 | 2.44 +/- 0.05 | 90.4 | 8.6 |
| unsw_nb15 / binary | 1 | 0.0148 | 4.39 +/- 0.31 | 4.39 +/- 0.31 | 296.9 | 296.9 |
| unsw_nb15 / multiclass | 10 | 0.2586 | 52.02 +/- 14.87 | 4.93 +/- 1.05 | 201.3 | 19.0 |

## Alert-rate budget (single thread)

| Dataset / task | max alerts/s (all) | max alerts/s (pred) | CPU fraction at 10 alerts/s (all) | at 10 alerts/s (pred) |
|---|---:|---:|---:|---:|
| edge_iiot / binary | 276.5 | 276.5 | 0.04 | 0.04 |
| edge_iiot / multiclass | 28.5 | 388.9 | 0.35 | 0.03 |
| ton_iot / binary | 306.4 | 306.4 | 0.03 | 0.03 |
| ton_iot / multiclass | 38.7 | 409.4 | 0.26 | 0.02 |
| unsw_nb15 / binary | 227.7 | 227.7 | 0.04 | 0.04 |
| unsw_nb15 / multiclass | 19.2 | 202.7 | 0.52 | 0.05 |

## Per-seed spread (predicted class)

| Dataset / task | median | min | max |
|---|---:|---:|---:|
| edge_iiot / binary | 2.84 | 2.50 | 8.33 |
| edge_iiot / multiclass | 2.51 | 1.91 | 3.46 |
| ton_iot / binary | 3.20 | 3.14 | 3.51 |
| ton_iot / multiclass | 2.45 | 2.38 | 2.54 |
| unsw_nb15 / binary | 4.30 | 4.00 | 4.84 |
| unsw_nb15 / multiclass | 4.61 | 4.31 | 7.48 |
