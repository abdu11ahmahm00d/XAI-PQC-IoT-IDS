# Model complexity and common compact format (seed 42)

`compact-tree-v1`: canonical nested-list trees `[feature, threshold, left, right]` or `[[leaf_values]]` (floats rounded to 7 decimals), gzip-9 compressed. Structural counts are library-independent; joblib bytes are library-specific.

| Dataset / task | Model | Trees | Nodes | Leaves | Mean depth | joblib MB | compact MB | compact SHA-256 (12) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| ton_iot binary | LightGBM | 300 | 37,500 | 18,900 | 10.74 | 1.98 | 0.12 | 34c0651883f7 |
| ton_iot binary | RandomForest | 200 | 208,672 | 104,436 | 13.72 | 16.00 | 0.42 | 63aa0919e776 |
| ton_iot binary | RandomForest-pruned | 200 | 32,568 | 16,384 | 7.06 | 2.56 | 0.13 | 4bcdc049cefc |
| ton_iot binary | ExtraTrees | 200 | 31,308 | 15,754 | 8.89 | 2.47 | 0.15 | 6e9a4c876013 |
| ton_iot binary | XGBoost | 300 | 19,626 | 9,963 | 5.49 | 0.83 | 0.06 | 625e94d70f2b |
| ton_iot multi-class | LightGBM | 4000 | 469,576 | 236,788 | 9.73 | 25.43 | 1.50 | e869e18f8b84 |
| ton_iot multi-class | RandomForest | 250 | 1,192,712 | 596,481 | 17.95 | 163.90 | 3.27 | 1285c1322bf7 |
| ton_iot multi-class | RandomForest-pruned | 250 | 57,288 | 28,769 | 7.41 | 7.98 | 0.49 | 1cd32219987a |
| ton_iot multi-class | ExtraTrees | 250 | 48,182 | 24,216 | 9.21 | 6.73 | 0.38 | 527e59c53e77 |
| ton_iot multi-class | XGBoost | 4000 | 218,708 | 111,354 | 5.35 | 9.60 | 0.71 | c73d04becee9 |
| unsw_nb15 binary | LightGBM | 300 | 37,500 | 18,900 | 10.44 | 1.97 | 0.15 | 07ec82cc2933 |
| unsw_nb15 binary | RandomForest | 200 | 3,577,698 | 1,788,949 | 23.92 | 273.03 | 9.79 | 3d5bb10d847e |
| unsw_nb15 binary | RandomForest-pruned | 200 | 43,680 | 21,940 | 7.44 | 3.41 | 0.22 | b36ec0f1d97b |
| unsw_nb15 binary | ExtraTrees | 200 | 114,416 | 57,308 | 10.48 | 8.81 | 0.58 | 65d68515550c |
| unsw_nb15 binary | XGBoost | 300 | 19,846 | 10,073 | 5.56 | 0.84 | 0.07 | fbceb30dc12a |
| unsw_nb15 multi-class | LightGBM | 4000 | 499,746 | 251,873 | 9.95 | 26.41 | 2.16 | af86bfccdf61 |
| unsw_nb15 multi-class | RandomForest | 250 | 7,859,016 | 3,929,633 | 22.93 | 1079.38 | 32.55 | a0206477cc93 |
| unsw_nb15 multi-class | RandomForest-pruned | 250 | 67,242 | 33,746 | 7.59 | 9.35 | 0.75 | bfb81b9f6f04 |
| unsw_nb15 multi-class | ExtraTrees | 250 | 242,702 | 121,476 | 10.80 | 33.44 | 2.04 | 294931b6bb2e |
| unsw_nb15 multi-class | XGBoost | 4000 | 292,648 | 148,324 | 5.62 | 12.00 | 1.14 | 6c6d6012dc78 |
| edge_iiot binary | LightGBM | 300 | 37,480 | 18,890 | 10.80 | 1.98 | 0.13 | 54b15c1aa521 |
| edge_iiot binary | RandomForest | 200 | 1,291,752 | 645,976 | 29.88 | 98.63 | 3.35 | ea647c78e4aa |
| edge_iiot binary | RandomForest-pruned | 200 | 16,420 | 8,310 | 6.81 | 1.33 | 0.07 | 441f023ea6c1 |
| edge_iiot binary | ExtraTrees | 200 | 39,060 | 19,630 | 10.19 | 3.06 | 0.23 | 2832d5250b1e |
| edge_iiot binary | XGBoost | 300 | 13,774 | 7,037 | 5.28 | 0.64 | 0.04 | fb34f5396cc4 |
| edge_iiot multi-class | LightGBM | 6000 | 669,074 | 337,537 | 10.28 | 35.91 | 2.38 | 32def57f27f1 |
| edge_iiot multi-class | RandomForest | 250 | 5,812,556 | 2,906,403 | 29.75 | 1020.09 | 18.06 | 4a42f24f7821 |
| edge_iiot multi-class | RandomForest-pruned | 250 | 25,698 | 12,974 | 7.02 | 4.63 | 0.24 | ab3837815321 |
| edge_iiot multi-class | ExtraTrees | 250 | 106,584 | 53,417 | 10.58 | 18.82 | 1.08 | d71b9b16d809 |
| edge_iiot multi-class | XGBoost | 6000 | 261,764 | 133,882 | 5.27 | 12.25 | 0.90 | 9d76ac095377 |
