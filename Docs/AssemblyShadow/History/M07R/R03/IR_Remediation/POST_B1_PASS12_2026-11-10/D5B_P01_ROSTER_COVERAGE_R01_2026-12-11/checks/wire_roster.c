/* Web-only synthetic codec checks. Keep every request and digest in memory. */
#define main unused_observation_test
#include "request_observation_test.c"
#undef main

#define REQUIRE(x) do { if (!(x)) { fprintf(stderr, "wire check at %d\n", __LINE__); exit(2); } } while (0)
_Static_assert(P01_STORE_FORBIDDEN_MAX == 64, "G1 roster width");

static uint64_t little(const unsigned char *p, unsigned bytes)
{
    uint64_t v = 0;
    while (bytes) v = v * 256 + p[--bytes];
    return v;
}

static void exercise(unsigned mode, const char *label)
{
    struct p01_store_scope *s = &request.store;
    struct p01_store_identity *pairs = s->forbidden;
    size_t n = 0, base = 0, offset = 0;
    char previous[65];
    make_request();
    request.mode = s->execution_mode = mode;
    if (mode == P01_MODE_OBSERVE) {
        REQUIRE(!p01_request_observation_pins(&request, scratch, sizeof scratch));
    } else {
        strcpy(request.runtime_admission_sha256, s->runtime_sha256);
        request.input_bytes = 10;
        pin("dummy data", request.input_sha256);
        if (mode == P01_MODE_QUALIFY) {
            request.fixture_case = 1;
            request.self_bytes = 1;
            strcpy(request.self_path, "/synthetic/image");
            pin("dummy-image", request.self_sha256);
        } else {
            pin("dummy-caller", request.caller_qualification_sha256);
            pin("dummy-continuity", request.continuity_sha256);
        }
    }

    /* Equality with the parent is representable. Storage is a separate check. */
    pairs[0] = (struct p01_store_identity){0, 0};
    pairs[1] = s->parent;
    pairs[2] = (struct p01_store_identity){UINT64_MAX, UINT64_MAX};
    for (unsigned i = 3; i < 64; ++i)
        pairs[i] = (struct p01_store_identity){UINT64_C(0x0123456789abcdef) + i,
                                               UINT64_C(0xfedcba9876543210) - i};
    const struct p01_store_identity last = pairs[63];
    static const struct { const char *name; unsigned count; } cases[] = {
        {"empty", 0}, {"zero", 1}, {"almost", 63}, {"full", 64},
        {"duplicate", 64}, {"reordered", 64}
    };
    for (size_t k = 0; k < sizeof cases / sizeof cases[0]; ++k) {
        unsigned count = s->forbidden_count = cases[k].count;
        int reordered = !strcmp(cases[k].name, "reordered");
        if (!strcmp(cases[k].name, "duplicate")) pairs[63] = pairs[1];
        if (reordered) {
            pairs[63] = pairs[0];
            pairs[0] = last;
        }
        REQUIRE(!p01_request_encode(&request, wire, sizeof wire, &n));
        if (!count) {
            base = n;
            /* The invocation digest ends immediately before the fresh flag. */
            offset = find_unique(wire, n, s->actual_invocation_sha256) + 64 + 4;
            REQUIRE(offset + 4 <= n);
        }
        REQUIRE(n == base + 16 * count && little(wire + offset, 4) == count);
        if (!strcmp(cases[k].name, "full")) p01_sha256_hex(wire, n, previous);
        if (reordered) REQUIRE(p01_request_decode(&decoded, wire, n, previous) != 0);
        REQUIRE(!decode(n) && decoded.store.forbidden_count == count);
        unsigned unique = 0;
        for (unsigned i = 0; i < count; ++i) {
            const unsigned char *p = wire + offset + 4 + 16 * i;
            REQUIRE(little(p, 8) == pairs[i].device && little(p + 8, 8) == pairs[i].inode);
            REQUIRE(decoded.store.forbidden[i].device == pairs[i].device &&
                    decoded.store.forbidden[i].inode == pairs[i].inode);
            unsigned j = 0;
            while (j < i && (pairs[j].device != pairs[i].device || pairs[j].inode != pairs[i].inode)) ++j;
            unique += j == i;
        }
        size_t again = 0;
        REQUIRE(!p01_request_encode(&decoded, scratch, sizeof scratch, &again));
        REQUIRE(again == n && !memcmp(wire, scratch, n));
        printf("%s\t%s\t%u\t%u\t%u\t%zu\t1\t1\t%d\n", label, cases[k].name,
               count, unique, 4 + 16 * count, n, reordered ? 1 : -1);
    }

    /* Add a complete distinct 65th pair before any Observe tail, so the
     * decoder test has a fresh digest and no missing bytes. */
    size_t ignored = 0, end = offset + 4 + 64 * 16;
    s->forbidden_count = 65;
    REQUIRE(p01_request_encode(&request, scratch, sizeof scratch, &ignored) != 0);
    REQUIRE(end <= n && n + 16 <= sizeof wire);
    memmove(wire + end + 16, wire + end, n - end);
    memset(wire + end, 0x55, 16);
    wire[offset] = 65;
    REQUIRE(decode(n + 16) != 0);
    printf("%s\tover\t65\t65\t1044\t%zu\t0\t0\t-1\n", label, n + 16);
}

int main(void)
{
    exercise(P01_MODE_OBSERVE, "Observe");
    exercise(P01_MODE_QUALIFY, "Qualify");
    exercise(P01_MODE_CALL, "Call");
    return fflush(stdout) != 0;
}
