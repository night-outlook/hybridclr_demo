#define _POSIX_C_SOURCE 200809L
#include "store.h"

#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

_Static_assert(P01_STORE_ATTEMPT_MAX + P01_STORE_STDOUT_MAX +
               P01_STORE_STDERR_MAX + P01_STORE_EVENTS_MAX +
               P01_STORE_RECEIPT_MAX + P01_STORE_MANIFEST_MAX ==
               P01_STORE_PAYLOAD_MAX, "six-file byte ceiling");
_Static_assert(P01_STORE_EVENT_COUNT_MAX * P01_STORE_EVENT_BYTES ==
               P01_STORE_EVENTS_MAX, "fixed event ceiling");
_Static_assert(sizeof(struct p01_store_event) == P01_STORE_EVENT_BYTES,
               "numeric event layout");

enum { S_WAIT = 0, S_PUBLISHING, S_PREPARE, S_PREPARING, S_READY,
       S_FINALIZE, S_FINALIZING, S_EXITED };
enum { D_PARENT = 0, D_ATTEMPT = 1, D_FILE0 = 2, D_TRANSIENT = 8 };

static const char *const names[P01_STORE_FILE_COUNT] = {
    "attempt.json", "stdout.bin", "stderr.bin", "events.bin",
    "caller_receipt.json", "manifest.json"
};
static const size_t capacities[P01_STORE_FILE_COUNT] = {
    P01_STORE_ATTEMPT_MAX, P01_STORE_STDOUT_MAX, P01_STORE_STDERR_MAX,
    P01_STORE_EVENTS_MAX, P01_STORE_RECEIPT_MAX, P01_STORE_MANIFEST_MAX
};

struct bounded_text { char *data; size_t cap, len; int failed; };

#if defined(__GNUC__) || defined(__clang__)
static void append(struct bounded_text *, const char *, ...)
    __attribute__((format(printf, 2, 3)));
#endif
static void append(struct bounded_text *b, const char *format, ...) {
    va_list args;
    int n;
    if (b->failed) return;
    va_start(args, format);
    n = vsnprintf(b->data + b->len, b->cap - b->len, format, args);
    va_end(args);
    if (n < 0 || (size_t)n >= b->cap - b->len) {
        b->failed = 1;
        return;
    }
    b->len += (size_t)n;
}

static int hex64(const char value[65]) {
    unsigned i;
    for (i = 0; i < 64; ++i)
        if (!((value[i] >= '0' && value[i] <= '9') ||
              (value[i] >= 'a' && value[i] <= 'f'))) return 0;
    return value[64] == '\0';
}

static int nonzero_hex64(const char value[65]) {
    unsigned nonzero = 0;
    if (!hex64(value)) return 0;
    for (unsigned i = 0; i < 64; ++i) nonzero |= value[i] != '0';
    return nonzero != 0;
}

static int path_valid(const char path[P01_STORE_PATH_MAX]) {
    const char *end = memchr(path, '\0', P01_STORE_PATH_MAX);
    size_t i, start;
    unsigned count = 0;
    if (!end || end - path < 2 || path[0] != '/') return 0;
    start = 1;
    for (i = 1; i <= (size_t)(end - path); ++i) {
        if (path[i] == '/' || path[i] == '\0') {
            size_t length = i - start;
            if (!length || length > P01_STORE_COMPONENT_MAX ||
                (length == 1 && path[start] == '.') ||
                (length == 2 && path[start] == '.' && path[start + 1] == '.') ||
                ++count > P01_STORE_COMPONENTS_MAX) return 0;
            start = i + 1;
        }
    }
    return 1;
}

static int scope_valid(const struct p01_store_scope *s) {
    return s && path_valid(s->parent_path) && s->fresh_scope_authorized == 1 &&
        s->forbidden_count <= P01_STORE_FORBIDDEN_MAX &&
        hex64(s->stable_scope_sha256) && hex64(s->release_sha256) &&
        hex64(s->session_sha256) && hex64(s->approval_sha256) &&
        hex64(s->eligibility_sha256) && hex64(s->disjointness_sha256) &&
        hex64(s->runtime_sha256) && hex64(s->launch_sha256) &&
        hex64(s->actual_invocation_sha256) &&
        nonzero_hex64(s->reviewed_request_sha256) &&
        (s->execution_mode == 2 || s->execution_mode == 3);
}

static int snapshot_valid(const struct p01_store_snapshot *s) {
    size_t i;
    if (!s || s->stdout_len > P01_STORE_STDOUT_MAX ||
        s->stderr_len > P01_STORE_STDERR_MAX ||
        s->event_count > P01_STORE_EVENT_COUNT_MAX ||
        s->input_bytes > 4096 || s->input_written > s->input_bytes ||
        s->reader_decision > P01_STORE_READER_SELECTED_PARTIAL_2 ||
        s->wait_kind > P01_STORE_WAIT_SIGNALED ||
        s->input_eof > 1 || s->input_closed > 1 || s->stdout_eof > 1 ||
        s->stderr_eof > 1 || s->stdout_overflow > 1 ||
        s->stderr_overflow > 1 || s->pipes_closed > 1 ||
        s->direct_child_reaped > 1 || s->ownership_resolved > 1 ||
        s->events_complete > 1 || s->whole_wrapper_gap > 1 ||
        s->snapshot_ns < s->t0_ns ||
        (s->first_fault_ns && s->first_fault_ns > s->snapshot_ns) ||
        (s->kill_started_ns && (!s->first_fault_ns ||
            s->kill_started_ns < s->first_fault_ns ||
            s->kill_started_ns > s->snapshot_ns)) ||
        (!s->first_fault_ns && s->first_fault_code) ||
        (s->first_fault_ns && !s->first_fault_code) ||
        (s->input_bytes && !hex64(s->input_sha256))) return 0;
    for (i = 0; i < s->event_count; ++i)
        if (s->events[i].sequence != i ||
            s->events[i].monotonic_ns > s->snapshot_ns ||
            (i && s->events[i].monotonic_ns < s->events[i - 1].monotonic_ns))
            return 0;
    return 1;
}

