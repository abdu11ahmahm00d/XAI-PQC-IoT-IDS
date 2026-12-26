# MLP baseline (8-seed means)

One hidden layer of 64 units, standardised features, early stopping; same grouped split and seeds as every other model.

| Dataset | Task | macro-F1 | F1 | Size MB | Infer ms/sample |
|---|---|---:|---:|---:|---:|
| Edge-IIoTset | binary | 0.7818 | 0.9464 | 0.1 | 0.0007 |
| Edge-IIoTset | multiclass | 0.5513 | 0.5513 | 0.1 | 0.0011 |
| ToN-IoT | binary | 0.9784 | 0.9903 | 0.1 | 0.0006 |
| ToN-IoT | multiclass | 0.5701 | 0.5701 | 0.1 | 0.0009 |
| UNSW-NB15 | binary | 0.9211 | 0.9436 | 0.1 | 0.0008 |
| UNSW-NB15 | multiclass | 0.4453 | 0.4453 | 0.1 | 0.0010 |
