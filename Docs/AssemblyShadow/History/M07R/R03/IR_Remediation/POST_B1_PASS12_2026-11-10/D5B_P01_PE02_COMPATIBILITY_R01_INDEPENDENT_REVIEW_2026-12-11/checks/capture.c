/* Test-only link wrappers for the two pure request helpers.
 * Keep the exact probe stdout. Emit only dimensions and digests on stderr. */
#include "request.h"
#include "hash.h"
#include <stdio.h>
#include <stdlib.h>

int __real_p01_request_observation_pins(struct p01_request *, void *, size_t);
int __real_p01_request_encode(const struct p01_request *, void *, size_t, size_t *);

int __wrap_p01_request_observation_pins(struct p01_request *r, void *buf, size_t cap)
{
    int rc = __real_p01_request_observation_pins(r, buf, cap);
    if (fprintf(stderr, "body\t%zu\t%d\t%s\t%s\n",
                sizeof(struct p01_obs_result), rc, r->profile.profile_sha256,
                r->profile.plan_sha256) < 0) exit(2);
    return rc;
}

int __wrap_p01_request_encode(const struct p01_request *r, void *buf, size_t cap, size_t *n)
{
    char digest[65];
    int rc = __real_p01_request_encode(r, buf, cap, n);
    if (rc || *n > cap) exit(2);
    p01_sha256_hex(buf, *n, digest);
    if (fprintf(stderr, "wire\t%zu\t%s\n", *n, digest) < 0) exit(2);
    return rc;
}
