/* Web source fixture. The worker runs synchronously with a simulated clock,
 * directory chain, six memory files and a scripted submission at idle ticks.
 * Only store.c is compiled with operation substitutions. */
#include "store.h"
#include "hash.h"
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define CHECK(c) do { if (!(c)) { fprintf(stderr, "check at line %d\n", __LINE__); exit(2); } } while (0)
enum { ROOT = 10, DIR = 50, BASE = 51, UID = 77, LIMIT = 131072, IDLE = 1048576 };
static const char *const files[] = {
    "attempt.json", "stdout.bin", "stderr.bin", "events.bin", "caller_receipt.json", "manifest.json"
};
static const unsigned caps[] = {4096, 32769, 4097, 16384, 8192, 8192};
static struct p01_store store;
static struct p01_store_scope scope;
static struct p01_store_snapshot snap;
static _Atomic uint64_t fault;
static unsigned char output[73730];
static struct {
    const char *name;
    unsigned depth, fail, expire, clocks, ops, sleeps, writes, active, peak, created;
    unsigned interrupts, start, submitted, unit, collision, zero, faulted;
    unsigned length[6], used, held[BASE + 6];
} m;

static int is(const char *s) { return !strcmp(m.name, s); }
static void live(int fd)
{
    CHECK(fd >= ROOT && fd < BASE + 6 && m.held[fd]);
}

static int step(unsigned code)
{
    ++m.ops;
    CHECK(m.ops <= LIMIT && m.ops == store.operations);
    CHECK(atomic_load(&store.active_operation) == code);
    if (m.ops != m.fail) return 0;
    errno = code == P01_STORE_OP_CLOSE ? EINTR : EIO;
    return -1;
}

static int hold(int fd)
{
    CHECK(fd >= ROOT && fd < BASE + 6 && !m.held[fd]);
    m.held[fd] = 1;
    if (++m.active > m.peak) m.peak = m.active;
    CHECK(m.peak <= 8);
    return fd;
}

static int child(int parent, const char *name)
{
    live(parent);
    if (parent < ROOT + (int)m.depth) {
        CHECK(!strcmp(name, "d"));
        return parent + 1;
    }
    if (parent == ROOT + (int)m.depth) {
        CHECK(!strncmp(name, "p01-", 4) && !strcmp(name + 4, scope.stable_scope_sha256));
        return DIR;
    }
    CHECK(parent == DIR);
    for (int i = 0; i < 6; ++i)
        if (!strcmp(name, files[i])) return BASE + i;
    exit(2);
}

static void info(int fd, struct stat *s)
{
    memset(s, 0, sizeof *s);
    s->st_dev = 1; s->st_ino = fd; s->st_uid = UID; s->st_nlink = 1;
    s->st_mode = fd < BASE ? S_IFDIR | 0700 : S_IFREG | 0600;
    if (fd >= BASE) s->st_size = m.length[fd - BASE];
}

uid_t sim_getuid(void) { return UID; }

int sim_open(const char *name, int flags, ...)
{
    CHECK(!strcmp(name, "/") && flags == (O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC));
    return step(P01_STORE_OP_OPEN) ? -1 : hold(ROOT);
}

int sim_openat(int parent, const char *name, int flags, ...)
{
    int fd = child(parent, name);
    if (fd < BASE) {
        CHECK(flags == (O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC));
        CHECK(fd != DIR || m.created == 1);
    } else {
        CHECK(flags == (O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC));
        va_list ap;
        va_start(ap, flags);
        int mode = va_arg(ap, int);
        va_end(ap);
        CHECK(mode == 0600);
        CHECK(m.created == (1u << (fd - BASE + 1)) - 1);
    }
    if (step(P01_STORE_OP_OPEN)) return -1;
    if (fd >= BASE) {
        if (fd == BASE + 3 && m.collision == 2) { errno = EEXIST; return -1; }
        m.created |= 1u << (fd - BASE + 1);
    }
    return hold(fd);
}

int sim_mkdirat(int parent, const char *name, mode_t mode)
{
    CHECK(child(parent, name) == DIR && mode == 0700 && !m.created);
    if (step(P01_STORE_OP_MKDIR)) return -1;
    if (m.collision == 1) { errno = EEXIST; return -1; }
    m.created = 1;
    return 0;
}

int sim_fstat(int fd, struct stat *s)
{
    live(fd);
    if (step(P01_STORE_OP_STAT)) return -1;
    info(fd, s);
    return 0;
}

int sim_fstatat(int parent, const char *name, struct stat *s, int flags)
{
    CHECK(flags == AT_SYMLINK_NOFOLLOW);
    int fd = child(parent, name);
    if (step(P01_STORE_OP_STAT)) return -1;
    info(fd, s);
    return 0;
}

int sim_fsync(int fd)
{
    live(fd);
    return step(P01_STORE_OP_FSYNC);
}

