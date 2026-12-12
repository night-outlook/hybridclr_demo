/* Only link to the operation-substituted store.c from the Web store replay. */
#define main unused_store_main
#include "store_model.c"
#undef main

_Static_assert(P01_STORE_FORBIDDEN_MAX == 64, "roster capacity");

static void probe(unsigned mode, unsigned depth, const char *name,
                  int position, unsigned inode)
{
    struct p01_store_result p, stop;
    prepare_fixture(mode == 2 ? "qualify" : "call", depth);
    CHECK(scope.execution_mode == mode);
    /* Use the existing cancellation callback after a successful prepare.
     * It stops the synchronous worker without submitting a finalization. */
    m.name = "cancel";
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

    atomic_store(&fault, 0);
    CHECK(!p01_store_init(&store, &fault, clock_sample, &m));
    submit();
    CHECK(p01_store_worker(&store) == NULL && atomic_load(&store.worker_exited));
    CHECK(!m.submitted && p01_store_get_prepare(&store, &p));
    unsigned conflict = p.code == P01_STORE_DISJOINTNESS;
    CHECK(conflict == (position >= 0) && (conflict || p.code == P01_STORE_OK));
    CHECK(p.complete == !conflict && p.consumed == !conflict && !p.native_errno);
    CHECK(p.total_payload == m.used && m.used == m.length[0]);
    CHECK(m.used == (conflict ? 0u : mode == 2 ? 1224u : 1221u));
    CHECK(p01_store_get_finalize(&store, &stop) == !conflict);
    if (!conflict) CHECK(stop.code == P01_STORE_CANCELLED && stop.total_payload == m.used);

    unsigned created = 0;
    for (unsigned mask = m.created; mask; mask >>= 1) created += mask & 1u;
    CHECK(created == (!conflict ? 7u : inode < DIR ? 0u : inode - DIR + 1));
    printf("%s\t%u\t%s\t%d\t%u\t%u\t%u\t%u\t%u\t%u\n",
           mode == 2 ? "Qualify" : "Call", depth, name, position,
           scope.forbidden_count, distinct, conflict, created, p.consumed, m.used);
}

int main(void)
{
    const unsigned depths[] = {2, 4, 32};
    const int positions[] = {0, 31, 63};
    const char *controls[] = {"empty", "full", "duplicate", "other_device", "other_inode"};
    const char *hits[] = {"root", "interior", "parent", "new_dir",
                          "file0", "file1", "file2", "file3", "file4", "file5"};
    for (unsigned mode = 2; mode <= 3; ++mode) {
        for (unsigned d = 0; d < 3; ++d) {
            unsigned depth = depths[d];
            unsigned ids[] = {ROOT, ROOT + depth / 2, ROOT + depth, DIR,
                              BASE, BASE + 1, BASE + 2, BASE + 3, BASE + 4, BASE + 5};
            for (unsigned i = 0; i < 5; ++i) probe(mode, depth, controls[i], -1, 0);
            for (unsigned i = 0; i < 10; ++i)
                for (unsigned j = 0; j < 3; ++j)
                    probe(mode, depth, hits[i], positions[j], ids[i]);
        }
    }
    return fflush(stdout) != 0;
}
