# Software PQC backend provenance and profiling

pqcrypto 1.0.0 at `C:\Users\YourName\AppData\Local\Programs\Python\Python311\Lib\site-packages\pqcrypto\__init__.py`.
CPU: `Intel(R) Core(TM) i7-7700HQ CPU @ 2.80GHz`.
OpenSSL compiler line: `compiler: gcc  -march=nocona -msahf -mtune=generic -O2 -pipe -DTERMIOS -DL_ENDIAN -DOPENSSL_PIC -DOPENSSL_BUILDING_OPENSSL -DNDEBUG` (no AVX2 flag detected).

cProfile partitions Python wrapper self-time from the native extension call:

| Operation | Iterations | Total self (ms) | Python wrapper (ms) | Native call (ms) | Wrapper fraction |
|---|---:|---:|---:|---:|---:|
| ML-DSA-44 sign | 200 | 2271.7 | 0.0 | 2271.2 | 0.00000 |
| ML-KEM-768 encaps | 1000 | 135.3 | 0.0 | 134.8 | 0.00000 |

The Python wrapper accounts for 0.00%-0.00% of self time, so wrapper overhead does not explain the software/native gap; the difference lies inside the compiled implementations. The native OpenSSL build carries no AVX2 flag, so a 'non-SIMD native versus SIMD' story cannot explain the gap on this host either. Neither path is device code: MCU numbers require reference-C (liboqs/PQClean) or MCU suites (pqm4) compiled for the target microcontroller.
