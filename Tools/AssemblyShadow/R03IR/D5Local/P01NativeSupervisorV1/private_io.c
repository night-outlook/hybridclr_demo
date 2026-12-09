#define _POSIX_C_SOURCE 200809L
#include "private_io.h"
#include "hash.h"
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

enum { OBJECT_SLOT = P01_PRIVATE_IO_DIRS_MAX };
static _Thread_local struct p01_private_io_status last_status;

struct io_context {
    p01_io_guard guard;
    void *guard_context;
    int cleanup;
    int descriptors[P01_PRIVATE_IO_SLOTS_MAX];
    unsigned directories;
    uint64_t uid;
    const struct p01_store_scope *scope;
    struct stat directory_identity[P01_PRIVATE_IO_DIRS_MAX];
    char components[P01_PRIVATE_IO_DIRS_MAX - 1u][256];
};

void p01_private_io_status_get(struct p01_private_io_status *out) {
    if (out) *out = last_status;
}

static void context_init(struct io_context *c, p01_io_guard guard,
                          void *argument, int cleanup) {
    memset(c, 0, sizeof *c);
    memset(&last_status, 0, sizeof last_status);
    for (unsigned i = 0; i < P01_PRIVATE_IO_SLOTS_MAX; ++i) c->descriptors[i] = -1;
    c->guard = guard; c->guard_context = argument; c->cleanup = cleanup;
}

static int fail(unsigned reason, unsigned operation, int error) {
    if (!last_status.reason) {
        last_status.reason = reason;
        last_status.failed_operation = operation;
    }
    if (error > 0 && !last_status.native_errno) last_status.native_errno = (uint32_t)error;
    return -1;
}

static int finish(struct io_context *c, int result) {
    last_status.open_count = 0; last_status.open_slots = 0;
    for (unsigned i = 0; i < P01_PRIVATE_IO_SLOTS_MAX; ++i) {
        if (c->descriptors[i] >= 0) {
            ++last_status.open_count;
            last_status.open_slots |= UINT64_C(1) << i;
        }
    }
    last_status.close_not_attempted_count = last_status.open_count;
    return result;
}

static int check_guard(struct io_context *c, unsigned operation, int after) {
    int failed = !c->guard || c->guard(c->guard_context, c->cleanup);
    if (!failed) return 0;
    if (after) last_status.guard_after_failed = 1;
    else last_status.guard_before_failed = 1;
    return fail(P01_PRIVATE_IO_GUARD, operation, 0);
}

static int begin(struct io_context *c, unsigned operation) {
    if (check_guard(c, operation, 0)) return -1;
    if (last_status.operations >= P01_PRIVATE_IO_OPERATIONS_MAX)
        return fail(P01_PRIVATE_IO_OPERATION_LIMIT, operation, 0);
    ++last_status.operations;
    return 0;
}

static int end(struct io_context *c, unsigned operation, int failed,
                int error, unsigned reason) {
    /* Unconditional, even after a failed or interrupted blocking operation. */
    int guard_failed = check_guard(c, operation, 1);
    if (failed) (void)fail(reason, operation, error);
    return guard_failed || failed ? -1 : 0;
}

static int identical(const struct stat *a, const struct stat *b) {
    if (a->st_dev != b->st_dev || a->st_ino != b->st_ino ||
        a->st_mode != b->st_mode || a->st_uid != b->st_uid ||
        a->st_gid != b->st_gid || a->st_nlink != b->st_nlink ||
        a->st_size != b->st_size) return 0;
#ifdef __APPLE__
    return a->st_mtimespec.tv_sec == b->st_mtimespec.tv_sec &&
        a->st_mtimespec.tv_nsec == b->st_mtimespec.tv_nsec &&
        a->st_ctimespec.tv_sec == b->st_ctimespec.tv_sec &&
        a->st_ctimespec.tv_nsec == b->st_ctimespec.tv_nsec;
#else
    return a->st_mtim.tv_sec == b->st_mtim.tv_sec &&
        a->st_mtim.tv_nsec == b->st_mtim.tv_nsec &&
        a->st_ctim.tv_sec == b->st_ctim.tv_sec &&
        a->st_ctim.tv_nsec == b->st_ctim.tv_nsec;
#endif
}