int sim_close(int fd)
{
    live(fd);
    m.held[fd] = 0; --m.active; /* numeric handle discarded even on uncertainty */
    return step(P01_STORE_OP_CLOSE);
}

ssize_t sim_write(int fd, const void *b, size_t n)
{
    live(fd);
    CHECK(fd >= BASE && n && n <= 4096);
    unsigned i = (unsigned)(fd - BASE);
    CHECK(m.length[i] + n <= caps[i]);
    for (unsigned j = i + 1; j < 6; ++j) CHECK(!m.length[j]);
    ++m.writes;
    if (step(P01_STORE_OP_WRITE)) return -1;
    if (m.zero) return 0;
    if (m.interrupts && i == (is("prep_budget") ? 0u : 5u)) {
        --m.interrupts; errno = EINTR; return -1;
    }
    if (m.unit || (i == 5 && is("partial_manifest"))) n = 1;
    CHECK(m.used + n <= sizeof output);
    memcpy(output + m.used, b, n);
    m.used += (unsigned)n; m.length[i] += (unsigned)n;
    return (ssize_t)n;
}

static uint64_t clock_sample(void *p)
{
    CHECK(p == &m && !atomic_load(&store.active_operation));
    if (++m.clocks == m.expire) return 1000;
    if (m.submitted && is("regress")) return 99;
    return m.submitted ? 210 : 100;
}

static void submit(void)
{
    CHECK(!p01_store_submit_prepare(&store, &scope, 1000));
}

int sim_nanosleep(const struct timespec *requested, struct timespec *remaining)
{
    CHECK(!remaining && requested->tv_sec == 0 && requested->tv_nsec == 1000000);
    CHECK(++m.sleeps <= IDLE);
    if (m.start == m.sleeps) submit();
    else if (atomic_load(&store.prepare_done)) {
        struct p01_store_result p;
        int list[8];
        CHECK(p01_store_get_prepare(&store, &p) && p.complete && p.consumed && !p.code);
        CHECK(p.unresolved_descriptors == 255 && p.durable_files == 1 && !p.closed_descriptors);
        CHECK(p.operations == m.ops && p.total_payload == m.used);
        CHECK(p01_store_descriptors(&store, list));
        for (int i = 0; i < 8; ++i) {
            CHECK(list[i] == (i ? DIR + i - 1 : ROOT + (int)m.depth));
            live(list[i]);
        }
        if (m.faulted) atomic_store(&fault, snap.first_fault_ns);
        if (is("cancel")) p01_store_cancel(&store);
        else if (is("refused")) {
            snap.whole_wrapper_gap = 0;
            CHECK(p01_store_submit_finalize(&store, &snap, 1000) == P01_STORE_BAD_ARGUMENT);
            p01_store_cancel(&store);
        } else {
            CHECK(!m.submitted && !p01_store_submit_finalize(&store, &snap, 1000));
            m.submitted = 1;
        }
    }
    errno = EINTR;
    return -1; /* no actual delay */
}

static void prepare_fixture(const char *name, unsigned depth)
{
    memset(&m, 0, sizeof m); memset(&scope, 0, sizeof scope); memset(&snap, 0, sizeof snap);
    m.name = name; m.depth = depth;
    CHECK(depth >= 1 && depth <= 32);
    for (unsigned i = 0; i < depth; ++i) strcat(scope.parent_path, "/d");
    scope.owner_uid = UID; scope.parent = (struct p01_store_identity){1, ROOT + depth};
    scope.fresh_scope_authorized = 1;
    scope.execution_mode = is("qualify") || is("full_qualify") ? 2 : 3;
    char *fields[] = {scope.stable_scope_sha256, scope.release_sha256, scope.session_sha256,
        scope.approval_sha256, scope.eligibility_sha256, scope.disjointness_sha256,
        scope.runtime_sha256, scope.launch_sha256, scope.actual_invocation_sha256,
        scope.reviewed_request_sha256, snap.input_sha256};
    for (unsigned i = 0; i < 11; ++i) memset(fields[i], "123456789ab"[i], 64);
    snap.t0_ns = 120; snap.snapshot_ns = 200;
    snap.input_bytes = snap.input_written = 10;
    snap.read_calls = 8; snap.write_calls = 1; snap.poll_calls = 2;
    snap.input_eof = snap.input_closed = snap.stdout_eof = snap.stderr_eof = 1;
    snap.pipes_closed = snap.direct_child_reaped = snap.ownership_resolved = snap.events_complete = 1;
    snap.wait_kind = 1;
    if (scope.execution_mode == 3) {
        snap.whole_wrapper_gap = 1; snap.reader_decision = 2; snap.wait_value = 2;
    }
    m.faulted = is("full_call") || is("full_qualify") || is("unit");
    if (m.faulted) {
        snap.first_fault_ns = 150; snap.first_fault_code = 42; snap.kill_started_ns = 170;
        snap.stdout_overflow = snap.stderr_overflow = 1;
        snap.stdout_len = 32769; snap.stderr_len = 4097; snap.event_count = 256;
    } else if (!is("qualify")) {
        snap.stdout_len = 4097; snap.event_count = 1;
    }
    memset(snap.stdout_bytes, 0xab, snap.stdout_len);
    memset(snap.stderr_bytes, 0xcd, snap.stderr_len);
    for (size_t i = 0; i < snap.event_count; ++i)
        snap.events[i] = (struct p01_store_event){i, 123, 4, 5, 6, 7, 8, UINT64_MAX - i};
}

