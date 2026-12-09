#define _POSIX_C_SOURCE 200809L
#include "observer.h"

#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

_Static_assert(sizeof(struct p01_obs_result) <= P01_OBS_RESULT_BYTES,
               "observation result must fit the fixed private ceiling");

static const char *const seeds[] = {
    "sys", "base64", "hashlib", "json", "zlib", "math", "os", "re",
    "stat", "time", "errno", "select"
};
static const char *const reader_pins[] = {
    "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8",
    "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076",
    "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc",
    "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2"
};

static int hex_pin(const char value[65])
{
    size_t i;
    for (i = 0; i < 64; ++i)
        if (!((value[i] >= '0' && value[i] <= '9') ||
              (value[i] >= 'a' && value[i] <= 'f'))) return 0;
    return value[64] == 0;
}

static int identifier(const char value[65], int module)
{
    size_t i, n = strnlen(value, 65);
    int segment_start = 1;
    if (n == 0 || n > 64) return 0;
    for (i = 0; i < n; ++i) {
        unsigned char c = (unsigned char)value[i];
        if (module && c == '.') {
            if (segment_start) return 0;
            segment_start = 1;
            continue;
        }
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
            c == '_' || (!segment_start && c >= '0' && c <= '9') ||
            (!module && !segment_start && (c == '-' || c == ':'))) {
            segment_start = 0;
        } else return 0;
    }
    return !segment_start;
}

/* Canonical byte paths are deliberately restricted to printable ASCII. There
 * is no realpath(), normalization, environment expansion or symlink fallback. */
static int path_ok(const char *value, size_t maximum, int absolute, int root)
{
    size_t i, n = strnlen(value, maximum + 1), start, components = 0;
    if (!n || n > maximum) return 0;
    if (absolute) {
        if (value[0] != '/') return 0;
        if (n == 1) return root;
        start = 1;
    } else {
        if (value[0] == '/') return 0;
        start = 0;
    }
    for (i = start; i <= n; ++i) {
        unsigned char c = (unsigned char)value[i];
        if (i < n && (c < 32 || c > 126 || c == '\\')) return 0;
        if (i == n || c == '/') {
            size_t length = i - start;
            if (!length || length > 255 ||
                (length == 1 && value[start] == '.') ||
                (length == 2 && value[start] == '.' && value[start + 1] == '.'))
                return 0;
            if (++components > 64) return 0;
            start = i + 1;
        }
    }
    return 1;
}

static int policy_ok(const struct p01_obs_policy *p, int file)
{
    return p->uid <= UINT32_MAX && p->gid <= UINT32_MAX &&
           p->mode <= 07777u && p->links > 0 && p->links <= UINT32_MAX &&
           (!file || p->links == 1);
}

static int ancestor_index(const struct p01_obs_profile *p,
                          const char *path, size_t length)
{
    uint16_t i;
    for (i = 0; i < p->ancestor_count; ++i)
        if (strlen(p->ancestors[i].path) == length &&
            !memcmp(p->ancestors[i].path, path, length)) return (int)i;
    return -1;
}

static int parent_index(const struct p01_obs_profile *p, const char *path)
{
    const char *slash = strrchr(path, '/');
    size_t length = (size_t)(slash - path);
    return ancestor_index(p, path, length ? length : 1);
}

static int mark_ancestors(const struct p01_obs_profile *p, const char *path,
                          unsigned char used[P01_OBS_ANCESTORS])
{
    size_t i;
    int a = ancestor_index(p, "/", 1);
    if (a < 0) return 0;
    used[a] = 1;
    for (i = 1; path[i]; ++i) {
        if (path[i] == '/') {
            a = ancestor_index(p, path, i);
            if (a < 0) return 0;
            used[a] = 1;
        }
    }
    return 1;
}