static int clean_observation(const struct p01_store_snapshot *s) {
    return !s->first_fault_ns && !s->first_fault_code &&
        s->wait_kind == P01_STORE_WAIT_EXITED && s->wait_value <= 255 &&
        s->input_bytes && s->input_written == s->input_bytes &&
        s->input_eof && s->input_closed && s->stdout_eof && s->stderr_eof &&
        !s->stdout_overflow && !s->stderr_overflow &&
        s->stdout_len <= 32768 && !s->stderr_len && s->pipes_closed &&
        s->direct_child_reaped && s->ownership_resolved && s->events_complete;
}

static int candidate_eligible(const struct p01_store *store,
                               const struct p01_store_snapshot *s) {
    return store->scope.execution_mode == 3 && clean_observation(s) &&
        s->reader_decision == P01_STORE_READER_SELECTED_PARTIAL_2 &&
        s->wait_value == 2 && s->whole_wrapper_gap;
}

static uint64_t bounded_add(uint64_t x, uint64_t y) {
    return x > UINT64_MAX - y ? UINT64_MAX : x + y;
}

static int fail(struct p01_store *s, struct p01_store_result *r,
                unsigned code, int error) {
    if (!r->code) {
        r->code = code;
        r->native_errno = error > 0 ? (uint32_t)error : 0;
        r->failure_ns = s->last_clock_ns;
        r->observed_failure_ns = s->last_clock_ns;
    }
    return -1;
}

static int guard(struct p01_store *s, struct p01_store_result *r) {
    uint64_t now = s->clock_ns(s->clock_context);
    uint64_t cutoff = atomic_load_explicit(&s->cutoff_ns, memory_order_acquire);
    uint64_t fault = atomic_load_explicit(s->shared_first_fault_ns,
                                          memory_order_acquire);
    if (!now || now == UINT64_MAX || now < s->last_clock_ns)
        return fail(s, r, P01_STORE_CLOCK, 0);
    s->last_clock_ns = now;
    if (cutoff > s->job_deadline_ns) cutoff = s->job_deadline_ns;
    if (s->final_job && s->snapshot.first_fault_ns) {
        uint64_t cleanup = bounded_add(s->snapshot.first_fault_ns,
                                       P01_STORE_CLEANUP_NS);
        if (s->snapshot.kill_started_ns) {
            uint64_t kill = bounded_add(s->snapshot.kill_started_ns,
                                        P01_STORE_KILL_NS);
            if (kill < cleanup) cleanup = kill;
        }
        if (cleanup < cutoff) cutoff = cleanup;
    }
    /* Conservative boundary: a completion observed AT the cutoff is refused. */
    if (!cutoff || now >= cutoff) {
        (void)fail(s, r, P01_STORE_DEADLINE, 0);
        if (r->code == P01_STORE_DEADLINE) r->failure_ns = cutoff;
        return -1;
    }
    if (atomic_load_explicit(&s->cancelled, memory_order_acquire))
        return fail(s, r, P01_STORE_CANCELLED, 0);
    if ((fault && (!s->final_job || !s->snapshot.first_fault_ns)) ||
        (s->final_job && s->snapshot.first_fault_ns &&
            fault != s->snapshot.first_fault_ns)) {
        (void)fail(s, r, P01_STORE_FIRST_FAULT, 0);
        if (r->code == P01_STORE_FIRST_FAULT && fault) r->failure_ns = fault;
        return -1;
    }
    return 0;
}

static int begin_operation(struct p01_store *s, struct p01_store_result *r,
                           unsigned operation) {
    if (guard(s, r)) return -1;
    if (s->operations >= P01_STORE_OPERATION_MAX)
        return fail(s, r, P01_STORE_OPERATION_LIMIT, 0);
    ++s->operations;
    atomic_store_explicit(&s->active_operation_ns, s->last_clock_ns,
                          memory_order_relaxed);
    atomic_store_explicit(&s->active_operation, operation, memory_order_release);
    return 0;
}

static int end_operation(struct p01_store *s, struct p01_store_result *r,
                         int result, int error, unsigned code) {
    atomic_store_explicit(&s->active_operation, P01_STORE_OP_NONE,
                          memory_order_release);
    if (guard(s, r)) return -1;
    if (result < 0) return fail(s, r, code, error);
    return 0;
}

static int forbidden(const struct p01_store *s, const struct stat *st) {
    unsigned i;
    for (i = 0; i < s->scope.forbidden_count; ++i)
        if (s->scope.forbidden[i].device == (uint64_t)st->st_dev &&
            s->scope.forbidden[i].inode == (uint64_t)st->st_ino) return 1;
    return 0;
}

static int identity_equal(const struct stat *a, const struct stat *b) {
    return a->st_dev == b->st_dev && a->st_ino == b->st_ino &&
           (a->st_mode & S_IFMT) == (b->st_mode & S_IFMT);
}

static int stat_fd(struct p01_store *s, struct p01_store_result *r,
                   int fd, struct stat *out) {
    int rc, error;
    if (begin_operation(s, r, P01_STORE_OP_STAT)) return -1;
    rc = fstat(fd, out); error = errno;
    return end_operation(s, r, rc, error, P01_STORE_IDENTITY);
}

