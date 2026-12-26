# Deletion curves: local-SHAP order vs random order (8 seeds)

| Dataset / task | Local AUC drop | Random AUC drop | Gap | Local drop@10 | Random drop@10 |
|---|---:|---:|---:|---:|---:|
| ToN-IoT / binary | 0.0015 | 0.0109 | -0.0094 | 0.0000 | 0.0130 |
| ToN-IoT / multiclass | 0.8448 | 0.4692 | +0.3756 | 0.8918 | 0.3200 |
| UNSW-NB15 / binary | 0.2383 | 0.0596 | +0.1788 | 0.2012 | 0.0220 |
| UNSW-NB15 / multiclass | 0.6187 | 0.2854 | +0.3332 | 0.6470 | 0.1859 |
| Edge-IIoTset / binary | 0.5074 | 0.0893 | +0.4182 | 0.5344 | 0.0341 |
| Edge-IIoTset / multiclass | 0.7588 | 0.3532 | +0.4056 | 0.7940 | 0.2585 |

AUC drop is the k-averaged predicted-class probability drop over k=1,3,5,10,20,30.
Positive gap means local SHAP order removes decision-critical features faster than random.