uint32_t p01_observer_validate(const struct p01_obs_profile *p,
                              const struct p01_obs_plan *q)
{
    uint16_t i, j, k, launcher = UINT16_MAX, interpreter = UINT16_MAX;
    uint32_t startup = 0, seed_mask = 0, coverage = 0;
    uint32_t edges = 0, candidates = 0, read_minimum = 0;
    uint64_t acquired = 0, metadata, filesystem;
    unsigned char ancestor_used[P01_OBS_ANCESTORS] = {0};
    unsigned char object_used[P01_OBS_OBJECTS] = {0};
    unsigned char selection_used[P01_OBS_SELECTIONS] = {0};
    unsigned char absence_used[P01_OBS_ABSENCES] = {0};
    unsigned char reached[P01_OBS_COMPONENTS] = {0};
    uint16_t queue[P01_OBS_COMPONENTS], head = 0, tail = 0;
    const char *pins[11];
    if (!p || !q || p->schema_version != 1 ||
        (p->scope != P01_OBS_EXTERNAL_COMPARISON && p->scope != P01_OBS_SOURCE_HOST))
        return P01_OBS_SCHEMA;
    if (!p->direct_same_image) return P01_OBS_UNSUPPORTED_DISPATCH;
    if (p->direct_same_image != 1) return P01_OBS_SCHEMA;
    pins[0] = p->profile_sha256; pins[1] = p->plan_sha256;
    pins[2] = p->pe02_evidence_sha256; pins[3] = p->installation_sha256;
    pins[4] = p->capability_evidence_sha256; pins[5] = p->selection_evidence_sha256;
    pins[6] = p->inventory_evidence_sha256; pins[7] = p->reader_source_sha256;
    pins[8] = p->reader_launch_sha256; pins[9] = p->reader_literal_sha256;
    pins[10] = p->reader_argv_sha256;
    for (i = 0; i < 11; ++i)
        if (!hex_pin(pins[i])) return P01_OBS_UNBOUND_PREREQUISITE;
    if (!hex_pin(q->expected_profile_sha256) || !hex_pin(q->expected_plan_sha256) ||
        !hex_pin(q->expected_pe02_evidence_sha256) ||
        strcmp(q->expected_profile_sha256, p->profile_sha256) ||
        strcmp(q->expected_plan_sha256, p->plan_sha256) ||
        strcmp(q->expected_pe02_evidence_sha256, p->pe02_evidence_sha256))
        return P01_OBS_UNBOUND_PREREQUISITE;
    for (i = 0; i < 4; ++i)
        if (strcmp(pins[7 + i], reader_pins[i])) return P01_OBS_UNBOUND_PREREQUISITE;
    if (!p->object_count || p->object_count > P01_OBS_OBJECTS ||
        !p->component_count || p->component_count > P01_OBS_COMPONENTS ||
        !p->ancestor_count || p->ancestor_count > P01_OBS_ANCESTORS ||
        p->absence_count > P01_OBS_ABSENCES ||
        !p->selection_count || p->selection_count > P01_OBS_SELECTIONS)
        return P01_OBS_SCHEMA;
    if (!q->chunk_bytes || q->chunk_bytes > P01_OBS_CHUNK_BYTES ||
        q->acquired_bytes_maximum > P01_OBS_ACQUIRED_BYTES ||
        q->metadata_calls_maximum > P01_OBS_METADATA_CALLS ||
        q->read_calls_maximum > P01_OBS_READ_CALLS ||
        q->filesystem_calls_maximum > P01_OBS_FILESYSTEM_CALLS ||
        q->private_result_bytes < sizeof(struct p01_obs_result) ||
        q->private_result_bytes > P01_OBS_RESULT_BYTES ||
        !q->total_seconds || q->total_seconds > 600 ||
        !q->cleanup_seconds || q->cleanup_seconds > 30 ||
        q->cleanup_seconds > q->total_seconds) return P01_OBS_BUDGET;
    for (i = 0; i < p->ancestor_count; ++i) {
        if (!path_ok(p->ancestors[i].path, P01_OBS_PATH_BYTES, 1, 1) ||
            !policy_ok(&p->ancestors[i].policy, 0)) return P01_OBS_PATH;
        for (j = 0; j < i; ++j)
            if (!strcmp(p->ancestors[i].path, p->ancestors[j].path))
                return P01_OBS_PATH;
    }
    if (strcmp(p->ancestors[0].path, "/")) return P01_OBS_PATH;
    for (i = 1; i < p->ancestor_count; ++i) {
        int parent = parent_index(p, p->ancestors[i].path);
        if (parent < 0 || parent >= i) return P01_OBS_PATH;
    }
    for (i = 0; i < p->object_count; ++i) {
        const struct p01_obs_object *o = &p->objects[i];
        if (o->storage < P01_OBS_ORDINARY_BYTES || o->storage > P01_OBS_ORDINARY_ARCHIVE)
            return P01_OBS_UNSUPPORTED_REPRESENTATION;
        if (!path_ok(o->path, P01_OBS_PATH_BYTES, 1, 0) ||
            !policy_ok(&o->policy, 1)) return P01_OBS_PATH;
        if (!hex_pin(o->expected_sha256) || o->expected_bytes > P01_OBS_FILE_BYTES ||
            (o->storage != P01_OBS_ORDINARY_BYTES && !o->expected_bytes))
            return P01_OBS_SCHEMA;
        for (j = 0; j < i; ++j)
            if (!strcmp(o->path, p->objects[j].path)) return P01_OBS_PATH;
        if (ancestor_index(p, o->path, strlen(o->path)) >= 0 ||
            !mark_ancestors(p, o->path, ancestor_used)) return P01_OBS_PATH;
        acquired += (uint64_t)o->expected_bytes + 1;
        read_minimum += (o->expected_bytes + q->chunk_bytes - 1) / q->chunk_bytes + 1;
    }
    for (i = 0; i < p->absence_count; ++i) {
        const char *path = p->absences[i].path;
        if (!path_ok(path, P01_OBS_PATH_BYTES, 1, 0) ||
            !mark_ancestors(p, path, ancestor_used)) return P01_OBS_PATH;
        if (ancestor_index(p, path, strlen(path)) >= 0) return P01_OBS_PATH;
        for (j = 0; j < p->object_count; ++j)
            if (!strcmp(path, p->objects[j].path)) return P01_OBS_PATH;
        for (j = 0; j < i; ++j)
            if (!strcmp(path, p->absences[j].path)) return P01_OBS_PATH;
    }
    for (i = 0; i < p->ancestor_count; ++i)
        if (!ancestor_used[i]) return P01_OBS_PATH;
    for (i = 0; i < p->selection_count; ++i) {
        const struct p01_obs_selection *s = &p->selections[i];
        if ((s->rule != P01_OBS_FIRST_PRESENT && s->rule != P01_OBS_FIXED_MEMBER) ||
            !hex_pin(s->rule_evidence_sha256) || !s->count ||
            s->count > P01_OBS_CANDIDATES || s->selected >= s->count)
            return P01_OBS_SELECTION;
        if (s->rule == P01_OBS_FIXED_MEMBER && (s->count != 1 || s->selected != 0))
            return P01_OBS_SELECTION;
        candidates += s->count;
        if (candidates > P01_OBS_TOTAL_CANDIDATES) return P01_OBS_BUDGET;
        for (j = 0; j < s->count; ++j) {
            const struct p01_obs_candidate *c = &s->candidates[j];
            if (c->kind == P01_OBS_PRESENT_OBJECT) {
                if (c->index >= p->object_count || j < s->selected)
                    return P01_OBS_SELECTION;
                object_used[c->index] = 1;
            } else if (c->kind == P01_OBS_ABSENT_PATH) {
                if (c->index >= p->absence_count || j == s->selected)
                    return P01_OBS_SELECTION;
                absence_used[c->index] = 1;
            } else return P01_OBS_SELECTION;
            for (k = 0; k < j; ++k)
                if (c->kind == s->candidates[k].kind && c->index == s->candidates[k].index)
                    return P01_OBS_SELECTION;
        }
        if (s->candidates[s->selected].kind != P01_OBS_PRESENT_OBJECT)
            return P01_OBS_SELECTION;
    }
    for (i = 0; i < p->component_count; ++i) {
        const struct p01_obs_component *c = &p->components[i];
        const struct p01_obs_object *o;
        const struct p01_obs_selection *s;
        if (c->role < P01_OBS_LAUNCHER || c->role > P01_OBS_NATIVE ||
            !identifier(c->name, c->role == P01_OBS_PYTHON_MODULE) ||
            c->object >= p->object_count || c->selection >= p->selection_count ||
            c->root > 1 || !c->coverage || c->coverage > P01_OBS_COVERAGE_ALL ||
            c->dependency_count > P01_OBS_DEPENDENCIES) return P01_OBS_REFERENCE;
        o = &p->objects[c->object]; s = &p->selections[c->selection];
        if (s->candidates[s->selected].index != c->object) return P01_OBS_SELECTION;
        selection_used[c->selection] = 1; object_used[c->object] = 1;
        if (c->form == P01_OBS_SOURCE || c->form == P01_OBS_BYTECODE) {
            if (o->storage != P01_OBS_ORDINARY_BYTES || c->member[0] ||
                c->membership_evidence_sha256[0] || s->rule != P01_OBS_FIRST_PRESENT)
                return P01_OBS_UNSUPPORTED_REPRESENTATION;
        } else if (c->form == P01_OBS_NATIVE_IMAGE) {
            if (o->storage != P01_OBS_ORDINARY_IMAGE || c->member[0] ||
                c->membership_evidence_sha256[0] || s->rule != P01_OBS_FIRST_PRESENT)
                return P01_OBS_UNSUPPORTED_REPRESENTATION;
        } else if (c->form == P01_OBS_BUILTIN || c->form == P01_OBS_FROZEN ||
                   c->form == P01_OBS_ARCHIVE_MEMBER) {
            uint32_t storage = c->form == P01_OBS_ARCHIVE_MEMBER ?
                P01_OBS_ORDINARY_ARCHIVE : P01_OBS_ORDINARY_IMAGE;
            if (o->storage != storage ||
                !path_ok(c->member, P01_OBS_MEMBER_BYTES, 0, 0) ||
                !hex_pin(c->membership_evidence_sha256))
                return P01_OBS_UNSUPPORTED_REPRESENTATION;
        } else return P01_OBS_UNSUPPORTED_REPRESENTATION;
        if ((c->role == P01_OBS_LAUNCHER || c->role == P01_OBS_INTERPRETER ||
             c->role == P01_OBS_NATIVE) && c->form != P01_OBS_NATIVE_IMAGE)
            return P01_OBS_UNSUPPORTED_REPRESENTATION;
        if (c->role == P01_OBS_LAUNCHER) {
            if (launcher != UINT16_MAX) return P01_OBS_COVERAGE;
            launcher = c->object;
        } else if (c->role == P01_OBS_INTERPRETER) {
            if (interpreter != UINT16_MAX) return P01_OBS_COVERAGE;
            interpreter = c->object;
        } else if (c->role == P01_OBS_STARTUP) ++startup;
        if (c->role == P01_OBS_PYTHON_MODULE) {
            for (j = 0; j < i; ++j)
                if (p->components[j].role == P01_OBS_PYTHON_MODULE &&
                    !strcmp(c->name, p->components[j].name)) return P01_OBS_COVERAGE;
            for (j = 0; j < sizeof seeds / sizeof seeds[0]; ++j)
                if (!strcmp(c->name, seeds[j])) seed_mask |= 1u << j;
        }
        edges += c->dependency_count; coverage |= c->coverage;
        if (edges > P01_OBS_TOTAL_DEPENDENCIES) return P01_OBS_BUDGET;
        for (j = 0; j < c->dependency_count; ++j) {
            if (c->dependencies[j] >= p->component_count) return P01_OBS_REFERENCE;
            for (k = 0; k < j; ++k)
                if (c->dependencies[k] == c->dependencies[j]) return P01_OBS_REFERENCE;
        }
        if (c->root) { reached[i] = 1; queue[tail++] = i; }
    }
    if (launcher == UINT16_MAX || interpreter == UINT16_MAX || !startup ||
        seed_mask != 4095u || coverage != P01_OBS_COVERAGE_ALL || !tail)
        return P01_OBS_COVERAGE;
    if (launcher != interpreter ||
        (p->scope == P01_OBS_EXTERNAL_COMPARISON &&
         strcmp(p->objects[launcher].path, "/usr/bin/python3")))
        return P01_OBS_UNSUPPORTED_DISPATCH;
    if (!(p->objects[launcher].policy.mode & 0111u)) return P01_OBS_METADATA;
    while (head < tail) {
        const struct p01_obs_component *c = &p->components[queue[head++]];
        for (j = 0; j < c->dependency_count; ++j) {
            k = c->dependencies[j];
            if (!reached[k]) { reached[k] = 1; queue[tail++] = k; }
        }
    }
    for (i = 0; i < p->component_count; ++i)
        if (!reached[i]) return P01_OBS_COVERAGE;
    for (i = 0; i < p->object_count; ++i)
        if (!object_used[i]) return P01_OBS_REFERENCE;
    for (i = 0; i < p->selection_count; ++i)
        if (!selection_used[i]) return P01_OBS_SELECTION;
    for (i = 0; i < p->absence_count; ++i)
        if (!absence_used[i]) return P01_OBS_SELECTION;
    metadata = 5u * p->ancestor_count + 7u * p->object_count + 2u * p->absence_count;
    filesystem = metadata + 2u * (p->ancestor_count + p->object_count) +
                 q->read_calls_maximum;
    if (acquired > q->acquired_bytes_maximum ||
        metadata > q->metadata_calls_maximum ||
        read_minimum > q->read_calls_maximum ||
        filesystem > q->filesystem_calls_maximum) return P01_OBS_BUDGET;
    return P01_OBS_OK;
}

