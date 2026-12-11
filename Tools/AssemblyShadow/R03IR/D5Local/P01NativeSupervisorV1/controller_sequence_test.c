#ifndef P01_DRIVER_SOURCE_HOST_TEST
#error "source-host controller tests only"
#endif

/* Only inert time and descriptor doubles. No supervisor or worker entry.
 * The generated include is the exact production loop. Keep STOP publication
 * and store cancellation real, replacing only termination and sleep. */
#include "init_backend_test.c"
#define sigaction(...) init_fake_sigaction(__VA_ARGS__)
#include "driver.c"
#undef sigaction
#include <inttypes.h>
#include <stdio.h>

#define S(n) ((uint64_t)(n) * P01_NS)
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define CHECK(c) do { ++checks; assert(c); } while (0)

enum event { NONE, OTHER, EARLY_KILL, SUPPLIED, REVERSE, ACTIVE, FINISH };
static enum event event;
static uint64_t ticks[8], watermark;
static unsigned reads, cases, checks;

uint64_t init_test_clock(void)
{
    struct driver *d = &context;
    assert(reads < COUNT(ticks));
    if (reads == 1) {
        if (event == OTHER) orchestration_fault(d, P01_FAULT_PROCESS, S(215));
        if (event == EARLY_KILL) atomic_store(&d->backend.kill_started_ns, S(221));
        if (event == SUPPLIED) atomic_min_nonzero(&d->backend.cleanup_deadline_ns, S(223));
    }
    return ticks[reads++];
}

#undef P01_DRIVER_POLLS
#define P01_DRIVER_POLLS 2u
#define stop_and_exit(ptr) do { publish_stop(ptr); watermark = last; return true; } while (0)
#define nanosleep(delay, remaining) 0
#define _Exit(code) do { assert(0 && "unexpected clean exit"); } while (0)
static bool exercise(struct driver *d)
{
    p01_control control;
    bool process_noted = false;
    unsigned mode = d->mode;
    uint64_t now, last = S(100), polls, fault, backend_fault, kill, cutoff;
    CHECK(!p01_control_init(&control, last, 120));
    if (event == REVERSE || event == ACTIVE || event == FINISH) {
        last = S(200);
        CHECK(!p01_control_submit(&control, last, true));
        atomic_store(&d->attempt_t0_ns, last);
        atomic_store(&d->attempt_end_ns, S(500));
        atomic_store(&d->attempt_armed, 1);
        CHECK(!g1_backend_start(&d->backend, last, S(500)));
        if (event == REVERSE) {
            controller_fault(d, P01_FAULT_INTERRUPTED, S(225));
            CHECK(!g1_backend_fault(&d->backend, G1_BF_CAPTURE, S(220)));
        }
        if (event == FINISH) atomic_store(&d->orchestration_done, 1);
    }
#include <controller_loop.inc>
    watermark = last;
    return false;
}
#undef _Exit
#undef nanosleep
#undef stop_and_exit

struct row {
    const char *name;
    enum event during;
    uint64_t main, second, third;
    unsigned samples;
    uint64_t last, first;
    unsigned command;
};

static void run(const struct row *r, unsigned mode, bool ready)
{
    static char *args[] = {"inert", NULL}, *env[] = {NULL};
    static const uint8_t input[] = {1};
    struct g1_backend_config cfg = {"inert", args, env, "/", input, 1, 64};
    struct driver *d = &context;
    bool observe_mode = mode == P01_MODE_OBSERVE;
    bool terminal = r->command == G1_BC_STOP;
    memset(d, 0, sizeof(*d));
    initialize_atomics(d);
    atomic_init(&interrupted, 0);
    atomic_init(&d->store.cancelled, 0);
    d->mode = mode;
    atomic_store(&d->setup_start_ns, S(100));
    atomic_store(&d->setup_end_ns, S(220));
    atomic_store(&d->prepared, 1);
    reads = 0;
    event = r->during;
    ticks[0] = r->main;
    ticks[1] = r->second;
    for (unsigned i = 2; i < COUNT(ticks); ++i) ticks[i] = r->third;
    init_test_reset(0);
    CHECK(!g1_backend_clock_init());
    if (observe_mode) {
        atomic_store(&d->observe_ready, ready);
        atomic_store(&d->observe_total_ns, S(600));
        atomic_store(&d->observe_cleanup_ns, S(30));
    } else {
        CHECK(!g1_backend_init(&d->backend, &cfg));
        atomic_store(&d->backend_initialized, 1);
        atomic_store(&d->backend.worker_claimed, true);
        state_advance(&d->backend, G1_BS_WAIT_START);
        atomic_store(&d->launch_ready, ready);
    }
    CHECK(!reads);
    bool stopped = exercise(d);
    unsigned command = observe_mode ? 0 : atomic_load(&d->backend.command);
    uint64_t first = atomic_load(&d->shared_first_fault_ns);
    printf("%s mode=%u reads=%u last=%" PRIu64 " first=%" PRIu64
           " command=%u stop=%d cancel=%u\n", r->name, mode, reads, watermark,
           first, command, stopped, atomic_load(&d->store.cancelled));
    CHECK(stopped == terminal);
    CHECK(atomic_load(&d->stop) == terminal);
    CHECK(atomic_load(&d->store.cancelled) == terminal);
    CHECK(reads == r->samples && watermark == r->last);
    CHECK(first == r->first && !init_test_closes());
    if (ready) {
        CHECK(atomic_load(&d->observe_go) == (observe_mode && !first));
        CHECK(atomic_load(&d->attempt_armed) == (!observe_mode && !first));
        if (!observe_mode) CHECK(atomic_load(&d->backend.start) == !first);
    }
    if (!observe_mode) {
        CHECK(command == r->command);
        if (event == REVERSE || (!ready && event == OTHER)) {
            CHECK(atomic_load(&d->backend.first_fault_ns) ==
                  (event == REVERSE ? S(225) : S(220)));
            CHECK(atomic_load(&d->backend.earliest_fault_ns) == first);
        }
        if (command == G1_BC_KILL) {
            CHECK(atomic_load(&d->backend.kill_started_ns) == atomic_load(&d->kill_started_ns));
            CHECK(atomic_load(&d->backend.cleanup_deadline_ns) <= first + S(10));
        }
        if (terminal) {
            /* No new time read and no reopening by weaker commands. */
            g1_backend_command(&d->backend, G1_BC_RUN, 0, 0);
            CHECK(atomic_load(&d->backend.command) == G1_BC_STOP && reads == r->samples);
        }
    }
    ++cases;
}