static int same_directory(const struct stat *a, const struct stat *b) {
    /* Creation changes directory size/times. Preserve original identity and
     * policy, then compare CURRENT named/held full metadata at each edge. */
    return a->st_dev == b->st_dev && a->st_ino == b->st_ino &&
        a->st_mode == b->st_mode && a->st_uid == b->st_uid &&
        a->st_gid == b->st_gid && a->st_nlink == b->st_nlink;
}

static int forbidden(const struct p01_store_scope *scope, const struct stat *st) {
    if (!scope) return 0;
    for (unsigned i = 0; i < scope->forbidden_count; ++i)
        if (scope->forbidden[i].device == (uint64_t)st->st_dev &&
            scope->forbidden[i].inode == (uint64_t)st->st_ino) return 1;
    return 0;
}

static int directory_policy(struct io_context *c, const struct stat *st) {
    if (!S_ISDIR(st->st_mode) || (st->st_mode & 0022) ||
        (st->st_uid != 0 && (uint64_t)st->st_uid != c->uid))
        return fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_STAT, 0);
    if (forbidden(c->scope, st))
        return fail(P01_PRIVATE_IO_DISJOINTNESS, P01_PRIVATE_OP_STAT, 0);
    return 0;
}

static int held(struct io_context *c, int fd, struct stat *out) {
    int rc, error;
    if (begin(c, P01_PRIVATE_OP_STAT)) return -1;
    rc = fstat(fd, out); error = errno;
    return end(c, P01_PRIVATE_OP_STAT, rc < 0, error, P01_PRIVATE_IO_SYSCALL);
}

static int named(struct io_context *c, int parent, const char *name, struct stat *out) {
    int rc, error;
    if (begin(c, P01_PRIVATE_OP_STAT)) return -1;
    rc = fstatat(parent, name, out, AT_SYMLINK_NOFOLLOW); error = errno;
    return end(c, P01_PRIVATE_OP_STAT, rc < 0, error, P01_PRIVATE_IO_SYSCALL);
}

static int open_into(struct io_context *c, unsigned slot, int parent,
                       const char *name, int flags, mode_t mode) {
    int fd, error;
    if (begin(c, P01_PRIVATE_OP_OPEN)) return -1;
    fd = openat(parent, name, flags, mode); error = errno;
    c->descriptors[slot] = fd; /* Preserve even a late successful open. */
    return end(c, P01_PRIVATE_OP_OPEN, fd < 0, error, P01_PRIVATE_IO_SYSCALL);
}

static int close_once(struct io_context *c, unsigned slot) {
    int rc, error;
    if (c->descriptors[slot] < 0) return 0;
    if (begin(c, P01_PRIVATE_OP_CLOSE)) return -1;
    rc = close(c->descriptors[slot]); error = errno;
    c->descriptors[slot] = -1; /* Unknown numeric descriptors are never retried. */
    if (rc == 0) ++last_status.closed_count;
    else {
        ++last_status.close_unknown_count;
        last_status.close_unknown_slots |= UINT64_C(1) << slot;
    }
    return end(c, P01_PRIVATE_OP_CLOSE, rc < 0, error,
               P01_PRIVATE_IO_CLOSE_UNKNOWN);
}

static int close_all(struct io_context *c) {
    if (close_once(c, OBJECT_SLOT)) return -1;
    for (unsigned i = c->directories; i > 0; --i)
        if (close_once(c, i - 1u)) return -1;
    return 0;
}

static int fcntl_call(struct io_context *c, int fd, int command, int argument,
                       int *value, unsigned operation) {
    int rc, error;
    if (begin(c, operation)) return -1;
    rc = fcntl(fd, command, argument); error = errno;
    if (end(c, operation, rc < 0, error, P01_PRIVATE_IO_SYSCALL)) return -1;
    if (value) *value = rc;
    return 0;
}

static int flush(struct io_context *c, int fd, int ordinary_file) {
    int rc, error;
    if (begin(c, P01_PRIVATE_OP_FSYNC)) return -1;
    rc = fsync(fd); error = errno;
    if (end(c, P01_PRIVATE_OP_FSYNC, rc < 0, error, P01_PRIVATE_IO_SYSCALL)) return -1;
#ifdef __APPLE__
    if (ordinary_file && fcntl_call(c, fd, F_FULLFSYNC, 0, NULL,
                                    P01_PRIVATE_OP_FULLFSYNC)) return -1;
#else
    (void)ordinary_file; /* Source-host operations do not prove Darwin durability. */
#endif
    return 0;
}

