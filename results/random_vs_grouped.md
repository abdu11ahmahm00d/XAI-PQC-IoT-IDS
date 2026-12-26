# Random versus grouped split (8 seeds, mean +/- SD)

Random split from `_pre_grouped_archive/results/findings_all.json`; grouped split
from `results/findings_all.json`. Multi-class metric is macro-F1; binary is F1.
Same seeds and hyperparameters; only the split changed.

| Dataset | Task | Model | Random | Grouped | Change |
|---|---|---|---:|---:|---:|
| ToN-IoT | binary | LightGBM | 0.9987 +/- 0.0001 | 0.9979 +/- 0.0017 | -0.0007 |
| ToN-IoT | binary | Random Forest | 0.9987 +/- 0.0001 | 0.9985 +/- 0.0006 | -0.0002 |
| ToN-IoT | multiclass | LightGBM | 0.9543 +/- 0.0016 | 0.9457 +/- 0.0052 | -0.0086 |
| ToN-IoT | multiclass | Random Forest | 0.9533 +/- 0.0014 | 0.9284 +/- 0.0100 | -0.0248 |
| UNSW-NB15 | binary | LightGBM | 0.9577 +/- 0.0008 | 0.9553 +/- 0.0011 | -0.0025 |
| UNSW-NB15 | binary | Random Forest | 0.9615 +/- 0.0008 | 0.9570 +/- 0.0008 | -0.0045 |
| UNSW-NB15 | multiclass | LightGBM | 0.5927 +/- 0.0077 | 0.6279 +/- 0.0088 | +0.0351 |
| UNSW-NB15 | multiclass | Random Forest | 0.5847 +/- 0.0091 | 0.6089 +/- 0.0076 | +0.0242 |
| Edge-IIoTset | binary | LightGBM | 0.9695 +/- 0.0008 | 0.9648 +/- 0.0046 | -0.0048 |
| Edge-IIoTset | binary | Random Forest | 0.9801 +/- 0.0005 | 0.9716 +/- 0.0055 | -0.0085 |
| Edge-IIoTset | multiclass | LightGBM | 0.8312 +/- 0.0015 | 0.8156 +/- 0.0032 | -0.0157 |
| Edge-IIoTset | multiclass | Random Forest | 0.8297 +/- 0.0014 | 0.8092 +/- 0.0032 | -0.0205 |
