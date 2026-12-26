# Single-output Random Forest projection (ToN-IoT multi-class)

3 seeds, 50 shared alert rows per seed, 250 trees per forest, TreeSHAP mean of 3 repetitions. The projection trains one binary forest per class (one-vs-rest), so every forest has a scalar output.

| Quantity | Mean over seeds |
|---|---:|
| Shared multi-output RF, all classes in one call | 16933.7 ms |
| Single-output RF, one class | 3291.1 ms |
| Single-output RF, all 10 classes | 32910.8 ms |
| LightGBM multi-class, all classes in one call | 1122.5 ms |
| Serialized size, all class forests | 194.6 MB |
| Serialized size, shared forest | 144.5 MB |

## Per-class single-output cost (ms)

| Seed | backdoor | ddos | dos | injection | mitm | normal | password | ransomware | scanning | xss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 42 | 296.26 | 4800.40 | 3754.75 | 5457.28 | 4113.40 | 4165.27 | 2635.61 | 220.59 | 1953.03 | 5254.24 |
| 2024 | 307.23 | 4699.18 | 3882.94 | 5731.52 | 4011.87 | 4041.25 | 2587.69 | 255.95 | 2176.85 | 5444.75 |
| 2025 | 323.88 | 4675.88 | 3953.77 | 5639.86 | 4013.66 | 4146.79 | 2591.34 | 213.65 | 2249.05 | 5134.37 |
