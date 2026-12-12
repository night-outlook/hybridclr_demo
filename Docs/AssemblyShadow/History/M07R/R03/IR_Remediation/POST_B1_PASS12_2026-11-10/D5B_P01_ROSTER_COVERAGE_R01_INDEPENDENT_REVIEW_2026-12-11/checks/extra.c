/* Linux Web synthetic only. Link with operation-substituted objects only. */
#define main unused_fixture_main
#ifdef IO_CASE
#include "io_cases.c"
#else
#include "store_model.c"
#endif
#undef main

_Static_assert(P01_STORE_FORBIDDEN_MAX == 64, "slot count");
typedef struct p01_store_identity identity;

static void fill(struct p01_store_scope *s, unsigned depth, unsigned last, unsigned k)
{
    const uint64_t high = UINT64_C(1) << 63;
    s->forbidden_count = k == 1 ? 65 : 64;
    for (unsigned i = 0; i < 64; ++i)
        s->forbidden[i] = (identity){UINT64_MAX, UINT64_MAX};
    /* Only the high bit differs from the root, parent or last creation. */
    s->forbidden[0] = (identity){1 + high, ROOT};
    s->forbidden[1] = (identity){1, high + ROOT + depth};
    s->forbidden[2] = (identity){1, high + last};
    s->forbidden[3] = (identity){1 + high, last};
    if (k) s->forbidden[0] = (identity){1, last};
    if (k == 1 || k == 2) s->forbidden[63] = (identity){1, ROOT};
    if (k == 2 || k == 3) s->forbidden[31] = s->parent;
    if (k == 5)
        for (unsigned i = 1; i < 64; ++i) s->forbidden[i] = s->forbidden[0];
    if (k >= 6) s->forbidden[63] = (identity){1, last - (k == 6 ? 6u : 3u)};
}

#ifdef IO_CASE
static void observe(unsigned depth, unsigned k)
{
    struct p01_store_scope s = {0};
    struct p01_private_io_status status;
    setup("extra", RESULT, depth+1, 1);
    if (!depth) strcpy(s.parent_path, "/");
    for (unsigned i = 0; i < depth; ++i) strcat(s.parent_path, "/d");
    s.parent = (identity){1, ROOT+depth};
    s.owner_uid = UID;
    s.fresh_scope_authorized = 1;
    p01_sha256_hex("synthetic",9,s.stable_scope_sha256);
    fill(&s,depth,OBJECT,k);
    data[0] = 0x55;
    int rc = p01_private_result(&s,data,1,guard,&m);
    p01_private_io_status_get(&status);
    require(rc == (k ? -1 : 0));
    require(status.reason == (k == 1 ? P01_PRIVATE_IO_ARGUMENT :
                             k ? P01_PRIVATE_IO_DISJOINTNESS : P01_PRIVATE_IO_OK));
    require(!status.native_errno && !status.close_unknown_slots && !m.unknown);
    require(status.operations == m.operations && (k != 1 || !m.operations));
    require(status.open_slots == m.live && status.written_bytes == m.transferred);
    require(status.closed_count == m.closed && status.open_count == status.close_not_attempted_count);
    require(k ? !m.closed && !m.syncs && !m.writes : m.closed == depth+2 && m.syncs == 2);
    unsigned created = (m.live & bit(OBJECT)) != 0 || m.transferred != 0;
    printf("Observe\t%u\t%u\t%s\t%u\t%" PRIu64 "\t%zu\t-\t-\n",
           depth,k,!k ? "ok" : k == 1 ? "count" : "hit",created,m.live,m.transferred);
}

int main(void)
{
    const unsigned depths[] = {0,1,3,32};
    for (unsigned i = 0; i < 4; ++i)
        for (unsigned k = 0; k < 6; ++k) observe(depths[i],k);
    return fflush(stdout) != 0;
}
#else
static void attempt(unsigned mode, unsigned depth, unsigned k)
{
    struct p01_store_result p, end;
    prepare_fixture(mode == 2 ? "qualify" : "call",depth);
    m.name = "cancel";
    fill(&scope,depth,BASE+5,k);
    atomic_store(&fault,0);
    CHECK(!p01_store_init(&store,&fault,clock_sample,&m));
    int rc = p01_store_submit_prepare(&store,&scope,1000);
    const char *label = mode == 2 ? "Qualify" : "Call";
    if (k == 1) {
        CHECK(rc == P01_STORE_BAD_ARGUMENT && !m.ops && !m.clocks && !m.created && !m.active);
        CHECK(!m.used && !p01_store_get_prepare(&store,&p));
        printf("%s\t%u\t1\tcount\t0\t0\t0\t-\t-\n",label,depth);
        return;
    }
    CHECK(!rc && !p01_store_worker(&store) && atomic_load(&store.worker_exited));
    CHECK(p01_store_get_prepare(&store,&p) && !m.submitted);
    CHECK(p.code == (k ? P01_STORE_DISJOINTNESS : P01_STORE_OK));
    CHECK(!p.close_unknown && !p.native_errno && !p.closed_descriptors && p.total_payload == m.used);
    CHECK(p.complete == !k && p.consumed == !k && p.durable_files == !k);
    int stop = p01_store_get_finalize(&store,&end);
    CHECK(stop == !k);
    if (stop) CHECK(end.code == P01_STORE_CANCELLED && end.consumed && !end.complete &&
                    end.unresolved_descriptors == p.unresolved_descriptors && end.total_payload == m.used);
    CHECK(p.unresolved_descriptors == (1u << m.active)-1 && (!k || !m.writes));
    printf("%s\t%u\t%u\t%s\t%u\t%u\t%u\t%u\t%d\n",label,depth,k,
           k ? "hit" : "ok",m.created,p.unresolved_descriptors,m.used,p.consumed,stop);
}

int main(void)
{
    const unsigned depths[] = {1,3,32};
    for (unsigned mode = 2; mode <= 3; ++mode)
        for (unsigned i = 0; i < 3; ++i)
            for (unsigned k = 0; k < 8; ++k) attempt(mode,depths[i],k);
    return fflush(stdout) != 0;
}
#endif
