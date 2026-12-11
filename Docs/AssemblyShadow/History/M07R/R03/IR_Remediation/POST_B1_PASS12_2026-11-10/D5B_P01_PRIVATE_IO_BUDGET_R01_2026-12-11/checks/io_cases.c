/* Pure Web-host test. Link only with the fully substituted private_io.o.
 * All paths, descriptors, identities and payloads below are synthetic. */
#include "private_io.h"
#include "hash.h"
#include "request.h"
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

enum { FIFO, IMAGE, RESULT };
enum { ROOT = 100, OBJECT = 133, UID = 501, READ_LIMIT = 1048576 };
static unsigned char data[READ_LIMIT + 1], scratch[READ_LIMIT + 1];
static struct {
    const char *name;
    int kind, fd, close_error_fd, syscall_error;
    unsigned depth, step, retries, poll_interrupt, operations, reads, polls, writes;
    unsigned syncs, closed, guard_calls, stop_at;
    size_t size, transferred;
    uint64_t live, unknown;
} m;

static void require(int ok)
{
    if (!ok) {
        fprintf(stderr, "model invariant failed in %s at operation %u\n", m.name, m.operations);
        exit(2);
    }
}

static uint64_t bit(int fd)
{
    if (fd == m.fd) return UINT64_C(1) << 33;
    require(fd >= ROOT && fd < OBJECT);
    return UINT64_C(1) << (fd - ROOT);
}

static void active(int fd) { require((m.live & bit(fd)) != 0); }
static int guard(void *arg, int cleanup)
{
    require(arg == &m && cleanup == (m.kind == RESULT));
    return ++m.guard_calls == m.stop_at;
}

uid_t model_getuid(void) { return UID; }
uid_t model_geteuid(void) { return UID; }

static int resolve(int parent, const char *name)
{
    if (parent == AT_FDCWD) {
        require(strcmp(name, "/") == 0);
        return ROOT;
    }
    active(parent);
    if (strcmp(name, "d") == 0) {
        require(parent < OBJECT - 1);
        return parent + 1;
    }
    require((unsigned)(parent - ROOT + 1) == m.depth);
    require(m.kind == IMAGE ? !strcmp(name, "image") : !strncmp(name, "observe-", 8));
    return OBJECT;
}

static void describe(int fd, struct stat *s)
{
    memset(s, 0, sizeof *s);
    s->st_uid = UID;
    s->st_dev = 1;
    s->st_ino = (ino_t)fd;
    s->st_nlink = 1;
    if (m.kind == FIFO) s->st_mode = S_IFIFO | 0600;
    else if (fd != OBJECT) s->st_mode = S_IFDIR | 0700;
    else {
        s->st_mode = S_IFREG | (m.kind == IMAGE ? 0700 : 0600);
        s->st_size = (off_t)(m.kind == RESULT ? m.transferred : m.size);
    }
}

int model_fstat(int fd, struct stat *s)
{
    ++m.operations; active(fd); describe(fd, s); return 0;
}

int model_fstatat(int parent, const char *name, struct stat *s, int flags)
{
    ++m.operations;
    require(flags == AT_SYMLINK_NOFOLLOW);
    describe(resolve(parent, name), s);
    return 0;
}

int model_openat(int parent, const char *name, int flags, ...)
{
    ++m.operations;
    int fd = resolve(parent, name);
    require((m.live & bit(fd)) == 0);
    require(((flags & O_DIRECTORY) != 0) == (fd != OBJECT));
    m.live |= bit(fd);
    return fd;
}

int model_fcntl(int fd, int command, ...)
{
    ++m.operations; active(fd);
    require(m.kind == FIFO && (command == F_GETFL || command == F_SETFL));
    return 0;
}

ssize_t model_read(int fd, void *buf, size_t n)
{
    ++m.operations; ++m.reads; active(fd);
    require(fd == m.fd && n > 0 && n <= (m.kind == FIFO ? 4096u : 65536u));
    if (m.reads <= m.retries) { errno = m.syscall_error; return -1; }
    size_t remaining = m.size - m.transferred;
    if (n > remaining) n = remaining;
    if (n > m.step) n = m.step;
    memcpy(buf, data + m.transferred, n);
    m.transferred += n;
    return (ssize_t)n;
}

