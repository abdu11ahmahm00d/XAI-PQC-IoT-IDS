/* Windows CSPRNG shim for the PQClean reference-C build.
 *
 * PQClean ships a POSIX /dev/urandom implementation, so this file provides the
 * single symbol the clean ML-KEM / ML-DSA code needs on Windows.
 */
#include <windows.h>
#include <bcrypt.h>
#include <stddef.h>
#include <stdint.h>

int PQCLEAN_randombytes(uint8_t *output, size_t n) {
    while (n > 0) {
        ULONG chunk = (n > 0x40000000u) ? 0x40000000u : (ULONG)n;
        if (BCryptGenRandom(NULL, output, chunk, BCRYPT_USE_SYSTEM_PREFERRED_RNG) != 0) {
            return -1;
        }
        output += chunk;
        n -= chunk;
    }
    return 0;
}
