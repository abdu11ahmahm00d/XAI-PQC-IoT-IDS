# Paired LightGBM vs Random-Forest TreeSHAP cost (seed 42, ToN-IoT, 200 alerts)

Both explainers were timed in one process on the same alert rows, alternating order between repeats, so the ratios are insensitive to session load. Random-Forest trees are shared across classes, so it has no single-class number; its all-class cost is compared both with LightGBM all-class (like for like) and with the alerted-class attribution the alert path actually needs. Absolute values remain host-dependent.

| Task | K | LGBM alerted (ms) | LGBM all (ms) | RF all (ms) | RF / LGBM all | RF / LGBM alerted |
|---|---:|---:|---:|---:|---:|---:|
| binary | 1 | 3.09 | 3.09 | 76.30 | 25.0x | 25.0x |
| multiclass | 10 | 2.57 | 27.12 | 373.00 | 13.8x | 145.9x |

| Task | LGBM trees | LGBM leaves/tree | RF trees | RF nodes/tree | LGBM infer (ms) | RF infer (ms) |
|---|---:|---:|---:|---:|---:|---:|
| binary | 300 | 63 | 200 | 1061 | 0.0291 | 0.0124 |
| multiclass | 4000 | 59 | 250 | 4100 | 0.3636 | 0.0182 |

- binary: per-repeat RF/LGBM-all ratio 24.96 (SD 2.99); RF/alerted 24.96 (SD 2.99); alert order [True, False, True].
- multiclass: per-repeat RF/LGBM-all ratio 13.84 (SD 1.24); RF/alerted 145.88 (SD 17.32); alert order [True, False, True].
