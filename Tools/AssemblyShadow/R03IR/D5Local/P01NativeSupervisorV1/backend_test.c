/*
 * Bounded source-host test only. Link only the reachable pure backend sections
 * with --gc-sections; fake Mach time below is never part of a Darwin release.
 * This does not call init, fork, exec, kevent, proc_pidinfo, waitpid, or signal.
 */
#if !defined(G1_BACKEND_SOURCE_HOST_TEST)
#error "backend_test.c is excluded from every production build"
#endif

#include "backend_darwin.h"
#include <assert.h>
#include <errno.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>

static uint64_t fake_ticks = 100;
static uint32_t fake_numer = 1, fake_denom = 1;
typedef struct { uint32_t numer, denom; } fake_timebase_info;

int mach_timebase_info(fake_timebase_info *info)
{
    info->numer = fake_numer;
    info->denom = fake_denom;
    return 0;
}

uint64_t mach_continuous_time(void)
{
    return fake_ticks;
}

static void initialize(struct g1_backend *b)
{
    memset(b, 0, sizeof(*b));
    atomic_init(&b->worker_claimed, false);
    atomic_init(&b->submitted, false);
    atomic_init(&b->start, false);
    atomic_init(&b->done, false);
    atomic_init(&b->command, G1_BC_RUN);
    atomic_init(&b->state, G1_BS_READY);
    atomic_init(&b->first_fault, G1_BF_NONE);
    atomic_init(&b->first_fault_ns, 0);
    atomic_init(&b->t0_ns, 0);
    atomic_init(&b->attempt_deadline_ns, 0);
    atomic_init(&b->earliest_fault_ns, 0);
    atomic_init(&b->cleanup_deadline_ns, 0);
    atomic_init(&b->kill_started_ns, 0);
}

struct fault_racer {
    struct g1_backend *backend;
    enum g1_backend_fault reason;
    uint64_t timestamp;
    bool won;
};

static void *race_fault(void *opaque)
{
    struct fault_racer *r = opaque;
    r->won = g1_backend_fault(r->backend, r->reason, r->timestamp);
    return NULL;
}

int main(void)
{
    struct g1_backend b;
    pthread_t left, right;
    struct fault_racer a, z;
    uint64_t first;
    const uint64_t billion = UINT64_C(1000000000);

    fake_numer = 3;
    fake_denom = 2;
    fake_ticks = 101;
    assert(g1_backend_clock_init() == 0);
    assert(g1_backend_clock_ns() == 151);
    fake_ticks = UINT64_MAX;
    assert(g1_backend_clock_ns() == 0); /* overflow refuses a usable clock */
    fake_numer = fake_denom = 1;
    fake_ticks = 100;
    assert(g1_backend_clock_init() == 0);

    initialize(&b);
    assert(g1_backend_start(&b, 100, 100 + 301 * billion) == EINVAL);
    assert(!atomic_load(&b.submitted));
    assert(g1_backend_start(&b, 100, 100 + 300 * billion) == 0);
    assert(atomic_load(&b.start));
    assert(g1_backend_start(&b, 100, 100 + 300 * billion) == EALREADY);
    first = 100 + 300 * billion;
    assert(g1_backend_fault(&b, G1_BF_CAPTURE, first + 123));
    assert(atomic_load(&b.first_fault_ns) == first);
    assert(atomic_load(&b.first_fault) == G1_BF_TIMEOUT);
    assert(atomic_load(&b.cleanup_deadline_ns) == first + 10 * billion);
    assert(!g1_backend_fault(&b, G1_BF_EXTERNAL, first + billion));
    assert(atomic_load(&b.first_fault_ns) == first);

    initialize(&b);
    assert(g1_backend_start(&b, 100, 100 + 300 * billion) == 0);
    assert(g1_backend_fault(&b, G1_BF_CAPTURE, 250));
    fake_ticks = 300;
    g1_backend_command(&b, G1_BC_TERM, 1000, fake_ticks);
    assert(atomic_load(&b.cleanup_deadline_ns) == 1000);
    assert(atomic_load(&b.command) == G1_BC_TERM);
    g1_backend_command(&b, G1_BC_KILL, 2000, fake_ticks);
    assert(atomic_load(&b.kill_started_ns) == 300);
    assert(atomic_load(&b.cleanup_deadline_ns) == 1000);
    fake_ticks = 400;
    g1_backend_command(&b, G1_BC_KILL, 3000, fake_ticks);
    assert(atomic_load(&b.kill_started_ns) == 300);
    assert(atomic_load(&b.cleanup_deadline_ns) == 1000);
    g1_backend_command(&b, G1_BC_STOP, 900, 0);
    g1_backend_command(&b, G1_BC_RUN, 0, 0);
    assert(atomic_load(&b.command) == G1_BC_STOP);
    assert(atomic_load(&b.cleanup_deadline_ns) == 900);
    assert(atomic_load(&b.first_fault_ns) == 250);
    assert(atomic_load(&b.first_fault) == G1_BF_CAPTURE);

    initialize(&b);
    assert(g1_backend_fault(&b, G1_BF_EXTERNAL, 10));
    assert(g1_backend_start(&b, 100, 100 + 300 * billion) == ECANCELED);
    assert(!atomic_load(&b.start));
    assert(g1_backend_start(&b, 100, 100 + 300 * billion) == EALREADY);

    initialize(&b);
    a = (struct fault_racer){&b, G1_BF_CAPTURE, 20, false};
    z = (struct fault_racer){&b, G1_BF_INPUT, 21, false};
    assert(pthread_create(&left, NULL, race_fault, &a) == 0);
    assert(pthread_create(&right, NULL, race_fault, &z) == 0);
    assert(pthread_join(left, NULL) == 0);
    assert(pthread_join(right, NULL) == 0);
    assert(a.won != z.won);
    assert(atomic_load(&b.first_fault_ns) == (a.won ? 20u : 21u));
    assert(atomic_load(&b.first_fault) ==
           (unsigned)(a.won ? G1_BF_CAPTURE : G1_BF_INPUT));
    assert(atomic_load(&b.earliest_fault_ns) == 20);
    assert(atomic_load(&b.cleanup_deadline_ns) == 20 + 10 * billion);
    puts("PASS: 5 bounded pure backend families; no process/API qualification");
    return 0;
}
