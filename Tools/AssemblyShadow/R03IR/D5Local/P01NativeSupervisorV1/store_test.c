#define _POSIX_C_SOURCE 200809L
/* Synthetic SOURCE-HOST storage tests only. No reader, private input, Mac
 * observation, or actual caller qualification. Build store.c separately with
 * -Dwrite=p01_test_write -Dfsync=p01_test_fsync -Dclose=p01_test_close.
 * The hooks model stalls/failures; real files exercise this host's file path.
 */
#include "store.h"
#include "json.h"

#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define FIXTURES_MAX 32u
#define NS UINT64_C(1000000000)

struct fixture {
    struct p01_store store;
    struct p01_store_scope scope;
    _Atomic uint64_t now;
    _Atomic uint64_t fault;
    char directory[P01_STORE_PATH_MAX];
};
static struct fixture fixtures[FIXTURES_MAX];
static struct p01_store_snapshot snapshot;
static p01_json parsed_record;
static unsigned fixture_count, case_count;
static atomic_int hook_write_fd, hook_sync_fd, hook_close_fd;
static atomic_int hook_entered, hook_release, hook_fail_sync;
static atomic_int hook_all_eintr, hook_short_write, hook_periodic_eintr;
static atomic_uint hook_writes, hook_close_calls;

static void check(int truth, const char *message) {
    if (!truth) {
        fprintf(stderr, "store test case %u failed: %s\n", case_count, message);
        exit(2);
    }
}

static uint64_t host_now(void) {
    struct timespec ts;
    check(clock_gettime(CLOCK_MONOTONIC, &ts) == 0, "host clock");
    return (uint64_t)ts.tv_sec * NS + (uint64_t)ts.tv_nsec;
}

static void pause_one_ms(void) {
    const struct timespec delay = {0, 1000000};
    (void)nanosleep(&delay, NULL);
}

static int model_stall(void) {
    uint64_t end = host_now() + 2 * NS;
    atomic_store(&hook_entered, 1);
    while (!atomic_load(&hook_release) && host_now() < end) pause_one_ms();
    if (!atomic_load(&hook_release)) { errno = EIO; return -1; }
    return 0;
}

ssize_t p01_test_write(int fd, const void *data, size_t bytes) {
    unsigned count = atomic_fetch_add(&hook_writes, 1) + 1;
    if (atomic_load(&hook_all_eintr) ||
        (atomic_load(&hook_periodic_eintr) && count % 7 == 0)) {
        errno = EINTR;
        return -1;
    }
    if (fd == atomic_load(&hook_write_fd) && model_stall()) return -1;
    if (atomic_load(&hook_short_write) && bytes > 1) bytes = 1;
    return write(fd, data, bytes);
}

int p01_test_fsync(int fd) {
    if (atomic_exchange(&hook_fail_sync, 0)) { errno = EIO; return -1; }
    if (fd == atomic_load(&hook_sync_fd) && model_stall()) return -1;
    return fsync(fd);
}

int p01_test_close(int fd) {
    if (fd == atomic_load(&hook_close_fd)) {
        atomic_fetch_add(&hook_close_calls, 1);
        (void)close(fd); /* It really closes, but the reported outcome is uncertain. */
        errno = EINTR;
        return -1;
    }
    return close(fd);
}

static void reset_hooks(void) {
    atomic_store(&hook_write_fd, -1); atomic_store(&hook_sync_fd, -1);
    atomic_store(&hook_close_fd, -1); atomic_store(&hook_entered, 0);
    atomic_store(&hook_release, 0); atomic_store(&hook_fail_sync, 0);
    atomic_store(&hook_all_eintr, 0); atomic_store(&hook_short_write, 0);
    atomic_store(&hook_periodic_eintr, 0); atomic_store(&hook_writes, 0);
    atomic_store(&hook_close_calls, 0);
}

static uint64_t fixture_clock(void *argument) {
    struct fixture *f = argument;
    return atomic_load(&f->now);
}

