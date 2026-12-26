# Alert protocol: measured sign/verify and end-to-end cost (8 seeds)

Envelope `ids-alert/1`: canonical JSON with model artifact hash and top-5 local SHAP; signed, then AES-256-GCM over the length-prefixed payload. Session key from ML-KEM-768 (or ECDH-P256) + HKDF-SHA256. All times in ms per alert, mean of per-alert measurements.

| Dataset / task | Variant | Sign | Verify | Sender | Receiver | Total | Wire B |
|---|---|---:|---:|---:|---:|---:|---:|
| ToN-IoT / binary | ml_dsa_44+ml_kem_768 | 12.920 | 0.279 | 13.019 | 0.288 | 13.307 | 3016 |
| ToN-IoT / binary | ecdsa_p256+ecdh_p256 | 0.145 | 0.122 | 0.185 | 0.127 | 0.312 | 667 |
| ToN-IoT / multiclass | ml_dsa_44+ml_kem_768 | 13.158 | 0.282 | 13.255 | 0.292 | 13.547 | 3025 |
| ToN-IoT / multiclass | ecdsa_p256+ecdh_p256 | 0.137 | 0.119 | 0.176 | 0.124 | 0.299 | 676 |
| UNSW-NB15 / binary | ml_dsa_44+ml_kem_768 | 13.819 | 0.296 | 13.922 | 0.306 | 14.229 | 3021 |
| UNSW-NB15 / binary | ecdsa_p256+ecdh_p256 | 0.144 | 0.124 | 0.185 | 0.129 | 0.314 | 672 |
| UNSW-NB15 / multiclass | ml_dsa_44+ml_kem_768 | 13.906 | 0.300 | 14.009 | 0.311 | 14.320 | 3014 |
| UNSW-NB15 / multiclass | ecdsa_p256+ecdh_p256 | 0.150 | 0.131 | 0.195 | 0.136 | 0.330 | 665 |
| Edge-IIoTset / binary | ml_dsa_44+ml_kem_768 | 12.718 | 0.272 | 12.811 | 0.282 | 13.093 | 3024 |
| Edge-IIoTset / binary | ecdsa_p256+ecdh_p256 | 0.132 | 0.116 | 0.170 | 0.120 | 0.290 | 675 |
| Edge-IIoTset / multiclass | ml_dsa_44+ml_kem_768 | 13.913 | 0.301 | 14.019 | 0.312 | 14.330 | 3034 |
| Edge-IIoTset / multiclass | ecdsa_p256+ecdh_p256 | 0.159 | 0.134 | 0.204 | 0.138 | 0.342 | 685 |

Sender = canonicalisation + signature + AEAD encrypt. Receiver = AEAD decrypt + signature verify + schema/allow-list checks. Total is the per-alert authentication path only; add inference and TreeSHAP for the full detect-to-verify budget.
