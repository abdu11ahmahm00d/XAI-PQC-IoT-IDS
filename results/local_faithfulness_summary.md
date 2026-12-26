# Local-alert TreeSHAP occlusion (8 seeds)

Per-alert top-5 features replaced with the training median (numeric) or training mode (ordinal-encoded categorical), compared with a per-alert random-5 control and a fixed global top-5 on the same alerts.

| Dataset / task | Local drop | Local flip | Random-5 drop | Random-5 flip | Global drop | Global flip |
|---|---:|---:|---:|---:|---:|---:|
| ToN-IoT / binary | 0.01091 ± 0.00795 | 0.007 | 0.00620 ± 0.00506 | 0.005 | 0.01273 | 0.000 |
| ToN-IoT / multiclass | 0.90807 ± 0.02689 | 0.916 | 0.17440 ± 0.03144 | 0.171 | 0.90355 | 0.916 |
| UNSW-NB15 / binary | 0.09135 ± 0.01512 | 0.042 | 0.01002 ± 0.00468 | 0.014 | 0.09422 | 0.024 |
| UNSW-NB15 / multiclass | 0.57505 ± 0.01936 | 0.770 | 0.08308 ± 0.02080 | 0.179 | 0.50376 | 0.653 |
| Edge-IIoTset / binary | 0.47214 ± 0.02553 | 0.560 | 0.00727 ± 0.00659 | 0.010 | 0.30605 | 0.381 |
| Edge-IIoTset / multiclass | 0.79646 ± 0.02461 | 0.922 | 0.11897 ± 0.02623 | 0.163 | 0.63772 | 0.756 |

Reading: the fair control for local relevance is the per-alert random-5 occlusion, not the fixed global top-5 (choosing each alert's own top-5 makes local>global expected by construction). Larger local than random-5 drop/flip indicates the per-alert attributions rank decision-critical features above chance. Report as measured; do not upgrade global-ranking claims unless the data support it.
