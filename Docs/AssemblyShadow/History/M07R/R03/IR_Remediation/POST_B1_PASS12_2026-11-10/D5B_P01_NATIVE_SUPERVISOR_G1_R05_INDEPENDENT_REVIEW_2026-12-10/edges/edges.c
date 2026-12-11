/* Independent R05 inert checks. Use the R04 supplement's doubles with the
 * loop regenerated from P. Never enter a production worker or controller. */
#define main prior_probe_main
#include "../supplement/deadline_gate.c"
#undef main

/* Include the first elapsed sample and poll exhaustion, beyond loop.inc.
 * Test a single iteration, turn sleep into a no-op and record decisions. */
#undef P01_DRIVER_POLLS
#define P01_DRIVER_POLLS 1u
#define nanosleep(a,b) 0
#define stop_and_exit(p) do { publish_stop(p); return 70; } while (0)
#define _Exit(code) return (code)
static int tail_test(struct driver *d)
{
    unsigned mode = d->mode;
    p01_control control;
    uint64_t now, last, polls, fault, backend_fault, kill, cutoff;
    bool process_noted = false;
#include "tail.inc"
}
#undef stop_and_exit
#undef nanosleep
#undef _Exit

static void tail_case(const char *name, uint64_t first, uint64_t next,
                      unsigned count, uint64_t attributable)
{
    struct driver *d = &context;
    reset(next);
    atomic_init(&d->store.cancelled, 0);
    atomic_store(&d->setup_start_ns, 0);
    atomic_store(&d->setup_end_ns, 0);
    atomic_store(&d->backend_initialized, 0);
    ticks[0] = first;
    int decision = tail_test(d);
    assert(decision == 70 && reads == count && atomic_load(&d->boot) == (count > 1));
    assert(atomic_load(&d->stop) && atomic_load(&d->store.cancelled));
    assert(atomic_load(&d->shared_first_fault_ns) == attributable);
    printf("%s decision=%d reads=%u boot=%u stop=%u cancelled=%u attributed=%"PRIu64" pass\n",
           name, decision, reads, atomic_load(&d->boot), atomic_load(&d->stop),
           atomic_load(&d->store.cancelled), attributable);
}

enum scenario { LATCH, CONTROLLER_FIRST, WORKER_FIRST, ORIGIN, EARLY, CAP };
static void worker_case(const char *name, enum scenario path, uint64_t t,
                        int expected, long span, bool expiry)
{
    struct driver *d = &context;
    struct g1_backend *b = &d->backend;
    struct worker_context w = {.b=b};
    reset(t);
    atomic_store(&d->attempt_t0_ns, S(200));
    atomic_store(&d->attempt_end_ns, S(500));
    atomic_store(&d->attempt_armed, 1);
    assert(!g1_backend_start(b, S(200), S(500)));
    b->result.created = true;
    b->result.child_pid = FAKE_PID;
    state_advance(b, G1_BS_CHILD_CREATED);
    if (path == LATCH) {
        /* Winner suspended between the latch and its reason. */
        atomic_store(&b->first_fault_ns, S(220));
        assert(!g1_backend_fault(b, G1_BF_CAPTURE, S(225)));
        assert(atomic_load(&b->first_fault) == G1_BF_NONE);
        assert(atomic_load(&b->earliest_fault_ns) == S(225));
    } else if (path == CONTROLLER_FIRST) {
        controller_fault(d, P01_FAULT_INTERRUPTED, S(224));
        assert(!g1_backend_fault(b, G1_BF_CAPTURE, S(220)));
        assert(atomic_load(&b->first_fault) == G1_BF_EXTERNAL);
        assert(atomic_load(&b->first_fault_ns) == S(224));
    } else if (path == WORKER_FIRST || path == ORIGIN) {
        assert(g1_backend_fault(b, G1_BF_CAPTURE, S(224)));
        if (path == ORIGIN) atomic_min_nonzero(&b->earliest_fault_ns, S(220));
        else controller_fault(d, P01_FAULT_INTERRUPTED, S(220));
        assert(atomic_load(&b->first_fault) == G1_BF_CAPTURE);
    } else {
        assert(g1_backend_fault(b, G1_BF_CAPTURE, S(220)));
        if (path == EARLY) {
            g1_backend_command(b, G1_BC_KILL, S(230), S(223));
            g1_backend_command(b, G1_BC_KILL, S(230), S(221));
            g1_backend_command(b, G1_BC_KILL, S(230), S(224));
            assert(atomic_load(&b->kill_started_ns) == S(221));
        } else g1_backend_command(b, G1_BC_TERM, S(224), S(222));
    }
    assert(backend_fault_time(b) == S(220) && !reads);
    if (span >= 0) poll_events(&w);
    else cleanup_signals(&w);
    assert(poll_ns == span && selection == expected && w.stopped == expiry);
    assert(b->result.cleanup_expired == expiry && w.term_end_ns == S(225));
    assert(b->result.poll_calls == (unsigned)(span >= 0));
    unsigned checked = reads;
    if (expiry) {
        ticks[reads] = S(221);
        poll_events(&w);
        assert(!action_allowed(&w, NULL) && reads == checked && !polls_seen);
    }
    printf("%s reads=%u termEnd=%"PRIu64" selection=%s pollNs=%ld expired=%d pass\n",
           name, reads, w.term_end_ns, label(selection), poll_ns, expiry);
}