static struct fixture *new_fixture(const struct p01_store_scope *reuse) {
    struct fixture *f;
    struct stat st;
    char directory[P01_STORE_PATH_MAX];
    check(fixture_count < FIXTURES_MAX, "finite fixture roster");
    f = &fixtures[fixture_count++];
    atomic_init(&f->now, NS); atomic_init(&f->fault, 0);
    if (reuse) f->scope = *reuse;
    else {
        strcpy(f->scope.parent_path, "/tmp/p01-store-H-XXXXXX");
        check(mkdtemp(f->scope.parent_path) != NULL, "synthetic private parent");
        check(stat(f->scope.parent_path, &st) == 0, "synthetic parent identity");
        f->scope.parent.device = (uint64_t)st.st_dev;
        f->scope.parent.inode = (uint64_t)st.st_ino;
        f->scope.owner_uid = (uint64_t)getuid();
        p01_sha256_hex("synthetic-stable-scope", 22, f->scope.stable_scope_sha256);
        p01_sha256_hex("synthetic-release", 17, f->scope.release_sha256);
        p01_sha256_hex("synthetic-session", 17, f->scope.session_sha256);
        p01_sha256_hex("synthetic-approval", 18, f->scope.approval_sha256);
        p01_sha256_hex("synthetic-eligibility", 21, f->scope.eligibility_sha256);
        p01_sha256_hex("synthetic-disjointness", 21, f->scope.disjointness_sha256);
        p01_sha256_hex("synthetic-runtime", 17, f->scope.runtime_sha256);
        p01_sha256_hex("synthetic-launch", 16, f->scope.launch_sha256);
        p01_sha256_hex("synthetic-invocation", 20, f->scope.actual_invocation_sha256);
        p01_sha256_hex("synthetic-reviewed-request", 26, f->scope.reviewed_request_sha256);
        f->scope.execution_mode = 3; /* Models Call records; never executes a reader. */
        f->scope.fresh_scope_authorized = 1;
    }
    check(snprintf(directory, sizeof directory, "%s/p01-%s",
          f->scope.parent_path, f->scope.stable_scope_sha256) < (int)sizeof directory,
          "bounded fixture path");
    strcpy(f->directory, directory);
    check(p01_store_init(&f->store, &f->fault, fixture_clock, f) == P01_STORE_OK,
          "store init");
    return f;
}

static void start(struct fixture *f) {
    pthread_t thread;
    check(pthread_create(&thread, NULL, p01_store_worker, &f->store) == 0,
          "source-host store thread");
    check(pthread_detach(thread) == 0, "no joining a worker");
}

static void wait_exited(struct fixture *f) {
    uint64_t end = host_now() + 3 * NS;
    while (!atomic_load(&f->store.worker_exited) && host_now() < end) pause_one_ms();
    check(atomic_load(&f->store.worker_exited), "bounded worker observation");
}

static struct p01_store_result wait_prepare(struct fixture *f) {
    struct p01_store_result result;
    uint64_t end = host_now() + 3 * NS;
    while (!p01_store_get_prepare(&f->store, &result) && host_now() < end)
        pause_one_ms();
    check(p01_store_get_prepare(&f->store, &result), "bounded prepare observation");
    return result;
}

static struct p01_store_result wait_final(struct fixture *f) {
    struct p01_store_result result;
    uint64_t end = host_now() + 3 * NS;
    while (!p01_store_get_finalize(&f->store, &result) && host_now() < end)
        pause_one_ms();
    check(p01_store_get_finalize(&f->store, &result), "bounded final observation");
    wait_exited(f);
    return result;
}

static void prepare_ok(struct fixture *f) {
    struct p01_store_result result;
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "prepare submit");
    start(f);
    result = wait_prepare(f);
    check(result.code == P01_STORE_OK && result.complete && result.consumed,
          "durable pre-creation consumption");
    check(result.unresolved_descriptors == 255 && !result.closed_descriptors,
          "all eight descriptors held for creation");
}

static void candidate(struct fixture *f) {
    static const unsigned char raw[] = {0x00, 0xff, '\r', '\n', '{', '}'};
    memset(&snapshot, 0, sizeof snapshot);
    snapshot.t0_ns = 2 * NS; snapshot.snapshot_ns = 3 * NS;
    snapshot.input_bytes = 3; snapshot.input_written = 3;
    snapshot.reader_decision = P01_STORE_READER_SELECTED_PARTIAL_2;
    snapshot.wait_kind = P01_STORE_WAIT_EXITED; snapshot.wait_value = 2;
    snapshot.input_eof = snapshot.input_closed = 1;
    snapshot.stdout_eof = snapshot.stderr_eof = 1;
    snapshot.pipes_closed = snapshot.direct_child_reaped = 1;
    snapshot.ownership_resolved = snapshot.events_complete = 1;
    snapshot.whole_wrapper_gap = 1;
    p01_sha256_hex("abc", 3, snapshot.input_sha256);
    snapshot.stdout_len = sizeof raw;
    memcpy(snapshot.stdout_bytes, raw, sizeof raw);
    snapshot.event_count = 2;
    snapshot.events[0].sequence = 0; snapshot.events[0].monotonic_ns = 2 * NS;
    snapshot.events[0].code = 1;
    snapshot.events[1].sequence = 1; snapshot.events[1].monotonic_ns = 3 * NS;
    snapshot.events[1].code = 2;
    atomic_store(&f->now, 3 * NS);
}

