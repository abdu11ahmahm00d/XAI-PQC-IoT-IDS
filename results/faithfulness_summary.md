# TreeSHAP faithfulness (8 seeds)

Mean +/- SD over seeds 42, 123, 2024, 7, 13, 19, 2025 and 2026.
High Spearman after randomisation means the ranking barely changed; a large occlusion drop means removing top features changed the decision.

| Dataset / task | Model randomisation rho | Data randomisation rho | Occlusion drop | Flip rate |
|---|---|---|---|---|
| ToN-IoT / binary | 0.958 +/- 0.010 | 0.844 +/- 0.034 | 0.01273 | 0.000 |
| ToN-IoT / multiclass | 0.987 +/- 0.004 | 0.942 +/- 0.008 | 0.90355 | 0.916 |
| UNSW-NB15 / binary | 0.791 +/- 0.045 | 0.217 +/- 0.097 | 0.09422 | 0.024 |
| UNSW-NB15 / multiclass | 0.940 +/- 0.019 | 0.556 +/- 0.048 | 0.54232 | 0.726 |
| Edge-IIoTset / binary | 0.983 +/- 0.005 | 0.916 +/- 0.019 | 0.30605 | 0.381 |
| Edge-IIoTset / multiclass | 0.995 +/- 0.001 | 0.961 +/- 0.004 | 0.50558 | 0.624 |

## Reading the result

The model-randomisation test shuffles leaf values while preserving tree structure. If the global |SHAP| ranking stays almost identical, the importance map is not strongly model-dependent. The data-randomisation test refits on permuted labels; a high Spearman there means the ranking survives label permutation and is therefore insensitive, which under Adebayo et al. is a failure of the sanity check, not a pass. The occlusion test replaces the top five features with the training median (numeric) or training mode (ordinal-encoded categorical) and measures the change in predicted-class probability and the class-flip rate.

Report these values as measured. Do not describe TreeSHAP as validated by these tests if the ranking barely changes or occlusion does not move the decision. Methods: arXiv:1810.03292 and arXiv:2002.11097.