static int stat_name(struct p01_store *s, struct p01_store_result *r,
                     int parent, const char *name, struct stat *out) {
    int rc, error;
    if (begin_operation(s, r, P01_STORE_OP_STAT)) return -1;
    rc = fstatat(parent, name, out, AT_SYMLINK_NOFOLLOW); error = errno;
    return end_operation(s, r, rc, error, P01_STORE_IDENTITY);
}

static void remember_identity(struct p01_store *s, unsigned slot,
                               const struct stat *st) {
    s->identities[slot].device = (uint64_t)st->st_dev;
    s->identities[slot].inode = (uint64_t)st->st_ino;
}

static int close_slot(struct p01_store *s, struct p01_store_result *r,
                       unsigned slot) {
    int *fd = slot == D_TRANSIENT ? &s->transient_descriptor :
                                   &s->descriptors[slot];
    int rc, error;
    if (*fd < 0) return 0;
    if (begin_operation(s, r, P01_STORE_OP_CLOSE)) return -1;
    rc = close(*fd); error = errno;
    /* A failed close is never retried: the numeric fd may already be released. */
    *fd = -1;
    if (rc < 0) s->close_unknown |= 1u << slot;
    else s->closed_descriptors |= 1u << slot;
    return end_operation(s, r, rc, error, P01_STORE_CLOSE_UNKNOWN);
}

static int check_parent(struct p01_store *s, struct p01_store_result *r) {
    struct stat st;
    if (stat_fd(s, r, s->descriptors[D_PARENT], &st)) return -1;
    if (!S_ISDIR(st.st_mode) || (uint64_t)st.st_dev != s->scope.parent.device ||
        (uint64_t)st.st_ino != s->scope.parent.inode)
        return fail(s, r, P01_STORE_IDENTITY, 0);
    if ((uint64_t)st.st_uid != s->scope.owner_uid ||
        (st.st_mode & 07777) != 0700)
        return fail(s, r, P01_STORE_PERMISSION, 0);
    if (forbidden(s, &st)) return fail(s, r, P01_STORE_DISJOINTNESS, 0);
    remember_identity(s, D_PARENT, &st);
    return 0;
}

static int open_parent(struct p01_store *s, struct p01_store_result *r) {
    char component[P01_STORE_COMPONENT_MAX + 1];
    struct stat named, held;
    size_t start = 1, i;
    int fd, error;
    if ((uint64_t)getuid() != s->scope.owner_uid)
        return fail(s, r, P01_STORE_PERMISSION, 0);
    if (begin_operation(s, r, P01_STORE_OP_OPEN)) return -1;
    fd = open("/", O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC);
    error = errno;
    s->descriptors[D_PARENT] = fd;
    if (end_operation(s, r, fd, error, P01_STORE_SCOPE_UNAVAILABLE)) return -1;
    if (stat_fd(s, r, fd, &held)) return -1;
    if (forbidden(s, &held)) return fail(s, r, P01_STORE_DISJOINTNESS, 0);
    for (i = 1; i < P01_STORE_PATH_MAX; ++i) {
        if (s->scope.parent_path[i] != '/' && s->scope.parent_path[i] != '\0')
            continue;
        memcpy(component, s->scope.parent_path + start, i - start);
        component[i - start] = '\0';
        if (stat_name(s, r, s->descriptors[D_PARENT], component, &named)) return -1;
        if (!S_ISDIR(named.st_mode)) return fail(s, r, P01_STORE_IDENTITY, 0);
        if (forbidden(s, &named)) return fail(s, r, P01_STORE_DISJOINTNESS, 0);
        if (begin_operation(s, r, P01_STORE_OP_OPEN)) return -1;
        fd = openat(s->descriptors[D_PARENT], component,
                    O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC);
        error = errno;
        s->transient_descriptor = fd;
        if (end_operation(s, r, fd, error, P01_STORE_SCOPE_UNAVAILABLE)) return -1;
        if (stat_fd(s, r, fd, &held)) return -1;
        if (!identity_equal(&named, &held)) return fail(s, r, P01_STORE_IDENTITY, 0);
        if (stat_name(s, r, s->descriptors[D_PARENT], component, &named)) return -1;
        if (!identity_equal(&named, &held)) return fail(s, r, P01_STORE_IDENTITY, 0);
        if (close_slot(s, r, D_PARENT)) return -1;
        s->descriptors[D_PARENT] = s->transient_descriptor;
        s->transient_descriptor = -1;
        s->closed_descriptors &= ~(1u << D_PARENT);
        if (!s->scope.parent_path[i]) break;
        start = i + 1;
    }
    return check_parent(s, r);
}

static int check_attempt_directory(struct p01_store *s,
                                    struct p01_store_result *r) {
    struct stat named, held;
    if (stat_fd(s, r, s->descriptors[D_ATTEMPT], &held) ||
        stat_name(s, r, s->descriptors[D_PARENT], s->dirname, &named)) return -1;
    if (!S_ISDIR(held.st_mode) || !identity_equal(&named, &held) ||
        (uint64_t)held.st_dev != s->identities[D_ATTEMPT].device ||
        (uint64_t)held.st_ino != s->identities[D_ATTEMPT].inode)
        return fail(s, r, P01_STORE_IDENTITY, 0);
    if ((uint64_t)held.st_uid != s->scope.owner_uid ||
        (held.st_mode & 07777) != 0700)
        return fail(s, r, P01_STORE_PERMISSION, 0);
    if (forbidden(s, &held)) return fail(s, r, P01_STORE_DISJOINTNESS, 0);
    return 0;
}

