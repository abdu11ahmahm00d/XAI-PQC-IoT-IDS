# Paired seed differences (LightGBM minus Random Forest)

Eight paired seeds per dataset/task. Diff = LightGBM - Random Forest on the same seed.

| Dataset | Task | Metric | Mean diff | SD diff | NB interval | p (NB) | LGBM wins |
|---|---|---|---:|---:|---|---:|---:|
| Edge-IIoTset | binary | f1 | -0.0068 | 0.0079 | [-0.0180, +0.0043] | 0.1902 | 2/8 |
| Edge-IIoTset | binary | macro_f1 | -0.0100 | 0.0176 | [-0.0348, +0.0148] | 0.3717 | 2/8 |
| Edge-IIoTset | multiclass | macro_f1 | +0.0063 | 0.0024 | [+0.0029, +0.0098] | 0.0034 | 8/8 |
| ToN-IoT | binary | f1 | -0.0006 | 0.0012 | [-0.0023, +0.0011] | 0.4533 | 2/8 |
| ToN-IoT | binary | macro_f1 | -0.0013 | 0.0026 | [-0.0050, +0.0025] | 0.4490 | 2/8 |
| ToN-IoT | multiclass | macro_f1 | +0.0173 | 0.0074 | [+0.0068, +0.0278] | 0.0060 | 8/8 |
| UNSW-NB15 | binary | f1 | -0.0017 | 0.0011 | [-0.0034, -0.0001] | 0.0430 | 0/8 |
| UNSW-NB15 | binary | macro_f1 | +0.0001 | 0.0015 | [-0.0021, +0.0023] | 0.8962 | 5/8 |
| UNSW-NB15 | multiclass | macro_f1 | +0.0190 | 0.0071 | [+0.0087, +0.0292] | 0.0032 | 8/8 |

Reading: the interval and p-value use the Nadeau-Bengio correction for eight overlapping resamples of one shared dataset, so they are not population confidence intervals; a naive t interval over the same differences is narrower. A sign count of 8/8 or 0/8 means the ordering held on every seed.
