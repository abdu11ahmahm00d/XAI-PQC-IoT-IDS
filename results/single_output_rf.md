# Single-output Random Forest projection (ToN-IoT multi-class)

3 seeds, 50 shared alert rows per seed, 250 trees per forest, TreeSHAP mean of 3 repetitions. The projection trains one binary forest per class (one-vs-rest), so every forest has a scalar output.

| Quantity | Mean over seeds |
|---|---:|
| Shared multi-output RF, all classes in one call | 18959.8 ms |
| Single-output RF, one class | 3704.2 ms |
| Single-output RF, all 10 classes | 37041.5 ms |
| LightGBM multi-class, all classes in one call | 1212.1 ms |
| Serialized size, all class forests | 217.2 MB |
| Serialized size, shared forest | 163.6 MB |

## Per-class single-output cost (ms)

| Seed | backdoor | ddos | dos | injection | mitm | normal | password | ransomware | scanning | xss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 42 | 257.62 | 4969.10 | 3570.77 | 7690.28 | 4363.77 | 4540.54 | 2701.28 | 203.08 | 2524.50 | 6988.13 |
| 2024 | 279.65 | 5807.38 | 3834.87 | 6708.59 | 4050.83 | 4011.40 | 2675.52 | 194.08 | 2212.82 | 7374.68 |
| 2025 | 289.40 | 5222.88 | 4022.38 | 6876.38 | 3852.47 | 4124.57 | 2640.26 | 203.44 | 2227.60 | 6706.25 |