int model_poll(struct pollfd *fds, nfds_t n, int timeout)
{
    ++m.operations; ++m.polls;
    require(n == 1 && fds[0].fd == m.fd && fds[0].events == POLLIN && timeout == 1);
    active(m.fd);
    if (m.poll_interrupt) { errno = EINTR; return -1; }
    return 0;
}

ssize_t model_write(int fd, const void *buf, size_t n)
{
    ++m.operations; ++m.writes; active(fd);
    require(m.kind == RESULT && fd == OBJECT && n > 0 && n <= 4096);
    require(buf == data + m.transferred && n <= m.size - m.transferred);
    if (m.writes <= m.retries) { errno = m.syscall_error; return -1; }
    if (n > m.step) n = m.step;
    m.transferred += n;
    return (ssize_t)n;
}

int model_fsync(int fd)
{
    ++m.operations; ++m.syncs; active(fd);
    require(m.kind == RESULT && m.transferred == m.size);
    require(fd == (m.syncs == 1 ? OBJECT : ROOT + (int)m.depth - 1));
    return 0;
}

int model_close(int fd)
{
    ++m.operations; active(fd);
    require(fd == (!m.closed ? m.fd : ROOT + (int)m.depth - (int)m.closed));
    m.live &= ~bit(fd);
    if (fd == m.close_error_fd) { m.unknown |= bit(fd); errno = EINTR; return -1; }
    ++m.closed;
    return 0;
}

static void setup(const char *name, int kind, unsigned depth, size_t size)
{
    memset(&m, 0, sizeof m);
    m.name = name; m.kind = kind; m.depth = depth; m.size = size;
    m.step = 65536; m.syscall_error = EINTR;
    m.fd = kind == FIFO ? (int)depth : OBJECT;
    if (kind == FIFO) { m.depth = 0; m.live = bit(m.fd); }
}

static void run(void)
{
    int rc;
    size_t length = 0;
    struct p01_private_io_status s;
    if (m.kind == FIFO) {
        size_t cap = m.fd == 3 ? P01_REQUEST_MAX + 1u : 4097u;
        rc = p01_pipe_read(m.fd, scratch, cap, &length, guard, &m);
    } else {
        struct p01_store_scope scope = {0};
        char path[96] = "/", hash[65];
        for (unsigned i = 1; i < m.depth; ++i) strcat(path, i == 1 ? "d" : "/d");
        if (m.kind == IMAGE) {
            strcat(path, m.depth == 1 ? "image" : "/image");
            p01_sha256_hex(data, m.size, hash);
            rc = p01_self_compare(path, m.size, hash, UID, scratch, sizeof scratch, guard, &m);
        } else {
            strcpy(scope.parent_path, path);
            scope.parent.device = 1; scope.parent.inode = ROOT + m.depth - 1;
            scope.owner_uid = UID; scope.fresh_scope_authorized = 1;
            p01_sha256_hex("inert", 5, scope.stable_scope_sha256);
            rc = p01_private_result(&scope, data, m.size, guard, &m);
        }
    }
    p01_private_io_status_get(&s);
    require(m.operations == s.operations && m.operations <= P01_PRIVATE_IO_OPERATIONS_MAX);
    require(s.closed_count == m.closed && s.close_unknown_slots == m.unknown);
    require(s.open_slots == m.live && (m.live & m.unknown) == 0);
    require(s.close_unknown_count == (unsigned)(m.unknown != 0));
    require(s.open_count == s.close_not_attempted_count);
    unsigned open_count = 0;
    for (uint64_t bits = m.live; bits; bits >>= 1) open_count += (unsigned)(bits & 1);
    require(open_count == s.open_count);
    require(s.acquired_bytes + s.written_bytes == m.transferred);
    if (!rc && m.kind != RESULT) require(!memcmp(scratch, data, m.size));
    printf("%s\t%d\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%" PRIu64 "\t%" PRIu64
           "\t%zu\t%u\t%" PRIu64 "\t%" PRIu64 "\t%u\t%u\t%u\n",
           m.name, rc, s.reason, s.failed_operation, m.operations, m.reads, m.polls,
           m.writes, m.syncs, s.acquired_bytes, s.written_bytes, length, s.closed_count,
           s.open_slots, s.close_unknown_slots, m.guard_calls,
           s.guard_before_failed, s.guard_after_failed);
}

