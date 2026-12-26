# Pinned, interleaved timing with bootstrap CIs

Pinned to cores [2, 3, 4, 5] (`[2, 3, 4, 5]`), priority 128, power scheme `Power Scheme GUID: 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c  (High performance)`; CPU frequency {'current': 2800.0, 'min': 0.0, 'max': 2801.0}. 3 sessions x 5 repeats, models interleaved inside each session, 2000 bootstrap resamples of the median.

| Setting | Model | Inference ms/sample [95% CI] | TreeSHAP ms/alert [95% CI] |
|---|---|---:|---:|
| ton_iot_binary | LightGBM | 0.02112 [0.02088, 0.02136] | 5.712 [3.851, 6.160] |
| ton_iot_binary | RandomForest-pruned | 0.00520 [0.00515, 0.00530] | 5.807 [5.724, 5.916] |
| ton_iot_binary | RandomForest | 0.00740 [0.00732, 0.00745] | 76.690 [74.054, 77.821] |
| ton_iot_binary | XGBoost | 0.00409 [0.00406, 0.00411] | 1.461 [1.412, 1.556] |
| unsw_nb15_multiclass | LightGBM | 0.26088 [0.26023, 0.26380] | 56.929 [55.732, 58.814] |
| unsw_nb15_multiclass | RandomForest-pruned | 0.01166 [0.01155, 0.01174] | 16.170 [15.602, 16.353] |
| unsw_nb15_multiclass | RandomForest | 0.02434 [0.02404, 0.02466] | 7117.593 [7077.562, 7372.479] |
| unsw_nb15_multiclass | XGBoost | 0.05132 [0.05123, 0.05154] | 20.955 [20.812, 21.411] |