struct worker {
    const struct p01_obs_profile *p;
    const struct p01_obs_plan *q;
    const struct p01_obs_callbacks *cb;
    struct p01_obs_result *r;
    int directories[P01_OBS_ANCESTORS], files[P01_OBS_OBJECTS];
    uint16_t kind, index;
};

static void fault(struct worker *w, uint32_t reason)
{
    if (w->r->reason == P01_OBS_OK) {
        w->r->reason = reason;
        w->r->failure_kind = w->kind; w->r->failure_index = w->index;
        w->cb->first_fault(w->cb->context, reason);
    }
}

static int stopped(struct worker *w, int cleanup)
{
    uint32_t reason = w->cb->stop(w->cb->context, cleanup);
    if (reason == P01_OBS_OK) return 0;
    fault(w, reason == P01_OBS_DEADLINE ? P01_OBS_DEADLINE : P01_OBS_CANCELLED);
    return 1;
}

/* Counts are charged before every call, including calls that fail or block. */
static int permit(struct worker *w, int metadata, int reading, int cleanup)
{
    if (stopped(w, cleanup)) return 0;
    if (w->r->filesystem_calls >= w->q->filesystem_calls_maximum ||
        (metadata && w->r->metadata_calls >= w->q->metadata_calls_maximum) ||
        (reading && w->r->read_calls >= w->q->read_calls_maximum)) {
        fault(w, P01_OBS_BUDGET); return 0;
    }
    ++w->r->filesystem_calls;
    if (metadata) ++w->r->metadata_calls;
    if (reading) ++w->r->read_calls;
    return 1;
}

