# Pinned, interleaved timing with bootstrap CIs

Pinned to cores [2, 3, 4, 5] (`[2, 3, 4, 5]`), priority 128, power scheme `Power Scheme GUID: 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c  (High performance)`; CPU frequency {'current': 2800.0, 'min': 0.0, 'max': 2801.0}. 3 sessions x 5 repeats, models interleaved inside each session, 2000 bootstrap resamples of the median.

| Setting | Model | Inference ms/sample [95% CI] | TreeSHAP ms/alert [95% CI] |
|---|---|---:|---:|
| ton_iot_binary | LightGBM | 0.02250 [0.02162, 0.02319] | 4.116 [3.682, 6.059] |
| ton_iot_binary | RandomForest-pruned | 0.00504 [0.00486, 0.00543] | 5.631 [5.542, 5.798] |
| ton_iot_binary | RandomForest | 0.00732 [0.00722, 0.00740] | 70.793 [67.338, 84.282] |
| ton_iot_binary | XGBoost | 0.00396 [0.00395, 0.00397] | 1.362 [1.350, 1.384] |
| unsw_nb15_multiclass | LightGBM | 0.26770 [0.25308, 0.27452] | 59.160 [54.334, 66.567] |
| unsw_nb15_multiclass | RandomForest-pruned | 0.01268 [0.01171, 0.01312] | 16.299 [15.950, 17.533] |
| unsw_nb15_multiclass | RandomForest | 0.02429 [0.02381, 0.02452] | 7321.849 [7215.615, 7697.433] |
| unsw_nb15_multiclass | XGBoost | 0.05145 [0.05037, 0.05546] | 20.894 [20.457, 22.482] |
