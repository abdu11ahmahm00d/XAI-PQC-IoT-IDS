# Model complexity and common compact format (seed 42)

`compact-tree-v1`: canonical nested-list trees `[feature, threshold, left, right]` or `[[leaf_values]]` (floats rounded to 7 decimals), gzip-9 compressed. Structural counts are library-independent; joblib bytes are library-specific.

| Dataset / task | Model | Trees | Nodes | Leaves | Mean depth | joblib MB | compact MB | compact SHA-256 (12) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| ton_iot binary | LightGBM | 300 | 37,500 | 18,900 | 10.88 | 1.98 | 0.12 | 41acb91a7ba0 |
| ton_iot binary | RandomForest | 200 | 212,166 | 106,183 | 13.93 | 16.26 | 0.43 | 027508c24796 |
| ton_iot binary | RandomForest-pruned | 200 | 32,352 | 16,276 | 7.04 | 2.55 | 0.13 | 2cf31461422a |
| ton_iot binary | ExtraTrees | 200 | 26,712 | 13,456 | 8.76 | 2.12 | 0.13 | a919ab8ed428 |
| ton_iot binary | XGBoost | 300 | 19,452 | 9,876 | 5.48 | 0.82 | 0.06 | 44346a0a0809 |
| ton_iot multi-class | LightGBM | 4000 | 469,944 | 236,972 | 9.68 | 25.47 | 1.50 | dc5ebc5c59a7 |
| ton_iot multi-class | RandomForest | 250 | 1,025,036 | 512,643 | 17.40 | 140.88 | 2.86 | 84f3c96cb613 |
| ton_iot multi-class | RandomForest-pruned | 250 | 57,494 | 28,872 | 7.40 | 8.01 | 0.49 | 55aaea0dda43 |
| ton_iot multi-class | ExtraTrees | 250 | 43,330 | 21,790 | 9.11 | 6.06 | 0.34 | 33d6092a3eab |
| ton_iot multi-class | XGBoost | 4000 | 217,884 | 110,942 | 5.34 | 9.58 | 0.70 | 1b6ab43d05db |
| unsw_nb15 binary | LightGBM | 300 | 37,500 | 18,900 | 10.64 | 1.97 | 0.15 | 68dddf202e94 |
| unsw_nb15 binary | RandomForest | 200 | 3,574,564 | 1,787,382 | 24.02 | 272.79 | 9.78 | fe9475865d14 |
| unsw_nb15 binary | RandomForest-pruned | 200 | 42,910 | 21,555 | 7.42 | 3.35 | 0.22 | 90dc929117e4 |
| unsw_nb15 binary | ExtraTrees | 200 | 115,268 | 57,734 | 10.49 | 8.87 | 0.59 | e8542b3a64f9 |
| unsw_nb15 binary | XGBoost | 300 | 19,902 | 10,101 | 5.56 | 0.84 | 0.07 | dbdf6ed88b16 |
| unsw_nb15 multi-class | LightGBM | 4000 | 499,366 | 251,683 | 9.90 | 26.41 | 2.17 | 0b0d1fe59635 |
| unsw_nb15 multi-class | RandomForest | 250 | 7,824,082 | 3,912,166 | 22.84 | 1074.58 | 32.48 | 0dfb8a090115 |
| unsw_nb15 multi-class | RandomForest-pruned | 250 | 65,520 | 32,885 | 7.58 | 9.11 | 0.73 | 312c5d68b802 |
| unsw_nb15 multi-class | ExtraTrees | 250 | 239,454 | 119,852 | 10.80 | 33.00 | 2.01 | 27b1aad1e6f6 |
| unsw_nb15 multi-class | XGBoost | 4000 | 291,900 | 147,950 | 5.62 | 11.98 | 1.13 | 07e21d67372b |
| edge_iiot binary | LightGBM | 300 | 37,482 | 18,891 | 10.95 | 1.99 | 0.13 | 0bf135d67ea7 |
| edge_iiot binary | RandomForest | 200 | 1,277,954 | 639,077 | 29.31 | 97.58 | 3.32 | 3aceba30a456 |
| edge_iiot binary | RandomForest-pruned | 200 | 16,738 | 8,469 | 6.84 | 1.36 | 0.07 | fdd1b034ac03 |
| edge_iiot binary | ExtraTrees | 200 | 36,768 | 18,484 | 10.17 | 2.88 | 0.22 | 735653aed9e7 |
| edge_iiot binary | XGBoost | 300 | 14,368 | 7,334 | 5.29 | 0.66 | 0.05 | 3c2f7aae8008 |
| edge_iiot multi-class | LightGBM | 6000 | 672,224 | 339,112 | 10.31 | 36.06 | 2.40 | 730cfa8d538d |
| edge_iiot multi-class | RandomForest | 250 | 5,854,256 | 2,927,253 | 29.23 | 1027.40 | 18.18 | 5ea04bd1c9d9 |
| edge_iiot multi-class | RandomForest-pruned | 250 | 26,758 | 13,504 | 7.05 | 4.82 | 0.24 | 288afb8aac62 |
| edge_iiot multi-class | ExtraTrees | 250 | 105,010 | 52,630 | 10.59 | 18.55 | 1.09 | 78367fd9671d |
| edge_iiot multi-class | XGBoost | 6000 | 259,704 | 132,852 | 5.26 | 12.19 | 0.89 | fe4a08694557 |