static void fingerprint(const struct stat *s, struct p01_obs_fingerprint *f)
{
    memset(f, 0, sizeof *f);
    f->device = (uint64_t)s->st_dev; f->inode = (uint64_t)s->st_ino;
    f->links = (uint64_t)s->st_nlink; f->uid = (uint64_t)s->st_uid;
    f->gid = (uint64_t)s->st_gid; f->size = (uint64_t)s->st_size;
    f->mode = (uint32_t)s->st_mode;
#if defined(__APPLE__)
    f->mtime_seconds = s->st_mtimespec.tv_sec;
    f->mtime_nanoseconds = (uint32_t)s->st_mtimespec.tv_nsec;
    f->ctime_seconds = s->st_ctimespec.tv_sec;
    f->ctime_nanoseconds = (uint32_t)s->st_ctimespec.tv_nsec;
#else
    f->mtime_seconds = s->st_mtim.tv_sec;
    f->mtime_nanoseconds = (uint32_t)s->st_mtim.tv_nsec;
    f->ctime_seconds = s->st_ctim.tv_sec;
    f->ctime_nanoseconds = (uint32_t)s->st_ctim.tv_nsec;
#endif
}

static int equal_fp(const struct p01_obs_fingerprint *a,
                    const struct p01_obs_fingerprint *b)
{
    return a->device == b->device && a->inode == b->inode &&
           a->links == b->links && a->uid == b->uid && a->gid == b->gid &&
           a->size == b->size && a->mode == b->mode &&
           a->mtime_seconds == b->mtime_seconds &&
           a->mtime_nanoseconds == b->mtime_nanoseconds &&
           a->ctime_seconds == b->ctime_seconds &&
           a->ctime_nanoseconds == b->ctime_nanoseconds;
}

