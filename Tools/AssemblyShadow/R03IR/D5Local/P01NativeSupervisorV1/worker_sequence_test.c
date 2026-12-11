#ifndef P01_DRIVER_SOURCE_HOST_TEST
#error "source-host worker helper tests only"
#endif

/* Real worker helpers with inert setup, descriptors and 1:1 time conversion.
 * No worker entry or process operations. Check the collected symbols before
 * execution. Each row models one owner after the successful transfer. */
#define kill worker_record_signal
#define kevent(...) worker_record_poll(__VA_ARGS__)
#include "init_backend_test.c"
#undef kevent
#undef kill
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

#define S(n) ((uint64_t)(n) * G1_NS_SECOND)
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define CHECK(expr) do { \
    ++checks; \
    if (!(expr)) { \
        fprintf(stderr, "%s:%d: %s: %s\n", __FILE__, __LINE__, name, #expr); \
        ++failures; \
    } \
} while (0)

static struct g1_backend b;
static struct worker_context w;
static int *const slots[] = {
    &b.stdin_pipe[0], &b.stdin_pipe[1], &b.stdout_pipe[0], &b.stdout_pipe[1],
    &b.stderr_pipe[0], &b.stderr_pipe[1], &b.ready_pipe[0], &b.ready_pipe[1],
    &b.go_pipe[0], &b.go_pipe[1], &b.kq
};
static const char *name;
static unsigned cases, checks, failures, prior_failures, reads, stop_on;
static uint64_t ticks[64];
static unsigned signals, polls;
static int selected;
static long span;

int worker_record_signal(pid_t target, int sig)
{
    CHECK(target == (b.result.setup_proved ? -FAKE_PID : FAKE_PID));
    CHECK(sig == SIGTERM || sig == SIGKILL);
    CHECK(!b.result.signals_closed && !b.result.reaped);
    ++signals;
    selected = sig;
    return 0;
}

int worker_record_poll(int queue, const struct kevent *changes, int count,
                       struct kevent *events, int n, const struct timespec *timeout)
{
    CHECK(queue == QUEUE_FD && !changes && !count && events && n == 8);
    CHECK(timeout->tv_sec == 0 && timeout->tv_nsec >= 0);
    ++polls;
    span = timeout->tv_nsec;
    return 0;
}

uint64_t init_test_clock(void)
{
    if (reads >= COUNT(ticks)) {
        fprintf(stderr, "%s: exhausted bounded clock\n", name);
        _Exit(3);
    }
    if (reads + 1 == stop_on) atomic_store(&b.command, G1_BC_STOP);
    return ticks[reads++];
}

static void setup(const char *label, bool started, uint64_t first)
{
    static char *args[] = {"inert", NULL}, *env[] = {NULL};
    static const uint8_t input[] = {1};
    struct g1_backend_config cfg = {"inert", args, env, "/", input, 1, 64};
    name = label;
    prior_failures = failures;
    ++cases;
    reads = stop_on = 0;
    for (size_t i = 0; i < COUNT(ticks); ++i) ticks[i] = first + i;
    init_test_reset(0);
    CHECK(g1_backend_clock_init() == 0);
    CHECK(g1_backend_init(&b, &cfg) == 0);
    CHECK(!reads && init_test_pipes() == 5 && init_test_audits() == 2);
    w = (struct worker_context){.b = &b};
    atomic_store(&b.worker_claimed, true);
    state_advance(&b, G1_BS_WAIT_START);
    if (started) {
        atomic_store(&b.submitted, true);
        atomic_store(&b.t0_ns, S(200));
        atomic_store(&b.attempt_deadline_ns, S(500));
        atomic_store(&b.start, true);
    } else {
        /* Launch refused by the setup owner after transfer. */
        CHECK(g1_backend_fault(&b, G1_BF_EXTERNAL, S(220)));
        CHECK(atomic_load(&b.cleanup_deadline_ns) == S(230));
        CHECK(!atomic_load(&b.submitted) && !atomic_load(&b.start));
    }
}

static void check_slots(unsigned attempted, bool uncertain, uint64_t final)
{
    CHECK(init_test_closes() == attempted);
    CHECK(b.result.close_uncertain == uncertain);
    CHECK(b.result.close_errno == (uncertain ? EIO : 0));
    for (unsigned i = 0; i < COUNT(slots); ++i) {
        int fd = (int)i + 3;
        CHECK(*slots[i] == (i >= attempted ? fd : uncertain && !i ? -2 : -1));
        CHECK(live[fd] == (i >= attempted));
    }
    CHECK(b.result.all_parent_pipes_closed == (final != 0));
    CHECK(b.result.final_close_ns == final);
}

/* A favorable tail must never restart sampling, authorize a different class
 * of submission or complete the slot set after a terminal denial. */
static void check_terminal(unsigned expected_reads, unsigned attempted, bool uncertain)
{
    uint64_t count = 0;
    CHECK(reads == expected_reads);
    CHECK(!normal_action_allowed(&w));
    CHECK(!action_allowed(&w, NULL));
    CHECK(!worker_timestamp(&w));
    CHECK(!reserve_call(&w, &count, G1_READ_CALL_CAP, true));
    CHECK(!count);
    close_all(&w);
    CHECK(reads == expected_reads);
    check_slots(attempted, uncertain, 0);
}

static void finish_case(enum g1_backend_fault reason, uint64_t fault, bool created)
{
    CHECK(atomic_load(&b.first_fault) == (unsigned)reason);
    CHECK(atomic_load(&b.first_fault_ns) == fault);
    CHECK(!atomic_load(&b.done) && b.result.created == created);
    printf("%s reads=%u closes=%u expired=%d uncertain=%d allClosed=%d "
           "finalNs=%" PRIu64 " faultNs=%" PRIu64 " reason=%u failures=%u\n",
           name, reads, init_test_closes(), b.result.cleanup_expired,
           b.result.close_uncertain, b.result.all_parent_pipes_closed,
           b.result.final_close_ns, (uint64_t)atomic_load(&b.first_fault_ns),
           atomic_load(&b.first_fault), failures - prior_failures);
}

static void finish(enum g1_backend_fault reason, uint64_t fault)
{
    finish_case(reason, fault, false);
}

static void normal_gates(void)
{
    static const struct {
        const char *label;
        uint64_t first, second, fault;
    } gates[] = {
        {"normal_monotone", S(250), S(251), 0},
        {"normal_equal_t0", S(200), S(200), 0},
        {"normal_before_end", S(250), S(500) - 1, 0},
        {"first_below_t0", S(200) - 1, S(201), S(200)},
        {"first_zero", 0, S(201), S(200)},
        {"first_max", UINT64_MAX, S(201), S(200)},
        {"second_rollback", S(250), S(249), S(250)},
        {"second_below_t0", S(250), S(199), S(250)},
        {"second_zero", S(250), 0, S(250)},
        {"second_max", S(250), UINT64_MAX, S(250)}
    };
    for (size_t i = 0; i < COUNT(gates); ++i) {
        uint64_t fault = gates[i].fault;
        bool first_ok = gates[i].first >= S(200) && gates[i].first != UINT64_MAX;
        setup(gates[i].label, true, S(251));
        ticks[0] = gates[i].first;
        ticks[1] = gates[i].second;
        CHECK(normal_action_allowed(&w) == first_ok);
        CHECK(normal_action_allowed(&w) == !fault);
        CHECK(reads == (first_ok ? 2u : 1u));
        if (fault) {
            check_terminal(first_ok ? 2 : 1, 0, false);
            CHECK(atomic_load(&b.cleanup_deadline_ns) == fault + S(10));
        }
        finish(fault ? G1_BF_CLOCK : G1_BF_NONE, fault);
    }

    setup("attempt_exact_then_cleanup", true, S(500));
    CHECK(!normal_action_allowed(&w));
    CHECK(action_allowed(&w, NULL));
    CHECK(!normal_action_allowed(&w));
    close_all(&w);
    CHECK(reads == 25 && !b.result.cleanup_expired);
    check_slots(11, false, ticks[24]);
    finish(G1_BF_TIMEOUT, S(500));

    setup("attempt_late_original_cutoff", true, S(509));
    ticks[1] = S(510) - 1;
    ticks[2] = S(510);
    CHECK(!normal_action_allowed(&w));
    CHECK(action_allowed(&w, NULL));
    CHECK(!action_allowed(&w, NULL));
    CHECK(b.result.cleanup_expired);
    CHECK(atomic_load(&b.cleanup_deadline_ns) == S(510));
    check_terminal(3, 0, false);
    finish(G1_BF_TIMEOUT, S(500));
}

static void mixed_samples(void)
{
    uint64_t count;
    setup("timestamp_then_gate_rollback", true, S(250));
    ticks[0] = S(251);
    CHECK(worker_timestamp(&w) == S(251));
    CHECK(!normal_action_allowed(&w));
    check_terminal(2, 0, false);
    finish(G1_BF_CLOCK, S(251));

    setup("gate_then_timestamp_rollback", true, S(250));
    ticks[1] = S(249);
    CHECK(normal_action_allowed(&w));
    CHECK(worker_timestamp(&w) == 0);
    check_terminal(2, 0, false);
    finish(G1_BF_CLOCK, S(250));

    setup("gate_then_fault_rollback", true, S(250));
    ticks[1] = S(249);
    CHECK(normal_action_allowed(&w));
    worker_fault_now(&w, G1_BF_SETUP);
    check_terminal(2, 0, false);
    finish(G1_BF_CLOCK, S(250));

    setup("fault_then_timestamp_rollback", true, S(250));
    ticks[1] = S(249);
    worker_fault_now(&w, G1_BF_SETUP);
    CHECK(!worker_timestamp(&w));
    check_terminal(2, 0, false);
    finish(G1_BF_SETUP, S(250));

    setup("reserve_rollback", true, S(250));
    ticks[1] = S(249);
    count = G1_POLL_CALL_CAP - G1_CLEANUP_CALL_RESERVE;
    CHECK(normal_action_allowed(&w));
    CHECK(!reserve_call(&w, &count, G1_POLL_CALL_CAP, true));
    CHECK(count == G1_POLL_CALL_CAP - G1_CLEANUP_CALL_RESERVE);
    check_terminal(2, 0, false);
    finish(G1_BF_CLOCK, S(250));

    setup("reserve_for_cleanup", true, S(250));
    count = G1_POLL_CALL_CAP - G1_CLEANUP_CALL_RESERVE;
    CHECK(normal_action_allowed(&w));
    CHECK(!reserve_call(&w, &count, G1_POLL_CALL_CAP, false));
    CHECK(count == G1_POLL_CALL_CAP - G1_CLEANUP_CALL_RESERVE);
    CHECK(action_allowed(&w, NULL));
    CHECK(reserve_call(&w, &count, G1_POLL_CALL_CAP, true));
    CHECK(count == G1_POLL_CALL_CAP - G1_CLEANUP_CALL_RESERVE + 1);
    CHECK(reads == 3);
    finish(G1_BF_OPERATION_LIMIT, ticks[1]);

    /* A backend fault can win the CAS before a controller supplies an
     * earlier original fault. Metadata stands, but the first limit wins. */
    setup("earlier_fault_tightens", true, S(230));
    CHECK(g1_backend_fault(&b, G1_BF_CAPTURE, S(225)));
    CHECK(!g1_backend_fault(&b, G1_BF_EXTERNAL, S(220)));
    CHECK(!g1_backend_fault(&b, G1_BF_SETUP, S(224)));
    CHECK(atomic_load(&b.cleanup_deadline_ns) == S(230));
    close_all(&w);
    CHECK(b.result.cleanup_expired);
    check_terminal(1, 0, false);
    finish(G1_BF_CAPTURE, S(225));

    setup("reservation_observes_tighter_limit", false, S(222));
    count = 0;
    CHECK(action_allowed(&w, NULL));
    CHECK(w.limit_ns == S(230));
    atomic_min_nonzero(&b.cleanup_deadline_ns, S(223));
    CHECK(reserve_call(&w, &count, G1_POLL_CALL_CAP, true));
    CHECK(count == 1 && w.limit_ns == S(223));
    CHECK(action_allowed(&w, NULL));
    atomic_min_nonzero(&b.cleanup_deadline_ns, ticks[1]);
    CHECK(!reserve_call(&w, &count, G1_POLL_CALL_CAP, true));
    CHECK(count == 1 && b.result.cleanup_expired);
    check_terminal(2, 0, false);
    finish(G1_BF_EXTERNAL, S(220));

    setup("budget_exhausted", false, S(222));
    count = G1_READ_CALL_CAP;
    CHECK(action_allowed(&w, NULL));
    CHECK(!reserve_call(&w, &count, G1_READ_CALL_CAP, true));
    CHECK(count == G1_READ_CALL_CAP);
    check_terminal(1, 0, false);
    finish(G1_BF_EXTERNAL, S(220));
}

/* Record only the real helpers' decisions for a modeled, unreaped child.
 * Hold the clock constant through each action, including the return gate. */
static void phase_setup(const char *label, uint64_t winner, uint64_t earlier,
                        uint64_t now)
{
    setup(label, true, now);
    signals = polls = 0;
    selected = 0;
    span = -1;
    b.result.created = true;
    b.result.child_pid = FAKE_PID;
    state_advance(&b, G1_BS_CHILD_CREATED);
    for (size_t i = 1; i < COUNT(ticks); ++i) ticks[i] = now;
    ticks[0] = winner;
    worker_fault_now(&w, G1_BF_CAPTURE);
    if (earlier) {
        CHECK(!g1_backend_fault(&b, G1_BF_EXTERNAL, earlier));
        CHECK(!g1_backend_fault(&b, G1_BF_SETUP, winner));
    }
    uint64_t first = earlier ? earlier : (winner < S(500) ? winner : S(500));
    CHECK(atomic_load(&b.earliest_fault_ns) == first);
    CHECK(atomic_load(&b.cleanup_deadline_ns) == first + S(10));
}

static void phase_finish(uint64_t winner)
{
    CHECK(!b.result.reaped && !init_test_closes());
    printf("%s signals=%u term=%d kill=%d polls=%u spanNs=%ld\n", name,
           signals, b.result.term_attempted, b.result.kill_attempted, polls, span);
    if (winner >= S(500)) finish_case(G1_BF_TIMEOUT, S(500), true);
    else finish_case(G1_BF_CAPTURE, winner, true);
}

static void phase_boundaries(void)
{
    static const struct {
        const char *label;
        uint64_t winner, earlier, now;
        int expected;
    } tests[] = {
        {"phase_single", S(225), 0, S(226), SIGTERM},
        {"phase_before", S(224), S(220), S(225) - 1, SIGTERM},
        {"phase_exact", S(225), S(220), S(225), SIGKILL},
        {"phase_late", S(225), S(220), S(226), SIGKILL},
        {"phase_final", S(225), S(220), S(230), 0},
        {"phase_attempt_clamp", S(503), 0, S(505), SIGKILL}
    };
    for (size_t i = 0; i < COUNT(tests); ++i) {
        phase_setup(tests[i].label, tests[i].winner, tests[i].earlier, tests[i].now);
        cleanup_signals(&w);
        cleanup_signals(&w); /* No duplicate on a second visit. */
        CHECK(signals == (unsigned)(tests[i].expected != 0) && selected == tests[i].expected);
        CHECK(b.result.term_attempted == (selected == SIGTERM));
        CHECK(b.result.kill_attempted == (selected == SIGKILL));
        CHECK(b.result.signals_closed == (selected == SIGKILL));
        CHECK(b.result.cleanup_expired == !tests[i].expected);
        CHECK(atomic_load(&b.kill_started_ns) == (selected == SIGKILL ? tests[i].now : 0));
        if (tests[i].expected == SIGKILL) {
            /* A KILL at 226 s must not move the original 230 s stop to 231 s. */
            uint64_t end = tests[i].earlier ? tests[i].earlier + S(10) : S(510);
            for (size_t j = reads; j < COUNT(ticks); ++j) ticks[j] = end;
            poll_events(&w);
            CHECK(!polls && w.stopped && b.result.cleanup_expired);
        }
        phase_finish(tests[i].winner);
    }

    phase_setup("phase_poll_competing", S(224), S(220), S(225) - 1);
    b.result.setup_proved = true;
    cleanup_signals(&w);
    CHECK(signals == 1 && selected == SIGTERM);
    poll_events(&w);
    CHECK(polls == 1 && span == 1 && b.result.poll_calls == 1);
    for (size_t i = reads; i < COUNT(ticks); ++i) ticks[i] = S(225);
    poll_events(&w); /* Never sleep through a due escalation. */
    CHECK(polls == 1 || (polls == 2 && !span));
    cleanup_signals(&w);
    CHECK(signals == 2 && selected == SIGKILL && b.result.signals_closed);
    CHECK(atomic_load(&b.kill_started_ns) == S(225));
    phase_finish(S(224));

    phase_setup("phase_supplied_cap", S(224), 0, S(226) - 1);
    atomic_min_nonzero(&b.cleanup_deadline_ns, S(226));
    cleanup_signals(&w);
    CHECK(signals == 1 && selected == SIGTERM); /* Final cap is not a fault. */
    poll_events(&w);
    CHECK(polls == 1 && span == 1);
    phase_finish(S(224));

    phase_setup("phase_pending_kill", S(220), 0, S(222));
    /* KILL time is already visible before the command CAS. */
    atomic_store(&b.kill_started_ns, S(221));
    poll_events(&w);
    CHECK(polls == 1 && !span);
    cleanup_signals(&w);
    CHECK(signals == 1 && selected == SIGKILL && b.result.signals_closed);
    poll_events(&w);
    CHECK(polls == 2 && span == (long)G1_EVENT_SLICE_NS);
    phase_finish(S(220));

    phase_setup("phase_origin_published", S(225), 0, S(230));
    /* Model an earlier proposer preempted before reducing the final cap. */
    atomic_store(&b.earliest_fault_ns, S(220));
    cleanup_signals(&w);
    CHECK(!signals && w.stopped && b.result.cleanup_expired);
    phase_finish(S(225));

    phase_setup("phase_early_kill", S(220), 0, S(222));
    atomic_store(&b.kill_started_ns, S(221));
    atomic_store(&b.command, G1_BC_KILL);
    cleanup_signals(&w);
    CHECK(signals == 1 && selected == SIGKILL && b.result.signals_closed);
    CHECK(atomic_load(&b.kill_started_ns) == S(221));
    for (size_t i = reads; i < COUNT(ticks); ++i) ticks[i] = S(226) - 1;
    poll_events(&w);
    CHECK(polls == 1 && span == 1);
    for (size_t i = reads; i < COUNT(ticks); ++i) ticks[i] = S(226);
    poll_events(&w);
    CHECK(polls == 1 && w.stopped && b.result.cleanup_expired);
    phase_finish(S(220));
}

/* Odd numbered reads precede a close. Even reads follow its return. The
 * unmodified script supplies valid in-budget ticks after every denial. */
static void cleanup_closes(void)
{
    enum effect { BASE, KILL, SUPPLIED, STOP, UNCERTAIN };
    static const struct {
        const char *label;
        enum effect effect;
        unsigned at;
        uint64_t sample;
        bool expired;
    } tests[] = {
        {"pre_expiry", BASE, 1, S(230), true},
        {"post_expiry", BASE, 2, S(230), true},
        {"pre_late", BASE, 3, S(231), true},
        {"post_last_expiry", BASE, 22, S(230), true},
        {"pre_kill", KILL, 1, S(226), true},
        {"post_kill", KILL, 2, S(226), true},
        {"pre_supplied", SUPPLIED, 1, S(224), true},
        {"post_supplied", SUPPLIED, 2, S(224), true},
        {"pre_zero", BASE, 1, 0, false},
        {"post_zero", BASE, 2, 0, false},
        {"pre_max", BASE, 1, UINT64_MAX, false},
        {"post_max", BASE, 2, UINT64_MAX, false},
        {"pre_rollback", BASE, 3, S(222), false},
        {"post_rollback", BASE, 2, S(221), false},
        {"post_last_rollback", BASE, 22, S(222), false},
        {"pre_stop", STOP, 1, S(222), false},
        {"post_stop", STOP, 2, S(222), false},
        {"uncertain_post_expiry", UNCERTAIN, 2, S(230), true},
        {"uncertain_post_rollback", UNCERTAIN, 2, S(221), false}
    };
    for (size_t i = 0; i < COUNT(tests); ++i) {
        unsigned at = tests[i].at;
        enum effect effect = tests[i].effect;
        setup(tests[i].label, false, S(222));
        ticks[at - 1] = tests[i].sample;
        /* With both bounds present, the supplied cutoff is earlier. */
        if (effect == KILL || effect == SUPPLIED) {
            atomic_store(&b.kill_started_ns, S(221));
            atomic_store(&b.command, G1_BC_KILL);
        }
        if (effect == SUPPLIED) atomic_min_nonzero(&b.cleanup_deadline_ns, S(224));
        if (effect == STOP) stop_on = at;
        if (effect == UNCERTAIN) init_test_uncertain_close();
        close_all(&w);
        CHECK(b.result.cleanup_expired == tests[i].expired);
        check_slots(at / 2, effect == UNCERTAIN, 0);
        check_terminal(at, at / 2, effect == UNCERTAIN);
        CHECK(atomic_load(&b.cleanup_deadline_ns) == (effect == SUPPLIED ? S(224) : S(230)));
        finish(G1_BF_EXTERNAL, S(220));
    }

    setup("close_owned_post_denied", false, S(222));
    ticks[1] = S(230);
    CHECK(!close_owned(&w, slots[0]));
    CHECK(b.result.cleanup_expired);
    check_terminal(2, 1, false);
    finish(G1_BF_EXTERNAL, S(220));

    setup("last_checked_close", false, S(222));
    ticks[21] = S(230) - 1;
    ticks[22] = S(221); /* An extra unchecked sample would regress. */
    close_all(&w);
    CHECK(reads == 22 && !b.result.cleanup_expired);
    check_slots(11, false, S(230) - 1);
    finish(G1_BF_EXTERNAL, S(220));

    setup("uncertain_no_retry", true, S(250));
    init_test_uncertain_close();
    close_all(&w);
    CHECK(reads == 22);
    check_slots(11, true, 0);
    CHECK(!close_owned(&w, slots[0]));
    close_all(&w);
    CHECK(reads == 22);
    check_slots(11, true, 0);
    finish(G1_BF_CLOSE, ticks[1]);
}

static void preclosed(const char *label, uint64_t final, bool valid)
{
    setup(label, false, S(222));
    for (size_t i = 0; i < COUNT(slots); ++i) CHECK(close_owned(&w, slots[i]));
    CHECK(reads == 22);
    ticks[22] = final;
    close_all(&w);
    CHECK(reads == 23);
    CHECK(b.result.cleanup_expired == (final == S(230)));
    check_slots(11, false, valid ? final : 0);
    if (!valid) check_terminal(23, 11, false);
    finish(G1_BF_EXTERNAL, S(220));
}

int main(void)
{
    normal_gates();
    mixed_samples();
    cleanup_closes();
    preclosed("preclosed_checked", S(223), true);
    preclosed("preclosed_rollback", S(221), false);
    preclosed("preclosed_expiry", S(230), false);
    phase_boundaries();
    printf("worker: %u cases, %u checks, %u failures\n", cases, checks, failures);
    return failures ? 1 : 0;
}