static int check_file(struct p01_store *s, struct p01_store_result *r,
                      unsigned file, uint64_t expected_size) {
    struct stat named, held;
    unsigned slot = D_FILE0 + file;
    if (stat_fd(s, r, s->descriptors[slot], &held) ||
        stat_name(s, r, s->descriptors[D_ATTEMPT], names[file], &named)) return -1;
    if (!S_ISREG(held.st_mode) || !identity_equal(&named, &held) ||
        (uint64_t)held.st_dev != s->identities[slot].device ||
        (uint64_t)held.st_ino != s->identities[slot].inode ||
        held.st_nlink != 1 || held.st_size < 0 ||
        (uint64_t)held.st_size != expected_size)
        return fail(s, r, P01_STORE_IDENTITY, 0);
    if ((uint64_t)held.st_uid != s->scope.owner_uid ||
        (held.st_mode & 07777) != 0600)
        return fail(s, r, P01_STORE_PERMISSION, 0);
    if (forbidden(s, &held)) return fail(s, r, P01_STORE_DISJOINTNESS, 0);
    return 0;
}

static int sync_descriptor(struct p01_store *s, struct p01_store_result *r,
                            unsigned slot, int ordinary_file) {
    int rc, error;
    if (begin_operation(s, r, P01_STORE_OP_FSYNC)) return -1;
    rc = fsync(s->descriptors[slot]); error = errno;
    if (end_operation(s, r, rc, error, P01_STORE_DURABILITY)) return -1;
#if defined(__APPLE__)
    if (ordinary_file) {
        if (begin_operation(s, r, P01_STORE_OP_FULLFSYNC)) return -1;
        rc = fcntl(s->descriptors[slot], F_FULLFSYNC); error = errno;
        if (end_operation(s, r, rc, error, P01_STORE_DURABILITY)) return -1;
    }
#else
    (void)ordinary_file; /* SOURCE-HOST ONLY: never evidence of Darwin durability. */
#endif
    return 0;
}

static int write_file(struct p01_store *s, struct p01_store_result *r,
                      unsigned file, const void *data, size_t length) {
    const unsigned char *bytes = data;
    size_t position = 0;
    if (length > capacities[file]) return fail(s, r, P01_STORE_FORMAT_LIMIT, 0);
    if (s->bytes_written[file]) return fail(s, r, P01_STORE_BAD_STATE, 0);
    while (position < length) {
        size_t chunk = length - position;
        ssize_t count;
        int error;
        if (chunk > P01_STORE_WRITE_CHUNK) chunk = P01_STORE_WRITE_CHUNK;
        if (begin_operation(s, r, P01_STORE_OP_WRITE)) return -1;
        count = write(s->descriptors[D_FILE0 + file], bytes + position, chunk);
        error = errno;
        if (count > 0) {
            position += (size_t)count;
            s->bytes_written[file] += (uint64_t)count;
        }
        if (count < 0 && error == EINTR) {
            if (end_operation(s, r, 0, 0, P01_STORE_IO)) return -1;
            continue; /* Each interrupted operation consumes the fixed counter. */
        }
        if (end_operation(s, r, count > 0 ? 0 : -1,
                          count < 0 ? error : EIO, P01_STORE_IO)) return -1;
    }
    if (check_file(s, r, file, length) ||
        sync_descriptor(s, r, D_FILE0 + file, 1) ||
        check_file(s, r, file, length)) return -1;
    s->durable_files |= 1u << file;
    return 0;
}

static int format_attempt(struct p01_store *s, struct p01_store_result *r) {
    struct bounded_text b = {s->attempt, sizeof s->attempt, 0, 0};
    append(&b, "{\"schemaVersion\":1,\"record\":\"P01AttemptConsumption\","
        "\"adjudication\":\"Unadjudicated\",\"recordAuthority\":\"EvidenceOnly\","
        "\"consumption\":\"ConsumedNoRetry\",\"recordLaunchAuthority\":\"None\","
        "\"reloadDecision\":\"RefuseAcceptanceAndLaunch\","
        "\"stableScopeSha256\":\"%s\",\"releaseSha256\":\"%s\","
        "\"sessionSha256\":\"%s\",\"approvalSha256\":\"%s\","
        "\"eligibilitySha256\":\"%s\",\"disjointnessSha256\":\"%s\","
        "\"runtimeSha256\":\"%s\",\"targetR05LaunchReferenceSha256\":\"%s\","
        "\"executionMode\":\"%s\",\"actualInvocationSha256\":\"%s\","
        "\"reviewedRequestSha256\":\"%s\","
        "\"fileCountLimit\":6,\"payloadByteLimit\":73730,"
        "\"durabilityClaim\":\"OnlyLivePrepareAcknowledgement\"}\n",
        s->scope.stable_scope_sha256, s->scope.release_sha256,
        s->scope.session_sha256, s->scope.approval_sha256,
        s->scope.eligibility_sha256, s->scope.disjointness_sha256,
        s->scope.runtime_sha256, s->scope.launch_sha256,
        s->scope.execution_mode == 3 ? "Call" : "Qualify",
        s->scope.actual_invocation_sha256, s->scope.reviewed_request_sha256);
    if (b.failed) return fail(s, r, P01_STORE_FORMAT_LIMIT, 0);
    s->attempt_len = b.len;
    p01_sha256_hex(s->attempt, b.len, s->hashes[0]);
    return 0;
}