static int open_chain(struct io_context *c, const char *path) {
    struct stat current, before, after;
    size_t length, position;
    if (!path || (length = strnlen(path, 4096)) == 0 || length == 4096 ||
        path[0] != '/' || (length > 1 && path[length - 1] == '/'))
        return fail(P01_PRIVATE_IO_ARGUMENT, P01_PRIVATE_OP_NONE, 0);
    if (open_into(c, 0, AT_FDCWD, "/",
                  O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK, 0))
        return -1;
    c->directories = 1;
    if (held(c, c->descriptors[0], &current) ||
        named(c, AT_FDCWD, "/", &after) || directory_policy(c, &current)) return -1;
    if (!identical(&current, &after))
        return fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
    c->directory_identity[0] = current;
    for (position = 1; position < length;) {
        size_t stop = position;
        unsigned index = c->directories;
        while (stop < length && path[stop] != '/') ++stop;
        size_t bytes = stop - position;
        if (!bytes || bytes > 255 || index >= P01_PRIVATE_IO_DIRS_MAX ||
            (bytes == 1 && path[position] == '.') ||
            (bytes == 2 && path[position] == '.' && path[position + 1] == '.'))
            return fail(P01_PRIVATE_IO_ARGUMENT, P01_PRIVATE_OP_NONE, 0);
        memcpy(c->components[index - 1u], path + position, bytes);
        c->components[index - 1u][bytes] = '\0';
        if (named(c, c->descriptors[index - 1u], c->components[index - 1u], &before) ||
            directory_policy(c, &before)) return -1;
        if (open_into(c, index, c->descriptors[index - 1u], c->components[index - 1u],
                      O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK, 0))
            return -1;
        c->directories = index + 1u;
        if (held(c, c->descriptors[index], &current) ||
            named(c, c->descriptors[index - 1u], c->components[index - 1u], &after))
            return -1;
        if (!identical(&before, &current) || !identical(&current, &after))
            return fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
        c->directory_identity[index] = current;
        position = stop + 1;
    }
    if (c->scope) {
        const struct stat *leaf = &c->directory_identity[c->directories - 1u];
        if ((uint64_t)leaf->st_dev != c->scope->parent.device ||
            (uint64_t)leaf->st_ino != c->scope->parent.inode)
            return fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
        if ((uint64_t)leaf->st_uid != c->uid || (leaf->st_mode & 07777) != 0700)
            return fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_STAT, 0);
    }
    return 0;
}

static int recheck_chain(struct io_context *c) {
    struct stat current, name;
    for (unsigned i = 0; i < c->directories; ++i) {
        if (held(c, c->descriptors[i], &current) ||
            named(c, i ? c->descriptors[i - 1u] : AT_FDCWD,
                  i ? c->components[i - 1u] : "/", &name) ||
            directory_policy(c, &current)) return -1;
        if (!same_directory(&current, &c->directory_identity[i]) ||
            !identical(&current, &name))
            return fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
    }
    if (c->scope) {
        const struct stat *leaf = &c->directory_identity[c->directories - 1u];
        if ((uint64_t)leaf->st_uid != c->uid || (leaf->st_mode & 07777) != 0700)
            return fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_STAT, 0);
    }
    return 0;
}