int main(void)
{
    memset(data, 0x5a, sizeof data);
    setup("request_full", FIFO, 3, 524288); run();
    setup("input_full", FIFO, 4, 4096); run();
    setup("request_over", FIFO, 3, 524289); run();
    setup("input_over", FIFO, 4, 4097); run();
    setup("request_unit", FIFO, 3, 524288); m.step = 1; run();
    setup("retry_then_eof", FIFO, 3, 0); m.retries = READ_LIMIT - 1; run();
    setup("retry_exhausted", FIFO, 3, 0); m.retries = READ_LIMIT; run();
    setup("last_positive", FIFO, 4, 1); m.retries = READ_LIMIT - 1; run();
    setup("latest_nonempty", FIFO, 4, 1); m.retries = READ_LIMIT - 2; run();
    setup("late_full_request", FIFO, 3, 524288); m.retries = READ_LIMIT - 129; run();
    setup("interrupted_poll", FIFO, 4, 7); m.retries = 3; m.poll_interrupt = 1; run();
    setup("would_block", FIFO, 4, 7); m.syscall_error = EAGAIN; m.retries = 1; run();
    setup("stop_before_read", FIFO, 3, 7); m.stop_at = 7; run();
    setup("stop_after_read", FIFO, 3, 7); m.stop_at = 8; run();
    setup("uncertain_pipe", FIFO, 4, 7); m.close_error_fd = 4; run();

    setup("image_root", IMAGE, 1, 1); run();
    setup("image_nominal", IMAGE, 5, 1048576); run();
    setup("image_max_ops", IMAGE, 33, 1048575); m.step = 1; run();
    setup("image_missing_eof", IMAGE, 33, 1048576); m.step = 1; run();
    setup("image_interrupted", IMAGE, 5, 8); m.retries = 1; run();
    setup("image_post_open_stop", IMAGE, 5, 8); m.stop_at = 2 * 21; run();
    setup("image_post_hash_stop", IMAGE, 5, 8); m.stop_at = 2 * 24 + 2; run();

    setup("result_root", RESULT, 1, 1); run();
    setup("result_nominal", RESULT, 5, 37124); run();
    setup("result_full", RESULT, 5, 65536); run();
    setup("result_max_ops", RESULT, 33, 65536); m.step = 1; run();
    setup("result_last_write", RESULT, 5, 1); m.retries = 65535; run();
    setup("result_no_progress", RESULT, 5, 1); m.retries = 65536; run();
    setup("result_one_short", RESULT, 5, 65536); m.retries = 1; m.step = 1; run();
    setup("result_zero", RESULT, 5, 1); m.step = 0; run();
    setup("result_oversize", RESULT, 5, 65537); run();
    setup("result_uncertain_object", RESULT, 5, 1); m.close_error_fd = OBJECT; run();
    setup("result_uncertain_dir", RESULT, 5, 1); m.close_error_fd = ROOT + 2; run();
    setup("result_before_close", RESULT, 5, 1); m.stop_at = 2 * 37 + 1; run();
    setup("result_after_close", RESULT, 5, 1); m.stop_at = 2 * 38; run();
    setup("too_deep", RESULT, 34, 1); run();

    char id[48];
    for (unsigned d = 1; d <= 33; ++d) {
        snprintf(id, sizeof id, "image_depth_%u", d);
        setup(id, IMAGE, d, 65537); run();
        snprintf(id, sizeof id, "result_depth_%u", d);
        setup(id, RESULT, d, 4097); run();
    }
    /* Stop at each possible close slot in the deepest allowed chain. */
    for (int slot = 33; slot >= 0; --slot) {
        snprintf(id, sizeof id, "uncertain_slot_%d", slot);
        setup(id, RESULT, 33, 1); m.close_error_fd = ROOT + slot; run();
    }
    return fflush(stdout) != 0;
}
