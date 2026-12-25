/* Reference-C (PQClean "clean") benchmark for ML-KEM-768 and ML-DSA-44.
 *
 * Purpose (T-035): the manuscript compares a Python/Rust software backend with
 * OpenSSL's C provider and cannot say whether the gap is algorithmic,
 * implementation-specific or SIMD-related. This harness runs the portable
 * reference C implementation, compiled by MSVC with default scalar code
 * generation, on the same host. Prototypes below mirror PQClean's api.h
 * constants for ml-kem-768 and ml-dsa-44.
 *
 * Emits one JSON object on stdout; the Python driver parses it.
 */
#include <windows.h>
#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define KEM_SK 2400
#define KEM_PK 1184
#define KEM_CT 1088
#define KEM_SS 32

#define SIG_PK 1312
#define SIG_SK 2560
#define SIG_BYTES 2420

extern int PQCLEAN_MLKEM768_CLEAN_crypto_kem_keypair(uint8_t *pk, uint8_t *sk);
extern int PQCLEAN_MLKEM768_CLEAN_crypto_kem_enc(uint8_t *ct, uint8_t *ss, const uint8_t *pk);
extern int PQCLEAN_MLKEM768_CLEAN_crypto_kem_dec(uint8_t *ss, const uint8_t *ct, const uint8_t *sk);

extern int PQCLEAN_MLDSA44_CLEAN_crypto_sign_keypair(uint8_t *pk, uint8_t *sk);
extern int PQCLEAN_MLDSA44_CLEAN_crypto_sign_signature(uint8_t *sig, size_t *siglen,
                                                       const uint8_t *m, size_t mlen,
                                                       const uint8_t *sk);
extern int PQCLEAN_MLDSA44_CLEAN_crypto_sign_verify(const uint8_t *sig, size_t siglen,
                                                    const uint8_t *m, size_t mlen,
                                                    const uint8_t *pk);

#define MAX_ITERS 2000

static int cmp_double(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

static double now_us(void) {
    static LARGE_INTEGER freq;
    static int init = 0;
    LARGE_INTEGER c;
    if (!init) { QueryPerformanceFrequency(&freq); init = 1; }
    QueryPerformanceCounter(&c);
    return (double)c.QuadPart * 1e6 / (double)freq.QuadPart;
}

/* Summarises and prints one series, then reuses the buffer for the next one. */
static void report(const char *name, double *v, int n, int *first) {
    double sum = 0.0, sq = 0.0;
    qsort(v, (size_t)n, sizeof(double), cmp_double);
    for (int i = 0; i < n; i++) sum += v[i];
    double mean = sum / n;
    for (int i = 0; i < n; i++) sq += (v[i] - mean) * (v[i] - mean);
    double sd = (n > 1) ? sqrt(sq / (n - 1)) : 0.0;
    double median = (n % 2) ? v[n / 2] : 0.5 * (v[n / 2 - 1] + v[n / 2]);
    double p95 = v[(int)(0.95 * (n - 1))];
    printf("%s\n    \"%s\": {\"iters\": %d, \"mean_us\": %.3f, \"median_us\": %.3f, "
           "\"p95_us\": %.3f, \"min_us\": %.3f, \"max_us\": %.3f, \"sd_us\": %.3f}",
           *first ? "" : ",", name, n, mean, median, p95, v[0], v[n - 1], sd);
    *first = 0;
}

int main(int argc, char **argv) {
    int iters = (argc > 1) ? atoi(argv[1]) : 1000;
    if (iters < 1 || iters > MAX_ITERS) iters = 1000;

    uint8_t *pk = malloc(KEM_PK), *sk = malloc(KEM_SK), *ct = malloc(KEM_CT);
    uint8_t *ss1 = malloc(KEM_SS), *ss2 = malloc(KEM_SS);
    uint8_t *spk = malloc(SIG_PK), *ssk = malloc(SIG_SK), *sig = malloc(SIG_BYTES);
    uint8_t msg[32] = "toniot-pqc-reference-c";
    double *buf = malloc(sizeof(double) * MAX_ITERS);
    if (!pk || !sk || !ct || !ss1 || !ss2 || !spk || !ssk || !sig || !buf) return 2;

    /* Warm-up keeps page faults and cold caches out of the measured blocks. */
    for (int i = 0; i < 30; i++) {
        PQCLEAN_MLKEM768_CLEAN_crypto_kem_keypair(pk, sk);
        PQCLEAN_MLKEM768_CLEAN_crypto_kem_enc(ct, ss1, pk);
    }
    size_t siglen = 0;
    for (int i = 0; i < 5; i++) {
        PQCLEAN_MLDSA44_CLEAN_crypto_sign_keypair(spk, ssk);
        PQCLEAN_MLDSA44_CLEAN_crypto_sign_signature(sig, &siglen, msg, sizeof(msg), ssk);
    }

    int kem_ok = 1, sig_ok = 1, first = 1;
    printf("{\n  \"language\": \"C\", \"implementation\": \"PQClean clean (reference)\",\n");
    printf("  \"compiler\": \"MSVC cl /O2 (no SIMD flags)\",\n");
    printf("  \"operations\": {");

    for (int i = 0; i < iters; i++) {
        double t0 = now_us();
        PQCLEAN_MLKEM768_CLEAN_crypto_kem_keypair(pk, sk);
        buf[i] = now_us() - t0;
    }
    report("ml_kem_768_keygen", buf, iters, &first);

    for (int i = 0; i < iters; i++) {
        double t0 = now_us();
        PQCLEAN_MLKEM768_CLEAN_crypto_kem_enc(ct, ss1, pk);
        buf[i] = now_us() - t0;
    }
    report("ml_kem_768_encaps", buf, iters, &first);

    for (int i = 0; i < iters; i++) {
        double t0 = now_us();
        PQCLEAN_MLKEM768_CLEAN_crypto_kem_dec(ss2, ct, sk);
        buf[i] = now_us() - t0;
        if (memcmp(ss1, ss2, KEM_SS) != 0) kem_ok = 0;
    }
    report("ml_kem_768_decaps", buf, iters, &first);

    /* Signing is far slower than encapsulation in C, so use fewer iterations. */
    int sig_iters = iters / 5 > 0 ? iters / 5 : 1;
    for (int i = 0; i < sig_iters; i++) {
        double t0 = now_us();
        PQCLEAN_MLDSA44_CLEAN_crypto_sign_signature(sig, &siglen, msg, sizeof(msg), ssk);
        buf[i] = now_us() - t0;
        if (PQCLEAN_MLDSA44_CLEAN_crypto_sign_verify(sig, siglen, msg, sizeof(msg), spk) != 0) {
            sig_ok = 0;
        }
    }
    report("ml_dsa_44_sign", buf, sig_iters, &first);

    printf("\n  },\n  \"shared_secret_match\": %s, \"signature_verify_ok\": %s\n}\n",
           kem_ok ? "true" : "false", sig_ok ? "true" : "false");

    free(pk); free(sk); free(ct); free(ss1); free(ss2);
    free(spk); free(ssk); free(sig); free(buf);
    return 0;
}
