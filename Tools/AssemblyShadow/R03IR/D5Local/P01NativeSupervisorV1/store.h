#ifndef P01_STORE_H
#define P01_STORE_H

/* One process-lifetime store. No reopen, resume, overwrite, unlink, or retry API. */
#include <stdatomic.h>
#include <stddef.h>
#include <stdint.h>

#define P01_STORE_FILE_COUNT 6u
#define P01_STORE_FD_COUNT 8u
#define P01_STORE_ATTEMPT_MAX 4096u
#define P01_STORE_STDOUT_MAX 32769u
#define P01_STORE_STDERR_MAX 4097u
#define P01_STORE_EVENTS_MAX 16384u
#define P01_STORE_RECEIPT_MAX 8192u
#define P01_STORE_MANIFEST_MAX 8192u
#define P01_STORE_PAYLOAD_MAX 73730u
#define P01_STORE_EVENT_BYTES 64u
#define P01_STORE_EVENT_COUNT_MAX 256u
#define P01_STORE_PATH_MAX 4096u
#define P01_STORE_COMPONENT_MAX 255u
#define P01_STORE_COMPONENTS_MAX 32u
#define P01_STORE_FORBIDDEN_MAX 64u
#define P01_STORE_OPERATION_MAX 131072u
#define P01_STORE_WRITE_CHUNK 4096u
#define P01_STORE_IDLE_POLLS_MAX 1048576u
#define P01_STORE_PREPARE_NS UINT64_C(120000000000)
#define P01_STORE_ATTEMPT_NS UINT64_C(300000000000)
#define P01_STORE_CLEANUP_NS UINT64_C(10000000000)
#define P01_STORE_KILL_NS UINT64_C(5000000000)

/* The admitted nonblocking clock returns nonzero nanoseconds; zero or
 * UINT64_MAX means unavailable. Its suspend/resume behavior is scope-bound. */
typedef uint64_t (*p01_store_clock_fn)(void *);

struct p01_store_identity {
    uint64_t device;
    uint64_t inode;
};

/* Supplied by the independently reviewed concrete scope, never invented here.
 * stable_scope_sha256 identifies the ONE permitted attempt. It must not change
 * with session, release, process, nonce, approval reserialization, or restart.
 * The finite forbidden roster must include all protected directory ancestors
 * and protected object identities relevant to this exact parent. Its source
 * and completeness, private-parent custody, and durable no-reset custody are
 * external scope/root obligations, not proved by this structure or its hash.
 */
struct p01_store_scope {
    char parent_path[P01_STORE_PATH_MAX];
    struct p01_store_identity parent;
    uint64_t owner_uid;
    char stable_scope_sha256[65];
    char release_sha256[65];
    char session_sha256[65];
    char approval_sha256[65];
    char eligibility_sha256[65];
    char disjointness_sha256[65];
    char runtime_sha256[65];
    char launch_sha256[65]; /* Target R05 reference, not necessarily actual argv. */
    char actual_invocation_sha256[65];
    /* Runtime-only binding populated after request pin verification. It is
     * EXCLUDED from request encoding, avoiding a self-referential digest. */
    char reviewed_request_sha256[65];
    unsigned execution_mode; /* 2 = Qualify, 3 = Call; no implicit transition. */
    unsigned fresh_scope_authorized;
    unsigned forbidden_count;
    struct p01_store_identity forbidden[P01_STORE_FORBIDDEN_MAX];
};

/* Numeric, fixed-size events only; no anchors, literal, stderr, or messages.
 * Stored as eight explicitly little-endian 64-bit fields, never native padding.
 */
struct p01_store_event {
    uint64_t sequence;
    uint64_t monotonic_ns;
    uint64_t code;
    uint64_t phase;
    uint64_t value0;
    uint64_t value1;
    uint64_t value2;
    uint64_t value3;
};

enum p01_store_reader_decision {
    P01_STORE_READER_UNKNOWN = 0,
    P01_STORE_READER_REFUSAL = 1,
    P01_STORE_READER_SELECTED_PARTIAL_2 = 2
};

enum p01_store_wait_kind {
    P01_STORE_WAIT_UNKNOWN = 0,
    P01_STORE_WAIT_EXITED = 1,
    P01_STORE_WAIT_SIGNALED = 2
};

/* The controller freezes this after capture/cleanup has stopped changing.
 * All buffers are owned by the context after submit_finalize returns.
 * A candidate receipt is explicitly CONDITIONAL on a timely live clean
 * controller acknowledgement and that same supervisor's normal exit 0.
 * No persisted field is a launch permit, accepted result, or replay token.
 */
struct p01_store_snapshot {
    uint64_t t0_ns;
    uint64_t snapshot_ns;
    uint64_t first_fault_ns;
    uint64_t kill_started_ns;
    uint64_t input_bytes;
    uint64_t input_written;
    uint64_t read_calls;
    uint64_t write_calls;
    uint64_t poll_calls;
    uint32_t first_fault_code;
    uint32_t reader_decision;
    uint32_t wait_kind;
    uint32_t wait_value;
    uint32_t input_eof;
    uint32_t input_closed;
    uint32_t stdout_eof;
    uint32_t stderr_eof;
    uint32_t stdout_overflow;
    uint32_t stderr_overflow;
    uint32_t pipes_closed;
    uint32_t direct_child_reaped;
    uint32_t ownership_resolved;
    uint32_t events_complete;
    uint32_t whole_wrapper_gap;
    char input_sha256[65];
    size_t stdout_len;
    size_t stderr_len;
    size_t event_count;
    unsigned char stdout_bytes[P01_STORE_STDOUT_MAX];
    unsigned char stderr_bytes[P01_STORE_STDERR_MAX];
    struct p01_store_event events[P01_STORE_EVENT_COUNT_MAX];
};

