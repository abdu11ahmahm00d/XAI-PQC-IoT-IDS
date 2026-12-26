# ToN-IoT multi-class capacity sweep over eight seeds

One grouped split per seed, shared by every configuration in that seed; macro-F1 on the same test rows, so differences are paired.

| Family | Setting | n | Mean | SD | Min | Max |
|---|---|---:|---:|---:|---:|---:|
| LightGBM | num_leaves=31 | 8 | 0.9465 | 0.0064 | 0.9391 | 0.9612 |
| LightGBM | num_leaves=63 | 8 | 0.9457 | 0.0051 | 0.9405 | 0.9576 |
| LightGBM | num_leaves=127 | 8 | 0.9441 | 0.0054 | 0.9391 | 0.9570 |
| RandomForest | reported (depth=None, leaf=1) | 8 | 0.9284 | 0.0100 | 0.9076 | 0.9413 |
| RandomForest | depth=None, leaf=5 | 8 | 0.9352 | 0.0084 | 0.9245 | 0.9530 |
| RandomForest | depth=12, leaf=5 | 8 | 0.9308 | 0.0080 | 0.9217 | 0.9478 |
| RandomForest | depth=8, leaf=5 | 8 | 0.9042 | 0.0079 | 0.8964 | 0.9209 |
| RandomForest | depth=6, leaf=5 | 8 | 0.7461 | 0.0118 | 0.7318 | 0.7701 |
| XGBoost | max_depth=3 | 8 | 0.9306 | 0.0074 | 0.9216 | 0.9455 |
| XGBoost | max_depth=6 | 8 | 0.9450 | 0.0066 | 0.9377 | 0.9595 |
| XGBoost | max_depth=9 | 8 | 0.9468 | 0.0070 | 0.9417 | 0.9635 |

## Paired differences against the reported configuration

| Comparison | Mean delta | SD | Min | Max |
|---|---:|---:|---:|---:|
| LightGBM | num_leaves=31 vs num_leaves=63 | +0.0008 | 0.0018 | -0.0014 | +0.0037 |
| LightGBM | num_leaves=127 vs num_leaves=63 | -0.0016 | 0.0010 | -0.0030 | -0.0001 |
| RandomForest | depth=None, leaf=5 vs reported (depth=None, leaf=1) | +0.0068 | 0.0086 | -0.0068 | +0.0201 |
| RandomForest | depth=12, leaf=5 vs reported (depth=None, leaf=1) | +0.0023 | 0.0082 | -0.0096 | +0.0158 |
| RandomForest | depth=8, leaf=5 vs reported (depth=None, leaf=1) | -0.0243 | 0.0082 | -0.0335 | -0.0093 |
| RandomForest | depth=6, leaf=5 vs reported (depth=None, leaf=1) | -0.1823 | 0.0141 | -0.1995 | -0.1610 |
| XGBoost | max_depth=3 vs max_depth=6 | -0.0145 | 0.0032 | -0.0197 | -0.0105 |
| XGBoost | max_depth=9 vs max_depth=6 | +0.0018 | 0.0033 | -0.0055 | +0.0040 |
