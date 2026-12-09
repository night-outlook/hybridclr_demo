#ifndef P01_OBSERVER_H
#define P01_OBSERVER_H

#include <stddef.h>
#include <stdint.h>

#define P01_OBS_OBJECTS 64u
#define P01_OBS_COMPONENTS 128u
#define P01_OBS_ANCESTORS 128u
#define P01_OBS_ABSENCES 128u
#define P01_OBS_SELECTIONS 128u
#define P01_OBS_CANDIDATES 16u
#define P01_OBS_TOTAL_CANDIDATES 512u
#define P01_OBS_DEPENDENCIES 16u
#define P01_OBS_TOTAL_DEPENDENCIES 512u
#define P01_OBS_PATH_BYTES 1024u
#define P01_OBS_MEMBER_BYTES 256u
#define P01_OBS_FILE_BYTES 1048576u
#define P01_OBS_ACQUIRED_BYTES 16777216u
#define P01_OBS_CHUNK_BYTES 65536u
#define P01_OBS_RESULT_BYTES 65536u
#define P01_OBS_METADATA_CALLS 4096u
#define P01_OBS_READ_CALLS 8192u
#define P01_OBS_FILESYSTEM_CALLS 16384u
#define P01_OBS_COVERAGE_ALL 63u

/* This is an in-process typed interface, not a packed wire format. The caller
 * validates/decodes and freezes exact request bytes before publishing these
 * immutable objects to a worker. Pin strings are external prerequisites, not
 * an authentication mechanism. No result grants admission or execution. */
enum p01_obs_scope { P01_OBS_EXTERNAL_COMPARISON = 1, P01_OBS_SOURCE_HOST = 2 };
enum p01_obs_storage {
    P01_OBS_ORDINARY_BYTES = 1, P01_OBS_ORDINARY_IMAGE = 2,
    P01_OBS_ORDINARY_ARCHIVE = 3,
    P01_OBS_OPAQUE_CONTAINER = 4, P01_OBS_SHARED_CACHE = 5
};
enum p01_obs_form {
    P01_OBS_SOURCE = 1, P01_OBS_BYTECODE = 2, P01_OBS_NATIVE_IMAGE = 3,
    P01_OBS_BUILTIN = 4, P01_OBS_FROZEN = 5, P01_OBS_ARCHIVE_MEMBER = 6
};
enum p01_obs_role {
    P01_OBS_LAUNCHER = 1, P01_OBS_INTERPRETER = 2, P01_OBS_STARTUP = 3,
    P01_OBS_PYTHON_MODULE = 4, P01_OBS_NATIVE = 5
};
enum p01_obs_candidate_kind { P01_OBS_PRESENT_OBJECT = 1, P01_OBS_ABSENT_PATH = 2 };
enum p01_obs_selection_rule { P01_OBS_FIRST_PRESENT = 1, P01_OBS_FIXED_MEMBER = 2 };
enum p01_obs_reason {
    P01_OBS_OK = 0, P01_OBS_SCHEMA, P01_OBS_UNBOUND_PREREQUISITE,
    P01_OBS_UNSUPPORTED_REPRESENTATION, P01_OBS_UNSUPPORTED_DISPATCH,
    P01_OBS_PATH, P01_OBS_REFERENCE, P01_OBS_COVERAGE, P01_OBS_SELECTION,
    P01_OBS_BUDGET, P01_OBS_CANCELLED, P01_OBS_DEADLINE,
    P01_OBS_IO, P01_OBS_KIND, P01_OBS_METADATA, P01_OBS_IDENTITY_CHANGED,
    P01_OBS_LENGTH, P01_OBS_DIGEST, P01_OBS_NOT_ABSENT,
    P01_OBS_CLOSE_UNCERTAIN, P01_OBS_CLEANUP_UNRESOLVED
};

