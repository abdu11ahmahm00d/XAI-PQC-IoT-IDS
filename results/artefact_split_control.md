# Artefact removal on the original split (control)

Same grouped splits as the reported run; the artefact columns are dropped from the model matrices only, so the split is unchanged. Deltas are paired by seed against the reported run for the same three seeds.

| Task / model | Macro-F1 (artefacts dropped, same split) | Reported | Paired delta |
|---|---:|---:|---:|
| binary_LightGBM | 0.6544 ± 0.0004 | 0.9105 | -0.2561 |
| binary_RandomForest | 0.6554 ± 0.0005 | 0.9347 | -0.2793 |
| multiclass_LightGBM | 0.4724 ± 0.0011 | 0.8480 | -0.3756 |
| multiclass_RandomForest | 0.4745 ± 0.0015 | 0.8692 | -0.3947 |