static int prepare(struct p01_store *s, struct p01_store_result *r) {
    struct stat st;
    int rc, error;
    unsigned i;
    if (guard(s, r)) return -1;
    if (s->job_deadline_ns > bounded_add(s->last_clock_ns, P01_STORE_PREPARE_NS))
        return fail(s, r, P01_STORE_BAD_ARGUMENT, 0);
    if (open_parent(s, r)) return -1;
    memcpy(s->dirname, "p01-", 4);
    memcpy(s->dirname + 4, s->scope.stable_scope_sha256, 65);
    if (begin_operation(s, r, P01_STORE_OP_MKDIR)) return -1;
    rc = mkdirat(s->descriptors[D_PARENT], s->dirname, 0700); error = errno;
    if (end_operation(s, r, rc, error,
        error == EEXIST ? P01_STORE_EXISTING_ATTEMPT : P01_STORE_IO)) return -1;
    if (begin_operation(s, r, P01_STORE_OP_OPEN)) return -1;
    rc = openat(s->descriptors[D_PARENT], s->dirname,
                O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC);
    error = errno; s->descriptors[D_ATTEMPT] = rc;
    if (end_operation(s, r, rc, error, P01_STORE_IO)) return -1;
    if (stat_fd(s, r, rc, &st)) return -1;
    remember_identity(s, D_ATTEMPT, &st);
    if (check_attempt_directory(s, r)) return -1;
    for (i = 0; i < P01_STORE_FILE_COUNT; ++i) {
        unsigned slot = D_FILE0 + i;
        if (begin_operation(s, r, P01_STORE_OP_OPEN)) return -1;
        rc = openat(s->descriptors[D_ATTEMPT], names[i],
                    O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, 0600);
        error = errno; s->descriptors[slot] = rc;
        if (end_operation(s, r, rc, error,
            error == EEXIST ? P01_STORE_EXISTING_ATTEMPT : P01_STORE_IO)) return -1;
        if (stat_fd(s, r, rc, &st)) return -1;
        remember_identity(s, slot, &st);
        if (check_file(s, r, i, 0)) return -1;
    }
    if (format_attempt(s, r) || write_file(s, r, 0, s->attempt, s->attempt_len) ||
        sync_descriptor(s, r, D_ATTEMPT, 0) ||
        sync_descriptor(s, r, D_PARENT, 0) ||
        check_parent(s, r) || check_attempt_directory(s, r) ||
        check_file(s, r, 0, s->attempt_len) || guard(s, r)) return -1;
    s->consumed = 1;
    r->complete = 1;
    return 0;
}

static const char *decision_name(uint32_t decision) {
    if (decision == P01_STORE_READER_SELECTED_PARTIAL_2)
        return "VerifiedSelectedRecordsPartialExit2";
    return decision == P01_STORE_READER_REFUSAL ? "ReaderRefusal" : "NotEstablished";
}

static void encode_u64(unsigned char *out, uint64_t value) {
    unsigned i;
    for (i = 0; i < 8; ++i) out[i] = (unsigned char)(value >> (i * 8));
}