struct p01_obs_policy {
    uint64_t uid, gid, links; /* Exact expectations. No inferred owner/links. */
    uint32_t mode;           /* Exact permission/special bits, at most 07777. */
};
struct p01_obs_object {
    char path[P01_OBS_PATH_BYTES + 1];
    char expected_sha256[65];
    uint32_t storage;
    uint32_t expected_bytes;
    struct p01_obs_policy policy;
};
struct p01_obs_ancestor {
    char path[P01_OBS_PATH_BYTES + 1];
    struct p01_obs_policy policy;
};
struct p01_obs_absence { char path[P01_OBS_PATH_BYTES + 1]; };
struct p01_obs_component {
    char name[65];
    char member[P01_OBS_MEMBER_BYTES + 1];
    char membership_evidence_sha256[65];
    uint16_t role, form, object, selection;
    uint16_t dependency_count, dependencies[P01_OBS_DEPENDENCIES];
    uint8_t root, coverage; /* Bits: startup, transport, normal, fallback,
                            * refusal, finalization. Authority establishes
                            * completeness; this checks declared coverage. */
};
struct p01_obs_candidate { uint16_t kind, index; };
struct p01_obs_selection {
    char rule_evidence_sha256[65];
    uint16_t rule, count, selected;
    struct p01_obs_candidate candidates[P01_OBS_CANDIDATES];
};
struct p01_obs_profile {
    uint32_t schema_version, scope;
    /* Direct launch of the same fully authenticated ordinary interpreter
     * image only. Any shim, service or unresolved dispatch is refused. */
    uint32_t direct_same_image;
    char profile_sha256[65], plan_sha256[65], pe02_evidence_sha256[65];
    char installation_sha256[65], capability_evidence_sha256[65];
    char selection_evidence_sha256[65], inventory_evidence_sha256[65];
    char reader_source_sha256[65], reader_launch_sha256[65];
    char reader_literal_sha256[65], reader_argv_sha256[65];
    uint16_t object_count, component_count, ancestor_count, absence_count;
    uint16_t selection_count;
    struct p01_obs_object objects[P01_OBS_OBJECTS];
    struct p01_obs_component components[P01_OBS_COMPONENTS];
    struct p01_obs_ancestor ancestors[P01_OBS_ANCESTORS];
    struct p01_obs_absence absences[P01_OBS_ABSENCES];
    struct p01_obs_selection selections[P01_OBS_SELECTIONS];
};
struct p01_obs_plan {
    char expected_profile_sha256[65], expected_plan_sha256[65];
    char expected_pe02_evidence_sha256[65];
    uint32_t chunk_bytes, acquired_bytes_maximum;
    uint32_t metadata_calls_maximum, read_calls_maximum;
    uint32_t filesystem_calls_maximum, private_result_bytes;
    uint16_t total_seconds, cleanup_seconds;
};
struct p01_obs_fingerprint {
    uint64_t device, inode, links, uid, gid, size;
    int64_t mtime_seconds, ctime_seconds;
    uint32_t mode, mtime_nanoseconds, ctime_nanoseconds;
};
struct p01_obs_object_result {
    struct p01_obs_fingerprint before, after;
    char observed_sha256[65];
    uint32_t acquired_bytes;
    uint8_t opened, eof_observed, digest_complete, matched, closed;
};
struct p01_obs_ancestor_result {
    struct p01_obs_fingerprint before, after;
    uint8_t opened, matched, closed;
};
struct p01_obs_result {
    uint32_t reason, scope;
    uint32_t matched_objects, matched_ancestors, matched_absences;
    uint32_t metadata_calls, read_calls, filesystem_calls, acquired_bytes;
    uint32_t close_uncertainties, unresolved_descriptors;
    uint16_t failure_index, failure_kind; /* 1 ancestor, 2 object, 3 absence. */
    uint8_t compared, runtime_admitted, caller_qualified, invocation_authorized;
    uint8_t provenance_authenticated; /* Always zero: supplied PE-02 prerequisite. */
    char profile_sha256[65], plan_sha256[65], pe02_evidence_sha256[65];
    struct p01_obs_object_result objects[P01_OBS_OBJECTS];
    struct p01_obs_ancestor_result ancestors[P01_OBS_ANCESTORS];
    uint8_t absence_observed[P01_OBS_ABSENCES];
    uint8_t selection_compared[P01_OBS_SELECTIONS];
    uint8_t component_compared[P01_OBS_COMPONENTS];
};
struct p01_obs_callbacks {
    /* Mandatory, nonblocking, controller-owned atomic/deadline query.
     * Return OK, CANCELLED or DEADLINE. cleanup=1 uses the already running
     * cleanup deadline; it never resets the initial fault's clock.
     * The controller must not wait/join indefinitely for this worker. */
    uint32_t (*stop)(void *context, int cleanup);
    /* Mandatory nonblocking first-fault notification. The controller latches
     * its monotonic cleanup start once; later notifications never reset it. */
    void (*first_fault)(void *context, uint32_t reason);
    void (*sha256_hex)(const void *bytes, size_t length, char out[65]);
    void *context;
};

/* Pure validation: no filesystem access or candidate execution. */
uint32_t p01_observer_validate(const struct p01_obs_profile *profile,
                              const struct p01_obs_plan *plan);
/* Blocking calls occur ONLY in this worker entry. Caller provides a frozen
 * profile, a result buffer, and FILE_BYTES+1 scratch bytes. Result is not read
 * concurrently; publish completion with a release/acquire handover. A timed
 * out worker may remain unresolved. Do not report it reaped/closed or valid. */
void p01_observer_run(const struct p01_obs_profile *profile,
                      const struct p01_obs_plan *plan,
                      const struct p01_obs_callbacks *callbacks,
                      unsigned char *scratch, size_t scratch_bytes,
                      struct p01_obs_result *result);
const char *p01_observer_reason(uint32_t reason);
/* Pure, explicit little-endian evidence encoding. No struct padding or file
 * contents. A nonzero return writes no usable result (*length remains zero).
 * Read a worker result only after its release/acquire completion handover. */
uint32_t p01_observer_encode_result(const struct p01_obs_profile *profile,
                                   const struct p01_obs_result *result,
                                   unsigned char *out, size_t capacity,
                                   size_t *length);

#endif
