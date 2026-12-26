# Artefact removal on the original split (control)

Same grouped splits as the reported run; the artefact columns are dropped from the model matrices only, so the split is unchanged. Deltas are paired by seed against the reported run for the same three seeds.

| Task / model | Macro-F1 (artefacts dropped, same split) | Reported | Paired delta |
|---|---:|---:|---:|
| binary_LightGBM | 0.6546 ± 0.0035 | 0.9019 | -0.2473 |
| binary_RandomForest | 0.6557 ± 0.0037 | 0.9055 | -0.2497 |
| multiclass_LightGBM | 0.4522 ± 0.0209 | 0.8175 | -0.3653 |
| multiclass_RandomForest | 0.4540 ± 0.0208 | 0.8100 | -0.3560 |