enum p01_store_code {
    P01_STORE_OK = 0,
    P01_STORE_BAD_ARGUMENT = 1,
    P01_STORE_BAD_STATE = 2,
    P01_STORE_ATOMICS_UNSUPPORTED = 3,
    P01_STORE_SCOPE_UNAVAILABLE = 4,
    P01_STORE_EXISTING_ATTEMPT = 5,
    P01_STORE_IDENTITY = 6,
    P01_STORE_PERMISSION = 7,
    P01_STORE_DISJOINTNESS = 8,
    P01_STORE_IO = 9,
    P01_STORE_DURABILITY = 10,
    P01_STORE_CLOSE_UNKNOWN = 11,
    P01_STORE_DEADLINE = 12,
    P01_STORE_FIRST_FAULT = 13,
    P01_STORE_CANCELLED = 14,
    P01_STORE_OPERATION_LIMIT = 15,
    P01_STORE_FORMAT_LIMIT = 16,
    P01_STORE_CLOCK = 17
};

enum p01_store_operation {
    P01_STORE_OP_NONE = 0,
    P01_STORE_OP_OPEN = 1,
    P01_STORE_OP_STAT = 2,
    P01_STORE_OP_MKDIR = 3,
    P01_STORE_OP_WRITE = 4,
    P01_STORE_OP_FSYNC = 5,
    P01_STORE_OP_FULLFSYNC = 6,
    P01_STORE_OP_CLOSE = 7
};

struct p01_store_result {
    uint32_t code;
    uint32_t native_errno;
    uint64_t completed_ns;
    uint64_t failure_ns; /* Deadline failures use the cutoff, never a late observation. */
    uint64_t observed_failure_ns;
    uint64_t operations;
    uint64_t bytes_written[P01_STORE_FILE_COUNT];
    uint32_t durable_files;
    uint32_t closed_descriptors;
    uint32_t close_unknown;
    uint32_t unresolved_descriptors;
    uint32_t consumed;
    uint32_t complete;
    uint64_t total_payload;
    char manifest_sha256[65];
};

/* Public storage permits caller-owned/static allocation; fields below are
 * implementation-private except atomic liveness indicators. Never put it on a
 * returning stack or reset/reuse it while a worker can still exist.
 */
struct p01_store {
    _Atomic unsigned state;
    _Atomic unsigned cancelled;
    _Atomic unsigned prepare_done;
    _Atomic unsigned finalize_done;
    _Atomic unsigned worker_exited;
    _Atomic unsigned active_operation;
    _Atomic uint64_t active_operation_ns;
    _Atomic uint64_t cutoff_ns;
    _Atomic uint64_t *shared_first_fault_ns;
    p01_store_clock_fn clock_ns;
    void *clock_context;
    struct p01_store_scope scope;
    struct p01_store_snapshot snapshot;
    struct p01_store_result prepare_result;
    struct p01_store_result finalize_result;
    int descriptors[P01_STORE_FD_COUNT];
    int transient_descriptor; /* Prepare-only; unresolved mask bit 8. */
    struct p01_store_identity identities[P01_STORE_FD_COUNT];
    char dirname[69];
    uint64_t operations;
    uint64_t last_clock_ns;
    uint64_t job_deadline_ns;
    unsigned final_job;
    unsigned consumed;
    unsigned close_unknown;
    unsigned closed_descriptors;
    unsigned durable_files;
    uint64_t bytes_written[P01_STORE_FILE_COUNT];
    char attempt[P01_STORE_ATTEMPT_MAX];
    size_t attempt_len;
    unsigned char event_bytes[P01_STORE_EVENTS_MAX];
    char receipt[P01_STORE_RECEIPT_MAX];
    size_t receipt_len;
    char manifest[P01_STORE_MANIFEST_MAX];
    size_t manifest_len;
    char hashes[P01_STORE_FILE_COUNT][65];
};

/* Root supplies this exact bounded hashing routine. It must not perform I/O. */
void p01_sha256_hex(const void *bytes, size_t length, char out[65]);

int p01_store_init(struct p01_store *, _Atomic uint64_t *shared_first_fault_ns,
                   p01_store_clock_fn, void *clock_context);
int p01_store_submit_prepare(struct p01_store *, const struct p01_store_scope *,
                            uint64_t absolute_deadline_ns);
int p01_store_submit_finalize(struct p01_store *,
                             const struct p01_store_snapshot *,
                             uint64_t absolute_deadline_ns);
void p01_store_tighten_deadline(struct p01_store *, uint64_t absolute_deadline_ns);
void p01_store_cancel(struct p01_store *);
void *p01_store_worker(void *);

/* Nonblocking copies of immutable release-published result slots. Return 1
 * when present, 0 while pending. A successful store result is NEVER acceptance.
 */
int p01_store_get_prepare(const struct p01_store *, struct p01_store_result *);
int p01_store_get_finalize(const struct p01_store *, struct p01_store_result *);
/* Only after successful prepare and before finalization; all eight remain
 * held, CLOEXEC, and numerically unchanged through creation handover. */
int p01_store_descriptors(const struct p01_store *, int out[P01_STORE_FD_COUNT]);

#endif
