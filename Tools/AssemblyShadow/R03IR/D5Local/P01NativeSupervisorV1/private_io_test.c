#define _POSIX_C_SOURCE 200809L
/* SOURCE-HOST synthetic tests. Compile private_io.c with the syscall-name
 * substitutions listed in the G1 test runner; hooks never enter production. */
#include "private_io.h"
#include "hash.h"
#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

enum { H_NONE, H_OPEN, H_STAT, H_READ, H_WRITE, H_SYNC, H_CLOSE };
static unsigned tests, fail_operation, close_calls, post_failure_guards;
static int failure_returned, stop_after_failure, close_succeeds_then_stops;
static int stop_before_close, eof_guards, eof_seen, rename_on_read, rename_on_write;
static int change_parent_mode, unit_reads;
static size_t unit_bytes;
static char original_ancestor[4096], displaced_ancestor[4096], leaf_directory[4096];
static unsigned char big_data[1048576], scratch[1048577];

static void check(int condition, const char *message) {
    if (!condition) { fprintf(stderr, "private-I/O test %u failed: %s\n", tests, message); exit(2); }
}

static void reset(void) {
    fail_operation = H_NONE; close_calls = post_failure_guards = 0;
    failure_returned = stop_after_failure = close_succeeds_then_stops = 0;
    stop_before_close = eof_guards = eof_seen = rename_on_read = rename_on_write = 0;
    change_parent_mode = unit_reads = 0; unit_bytes = 0;
}

static int guard(void *unused, int cleanup) {
    (void)unused; (void)cleanup;
    if (failure_returned) { ++post_failure_guards; if (stop_after_failure) return -1; }
    if (stop_before_close && eof_seen && ++eof_guards >= 2) return -1;
    return 0;
}

static int inject(unsigned operation) {
    if (fail_operation != operation) return 0;
    fail_operation = H_NONE; failure_returned = 1; errno = EIO; return 1;
}

static void change_ancestor(void) {
    check(rename(original_ancestor, displaced_ancestor) == 0, "move synthetic ancestor");
    check(mkdir(original_ancestor, 0700) == 0 && mkdir(leaf_directory, 0700) == 0,
          "replace old absolute path with a different directory chain");
}

int p01_io_test_openat(int parent, const char *name, int flags, ...) {
    mode_t mode = 0;
    va_list args;
    va_start(args, flags);
    if (flags & O_CREAT) mode = va_arg(args, mode_t);
    va_end(args);
    if (inject(H_OPEN)) return -1;
    return openat(parent, name, flags, mode);
}

int p01_io_test_fstat(int fd, struct stat *out) {
    if (inject(H_STAT)) return -1;
    return fstat(fd, out);
}

ssize_t p01_io_test_read(int fd, void *out, size_t capacity) {
    ssize_t n;
    if (inject(H_READ)) return -1;
    if (unit_reads && unit_bytes) {
        check(capacity > 0, "positive simulated read capacity");
        *(unsigned char *)out = 0x6a; --unit_bytes; n = 1;
    } else n = read(fd, out, capacity);
    if (n > 0 && rename_on_read) { rename_on_read = 0; change_ancestor(); }
    if (n == 0) eof_seen = 1;
    return n;
}

ssize_t p01_io_test_write(int fd, const void *data, size_t length) {
    if (inject(H_WRITE)) return -1;
    ssize_t n = write(fd, data, length);
    if (n > 0 && rename_on_write) { rename_on_write = 0; change_ancestor(); }
    if (n > 0 && change_parent_mode) {
        change_parent_mode = 0;
        check(chmod(leaf_directory, 0755) == 0, "change synthetic parent privacy");
    }
    return n;
}

int p01_io_test_fsync(int fd) {
    if (inject(H_SYNC)) return -1;
    return fsync(fd);
}

int p01_io_test_close(int fd) {
    ++close_calls;
    if (fail_operation == H_CLOSE) {
        fail_operation = H_NONE;
        (void)close(fd);
        failure_returned = 1; errno = EINTR; return -1;
    }
    int rc = close(fd);
    if (close_succeeds_then_stops) {
        close_succeeds_then_stops = 0;
        failure_returned = stop_after_failure = 1;
    }
    return rc;
}