static int format_final(struct p01_store *s, struct p01_store_result *r) {
    struct p01_store_snapshot *x = &s->snapshot;
    struct bounded_text receipt = {s->receipt, sizeof s->receipt, 0, 0};
    struct bounded_text manifest = {s->manifest, sizeof s->manifest, 0, 0};
    size_t lengths[P01_STORE_FILE_COUNT];
    unsigned i;
    /* An invalid snapshot conservatively labels all acquired bytes prefixes;
     * an EOF alone cannot erase an earlier capture uncertainty. */
    int out_complete = x->stdout_eof && !x->stdout_overflow && !x->first_fault_ns;
    int err_complete = x->stderr_eof && !x->stderr_overflow && !x->first_fault_ns;
    for (i = 0; i < x->event_count; ++i) {
        const struct p01_store_event *e = &x->events[i];
        unsigned char *out = s->event_bytes + i * P01_STORE_EVENT_BYTES;
        encode_u64(out, e->sequence); encode_u64(out + 8, e->monotonic_ns);
        encode_u64(out + 16, e->code); encode_u64(out + 24, e->phase);
        encode_u64(out + 32, e->value0); encode_u64(out + 40, e->value1);
        encode_u64(out + 48, e->value2); encode_u64(out + 56, e->value3);
    }
    p01_sha256_hex(x->stdout_bytes, x->stdout_len, s->hashes[1]);
    p01_sha256_hex(x->stderr_bytes, x->stderr_len, s->hashes[2]);
    p01_sha256_hex(s->event_bytes, x->event_count * P01_STORE_EVENT_BYTES,
                   s->hashes[3]);
    append(&receipt,
        "{\"schemaVersion\":1,\"record\":\"P01CallerReceipt\","
        "\"adjudication\":\"Unadjudicated\",\"recordAuthority\":\"EvidenceOnly\","
        "\"reloadDecision\":\"RefuseAcceptanceAndLaunch\","
        "\"candidateDecision\":\"%s\","
        "\"decisionCondition\":\"TimelyLiveCleanControllerAckAndSameSupervisorNormalExit0\","
        "\"recordAloneSatisfiesDecisionCondition\":false,"
        "\"stableScopeSha256\":\"%s\",\"releaseSha256\":\"%s\","
        "\"sessionSha256\":\"%s\",\"approvalSha256\":\"%s\","
        "\"runtimeSha256\":\"%s\",\"targetR05LaunchReferenceSha256\":\"%s\","
        "\"executionMode\":\"%s\",\"actualInvocationSha256\":\"%s\","
        "\"reviewedRequestSha256\":\"%s\","
        "\"liveExit0Meaning\":\"%s\","
        "\"t0Ns\":%llu,\"snapshotNs\":%llu,\"retentionCutoffNs\":%llu,"
        "\"firstFaultNsAtSnapshot\":%llu,\"firstFaultCodeAtSnapshot\":%u,"
        "\"killStartedNsAtSnapshot\":%llu,"
        "\"laterEvents\":\"NotAssertedBySnapshot\","
        "\"readerDecision\":\"%s\",\"wholeR04WrapperDigestNotRecorded\":%s,"
        "\"input\":{\"bytes\":%llu,\"written\":%llu,\"handledSha256\":\"%s\","
        "\"eof\":%s,\"closed\":%s,\"childConsumptionProved\":false},"
        "\"stdout\":{\"object\":\"stdout.bin\",\"acquiredBytes\":%zu,"
        "\"objectSha256\":\"%s\",\"coverage\":\"%s\",\"eof\":%s,\"overflow\":%s,"
        "\"completeStreamSha256\":",
        candidate_eligible(s, x) ? "ConditionalCandidate" :
            (s->scope.execution_mode == 2 && clean_observation(x) ?
                "FixtureObservationOnly" : "RefuseAcceptance"),
        s->scope.stable_scope_sha256, s->scope.release_sha256,
        s->scope.session_sha256, s->scope.approval_sha256,
        s->scope.runtime_sha256, s->scope.launch_sha256,
        s->scope.execution_mode == 3 ? "Call" : "Qualify",
        s->scope.actual_invocation_sha256,
        s->scope.reviewed_request_sha256,
        s->scope.execution_mode == 3 ? "LiveSelectedRecordDecisionOnly" :
                                       "RetainedSyntheticObservationOnly",
        (unsigned long long)x->t0_ns, (unsigned long long)x->snapshot_ns,
        (unsigned long long)s->job_deadline_ns,
        (unsigned long long)x->first_fault_ns, x->first_fault_code,
        (unsigned long long)x->kill_started_ns, decision_name(x->reader_decision),
        x->whole_wrapper_gap ? "true" : "false",
        (unsigned long long)x->input_bytes, (unsigned long long)x->input_written,
        x->input_bytes ? x->input_sha256 : "NotEstablished",
        x->input_eof ? "true" : "false", x->input_closed ? "true" : "false",
        x->stdout_len, s->hashes[1], out_complete ? "CompleteStream" : "AcquiredPrefix",
        x->stdout_eof ? "true" : "false", x->stdout_overflow ? "true" : "false");
    if (out_complete) append(&receipt, "\"%s\"", s->hashes[1]);
    else append(&receipt, "null");
    append(&receipt,
        "},\"stderr\":{\"object\":\"stderr.bin\",\"acquiredBytes\":%zu,"
        "\"objectSha256\":\"%s\",\"coverage\":\"%s\",\"eof\":%s,\"overflow\":%s,"
        "\"completeStreamSha256\":",
        x->stderr_len, s->hashes[2], err_complete ? "CompleteStream" : "AcquiredPrefix",
        x->stderr_eof ? "true" : "false", x->stderr_overflow ? "true" : "false");
    if (err_complete) append(&receipt, "\"%s\"", s->hashes[2]);
    else append(&receipt, "null");
    append(&receipt,
        "},\"wait\":{\"kind\":%u,\"value\":%u,\"directChildReaped\":%s},"
        "\"pipesClosed\":%s,\"ownershipResolved\":%s,"
        "\"events\":{\"object\":\"events.bin\",\"records\":%zu,\"recordBytes\":64,"
        "\"completeThroughSnapshot\":%s,\"objectSha256\":\"%s\"},"
        "\"ioCalls\":{\"read\":%llu,\"write\":%llu,\"poll\":%llu},"
        "\"retentionCompletion\":\"OnlyLiveFinalAcknowledgement\","
        "\"provenance\":\"CallerSelfReportUnderDeclaredRoot\"}\n",
        x->wait_kind, x->wait_value, x->direct_child_reaped ? "true" : "false",
        x->pipes_closed ? "true" : "false", x->ownership_resolved ? "true" : "false",
        x->event_count, x->events_complete ? "true" : "false", s->hashes[3],
        (unsigned long long)x->read_calls, (unsigned long long)x->write_calls,
        (unsigned long long)x->poll_calls);
    if (receipt.failed) return fail(s, r, P01_STORE_FORMAT_LIMIT, 0);
    s->receipt_len = receipt.len;
    p01_sha256_hex(s->receipt, s->receipt_len, s->hashes[4]);
    lengths[0] = s->attempt_len; lengths[1] = x->stdout_len;
    lengths[2] = x->stderr_len;
    lengths[3] = x->event_count * P01_STORE_EVENT_BYTES;
    lengths[4] = s->receipt_len; lengths[5] = 0;
    append(&manifest,
        "{\"schemaVersion\":1,\"record\":\"P01AttemptManifest\","
        "\"adjudication\":\"Unadjudicated\",\"recordAuthority\":\"EvidenceOnly\","
        "\"reloadDecision\":\"RefuseAcceptanceAndLaunch\","
        "\"stableScopeSha256\":\"%s\",\"sessionSha256\":\"%s\","
        "\"reviewedRequestSha256\":\"%s\","
        "\"snapshotNs\":%llu,\"firstFaultNsAtSnapshot\":%llu,"
        "\"bindingsDescribe\":\"ExpectedImmutableSnapshotObjects\",\"objects\":[",
        s->scope.stable_scope_sha256, s->scope.session_sha256, s->scope.reviewed_request_sha256,
        (unsigned long long)x->snapshot_ns, (unsigned long long)x->first_fault_ns);
    for (i = 0; i < 5; ++i)
        append(&manifest,
            "%s{\"name\":\"%s\",\"expectedBytes\":%zu,\"sha256\":\"%s\","
            "\"maximumBytes\":%zu,\"mode\":\"0600\",\"ordinarySingleLink\":true}",
            i ? "," : "", names[i], lengths[i], s->hashes[i], capacities[i]);
    append(&manifest,
        "],\"manifestMaximumBytes\":8192,\"manifestSelfHash\":\"OnlyLiveAcknowledgement\","
        "\"retentionCompletion\":\"NotAssertedByRecord\","
        "\"fileCountLimit\":6,\"payloadByteLimit\":73730,"
        "\"operationLimit\":131072,\"eventRecordLimit\":256,"
        "\"eventRecordBytes\":64,\"metadataCapacityAdditional\":true,"
        "\"durabilityBackend\":\"%s\",\"rawPrivateInputRetained\":false}\n",
#if defined(__APPLE__)
        "DarwinFsyncThenFullFsyncAndDirectoryFsync"
#else
        "SourceHostFsyncOnlyNotDarwinEvidence"
#endif
    );
    if (manifest.failed) return fail(s, r, P01_STORE_FORMAT_LIMIT, 0);
    s->manifest_len = manifest.len;
    p01_sha256_hex(s->manifest, s->manifest_len, s->hashes[5]);
    return guard(s, r);
}

