# Attribution-baseline occlusion (8 seeds)

Each ranking's top-5 features replaced with the training median (numeric) or mode (categorical) on the same 200 alerts per model.

| Dataset / task | Local drop | Local flip | Gain drop | Gain flip | Perm drop | Perm flip | Random drop | Random flip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ToN-IoT / binary | 0.0109 | 0.007 | 0.0023 | 0.001 | 0.0043 | 0.001 | 0.0062 | 0.005 |
| ToN-IoT / multiclass | 0.9081 | 0.916 | 0.7999 | 0.813 | 0.8298 | 0.846 | 0.1744 | 0.171 |
| UNSW-NB15 / binary | 0.0913 | 0.042 | 0.0239 | 0.022 | 0.0371 | 0.034 | 0.0100 | 0.014 |
| UNSW-NB15 / multiclass | 0.5750 | 0.770 | 0.5138 | 0.672 | 0.5272 | 0.693 | 0.0831 | 0.179 |
| Edge-IIoTset / binary | 0.4721 | 0.560 | 0.3393 | 0.481 | 0.1341 | 0.154 | 0.0073 | 0.010 |
| Edge-IIoTset / multiclass | 0.7965 | 0.922 | 0.6477 | 0.767 | 0.5429 | 0.664 | 0.1190 | 0.163 |

Reading: each global ranking is a fixed top-5, so it is a stronger control than the per-alert random-5 draw. If local SHAP does not beat gain and permutation occlusion, the local claim is not diagnostic. The paired tests compare local against each ranking on the same seeds (t-test, k-1 df; sign counts are in the findings JSON).