static void run(void)
{
    struct p01_store_result p, f;
    char hash[65];
    atomic_store(&fault, 0);
    CHECK(!p01_store_init(&store, &fault, clock_sample, &m));
    if (!m.start) submit();
    CHECK(p01_store_worker(&store) == NULL && atomic_load(&store.worker_exited));
    int prepared = p01_store_get_prepare(&store, &p);
    int final = p01_store_get_finalize(&store, &f);
    CHECK((prepared || final) && (!prepared || p.complete == (unsigned)final));
    const struct p01_store_result *r = final ? &f : &p;
    CHECK(r->operations == m.ops && r->total_payload == m.used);
    CHECK(!atomic_load(&store.active_operation));
    CHECK(r->complete == (r->code == 0));
    if (r->code == P01_STORE_DEADLINE) CHECK(r->failure_ns == 1000 && r->observed_failure_ns == 1000);
    if (r->code == P01_STORE_CLOCK) CHECK(r->failure_ns == 100 && r->observed_failure_ns == 100);
    CHECK(!(r->closed_descriptors & r->unresolved_descriptors));
    CHECK(!(r->close_unknown & ~r->unresolved_descriptors));
    p01_sha256_hex(output, m.used, hash);
    if (r->complete) {
        char manifest[65];
        p01_sha256_hex(output + m.used - m.length[5], m.length[5], manifest);
        CHECK(!strcmp(manifest, r->manifest_sha256));
    } else CHECK(!r->manifest_sha256[0]);
    printf("%s\t%c\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u",
           m.name, final ? 'F' : 'P', r->code, r->native_errno, m.ops, m.clocks,
           m.sleeps, m.created, r->durable_files, r->closed_descriptors, r->close_unknown,
           r->unresolved_descriptors, r->consumed, r->complete, m.peak, m.writes);
    for (unsigned i = 0; i < 6; ++i) {
        CHECK(m.length[i] == r->bytes_written[i]);
        printf("\t%u", m.length[i]);
    }
    printf("\t%u\t%s\n", m.used, hash);
}

int main(void)
{
    char name[48];
    for (unsigned i = 1; i <= 32; ++i) {
        snprintf(name, sizeof name, "depth_%u", i);
        prepare_fixture(name, i); run();
    }
    for (unsigned i = 1; i <= 138; ++i) {
        snprintf(name, sizeof name, "operation_%u", i);
        prepare_fixture(name, 4); m.fail = i; run();
    }
    for (unsigned i = 1; i <= 281; ++i) {
        snprintf(name, sizeof name, "guard_%u", i);
        prepare_fixture(name, 4); m.expire = i; run();
    }
#define CASE(s) prepare_fixture(s, 4)
    CASE("qualify"); run();
    CASE("full_call"); run();
    CASE("full_qualify"); run();
    prepare_fixture("unit", 32); m.unit = 1; run();
    CASE("directory_collision"); m.collision = 1; run();
    CASE("file_collision"); m.collision = 2; run();
    CASE("zero"); m.zero = 1; run();
    CASE("prep_budget"); m.interrupts = LIMIT; run();
    CASE("final_budget"); m.interrupts = LIMIT; run();
    CASE("exact_budget"); m.interrupts = LIMIT - 138; run();
    CASE("short_budget"); m.interrupts = LIMIT - 137; run();
    CASE("cancel"); run();
    CASE("refused"); run();
    CASE("regress"); run();
    CASE("idle"); m.start = IDLE + 1; run();
    CASE("last_prepare"); m.start = IDLE - 1; run();
    CASE("last_final"); m.start = IDLE - 2; run();
    CASE("overlap"); m.fail = 138; m.expire = 280; run();
    CASE("partial_attempt"); m.unit = 1; m.expire = 107; run();
    CASE("partial_manifest"); m.expire = 214; run();
    /* Put the conflicting identity last in a full roster. The clear
     * control contains only unrelated identities. */
    for (unsigned i = 0; i <= 12; ++i) {
        snprintf(name, sizeof name, "roster_%u", i);
        prepare_fixture(name, 4);
        scope.forbidden_count = 64;
        for (unsigned j = 0; j < 64; ++j)
            scope.forbidden[j] = (struct p01_store_identity){1, 1000 + j};
        if (i < 12) scope.forbidden[63].inode = i < 5 ? ROOT + i : DIR + i - 5;
        run();
    }
    return fflush(stdout) != 0;
}