static int finalize(struct p01_store *s, struct p01_store_result *r) {
    struct p01_store_snapshot *x = &s->snapshot;
    const void *data[P01_STORE_FILE_COUNT];
    size_t lengths[P01_STORE_FILE_COUNT];
    unsigned i;
    if (!s->consumed) return fail(s, r, P01_STORE_BAD_STATE, 0);
    if (guard(s, r) || check_parent(s, r) || check_attempt_directory(s, r) ||
        format_final(s, r)) return -1;
    data[0] = s->attempt; lengths[0] = s->attempt_len;
    data[1] = x->stdout_bytes; lengths[1] = x->stdout_len;
    data[2] = x->stderr_bytes; lengths[2] = x->stderr_len;
    data[3] = s->event_bytes; lengths[3] = x->event_count * P01_STORE_EVENT_BYTES;
    data[4] = s->receipt; lengths[4] = s->receipt_len;
    data[5] = s->manifest; lengths[5] = s->manifest_len;
    if (check_file(s, r, 0, lengths[0])) return -1;
    for (i = 1; i < P01_STORE_FILE_COUNT; ++i)
        if (check_file(s, r, i, 0) || write_file(s, r, i, data[i], lengths[i])) return -1;
    for (i = 0; i < P01_STORE_FILE_COUNT; ++i)
        if (check_file(s, r, i, lengths[i])) return -1;
    if (check_parent(s, r) || check_attempt_directory(s, r)) return -1;
    for (i = 0; i < P01_STORE_FILE_COUNT; ++i)
        if (close_slot(s, r, D_FILE0 + i)) return -1;
    if (sync_descriptor(s, r, D_ATTEMPT, 0) ||
        sync_descriptor(s, r, D_PARENT, 0) ||
        check_parent(s, r) || check_attempt_directory(s, r) ||
        close_slot(s, r, D_ATTEMPT) || close_slot(s, r, D_PARENT) || guard(s, r)) return -1;
    r->complete = 1;
    memcpy(r->manifest_sha256, s->hashes[5], 65);
    return 0;
}

static void result_finish(struct p01_store *s, struct p01_store_result *r) {
    unsigned i;
    r->completed_ns = s->last_clock_ns;
    r->operations = s->operations;
    r->durable_files = s->durable_files;
    r->closed_descriptors = s->closed_descriptors;
    r->close_unknown = s->close_unknown;
    r->consumed = s->consumed;
    for (i = 0; i < P01_STORE_FILE_COUNT; ++i) {
        r->bytes_written[i] = s->bytes_written[i];
        r->total_payload += s->bytes_written[i];
    }
    for (i = 0; i < P01_STORE_FD_COUNT; ++i)
        if (s->descriptors[i] >= 0) r->unresolved_descriptors |= 1u << i;
    if (s->transient_descriptor >= 0) r->unresolved_descriptors |= 1u << D_TRANSIENT;
    r->unresolved_descriptors |= s->close_unknown;
}

int p01_store_init(struct p01_store *s, _Atomic uint64_t *first_fault,
                   p01_store_clock_fn clock_ns, void *clock_context) {
    unsigned i;
    if (!s || !first_fault || !clock_ns) return P01_STORE_BAD_ARGUMENT;
    memset(s, 0, sizeof *s);
    atomic_init(&s->state, S_WAIT); atomic_init(&s->cancelled, 0);
    atomic_init(&s->prepare_done, 0); atomic_init(&s->finalize_done, 0);
    atomic_init(&s->worker_exited, 0); atomic_init(&s->active_operation, 0);
    atomic_init(&s->active_operation_ns, 0); atomic_init(&s->cutoff_ns, 0);
    if (!atomic_is_lock_free(&s->state) || !atomic_is_lock_free(&s->cutoff_ns) ||
        !atomic_is_lock_free(first_fault)) return P01_STORE_ATOMICS_UNSUPPORTED;
    s->shared_first_fault_ns = first_fault;
    s->clock_ns = clock_ns; s->clock_context = clock_context;
    for (i = 0; i < P01_STORE_FD_COUNT; ++i) s->descriptors[i] = -1;
    s->transient_descriptor = -1;
    return P01_STORE_OK;
}

int p01_store_submit_prepare(struct p01_store *s,
                            const struct p01_store_scope *scope, uint64_t deadline) {
    unsigned expected = S_WAIT;
    if (!s || !scope_valid(scope) || !deadline) return P01_STORE_BAD_ARGUMENT;
    if (!atomic_compare_exchange_strong_explicit(&s->state, &expected, S_PUBLISHING,
            memory_order_acq_rel, memory_order_acquire)) return P01_STORE_BAD_STATE;
    memcpy(&s->scope, scope, sizeof *scope);
    s->job_deadline_ns = deadline;
    atomic_store_explicit(&s->cutoff_ns, deadline, memory_order_release);
    atomic_store_explicit(&s->state, S_PREPARE, memory_order_release);
    return P01_STORE_OK;
}