static struct p01_store_scope make_scope(void) {
    struct p01_store_scope s;
    struct stat st;
    char base[4096] = "/tmp/p01-private-H-XXXXXX", parking[4096];
    memset(&s, 0, sizeof s);
    check(mkdtemp(base) != NULL, "synthetic private root");
    check(snprintf(original_ancestor, sizeof original_ancestor, "%s/ancestor", base) > 0,
          "ancestor path");
    check(snprintf(parking, sizeof parking, "%s/parking", base) > 0, "parking path");
    check(snprintf(displaced_ancestor, sizeof displaced_ancestor, "%s/saved", parking) > 0,
          "displaced ancestor path");
    check(snprintf(leaf_directory, sizeof leaf_directory, "%s/leaf", original_ancestor) > 0,
          "leaf path");
    check(mkdir(original_ancestor, 0700) == 0 && mkdir(parking, 0700) == 0 &&
          mkdir(leaf_directory, 0700) == 0, "finite synthetic directory chain");
    strcpy(s.parent_path, leaf_directory);
    check(stat(s.parent_path, &st) == 0, "parent identity");
    s.parent.device = (uint64_t)st.st_dev; s.parent.inode = (uint64_t)st.st_ino;
    s.owner_uid = (uint64_t)getuid(); s.fresh_scope_authorized = 1;
    p01_sha256_hex("synthetic observation", 21, s.stable_scope_sha256);
    return s;
}

static void make_subject(const struct p01_store_scope *s, const void *data,
                           size_t length, char path[4096], char sha[65]) {
    check(snprintf(path, 4096, "%s/native-subject", s->parent_path) < 4096,
          "subject path");
    int fd = open(path, O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC, 0700);
    check(fd >= 0, "exclusive synthetic subject");
    size_t used = 0;
    for (unsigned calls = 0; used < length && calls < 1024; ++calls) {
        size_t n = length - used; if (n > 65536) n = 65536;
        ssize_t written = write(fd, (const unsigned char *)data + used, n);
        check(written > 0, "synthetic subject bytes"); used += (size_t)written;
    }
    check(used == length && close(fd) == 0, "bounded synthetic subject creation");
    p01_sha256_hex(data, length, sha);
}

static void pipe_bytes(int ends[2], const void *data, size_t length) {
    check(pipe(ends) == 0, "synthetic private pipe");
    if (length) check(write(ends[1], data, length) == (ssize_t)length, "small pipe input");
    check(close(ends[1]) == 0, "synthetic writer EOF");
}

static void closed_success(const struct p01_private_io_status *s) {
    check(s->reason == P01_PRIVATE_IO_OK && s->closed_count > 0 &&
          !s->open_count && !s->open_slots && !s->close_unknown_count &&
          !s->close_unknown_slots && !s->close_not_attempted_count,
          "complete close-state acknowledgement");
}