static void completed_case(const char *name, bool observe_mode, uint64_t at)
{
    struct driver *d = &context;
    p01_control c;
    uint64_t last = S(219);
    reset(at);
    atomic_init(&d->store.cancelled, 0);
    if (observe_mode) {
        d->mode = P01_MODE_OBSERVE;
        atomic_store(&d->backend_initialized, 0);
        atomic_store(&d->observe_end_ns, S(300));
        atomic_store(&d->observe_cleanup_ns, S(30));
        atomic_store(&d->observe_go, 1);
    } else {
        assert(!p01_control_init(&c, S(100), 120));
        assert(!p01_control_submit(&c, S(200), true));
        assert(!p01_control_process_complete(&c, S(210), true, true));
        assert(!p01_control_retained(&c, last, true));
        assert(p01_control_accepted(&c));
        atomic_store(&d->attempt_armed, 1);
        atomic_store(&d->attempt_end_ns, S(500));
        assert(!g1_backend_start(&d->backend, S(200), S(500)));
    }
    orchestration_fault(d, P01_FAULT_PROCESS, S(220));
    assert(!controller_sample(d, &last) && last == at && reads == 1);
    publish_stop(d);
    assert(atomic_load(&d->stop) && atomic_load(&d->store.cancelled) && reads == 1);
    if (!observe_mode) assert(atomic_load(&d->backend.command) == G1_BC_STOP);
    printf("%s last=%"PRIu64" reads=%u stop=1 cancelled=1 pass\n",name,last,reads);
}

int main(void)
{
    worker_case("latch_kill", LATCH, S(225), SIGKILL, -1, false);
    worker_case("latch_end", LATCH, S(230), 0, -1, true);
    worker_case("controller_first_poll", CONTROLLER_FIRST, S(225)-1, 0, 1, false);
    worker_case("controller_first_kill", CONTROLLER_FIRST, S(225), SIGKILL, -1, false);
    worker_case("worker_first_poll", WORKER_FIRST, S(225), 0, 0, false);
    worker_case("origin_only_poll", ORIGIN, S(225)-1, 0, 1, false);
    worker_case("origin_only_kill", ORIGIN, S(225), SIGKILL, -1, false);
    worker_case("earlier_kill_no_reset", EARLY, S(226), 0, -1, true);
    worker_case("supplied_end", CAP, S(224), 0, -1, true);
    tail_case("bootstrap_zero", 0, S(1), 1, 1);
    tail_case("bootstrap_max", UINT64_MAX, S(1), 1, 1);
    tail_case("bootstrap_overflow", UINT64_MAX-S(310)+1, S(1), 1, 1);
    tail_case("first_tick_rollback", S(100), S(99), 2, S(100));
    tail_case("exhaustion", S(100), S(110), 2, S(110));
    completed_case("complete_then_final", false, S(230));
    completed_case("observe_final", true, S(250));
    assert(cases == 16);
    printf("cases=%u failed=0\n", cases);
    return 0;
}