static int policy_matches(struct worker *w, const struct stat *s,
                          const struct p01_obs_policy *p, int directory)
{
    if ((directory && !S_ISDIR(s->st_mode)) || (!directory && !S_ISREG(s->st_mode))) {
        fault(w, P01_OBS_KIND); return 0;
    }
    if (s->st_size < 0 || (uint64_t)s->st_uid != p->uid ||
        (uint64_t)s->st_gid != p->gid || (uint64_t)s->st_nlink != p->links ||
        ((uint32_t)s->st_mode & 07777u) != p->mode) {
        fault(w, P01_OBS_METADATA); return 0;
    }
    return 1;
}

static int named(struct worker *w, int parent, const char *name, struct stat *s)
{
    if (!permit(w, 1, 0, 0)) return 0;
    if (fstatat(parent, name, s, AT_SYMLINK_NOFOLLOW) != 0) {
        fault(w, P01_OBS_IO); return 0;
    }
    return 1;
}

static int held(struct worker *w, int fd, struct stat *s)
{
    if (!permit(w, 1, 0, 0)) return 0;
    if (fstat(fd, s) != 0) { fault(w, P01_OBS_IO); return 0; }
    return 1;
}

static const char *leaf(const char *path) { return strrchr(path, '/') + 1; }

static int open_checked(struct worker *w, const char *path,
                        const struct p01_obs_policy *policy, int directory,
                        int *fd, struct p01_obs_fingerprint *before)
{
    struct stat a, b, c;
    struct p01_obs_fingerprint f, g;
    int parent = !strcmp(path, "/") ? AT_FDCWD :
                 w->directories[parent_index(w->p, path)];
    const char *name = !strcmp(path, "/") ? "/" : leaf(path);
    int flags = O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC;
    if (directory) flags |= O_DIRECTORY;
    if (!named(w, parent, name, &a) || !policy_matches(w, &a, policy, directory))
        return 0;
    fingerprint(&a, before);
    if (!permit(w, 0, 0, 0)) return 0;
    *fd = openat(parent, name, flags);
    if (*fd < 0) { fault(w, P01_OBS_IO); return 0; }
    if (!held(w, *fd, &b) || !named(w, parent, name, &c)) return 0;
    fingerprint(&b, &f); fingerprint(&c, &g);
    if (!equal_fp(before, &f) || !equal_fp(before, &g)) {
        fault(w, P01_OBS_IDENTITY_CHANGED); return 0;
    }
    return 1;
}

static int final_checked(struct worker *w, const char *path, int fd,
                         const struct p01_obs_fingerprint *before,
                         struct p01_obs_fingerprint *after)
{
    struct stat a, b;
    struct p01_obs_fingerprint other;
    int parent = !strcmp(path, "/") ? AT_FDCWD :
                 w->directories[parent_index(w->p, path)];
    const char *name = !strcmp(path, "/") ? "/" : leaf(path);
    if (!held(w, fd, &a) || !named(w, parent, name, &b)) return 0;
    fingerprint(&a, after); fingerprint(&b, &other);
    if (!equal_fp(before, after) || !equal_fp(before, &other)) {
        fault(w, P01_OBS_IDENTITY_CHANGED); return 0;
    }
    return 1;
}

static int absent(struct worker *w, const char *path)
{
    struct stat ignored;
    int status, saved_errno;
    if (!permit(w, 1, 0, 0)) return 0;
    status = fstatat(w->directories[parent_index(w->p, path)], leaf(path),
                    &ignored, AT_SYMLINK_NOFOLLOW);
    saved_errno = errno;
    if (status == -1 && saved_errno == ENOENT) return 1;
    fault(w, status == 0 ? P01_OBS_NOT_ABSENT : P01_OBS_IO);
    return 0;
}

static int read_object(struct worker *w, uint16_t index, unsigned char *buffer)
{
    const struct p01_obs_object *o = &w->p->objects[index];
    struct p01_obs_object_result *r = &w->r->objects[index];
    uint32_t length = 0;
    while (length < o->expected_bytes) {
        size_t request = o->expected_bytes - length;
        ssize_t got;
        if (request > w->q->chunk_bytes) request = w->q->chunk_bytes;
        if (request > w->q->acquired_bytes_maximum - w->r->acquired_bytes ||
            !permit(w, 0, 1, 0)) { fault(w, P01_OBS_BUDGET); return 0; }
        got = read(w->files[index], buffer + length, request);
        if (got <= 0) { fault(w, got == 0 ? P01_OBS_LENGTH : P01_OBS_IO); return 0; }
        length += (uint32_t)got; r->acquired_bytes += (uint32_t)got;
        w->r->acquired_bytes += (uint32_t)got;
    }
    if (w->r->acquired_bytes >= w->q->acquired_bytes_maximum ||
        !permit(w, 0, 1, 0)) { fault(w, P01_OBS_BUDGET); return 0; }
    {
        ssize_t got = read(w->files[index], buffer + length, 1);
        if (got < 0) { fault(w, P01_OBS_IO); return 0; }
        if (got > 0) {
            ++r->acquired_bytes; ++w->r->acquired_bytes;
            fault(w, P01_OBS_LENGTH); return 0;
        }
    }
    r->eof_observed = 1;
    if (stopped(w, 0)) return 0;
    w->cb->sha256_hex(buffer, length, r->observed_sha256);
    r->digest_complete = 1;
    if (!hex_pin(r->observed_sha256) || strcmp(r->observed_sha256, o->expected_sha256)) {
        fault(w, P01_OBS_DIGEST); return 0;
    }
    return final_checked(w, o->path, w->files[index], &r->before, &r->after);
}

