#ifndef P01_REQUEST_H
#define P01_REQUEST_H
#include "observer.h"
#include "store.h"
#define P01_REQUEST_MAX 524288u
enum p01_mode { P01_MODE_OBSERVE=1,P01_MODE_QUALIFY=2,P01_MODE_CALL=3 };
/* Wire v1 uses explicit little-endian integers and u16-length ASCII strings.
 * No C padding, pointers, atomics, native enum layout or JSON is serialized.
 * Digest references name EXTERNAL reviewed evidence. This decoder does not
 * authenticate those records, adopt a root, or grant Local authorization. */
struct p01_request {
 uint32_t mode,setup_seconds,fixture_case,input_bytes,self_bytes;
 char root_decision_sha256[65],bootstrap_sha256[65],runtime_admission_sha256[65];
 char caller_qualification_sha256[65],continuity_sha256[65],decision_sha256[65];
 char input_sha256[65],self_path[4096],self_sha256[65];
 struct p01_store_scope store;
 struct p01_obs_profile profile;
 struct p01_obs_plan plan;
};
int p01_request_decode(struct p01_request *,const void *,size_t,const char *expected_request_sha256);
/* Pure preparation helper for an externally reviewed scope; no file I/O. */
int p01_request_encode(const struct p01_request *,void *,size_t,size_t *);
/* Pure preparation only, never called by the native runtime decoder. Computes
 * domain-separated pins of exact profile/plan payload bytes, excluding their
 * self-pin metadata. Discard scratch, review the pins externally, then encode.
 * This derives byte identities, never provenance or invocation authority. */
int p01_request_observation_pins(struct p01_request *,void *,size_t);
#endif
