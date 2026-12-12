/* Only link to the operation-substituted private_io.c from the Web I/O replay. */
#define main unused_io_main
#define model_openat memory_openat
#include "io_cases.c"
#undef model_openat
#undef main
#include <stdarg.h>

_Static_assert(P01_STORE_FORBIDDEN_MAX == 64, "roster capacity");

static unsigned created;

int model_openat(int parent, const char *name, int flags, ...)
{
    if (!(flags & O_CREAT)) return memory_openat(parent, name, flags);
    va_list ap;
    va_start(ap, flags);
    mode_t mode = va_arg(ap, mode_t);
    va_end(ap);
    require((flags & O_EXCL) && mode == 0600);
    int fd = memory_openat(parent, name, flags, mode);
    if (fd >= 0) ++created;
    return fd;
}

static void probe(unsigned depth, const char *name, int position, unsigned inode)
{
    struct p01_store_scope scope = {0};
    struct p01_private_io_status s;
    setup(name, RESULT, depth + 1, 1); /* The I/O model counts root as a directory. */
    for (unsigned i = 0; i < depth; ++i) strcat(scope.parent_path, "/d");
    scope.parent = (struct p01_store_identity){1, ROOT + depth};
    scope.owner_uid = UID;
    scope.fresh_scope_authorized = 1;
    p01_sha256_hex("inert", 5, scope.stable_scope_sha256);
    scope.forbidden_count = !strcmp(name, "empty") ? 0 : 64;
    for (unsigned i = 0; i < scope.forbidden_count; ++i)
        scope.forbidden[i] = (struct p01_store_identity){
            2, !strcmp(name, "duplicate") ? 1000 : 1000 + i};
    if (!strcmp(name, "other_device")) scope.forbidden[63].inode = ROOT + depth;
    if (!strcmp(name, "other_inode")) scope.forbidden[63].device = 1;
    if (position >= 0) scope.forbidden[position] = (struct p01_store_identity){1, inode};
    unsigned distinct = 0;
    for (unsigned i = 0; i < scope.forbidden_count; ++i) {
        unsigned j = 0;
        while (j < i && (scope.forbidden[j].device != scope.forbidden[i].device ||
                         scope.forbidden[j].inode != scope.forbidden[i].inode)) ++j;
        if (j == i) ++distinct;
    }

    created = 0;
    int rc = p01_private_result(&scope, data, m.size, guard, &m);
    p01_private_io_status_get(&s);
    unsigned conflict = s.reason == P01_PRIVATE_IO_DISJOINTNESS;
    require(conflict == (position >= 0) && rc == (conflict ? -1 : 0));
    require(conflict ? s.failed_operation == P01_PRIVATE_OP_STAT : s.reason == P01_PRIVATE_IO_OK);
    require(s.operations == m.operations && s.written_bytes == m.transferred);
    require(m.transferred == !conflict && !s.native_errno && !m.unknown);
    require(s.open_slots == m.live && s.closed_count == m.closed);
    require(created == (!conflict || inode == OBJECT));
    printf("Observe\t%u\t%s\t%d\t%u\t%u\t%u\t%u\t0\t%zu\n", depth, name,
           position, scope.forbidden_count, distinct, conflict, created, m.transferred);
}

int main(void)
{
    const unsigned depths[] = {2, 4, 32};
    const int positions[] = {0, 31, 63};
    const char *controls[] = {"empty", "full", "duplicate", "other_device", "other_inode"};
    const char *hits[] = {"root", "interior", "parent", "file0"};
    data[0] = 0x5a;
    for (unsigned d = 0; d < 3; ++d) {
        unsigned depth = depths[d];
        unsigned ids[] = {ROOT, ROOT + depth / 2, ROOT + depth, OBJECT};
        for (unsigned i = 0; i < 5; ++i) probe(depth, controls[i], -1, 0);
        for (unsigned i = 0; i < 4; ++i)
            for (unsigned j = 0; j < 3; ++j)
                probe(depth, hits[i], positions[j], ids[i]);
    }
    return fflush(stdout) != 0;
}