static void close_one(struct worker *w, int *fd, uint8_t *closed)
{
    int status, value, was_valid;
    if (*fd < 0) return;
    was_valid = w->r->reason == P01_OBS_OK;
    if (!permit(w, 0, 0, w->r->reason != P01_OBS_OK)) {
        /* A first deadline observed immediately before close starts cleanup.
         * No close was submitted yet; allow its ONE submission under that
         * cleanup clock. This is not a retry of a descriptor operation. */
        if (!(was_valid && (w->r->reason == P01_OBS_DEADLINE ||
                            w->r->reason == P01_OBS_CANCELLED) &&
              permit(w, 0, 0, 1))) {
            ++w->r->unresolved_descriptors;
            fault(w, P01_OBS_CLEANUP_UNRESOLVED);
            return;
        }
    }
    value = *fd;
    /* Never retry an uncertain close: the descriptor might already be free. */
    status = close(value);
    *fd = -1;
    if (status != 0) {
        ++w->r->close_uncertainties; ++w->r->unresolved_descriptors;
        fault(w, P01_OBS_CLOSE_UNCERTAIN);
    } else *closed = 1;
    (void)stopped(w, w->r->reason != P01_OBS_OK);
}

void p01_observer_run(const struct p01_obs_profile *p, const struct p01_obs_plan *q,
                      const struct p01_obs_callbacks *cb, unsigned char *scratch,
                      size_t scratch_bytes, struct p01_obs_result *r)
{
    struct worker w;
    uint16_t i, j;
    uint32_t reason;
    if (!r) return;
    memset(r, 0, sizeof *r);
    reason = p01_observer_validate(p, q);
    if (reason != P01_OBS_OK) { r->reason = reason; return; }
    r->scope = p->scope;
    memcpy(r->profile_sha256, p->profile_sha256, 65);
    memcpy(r->plan_sha256, p->plan_sha256, 65);
    memcpy(r->pe02_evidence_sha256, p->pe02_evidence_sha256, 65);
    if (!cb || !cb->stop || !cb->first_fault || !cb->sha256_hex || !scratch ||
        scratch_bytes < P01_OBS_FILE_BYTES + 1u) {
        r->reason = P01_OBS_SCHEMA; return;
    }
    memset(&w, 0, sizeof w);
    w.p = p; w.q = q; w.cb = cb; w.r = r;
    for (i = 0; i < P01_OBS_ANCESTORS; ++i) w.directories[i] = -1;
    for (i = 0; i < P01_OBS_OBJECTS; ++i) w.files[i] = -1;
    for (i = 0; i < p->ancestor_count; ++i) {
        int ok;
        w.kind = 1; w.index = i;
        ok = open_checked(&w, p->ancestors[i].path, &p->ancestors[i].policy, 1,
                          &w.directories[i], &r->ancestors[i].before);
        r->ancestors[i].opened = w.directories[i] >= 0;
        if (!ok) goto cleanup;
    }
    /* Establish absence before reading potentially selected bytes. All
     * absences are checked again before a successful comparison. */
    for (i = 0; i < p->absence_count; ++i) {
        w.kind = 3; w.index = i;
        if (!absent(&w, p->absences[i].path)) goto cleanup;
        r->absence_observed[i] = 1;
    }
    for (i = 0; i < p->object_count; ++i) {
        int ok;
        w.kind = 2; w.index = i;
        ok = open_checked(&w, p->objects[i].path, &p->objects[i].policy, 0,
                          &w.files[i], &r->objects[i].before);
        r->objects[i].opened = w.files[i] >= 0;
        if (!ok) goto cleanup;
        if (r->objects[i].before.size != p->objects[i].expected_bytes) {
            fault(&w, P01_OBS_LENGTH); goto cleanup;
        }
        if (!read_object(&w, i, scratch)) goto cleanup;
    }
    for (i = 0; i < p->object_count; ++i) {
        w.kind = 2; w.index = i;
        if (!final_checked(&w, p->objects[i].path, w.files[i],
                           &r->objects[i].before, &r->objects[i].after)) goto cleanup;
        r->objects[i].matched = 1; ++r->matched_objects;
    }
    for (i = 0; i < p->absence_count; ++i) {
        w.kind = 3; w.index = i;
        if (!absent(&w, p->absences[i].path)) goto cleanup;
        r->absence_observed[i] = 2; ++r->matched_absences;
    }
    for (i = p->ancestor_count; i > 0; --i) {
        j = i - 1; w.kind = 1; w.index = j;
        if (!final_checked(&w, p->ancestors[j].path, w.directories[j],
                           &r->ancestors[j].before, &r->ancestors[j].after)) goto cleanup;
        r->ancestors[j].matched = 1; ++r->matched_ancestors;
    }
    for (i = 0; i < p->selection_count; ++i) {
        const struct p01_obs_selection *s = &p->selections[i];
        for (j = 0; j < s->count; ++j) {
            const struct p01_obs_candidate *c = &s->candidates[j];
            if ((c->kind == P01_OBS_PRESENT_OBJECT && !r->objects[c->index].matched) ||
                (c->kind == P01_OBS_ABSENT_PATH && r->absence_observed[c->index] != 2)) {
                fault(&w, P01_OBS_SELECTION); goto cleanup;
            }
        }
        r->selection_compared[i] = 1;
    }
    for (i = 0; i < p->component_count; ++i)
        r->component_compared[i] = r->selection_compared[p->components[i].selection];
cleanup:
    for (i = p->object_count; i > 0; --i) {
        w.kind = 2; w.index = i - 1;
        close_one(&w, &w.files[i - 1], &r->objects[i - 1].closed);
    }
    for (i = p->ancestor_count; i > 0; --i) {
        w.kind = 1; w.index = i - 1;
        close_one(&w, &w.directories[i - 1], &r->ancestors[i - 1].closed);
    }
    (void)stopped(&w, r->reason != P01_OBS_OK);
    r->compared = r->reason == P01_OBS_OK &&
                  !r->unresolved_descriptors && !r->close_uncertainties;
}