static void invalid_snapshot(struct fixture *f) {
    candidate(f);
    snapshot.first_fault_ns = 4 * NS; snapshot.first_fault_code = 7;
    snapshot.kill_started_ns = 5 * NS; snapshot.snapshot_ns = 6 * NS;
    atomic_store(&f->now, 6 * NS); atomic_store(&f->fault, 4 * NS);
}

static size_t read_object(const struct fixture *f, const char *name,
                           unsigned char *bytes, size_t capacity) {
    char path[P01_STORE_PATH_MAX];
    ssize_t count;
    int fd;
    struct stat st;
    check(snprintf(path, sizeof path, "%s/%s", f->directory, name) < (int)sizeof path,
          "bounded retained-object path");
    fd = open(path, O_RDONLY | O_NOFOLLOW | O_CLOEXEC);
    check(fd >= 0 && fstat(fd, &st) == 0 && S_ISREG(st.st_mode) &&
          st.st_nlink == 1 && (st.st_mode & 07777) == 0600, "private single-link object");
    check(st.st_size >= 0 && (uint64_t)st.st_size < capacity, "bounded retained object");
    count = read(fd, bytes, capacity);
    check(count == st.st_size, "complete synthetic retained-object read");
    bytes[count] = '\0';
    check(close(fd) == 0, "fixture object close");
    return (size_t)count;
}

static void inspect_completed(const struct fixture *f,
                               const struct p01_store_result *r) {
    const char *files[] = {"attempt.json", "stdout.bin", "stderr.bin", "events.bin",
                          "caller_receipt.json", "manifest.json"};
    const size_t limits[] = {4096, 32769, 4097, 16384, 8192, 8192};
    unsigned char buffer[32770];
    size_t i, total = 0;
    unsigned entries = 0;
    struct dirent *entry;
    struct stat st;
    DIR *dir;
    check(stat(f->directory, &st) == 0 && (st.st_mode & 07777) == 0700,
          "private attempt directory");
    dir = opendir(f->directory); check(dir != NULL, "fixture directory inspection");
    while ((entry = readdir(dir)) != NULL) {
        if (!strcmp(entry->d_name, ".") || !strcmp(entry->d_name, "..")) continue;
        check(++entries <= 6, "exactly six file ceiling");
    }
    check(closedir(dir) == 0 && entries == 6, "six exact ordinary files");
    for (i = 0; i < 6; ++i) {
        size_t n = read_object(f, files[i], buffer, sizeof buffer);
        check(n <= limits[i], "per-object ceiling"); total += n;
        if (i == 0 || i == 4 || i == 5) {
            check(p01_json_parse(&parsed_record, buffer, n) == 0 &&
                  p01_json_string(&parsed_record,
                    p01_json_get(&parsed_record, 1, "adjudication"), "Unadjudicated"),
                  "complete ASCII JSON record parses with exact adjudication");
            check(strstr((char *)buffer, "\"adjudication\":\"Unadjudicated\"") != NULL,
                  "persisted records never adjudicate");
            check(strstr((char *)buffer, "RefuseAcceptanceAndLaunch") != NULL,
                  "all record formats prohibit replay");
        }
        if (i == 1) check(n == snapshot.stdout_len &&
            !memcmp(buffer, snapshot.stdout_bytes, n), "exact raw stdout bytes");
        if (i == 2) check(n == snapshot.stderr_len &&
            !memcmp(buffer, snapshot.stderr_bytes, n), "exact raw stderr bytes");
        if (i == 3) check(n == snapshot.event_count * 64, "64-byte event wire format");
        if (i == 5) {
            char digest[65]; p01_sha256_hex(buffer, n, digest);
            check(!strcmp(digest, r->manifest_sha256), "live ack binds manifest bytes");
        }
    }
    check(total == r->total_payload && total <= 73730, "whole payload ceiling");
    check(r->closed_descriptors == 255 && !r->close_unknown &&
          !r->unresolved_descriptors && r->durable_files == 63,
          "complete ack requires every close and durable file");
}

