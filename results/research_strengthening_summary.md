# Research strengthening summary

Post-hoc analyses on saved models and ledgers (no retraining).

## R2 Binary operational analysis (LightGBM, 8-seed mean ± SD)

| Dataset | ROC AUC | PR AUC | ECE | TPR@FPR0.1% | TPR@FPR1% |
|---|---:|---:|---:|---:|---:|
| ToN-IoT | 0.9999 ± 0.0000 | 1.0000 ± 0.0000 | 0.0021 ± 0.0020 | 0.969 ± 0.048 | 0.998 ± 0.003 |
| UNSW-NB15 | 0.9913 ± 0.0002 | 0.9953 ± 0.0001 | 0.0178 ± 0.0007 | 0.824 ± 0.006 | 0.898 ± 0.003 |
| Edge-IIoTset | 0.9909 ± 0.0002 | 0.9981 ± 0.0000 | 0.0444 ± 0.0023 | 0.860 ± 0.002 | 0.870 ± 0.003 |

## R3 Top confusions for weak classes (row-normalised, seed-averaged)

### ToN-IoT
- mitm: recall 0.869; predicted as: dos 0.052, normal 0.030, password 0.016
- xss: recall 0.940; predicted as: injection 0.036, normal 0.011, ddos 0.008
- ransomware: recall 0.994; predicted as: dos 0.003, normal 0.003, xss 0.000

### UNSW-NB15
- backdoor: recall 0.454; predicted as: dos 0.461, analysis 0.030, exploits 0.030
- analysis: recall 0.108; predicted as: dos 0.460, backdoor 0.278, normal 0.134
- dos: recall 0.656; predicted as: backdoor 0.187, exploits 0.106, analysis 0.020
- worms: recall 0.693; predicted as: exploits 0.211, shellcode 0.029, fuzzers 0.025

### Edge-IIoTset
- fingerprinting: recall 0.006; predicted as: port_scanning 0.523, ddos_http 0.288, uploading 0.060
- uploading: recall 0.606; predicted as: ddos_http 0.153, port_scanning 0.090, password 0.046
- ddos_http: recall 0.771; predicted as: uploading 0.075, sql_injection 0.049, password 0.040
- sql_injection: recall 0.729; predicted as: ddos_http 0.108, password 0.063, xss 0.034

## R4 Alert-path budget, detect -> explain -> sign (ms, 8-seed means)

| Dataset | Task | Inference | TreeSHAP | ML-DSA sign | Total | SHAP share |
|---|---|---:|---:|---:|---:|---:|
| ToN-IoT | binary | 0.020 | 3.16 | 12.68 | 15.86 | 19.9% |
| ToN-IoT | multiclass | 0.238 | 26.75 | 12.68 | 39.67 | 67.4% |
| UNSW-NB15 | binary | 0.016 | 7.31 | 12.68 | 20.01 | 36.5% |
| UNSW-NB15 | multiclass | 0.398 | 65.48 | 12.68 | 78.56 | 83.3% |
| Edge-IIoTset | binary | 0.025 | 3.93 | 12.68 | 16.64 | 23.6% |
| Edge-IIoTset | multiclass | 0.612 | 41.32 | 12.68 | 54.61 | 75.7% |