const char *p01_observer_reason(uint32_t reason)
{
    static const char *const names[] = {
        "ComparedSuppliedExpectedProfile", "SchemaInvalid", "PrerequisiteUnbound",
        "UnsupportedRepresentation", "UnsupportedDispatch", "PathInvalid",
        "ReferenceInvalid", "DeclaredCoverageInvalid", "SelectionInvalid",
        "BudgetInvalidOrExhausted", "Cancelled", "Deadline", "ObservationIO",
        "ObjectKindMismatch", "MetadataMismatch", "IdentityChanged",
        "LengthMismatch", "DigestMismatch", "RequiredAbsenceNotEstablished",
        "CloseUncertain", "CleanupUnresolved"
    };
    if (reason >= sizeof names / sizeof names[0]) return "SchemaInvalid";
    return names[reason];
}

struct writer { unsigned char *out; size_t used, capacity; int failed; };

static void bytes(struct writer *w, const void *data, size_t length)
{
    if (w->failed) return;
    if (length > w->capacity - w->used) { w->failed = 1; return; }
    if (w->out) memcpy(w->out + w->used, data, length);
    w->used += length;
}

static void u32(struct writer *w, uint32_t value)
{
    unsigned char b[4];
    unsigned i;
    for (i = 0; i < 4; ++i) b[i] = (unsigned char)(value >> (8u * i));
    bytes(w, b, sizeof b);
}

static void u64(struct writer *w, uint64_t value)
{
    unsigned char b[8];
    unsigned i;
    for (i = 0; i < 8; ++i) b[i] = (unsigned char)(value >> (8u * i));
    bytes(w, b, sizeof b);
}

static void pin_string(struct writer *w, const char value[65])
{
    uint32_t n = value[0] ? 64u : 0u;
    u32(w, n); bytes(w, value, n);
}

static void encoded_fingerprint(struct writer *w, const struct p01_obs_fingerprint *f)
{
    u64(w, f->device); u64(w, f->inode); u64(w, f->links);
    u64(w, f->uid); u64(w, f->gid); u64(w, f->size);
    u64(w, (uint64_t)f->mtime_seconds); u64(w, (uint64_t)f->ctime_seconds);
    u32(w, f->mode); u32(w, f->mtime_nanoseconds); u32(w, f->ctime_nanoseconds);
}

static void encoded_result(struct writer *w, const struct p01_obs_profile *p,
                            const struct p01_obs_result *r, uint32_t total)
{
    static const unsigned char magic[8] = {'P','0','1','O','B','S','1',0};
    uint16_t i;
    bytes(w, magic, sizeof magic); u32(w, 1); u32(w, total);
    u32(w, r->reason); u32(w, r->scope);
    u32(w, r->compared); u32(w, r->runtime_admitted);
    u32(w, r->caller_qualified); u32(w, r->invocation_authorized);
    u32(w, r->provenance_authenticated);
    u32(w, r->matched_objects); u32(w, r->matched_ancestors);
    u32(w, r->matched_absences); u32(w, r->metadata_calls);
    u32(w, r->read_calls); u32(w, r->filesystem_calls); u32(w, r->acquired_bytes);
    u32(w, r->close_uncertainties); u32(w, r->unresolved_descriptors);
    u32(w, r->failure_kind); u32(w, r->failure_index);
    u32(w, p->object_count); u32(w, p->ancestor_count); u32(w, p->absence_count);
    u32(w, p->selection_count); u32(w, p->component_count);
    pin_string(w, r->profile_sha256); pin_string(w, r->plan_sha256);
    pin_string(w, r->pe02_evidence_sha256);
    for (i = 0; i < p->object_count; ++i) {
        const struct p01_obs_object_result *o = &r->objects[i];
        uint32_t flags = o->opened | ((uint32_t)o->eof_observed << 1) |
            ((uint32_t)o->digest_complete << 2) | ((uint32_t)o->matched << 3) |
            ((uint32_t)o->closed << 4);
        encoded_fingerprint(w, &o->before); encoded_fingerprint(w, &o->after);
        pin_string(w, o->observed_sha256);
        u32(w, o->acquired_bytes); u32(w, flags);
    }
    for (i = 0; i < p->ancestor_count; ++i) {
        const struct p01_obs_ancestor_result *a = &r->ancestors[i];
        encoded_fingerprint(w, &a->before); encoded_fingerprint(w, &a->after);
        u32(w, a->opened | ((uint32_t)a->matched << 1) | ((uint32_t)a->closed << 2));
    }
    for (i = 0; i < p->absence_count; ++i) u32(w, r->absence_observed[i]);
    for (i = 0; i < p->selection_count; ++i) u32(w, r->selection_compared[i]);
    for (i = 0; i < p->component_count; ++i) u32(w, r->component_compared[i]);
}