static void refuse_existing(const struct p01_store_scope *scope) {
    struct fixture *f = new_fixture(scope);
    struct p01_store_result r;
    p01_sha256_hex("changed-session", 15, f->scope.session_sha256);
    p01_sha256_hex("changed-release", 15, f->scope.release_sha256);
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "restart submit");
    start(f); r = wait_prepare(f); wait_exited(f);
    check(r.code == P01_STORE_EXISTING_ATTEMPT && !r.consumed && !r.complete,
          "existing stable scope refuses after all session/release changes");
}

static void wait_hook(void) {
    uint64_t end = host_now() + NS;
    while (!atomic_load(&hook_entered) && host_now() < end) pause_one_ms();
    check(atomic_load(&hook_entered), "modelled blocking operation reached");
}

int main(void) {
    struct fixture *f;
    struct p01_store_result r;
    int descriptors[P01_STORE_FD_COUNT];
    unsigned char text[8193];
    char path[P01_STORE_PATH_MAX], alias[P01_STORE_PATH_MAX];
    struct stat st;
    unsigned i;
    reset_hooks();

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    check(p01_store_descriptors(&f->store, descriptors), "held descriptor roster");
    for (i = 0; i < P01_STORE_FD_COUNT; ++i)
        check((fcntl(descriptors[i], F_GETFD) & FD_CLOEXEC) != 0, "all descriptors CLOEXEC");
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "final submit");
    r = wait_final(f); check(!r.code && r.complete, "successful live storage ack");
    inspect_completed(f, &r);
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_BAD_STATE,
          "one finalization only");

    ++case_count; refuse_existing(&f->scope);

    ++case_count; f = new_fixture(NULL); prepare_ok(f);
    check(p01_store_descriptors(&f->store, descriptors), "pre-cancel roster");
    p01_store_cancel(&f->store); r = wait_final(f);
    check(r.code == P01_STORE_CANCELLED && r.unresolved_descriptors == 255 &&
          !r.closed_descriptors, "idle cancellation preserves audited descriptors");
    for (i = 0; i < P01_STORE_FD_COUNT; ++i)
        check(fstat(descriptors[i], &st) == 0, "no descriptor mutation in uncertain creation");
    refuse_existing(&f->scope);

    ++case_count; f = new_fixture(NULL);
    check(mkdir(f->directory, 0700) == 0, "existing partial directory");
    refuse_existing(&f->scope);

    ++case_count; f = new_fixture(NULL);
    f->scope.forbidden_count = 1; f->scope.forbidden[0] = f->scope.parent;
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "forbidden parent submit");
    start(f); r = wait_prepare(f); wait_exited(f);
    check(r.code == P01_STORE_DISJOINTNESS && access(f->directory, F_OK) < 0,
          "protected parent refused before effects");

    ++case_count; f = new_fixture(NULL);
    check(chmod(f->scope.parent_path, 0755) == 0, "synthetic wrong mode");
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "wrong mode submit");
    start(f); r = wait_prepare(f); wait_exited(f);
    check(r.code == P01_STORE_PERMISSION, "parent privacy checked");

    ++case_count; f = new_fixture(NULL);
    check(snprintf(alias, sizeof alias, "%s-link", f->scope.parent_path) < (int)sizeof alias,
          "bounded synthetic symlink path");
    check(symlink(f->scope.parent_path, alias) == 0, "synthetic symlink");
    strcpy(f->scope.parent_path, alias);
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "symlink scope submit");
    start(f); r = wait_prepare(f); wait_exited(f);
    check(r.code == P01_STORE_IDENTITY, "no-follow traversal refuses symlink");

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    check(snprintf(path, sizeof path, "%s/stdout.bin", f->directory) < (int)sizeof path,
          "bounded synthetic raw path");
    check(snprintf(alias, sizeof alias, "%s/extra-link", f->scope.parent_path) < (int)sizeof alias,
          "bounded synthetic hard-link path");
    check(link(path, alias) == 0, "synthetic extra hard link");
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "linked final submit");
    r = wait_final(f); check(r.code == P01_STORE_IDENTITY && !r.complete,
          "single-link identity failure cannot finalize");

    ++case_count; reset_hooks(); f = new_fixture(NULL);
    atomic_store(&hook_fail_sync, 1);
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "failed sync prepare submit");
    start(f); r = wait_prepare(f); wait_exited(f);
    check(r.code == P01_STORE_DURABILITY && !r.consumed,
          "failed durability gives no creation permit");
    reset_hooks(); refuse_existing(&f->scope);

    ++case_count; f = new_fixture(NULL);
    atomic_store(&hook_short_write, 1); atomic_store(&hook_periodic_eintr, 1);
    prepare_ok(f); candidate(f);
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "short-write final submit");
    r = wait_final(f); check(!r.code && r.complete, "bounded short writes and EINTR");
    inspect_completed(f, &r); reset_hooks();

    ++case_count; f = new_fixture(NULL); prepare_ok(f); invalid_snapshot(f);
    snapshot.stdout_len = P01_STORE_STDOUT_MAX;
    snapshot.stderr_len = P01_STORE_STDERR_MAX;
    snapshot.stdout_overflow = snapshot.stderr_overflow = 1;
    memset(snapshot.stdout_bytes, 0xa5, snapshot.stdout_len);
    memset(snapshot.stderr_bytes, 0x5a, snapshot.stderr_len);
    snapshot.event_count = P01_STORE_EVENT_COUNT_MAX;
    for (i = 0; i < snapshot.event_count; ++i) {
        snapshot.events[i].sequence = i; snapshot.events[i].monotonic_ns = 3 * NS;
        snapshot.events[i].code = 1;
    }
    check(p01_store_submit_finalize(&f->store, &snapshot, 14 * NS) == P01_STORE_BAD_ARGUMENT,
          "early KILL cannot borrow the remaining ten seconds");
    check(p01_store_submit_finalize(&f->store, &snapshot, 10 * NS) == P01_STORE_OK,
          "bounded invalid retention submit");
    r = wait_final(f); check(!r.code && r.complete, "invalid evidence can retain within cleanup");
    inspect_completed(f, &r);
    (void)read_object(f, "caller_receipt.json", text, sizeof text);
    check(strstr((char *)text, "RefuseAcceptance") &&
          strstr((char *)text, "\"completeStreamSha256\":null"),
          "invalid maximum prefixes never receive complete-stream digests");

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    snapshot.stdout_len = P01_STORE_STDOUT_MAX + 1u;
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_BAD_ARGUMENT,
          "oversize stream rejected before copying");
    snapshot.stdout_len = 0; snapshot.event_count = P01_STORE_EVENT_COUNT_MAX + 1u;
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_BAD_ARGUMENT,
          "oversize event roster rejected before copying");
    p01_store_cancel(&f->store); (void)wait_final(f);

    ++case_count; f = new_fixture(NULL); atomic_store(&hook_all_eintr, 1);
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "interrupted writes submit");
    start(f); r = wait_prepare(f); wait_exited(f);
    check(r.code == P01_STORE_OPERATION_LIMIT && r.operations == P01_STORE_OPERATION_MAX,
          "interruption cannot form an unbounded retry loop");
    reset_hooks();

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    check(p01_store_descriptors(&f->store, descriptors), "late write fd roster");
    atomic_store(&hook_write_fd, descriptors[7]);
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "late manifest submit");
    wait_hook();
    check(!p01_store_get_finalize(&f->store, &r), "controller observes pending work without join");
    atomic_store(&f->now, 303 * NS); atomic_store(&hook_release, 1);
    r = wait_final(f);
    check(r.code == P01_STORE_DEADLINE && !r.complete &&
          r.failure_ns == 302 * NS && r.observed_failure_ns == 303 * NS,
          "late write failure uses original cutoff and records delay");
    (void)read_object(f, "manifest.json", text, sizeof text);
    check(strstr((char *)text, "Unadjudicated") && strstr((char *)text, "RefuseAcceptanceAndLaunch"),
          "late success-looking manifest has no accepting authority");
    reset_hooks(); refuse_existing(&f->scope);

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    check(p01_store_descriptors(&f->store, descriptors), "late fsync fd roster");
    atomic_store(&hook_sync_fd, descriptors[7]);
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "late fsync submit");
    wait_hook(); atomic_store(&f->now, 303 * NS); atomic_store(&hook_release, 1);
    r = wait_final(f); check(r.code == P01_STORE_DEADLINE && !r.complete,
          "late durable manifestation cannot become a completion ack");
    reset_hooks(); refuse_existing(&f->scope);

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    check(p01_store_descriptors(&f->store, descriptors), "uncertain close fd roster");
    atomic_store(&hook_close_fd, descriptors[7]);
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "uncertain close submit");
    r = wait_final(f);
    check(r.code == P01_STORE_CLOSE_UNKNOWN && !r.complete &&
          (r.close_unknown & 128u) && atomic_load(&hook_close_calls) == 1,
          "uncertain close is recorded and never retried");
    reset_hooks();

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    check(p01_store_descriptors(&f->store, descriptors), "first-fault fd roster");
    atomic_store(&hook_write_fd, descriptors[7]);
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "first-fault submit");
    wait_hook(); atomic_store(&f->now, 4 * NS); atomic_store(&f->fault, 4 * NS);
    atomic_store(&hook_release, 1); r = wait_final(f);
    check(r.code == P01_STORE_FIRST_FAULT && !r.complete && atomic_load(&f->fault) == 4 * NS,
          "late success-shaped bytes never clear shared first fault");
    reset_hooks();

    ++case_count; f = new_fixture(NULL);
    f->scope.fresh_scope_authorized = 0;
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_BAD_ARGUMENT &&
          access(f->directory, F_OK) < 0, "ambiguous absence never proves fresh eligibility");

    ++case_count;
    {
        struct fixture *a = new_fixture(NULL), *b = new_fixture(&a->scope);
        struct p01_store_result ar, br;
        check(p01_store_submit_prepare(&a->store, &a->scope, 31 * NS) == P01_STORE_OK &&
              p01_store_submit_prepare(&b->store, &b->scope, 31 * NS) == P01_STORE_OK,
              "same stable-scope concurrent submissions");
        start(a); start(b); ar = wait_prepare(a); br = wait_prepare(b);
        check(ar.consumed + br.consumed == 1 &&
              ((ar.code == P01_STORE_EXISTING_ATTEMPT && !br.code) ||
               (br.code == P01_STORE_EXISTING_ATTEMPT && !ar.code)),
              "exclusive directory claim gives at most one live consumption ack");
        if (ar.consumed) { p01_store_cancel(&a->store); (void)wait_final(a); wait_exited(b); }
        else { p01_store_cancel(&b->store); (void)wait_final(b); wait_exited(a); }
    }

    ++case_count; f = new_fixture(NULL); f->scope.execution_mode = 2;
    prepare_ok(f); candidate(f);
    snapshot.wait_value = 0; snapshot.reader_decision = P01_STORE_READER_UNKNOWN;
    snapshot.whole_wrapper_gap = 0;
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "clean Qualify observation can retain without a reader decision");
    r = wait_final(f); check(!r.code && r.complete, "Qualify retention completes");
    inspect_completed(f, &r);
    (void)read_object(f, "caller_receipt.json", text, sizeof text);
    check(strstr((char *)text, "FixtureObservationOnly") &&
          strstr((char *)text, "RetainedSyntheticObservationOnly") &&
          strstr((char *)text, "targetR05LaunchReferenceSha256") &&
          strstr((char *)text, "actualInvocationSha256") &&
          !strstr((char *)text, "ConditionalCandidate"),
          "Qualify never claims an actual R05 selected-record acceptance");

    ++case_count; f = new_fixture(NULL);
    check(p01_store_submit_prepare(&f->store, &f->scope, 31 * NS) == P01_STORE_OK,
          "exact deadline prepare submission");
    atomic_store(&f->now, 31 * NS); start(f); r = wait_prepare(f); wait_exited(f);
    check(r.code == P01_STORE_DEADLINE && r.failure_ns == 31 * NS &&
          r.observed_failure_ns == 31 * NS && !r.operations,
          "exact cutoff is refused before any filesystem operation");

    ++case_count; f = new_fixture(NULL); prepare_ok(f); candidate(f);
    check(p01_store_descriptors(&f->store, descriptors), "backward-clock fd roster");
    atomic_store(&hook_write_fd, descriptors[7]);
    check(p01_store_submit_finalize(&f->store, &snapshot, 302 * NS) == P01_STORE_OK,
          "backward-clock final submit");
    wait_hook(); atomic_store(&f->now, 2 * NS); atomic_store(&hook_release, 1);
    r = wait_final(f); check(r.code == P01_STORE_CLOCK && !r.complete,
          "a backward clock cannot authorize durable completion");
    reset_hooks();

    printf("store source-host tests: %u cases passed; %u bounded synthetic contexts; "
           "no Darwin/API/Mac qualification claimed\n", case_count, fixture_count);
    return 0;
}