int main(void) {
    static const unsigned char data[] = {0, 255, '\n', 'x'};
    struct p01_store_scope scope;
    struct p01_private_io_status status;
    char path[4096], sha[65];
    unsigned char received[16];
    size_t length;
    int ends[2];
    reset();

    ++tests; pipe_bytes(ends, data, sizeof data);
    check(p01_pipe_read(ends[0], received, sizeof received, &length, guard, NULL) == 0 &&
          length == sizeof data && !memcmp(received, data, length), "exact pipe bytes and EOF");
    p01_private_io_status_get(&status); closed_success(&status);
    check(status.acquired_bytes == sizeof data && status.closed_count == 1, "pipe counts");

    ++tests; scope = make_scope();
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) == 0,
          "result creation permits intentional parent timestamp changes");
    p01_private_io_status_get(&status); closed_success(&status);
    check(status.written_bytes == sizeof data, "exact result byte count");

    ++tests;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0, "existing result refuses");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_SYSCALL && status.native_errno == EEXIST &&
          status.open_count > 0 && status.close_not_attempted_count == status.open_count,
          "existing destination leaves explicit unresolved chain without overwrite");

    ++tests; scope = make_scope(); make_subject(&scope, data, sizeof data, path, sha);
    check(p01_self_compare(path, sizeof data, sha, scope.owner_uid,
                          scratch, sizeof scratch, guard, NULL) == 0,
          "exact self bytes require final identity, EOF, and complete ancestor chain");
    p01_private_io_status_get(&status); closed_success(&status);
    check(status.acquired_bytes == sizeof data, "self exact acquired count");

    ++tests; scope = make_scope(); rename_on_write = 1;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0,
          "result cannot accept a moved absolute ancestor");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_IDENTITY && status.written_bytes == sizeof data &&
          status.open_count > 0 && !status.close_unknown_count,
          "late ancestry change distinguished from close uncertainty"); reset();

    ++tests; scope = make_scope(); make_subject(&scope, data, sizeof data, path, sha);
    rename_on_read = 1;
    check(p01_self_compare(path, sizeof data, sha, scope.owner_uid,
                          scratch, sizeof scratch, guard, NULL) < 0,
          "self comparison cannot accept a moved absolute ancestor");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_IDENTITY && status.acquired_bytes == sizeof data,
          "correct old held bytes cannot replace final absolute binding"); reset();

    ++tests; scope = make_scope(); change_parent_mode = 1;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0,
          "final parent privacy changes refuse");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_IDENTITY || status.reason == P01_PRIVATE_IO_POLICY,
          "final parent policy failure is explicit"); reset();

    ++tests; pipe_bytes(ends, data, sizeof data); fail_operation = H_CLOSE;
    check(p01_pipe_read(ends[0], received, sizeof received, &length, guard, NULL) < 0,
          "uncertain pipe close refuses");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_CLOSE_UNKNOWN && status.native_errno == EINTR &&
          status.close_unknown_count == 1 && status.close_unknown_slots == (UINT64_C(1) << 33) &&
          !status.open_count && !status.closed_count && close_calls == 1 && post_failure_guards == 1,
          "unknown close gets an unconditional post-guard and is never retried"); reset();

    ++tests; pipe_bytes(ends, data, sizeof data); close_succeeds_then_stops = 1;
    check(p01_pipe_read(ends[0], received, sizeof received, &length, guard, NULL) < 0,
          "deadline after successful close refuses completion");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_GUARD && status.guard_after_failed &&
          status.closed_count == 1 && !status.close_unknown_count && !status.open_count,
          "successful close plus late guard is not an unknown close"); reset();

    ++tests; pipe_bytes(ends, data, sizeof data); stop_before_close = 1;
    check(p01_pipe_read(ends[0], received, sizeof received, &length, guard, NULL) < 0,
          "expired guard prevents a new close operation");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_GUARD && status.guard_before_failed &&
          status.open_count == 1 && status.close_not_attempted_count == 1 &&
          !status.closed_count && !status.close_unknown_count && !close_calls,
          "not-attempted close has its own explicit state"); reset();

    ++tests; pipe_bytes(ends, data, sizeof data);
    fail_operation = H_READ; stop_after_failure = 1;
    check(p01_pipe_read(ends[0], received, sizeof received, &length, guard, NULL) < 0,
          "failed read at cutoff refuses");
    p01_private_io_status_get(&status);
    check(status.guard_after_failed && status.native_errno == EIO && post_failure_guards == 1 &&
          status.failed_operation == P01_PRIVATE_OP_READ, "failed read still checks post-call guard"); reset();

    ++tests; scope = make_scope(); fail_operation = H_OPEN; stop_after_failure = 1;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0, "failed open refuses");
    p01_private_io_status_get(&status);
    check(status.guard_after_failed && status.native_errno == EIO && !status.open_count &&
          post_failure_guards == 1, "failed open checks post-call guard without inventing descriptor"); reset();

    ++tests; scope = make_scope(); fail_operation = H_STAT; stop_after_failure = 1;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0, "failed stat refuses");
    p01_private_io_status_get(&status);
    check(status.guard_after_failed && status.native_errno == EIO && status.open_count == 1 &&
          post_failure_guards == 1, "failed stat checks post-call guard and retains open root fact"); reset();

    ++tests; scope = make_scope(); fail_operation = H_SYNC; stop_after_failure = 1;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0, "failed flush refuses");
    p01_private_io_status_get(&status);
    check(status.guard_after_failed && status.native_errno == EIO &&
          status.written_bytes == sizeof data && post_failure_guards == 1,
          "failed flush checks deadline even after full-looking bytes exist"); reset();

    ++tests; scope = make_scope(); fail_operation = H_WRITE; stop_after_failure = 1;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0, "failed write refuses");
    p01_private_io_status_get(&status);
    check(status.guard_after_failed && status.native_errno == EIO &&
          !status.written_bytes && post_failure_guards == 1,
          "failed write still checks its post-call deadline"); reset();

    ++tests; scope = make_scope(); ++scope.owner_uid;
    check(p01_private_result(&scope, data, sizeof data, guard, NULL) < 0, "different owner refuses");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_POLICY && !status.operations,
          "current owner required before filesystem effects"); reset();

    ++tests; scope = make_scope(); memset(big_data, 0x6a, sizeof big_data);
    make_subject(&scope, big_data, sizeof big_data, path, sha);
    unit_reads = 1; unit_bytes = sizeof big_data;
    check(p01_self_compare(path, sizeof big_data, sha, scope.owner_uid,
                          scratch, sizeof scratch, guard, NULL) < 0,
          "read ceiling with exact expected bytes still requires an observed EOF");
    p01_private_io_status_get(&status);
    check(status.reason == P01_PRIVATE_IO_LENGTH && status.acquired_bytes == sizeof big_data &&
          !status.closed_count && status.open_count > 0,
          "quota exhaustion never labels an unprobed prefix complete"); reset();

    printf("private-I/O source-host tests: %u cases passed; ancestry, post-call guards, "
           "EOF and once-only close status; no Darwin/Mac qualification claimed\n", tests);
    return 0;
}