uint32_t p01_observer_encode_result(const struct p01_obs_profile *p,
                                   const struct p01_obs_result *r,
                                   unsigned char *out, size_t capacity,
                                   size_t *length)
{
    struct writer w = {NULL, 0, P01_OBS_RESULT_BYTES, 0};
    uint16_t i;
    uint32_t total;
    if (!length) return P01_OBS_SCHEMA;
    *length = 0;
    if (!p || !r || !out || p->object_count > P01_OBS_OBJECTS ||
        p->ancestor_count > P01_OBS_ANCESTORS || p->absence_count > P01_OBS_ABSENCES ||
        p->selection_count > P01_OBS_SELECTIONS || p->component_count > P01_OBS_COMPONENTS ||
        r->reason > P01_OBS_CLEANUP_UNRESOLVED || r->compared > 1 ||
        r->runtime_admitted || r->caller_qualified || r->invocation_authorized ||
        r->provenance_authenticated || (r->reason == P01_OBS_OK && !r->compared) ||
        (r->reason != P01_OBS_OK && r->compared)) return P01_OBS_SCHEMA;
    if ((r->profile_sha256[0] && !hex_pin(r->profile_sha256)) ||
        (r->plan_sha256[0] && !hex_pin(r->plan_sha256)) ||
        (r->pe02_evidence_sha256[0] && !hex_pin(r->pe02_evidence_sha256)))
        return P01_OBS_SCHEMA;
    if ((r->profile_sha256[0] &&
         (!hex_pin(p->profile_sha256) || strcmp(r->profile_sha256, p->profile_sha256))) ||
        (r->plan_sha256[0] &&
         (!hex_pin(p->plan_sha256) || strcmp(r->plan_sha256, p->plan_sha256))) ||
        (r->pe02_evidence_sha256[0] &&
         (!hex_pin(p->pe02_evidence_sha256) ||
          strcmp(r->pe02_evidence_sha256, p->pe02_evidence_sha256))) ||
        (r->scope && r->scope != p->scope)) return P01_OBS_SCHEMA;
    if (r->compared &&
        (r->close_uncertainties || r->unresolved_descriptors ||
         r->matched_objects != p->object_count ||
         r->matched_ancestors != p->ancestor_count ||
         r->matched_absences != p->absence_count ||
         !hex_pin(r->profile_sha256) || !hex_pin(r->plan_sha256) ||
         !hex_pin(r->pe02_evidence_sha256))) return P01_OBS_SCHEMA;
    for (i = 0; i < p->object_count; ++i) {
        const struct p01_obs_object_result *o = &r->objects[i];
        if (o->opened > 1 || o->eof_observed > 1 || o->digest_complete > 1 ||
            o->matched > 1 || o->closed > 1 ||
            (o->digest_complete && (!o->eof_observed || !hex_pin(o->observed_sha256))) ||
            (!o->digest_complete && o->observed_sha256[0]) ||
            (r->compared && (!o->opened || !o->eof_observed ||
                             !o->digest_complete || !o->matched || !o->closed ||
                             o->acquired_bytes != p->objects[i].expected_bytes ||
                             !hex_pin(p->objects[i].expected_sha256) ||
                             strcmp(o->observed_sha256, p->objects[i].expected_sha256) ||
                             !equal_fp(&o->before, &o->after))))
            return P01_OBS_SCHEMA;
    }
    for (i = 0; i < p->ancestor_count; ++i) {
        const struct p01_obs_ancestor_result *a = &r->ancestors[i];
        if (a->opened > 1 || a->matched > 1 || a->closed > 1 ||
            (r->compared && (!a->opened || !a->matched || !a->closed)))
            return P01_OBS_SCHEMA;
    }
    for (i = 0; i < p->absence_count; ++i)
        if (r->absence_observed[i] > 2 || (r->compared && r->absence_observed[i] != 2))
            return P01_OBS_SCHEMA;
    for (i = 0; i < p->selection_count; ++i)
        if (r->selection_compared[i] > 1 || (r->compared && !r->selection_compared[i]))
            return P01_OBS_SCHEMA;
    for (i = 0; i < p->component_count; ++i)
        if (r->component_compared[i] > 1 || (r->compared && !r->component_compared[i]))
            return P01_OBS_SCHEMA;
    encoded_result(&w, p, r, 0);
    if (w.failed || w.used > capacity) return P01_OBS_BUDGET;
    total = (uint32_t)w.used;
    w.out = out; w.used = 0; w.capacity = capacity;
    encoded_result(&w, p, r, total);
    if (w.failed) return P01_OBS_BUDGET;
    *length = w.used;
    return P01_OBS_OK;
}
