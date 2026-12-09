#ifndef P01_HASH_H
#define P01_HASH_H
#include <stddef.h>
#include <stdint.h>
typedef struct {
    uint32_t h[8]; uint64_t bytes; unsigned char block[64]; size_t used;
} p01_sha256;
void p01_sha256_init(p01_sha256 *s);
void p01_sha256_update(p01_sha256 *s, const void *bytes, size_t n);
void p01_sha256_final(p01_sha256 *s, unsigned char digest[32]);
void p01_sha256_hex(const void *bytes, size_t n, char out[65]);
int p01_digest_valid(const char *s);
#endif