int main(void)
{
    static const struct row arms[] = {
        {"arm_equal", NONE, S(218), S(218), S(218), 3, S(218), 0, G1_BC_RUN},
        {"arm_live", NONE, S(218), S(219), S(220), 3, S(220), 0, G1_BC_RUN},
        {"arm_zero", NONE, S(219), 0, S(219), 2, S(219), S(219), G1_BC_STOP},
        {"arm_max", NONE, S(219), UINT64_MAX, S(219), 2, S(219), S(219), G1_BC_STOP},
        {"arm_rollback", NONE, S(219), S(218), S(219), 2, S(219), S(219), G1_BC_STOP},
        {"arm_final", NONE, S(219), S(230), S(221), 2, S(230), S(220), G1_BC_STOP},
        {"arm_late", NONE, S(219), S(231), S(221), 2, S(231), S(220), G1_BC_STOP},
        {"arm_abandoned", NONE, S(219), S(225), S(221), 3, S(225), S(220), G1_BC_STOP},
        {"arm_concurrent", OTHER, S(216), S(218), S(217), 3, S(218), S(215), G1_BC_STOP},
        {"arm_tighter", OTHER, S(216), S(225), S(217), 2, S(225), S(215), G1_BC_STOP}
    };
    static const struct row dispatch[] = {
        {"term_equal", NONE, S(220), S(220), S(220), 3, S(220), S(220), G1_BC_TERM},
        {"term_live", NONE, S(220), S(221), S(222), 3, S(222), S(220), G1_BC_TERM},
        {"term_zero", NONE, S(220), 0, S(221), 2, S(220), S(220), G1_BC_STOP},
        {"term_max", NONE, S(220), UINT64_MAX, S(221), 2, S(220), S(220), G1_BC_STOP},
        {"term_rollback", NONE, S(220), S(219), S(221), 2, S(220), S(220), G1_BC_STOP},
        {"term_history", NONE, S(220), S(222), S(221), 3, S(222), S(220), G1_BC_STOP},
        {"term_final", NONE, S(220), S(230), S(221), 2, S(230), S(220), G1_BC_STOP},
        {"term_cross", NONE, S(220), S(225), S(226), 3, S(226), S(220), G1_BC_KILL},
        {"term_race", OTHER, S(220), S(221), S(222), 3, S(222), S(215), G1_BC_KILL},
        {"term_cap", SUPPLIED, S(220), S(223), S(221), 2, S(223), S(220), G1_BC_STOP},
        {"term_early_kill", EARLY_KILL, S(220), S(226), S(221), 2, S(226), S(220), G1_BC_STOP},
        {"kill_equal", NONE, S(225), S(225), S(225), 3, S(225), S(220), G1_BC_KILL},
        {"kill_live", NONE, S(225), S(226), S(229), 3, S(229), S(220), G1_BC_KILL},
        {"kill_zero", NONE, S(225), 0, S(226), 2, S(225), S(220), G1_BC_STOP},
        {"kill_max", NONE, S(225), UINT64_MAX, S(226), 2, S(225), S(220), G1_BC_STOP},
        {"kill_rollback", NONE, S(225), S(224), S(226), 2, S(225), S(220), G1_BC_STOP},
        {"kill_history", NONE, S(225), S(227), S(226), 3, S(227), S(220), G1_BC_STOP},
        {"kill_final", NONE, S(225), S(230), S(226), 2, S(230), S(220), G1_BC_STOP},
        {"kill_race", OTHER, S(225), S(226), S(227), 2, S(226), S(215), G1_BC_STOP},
        {"reverse", REVERSE, S(226), S(226), S(227), 3, S(227), S(220), G1_BC_KILL},
        {"reverse_final", REVERSE, S(230), S(222), S(222), 1, S(230), S(220), G1_BC_STOP},
        {"active_final", ACTIVE, S(501), S(510), S(501), 2, S(510), S(500), G1_BC_STOP},
        {"exit_rollback", FINISH, S(225), S(224), S(226), 2, S(225), S(225), G1_BC_STOP}
    };
    for (unsigned mode = P01_MODE_OBSERVE; mode <= P01_MODE_CALL; ++mode) {
        for (size_t i = 0; i < COUNT(arms); ++i) run(&arms[i], mode, true);
        const struct row timeout = {"arm_timeout", NONE, S(219), S(220), S(221),
            mode == P01_MODE_OBSERVE ? 3u : 4u, S(221), S(220), G1_BC_TERM};
        run(&timeout, mode, true);
    }
    for (size_t i = 0; i < COUNT(dispatch); ++i) run(&dispatch[i], P01_MODE_CALL, false);
    printf("controller: %u cases, %u checks\n", cases, checks);
    return 0;
}