int p01_store_submit_finalize(struct p01_store *s,
                              const struct p01_store_snapshot *snapshot,
                              uint64_t deadline) {
    unsigned expected = S_READY;
    uint64_t maximum;
    if (!s || !snapshot_valid(snapshot) || !deadline) return P01_STORE_BAD_ARGUMENT;
    if (snapshot->first_fault_ns &&
        atomic_load_explicit(s->shared_first_fault_ns, memory_order_acquire) !=
            snapshot->first_fault_ns) return P01_STORE_BAD_ARGUMENT;
    maximum = snapshot->first_fault_ns ?
        bounded_add(snapshot->first_fault_ns, P01_STORE_CLEANUP_NS) :
        bounded_add(snapshot->t0_ns, P01_STORE_ATTEMPT_NS);
    if (snapshot->kill_started_ns) {
        uint64_t kill = bounded_add(snapshot->kill_started_ns, P01_STORE_KILL_NS);
        if (kill < maximum) maximum = kill;
    }
    if (maximum == UINT64_MAX || deadline > maximum ||
        deadline <= snapshot->snapshot_ns ||
        (!snapshot->first_fault_ns &&
            !(candidate_eligible(s, snapshot) ||
              (s->scope.execution_mode == 2 && clean_observation(snapshot)))))
        return P01_STORE_BAD_ARGUMENT;
    if (!atomic_compare_exchange_strong_explicit(&s->state, &expected, S_PUBLISHING,
            memory_order_acq_rel, memory_order_acquire)) return P01_STORE_BAD_STATE;
    memcpy(&s->snapshot, snapshot, sizeof *snapshot);
    s->job_deadline_ns = deadline;
    atomic_store_explicit(&s->cutoff_ns, deadline, memory_order_release);
    atomic_store_explicit(&s->state, S_FINALIZE, memory_order_release);
    return P01_STORE_OK;
}

void p01_store_tighten_deadline(struct p01_store *s, uint64_t deadline) {
    uint64_t old;
    if (!s) return;
    old = atomic_load_explicit(&s->cutoff_ns, memory_order_acquire);
    /* One controller writes cutoff; the bounded CAS also tolerates a race. */
    if (deadline < old)
        (void)atomic_compare_exchange_strong_explicit(&s->cutoff_ns, &old, deadline,
            memory_order_acq_rel, memory_order_acquire);
}

void p01_store_cancel(struct p01_store *s) {
    if (s) atomic_store_explicit(&s->cancelled, 1, memory_order_release);
}

void *p01_store_worker(void *argument) {
    struct p01_store *s = argument;
    const struct timespec delay = {0, 1000000};
    unsigned polls;
    if (!s) return NULL;
    for (polls = 0; polls < P01_STORE_IDLE_POLLS_MAX; ++polls) {
        unsigned state = atomic_load_explicit(&s->state, memory_order_acquire);
        if (state == S_PREPARE) {
            atomic_store_explicit(&s->state, S_PREPARING, memory_order_release);
            (void)prepare(s, &s->prepare_result);
            result_finish(s, &s->prepare_result);
            atomic_store_explicit(&s->state,
                s->prepare_result.code ? S_EXITED : S_READY, memory_order_release);
            atomic_store_explicit(&s->prepare_done, 1, memory_order_release);
            if (s->prepare_result.code) break;
        } else if (state == S_FINALIZE) {
            atomic_store_explicit(&s->state, S_FINALIZING, memory_order_release);
            s->final_job = 1;
            (void)finalize(s, &s->finalize_result);
            result_finish(s, &s->finalize_result);
            atomic_store_explicit(&s->finalize_done, 1, memory_order_release);
            break;
        } else if (atomic_load_explicit(&s->cancelled, memory_order_acquire)) {
            /* Do not mutate the audited fd roster during uncertain creation. */
            (void)fail(s, &s->finalize_result, P01_STORE_CANCELLED, 0);
            result_finish(s, &s->finalize_result);
            atomic_store_explicit(&s->finalize_done, 1, memory_order_release);
            break;
        }
        (void)nanosleep(&delay, NULL); /* No retry; fixed poll count, no controller wait. */
    }
    if (polls == P01_STORE_IDLE_POLLS_MAX) {
        (void)fail(s, &s->finalize_result, P01_STORE_OPERATION_LIMIT, 0);
        result_finish(s, &s->finalize_result);
        atomic_store_explicit(&s->finalize_done, 1, memory_order_release);
    }
    atomic_store_explicit(&s->state, S_EXITED, memory_order_release);
    atomic_store_explicit(&s->worker_exited, 1, memory_order_release);
    return NULL;
}

int p01_store_get_prepare(const struct p01_store *s, struct p01_store_result *out) {
    if (!s || !out || !atomic_load_explicit(&s->prepare_done, memory_order_acquire))
        return 0;
    memcpy(out, &s->prepare_result, sizeof *out);
    return 1;
}

int p01_store_get_finalize(const struct p01_store *s, struct p01_store_result *out) {
    if (!s || !out || !atomic_load_explicit(&s->finalize_done, memory_order_acquire))
        return 0;
    memcpy(out, &s->finalize_result, sizeof *out);
    return 1;
}

int p01_store_descriptors(const struct p01_store *s, int out[P01_STORE_FD_COUNT]) {
    if (!s || !out ||
        !atomic_load_explicit(&s->prepare_done, memory_order_acquire) ||
        atomic_load_explicit(&s->state, memory_order_acquire) != S_READY ||
        s->prepare_result.code || !s->prepare_result.consumed) return 0;
    memcpy(out, s->descriptors, sizeof s->descriptors);
    return 1;
}
