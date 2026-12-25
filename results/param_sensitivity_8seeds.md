# ToN-IoT multi-class capacity sweep over eight seeds

One grouped split per seed, shared by every configuration in that seed; macro-F1 on the same test rows, so differences are paired.

| Family | Setting | n | Mean | SD | Min | Max |
|---|---|---:|---:|---:|---:|---:|
| LightGBM | num_leaves=31 | 8 | 0.8197 | 0.0013 | 0.8177 | 0.8219 |
| LightGBM | num_leaves=63 | 8 | 0.8192 | 0.0016 | 0.8174 | 0.8224 |
| LightGBM | num_leaves=127 | 8 | 0.8193 | 0.0011 | 0.8177 | 0.8213 |
| RandomForest | reported (depth=None, leaf=1) | 8 | 0.9023 | 0.0701 | 0.8171 | 0.9571 |
| RandomForest | depth=None, leaf=5 | 8 | 0.8075 | 0.0015 | 0.8058 | 0.8101 |
| RandomForest | depth=12, leaf=5 | 8 | 0.8046 | 0.0019 | 0.8020 | 0.8076 |
| RandomForest | depth=8, leaf=5 | 8 | 0.7769 | 0.0026 | 0.7740 | 0.7809 |
| RandomForest | depth=6, leaf=5 | 8 | 0.6466 | 0.0035 | 0.6435 | 0.6547 |
| XGBoost | max_depth=3 | 8 | 0.9190 | 0.0466 | 0.8037 | 0.9380 |
| XGBoost | max_depth=6 | 8 | 0.8333 | 0.0472 | 0.8151 | 0.9501 |
| XGBoost | max_depth=9 | 8 | 0.8860 | 0.0709 | 0.8187 | 0.9532 |

## Paired differences against the reported configuration

| Comparison | Mean delta | SD | Min | Max |
|---|---:|---:|---:|---:|
| LightGBM | num_leaves=31 vs num_leaves=63 | +0.0005 | 0.0009 | -0.0008 | +0.0015 |
| LightGBM | num_leaves=127 vs num_leaves=63 | +0.0001 | 0.0010 | -0.0012 | +0.0016 |
| RandomForest | depth=None, leaf=5 vs reported (depth=None, leaf=1) | -0.0948 | 0.0698 | -0.1501 | -0.0097 |
| RandomForest | depth=12, leaf=5 vs reported (depth=None, leaf=1) | -0.0977 | 0.0706 | -0.1547 | -0.0114 |
| RandomForest | depth=8, leaf=5 vs reported (depth=None, leaf=1) | -0.1254 | 0.0713 | -0.1831 | -0.0373 |
| RandomForest | depth=6, leaf=5 vs reported (depth=None, leaf=1) | -0.2557 | 0.0698 | -0.3135 | -0.1711 |
| XGBoost | max_depth=3 vs max_depth=6 | +0.0857 | 0.0607 | -0.0132 | +0.1194 |
| XGBoost | max_depth=9 vs max_depth=6 | +0.0527 | 0.0982 | -0.1286 | +0.1358 |
