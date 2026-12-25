# Reference-C (PQClean clean) PQC benchmark

PQClean commit `0586a824fc0d49df0b6b6e9179d8d15d06d0974f`; compiled with MSVC `/O2` and no SIMD flags; 1,000 iterations for KEM operations, 200 for signing. Shared-secret match: True; signature verifies: True.

| Operation | Mean (ms) | Median (ms) | p95 (ms) | SD (ms) |
|---|---:|---:|---:|---:|
| ml_kem_768_keygen | 0.1163 | 0.1020 | 0.1964 | 0.0335 |
| ml_kem_768_encaps | 0.1540 | 0.1436 | 0.2410 | 0.0364 |
| ml_kem_768_decaps | 0.1626 | 0.1463 | 0.2197 | 0.0398 |
| ml_dsa_44_sign | 0.7101 | 0.5901 | 1.5238 | 0.3961 |