int p01_pipe_read(int fd, void *out, size_t cap, size_t *length,
                   p01_io_guard guard, void *argument) {
    struct io_context c;
    struct stat st;
    size_t used = 0;
    int flags;
    context_init(&c, guard, argument, 0);
    c.descriptors[OBJECT_SLOT] = fd;
    if (!out || !cap || !length || !guard || fd < 0) {
        (void)fail(P01_PRIVATE_IO_ARGUMENT, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    *length = 0;
    if (held(&c, fd, &st)) return finish(&c, -1);
    if (!S_ISFIFO(st.st_mode)) {
        (void)fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    if (fcntl_call(&c, fd, F_GETFL, 0, &flags, P01_PRIVATE_OP_FCNTL) ||
        fcntl_call(&c, fd, F_SETFL, flags | O_NONBLOCK, NULL, P01_PRIVATE_OP_FCNTL))
        return finish(&c, -1);
    for (unsigned calls = 0; calls < 1048576; ++calls) {
        ssize_t n;
        int error;
        size_t room;
        if (used == cap) break;
        room = cap - used; if (room > 4096) room = 4096;
        if (begin(&c, P01_PRIVATE_OP_READ)) return finish(&c, -1);
        n = read(fd, (unsigned char *)out + used, room); error = errno;
        if (n > 0) { used += (size_t)n; last_status.acquired_bytes += (uint64_t)n; }
        int retry = n < 0 && (error == EINTR || error == EAGAIN || error == EWOULDBLOCK);
        if (end(&c, P01_PRIVATE_OP_READ, n < 0 && !retry, error,
                P01_PRIVATE_IO_SYSCALL)) return finish(&c, -1);
        if (n > 0) continue;
        if (n == 0) {
            if (close_all(&c)) return finish(&c, -1);
            *length = used;
            return finish(&c, 0);
        }
        struct pollfd poll_fd = {fd, POLLIN, 0};
        int rc;
        if (begin(&c, P01_PRIVATE_OP_POLL)) return finish(&c, -1);
        rc = poll(&poll_fd, 1, 1); error = errno;
        if (end(&c, P01_PRIVATE_OP_POLL, rc < 0 && error != EINTR, error,
                P01_PRIVATE_IO_SYSCALL)) return finish(&c, -1);
    }
    (void)fail(used == cap ? P01_PRIVATE_IO_LENGTH : P01_PRIVATE_IO_OPERATION_LIMIT,
               P01_PRIVATE_OP_READ, 0);
    return finish(&c, -1);
}

int p01_private_result(const struct p01_store_scope *scope, const void *data,
                       size_t length, p01_io_guard guard, void *argument) {
    struct io_context c;
    struct stat before, name, after;
    char filename[80];
    size_t written = 0;
    context_init(&c, guard, argument, 1);
    if (!scope || !data || !length || length > P01_OBS_RESULT_BYTES || !guard ||
        scope->forbidden_count > P01_STORE_FORBIDDEN_MAX ||
        scope->fresh_scope_authorized != 1 ||
        !p01_digest_valid(scope->stable_scope_sha256)) {
        (void)fail(P01_PRIVATE_IO_ARGUMENT, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    c.scope = scope; c.uid = scope->owner_uid;
    if ((uint64_t)getuid() != c.uid || geteuid() != getuid()) {
        (void)fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    if (open_chain(&c, scope->parent_path)) return finish(&c, -1);
    int parent = c.descriptors[c.directories - 1u];
    int name_length = snprintf(filename, sizeof filename, "observe-%s.bin",
                                scope->stable_scope_sha256);
    if (name_length < 0 || (size_t)name_length >= sizeof filename) {
        (void)fail(P01_PRIVATE_IO_LENGTH, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    if (open_into(&c, OBJECT_SLOT, parent, filename,
                  O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK, 0600) ||
        held(&c, c.descriptors[OBJECT_SLOT], &before)) return finish(&c, -1);
    if (!S_ISREG(before.st_mode) || before.st_nlink != 1 || before.st_size != 0 ||
        (before.st_mode & 07777) != 0600 || (uint64_t)before.st_uid != c.uid) {
        (void)fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    if (forbidden(scope, &before)) {
        (void)fail(P01_PRIVATE_IO_DISJOINTNESS, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    if (named(&c, parent, filename, &name)) return finish(&c, -1);
    if (!identical(&before, &name)) {
        (void)fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    for (unsigned calls = 0; written < length && calls < 65536; ++calls) {
        size_t bytes = length - written;
        ssize_t n;
        int error;
        if (bytes > 4096) bytes = 4096;
        if (begin(&c, P01_PRIVATE_OP_WRITE)) return finish(&c, -1);
        n = write(c.descriptors[OBJECT_SLOT], (const unsigned char *)data + written, bytes);
        error = errno;
        if (n > 0) { written += (size_t)n; last_status.written_bytes += (uint64_t)n; }
        if (end(&c, P01_PRIVATE_OP_WRITE, n <= 0 && !(n < 0 && error == EINTR),
                n == 0 ? EIO : error, P01_PRIVATE_IO_SYSCALL)) return finish(&c, -1);
    }
    if (written != length) {
        (void)fail(P01_PRIVATE_IO_OPERATION_LIMIT, P01_PRIVATE_OP_WRITE, 0);
        return finish(&c, -1);
    }
    if (flush(&c, c.descriptors[OBJECT_SLOT], 1) ||
        held(&c, c.descriptors[OBJECT_SLOT], &after)) return finish(&c, -1);
    if (after.st_dev != before.st_dev || after.st_ino != before.st_ino ||
        after.st_mode != before.st_mode || after.st_nlink != 1 ||
        after.st_uid != before.st_uid || after.st_gid != before.st_gid ||
        after.st_size < 0 || (uint64_t)after.st_size != length) {
        (void)fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    if (named(&c, parent, filename, &name)) return finish(&c, -1);
    if (!identical(&name, &after)) {
        (void)fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    if (flush(&c, parent, 0) || recheck_chain(&c) || close_all(&c)) return finish(&c, -1);
    return finish(&c, 0);
}

int p01_self_compare(const char *path, size_t expected, const char *sha,
                      uint64_t uid, void *scratch, size_t cap,
                      p01_io_guard guard, void *argument) {
    struct io_context c;
    struct stat name, before, after;
    char parent_path[4096], leaf[256], digest[65];
    size_t length, got = 0;
    unsigned calls = 0;
    int eof = 0;
    context_init(&c, guard, argument, 0);
    if (!path || !scratch || !guard || !expected || expected >= cap ||
        expected > 1048576 || !sha || !p01_digest_valid(sha) ||
        (length = strnlen(path, sizeof parent_path)) < 2 ||
        length == sizeof parent_path || path[0] != '/') {
        (void)fail(P01_PRIVATE_IO_ARGUMENT, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    c.uid = uid;
    if ((uint64_t)getuid() != uid || geteuid() != getuid()) {
        (void)fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    memcpy(parent_path, path, length + 1u);
    char *separator = strrchr(parent_path, '/');
    size_t leaf_length = strlen(separator + 1);
    if (!leaf_length || leaf_length > 255 || !strcmp(separator + 1, ".") ||
        !strcmp(separator + 1, "..")) {
        (void)fail(P01_PRIVATE_IO_ARGUMENT, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    memcpy(leaf, separator + 1, leaf_length + 1u);
    if (separator == parent_path) parent_path[1] = '\0';
    else *separator = '\0';
    if (open_chain(&c, parent_path)) return finish(&c, -1);
    int parent = c.descriptors[c.directories - 1u];
    if (named(&c, parent, leaf, &name)) return finish(&c, -1);
    if (!S_ISREG(name.st_mode) || name.st_nlink != 1 ||
        (uint64_t)name.st_uid != uid || (name.st_mode & 07022) ||
        !(name.st_mode & 0100) || name.st_size < 0 || (uint64_t)name.st_size != expected) {
        (void)fail(P01_PRIVATE_IO_POLICY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    if (open_into(&c, OBJECT_SLOT, parent, leaf,
                  O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK, 0) ||
        held(&c, c.descriptors[OBJECT_SLOT], &before)) return finish(&c, -1);
    if (!identical(&name, &before)) {
        (void)fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    while (got <= expected && calls++ < 1048576) {
        size_t bytes = expected + 1u - got;
        ssize_t n;
        int error;
        if (bytes > 65536) bytes = 65536;
        if (begin(&c, P01_PRIVATE_OP_READ)) return finish(&c, -1);
        n = read(c.descriptors[OBJECT_SLOT], (unsigned char *)scratch + got, bytes);
        error = errno;
        if (n > 0) { got += (size_t)n; last_status.acquired_bytes += (uint64_t)n; }
        if (end(&c, P01_PRIVATE_OP_READ, n < 0, error, P01_PRIVATE_IO_SYSCALL))
            return finish(&c, -1);
        if (!n) { eof = 1; break; }
    }
    if (!eof || got != expected) {
        (void)fail(P01_PRIVATE_IO_LENGTH, P01_PRIVATE_OP_READ, 0);
        return finish(&c, -1);
    }
    if (check_guard(&c, P01_PRIVATE_OP_NONE, 0)) return finish(&c, -1);
    p01_sha256_hex(scratch, got, digest);
    if (check_guard(&c, P01_PRIVATE_OP_NONE, 1)) return finish(&c, -1);
    if (strcmp(digest, sha)) {
        (void)fail(P01_PRIVATE_IO_DIGEST, P01_PRIVATE_OP_NONE, 0);
        return finish(&c, -1);
    }
    if (held(&c, c.descriptors[OBJECT_SLOT], &after) || named(&c, parent, leaf, &name))
        return finish(&c, -1);
    if (!identical(&before, &after) || !identical(&after, &name)) {
        (void)fail(P01_PRIVATE_IO_IDENTITY, P01_PRIVATE_OP_STAT, 0);
        return finish(&c, -1);
    }
    if (recheck_chain(&c) || close_all(&c)) return finish(&c, -1);
    return finish(&c, 0);
}
