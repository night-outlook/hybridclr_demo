#ifndef P01_DRIVER_SOURCE_HOST_TEST
#error "source-host initialization test only"
#endif

/* Exercise the real setup helper. Count ticks inside (not just around)
 * g1_backend_init. Simulate thread creation without taking a worker address. */
#define _POSIX_C_SOURCE 200809L
#include "backend_darwin.h"
#include <pthread.h>
#include <stdio.h>
static int observed_init(struct g1_backend *, const struct g1_backend_config *);
static int simulated_create(void *);
#define g1_backend_init observed_init
#define pthread_create(t, a, fn, arg) \
    ((void)sizeof(t), (void)sizeof(&(fn)), simulated_create(arg))
#include "driver.c"
#undef pthread_create
#undef g1_backend_init

void init_test_reset(int);
unsigned init_test_pipes(void);
unsigned init_test_closes(void);
unsigned init_test_audits(void);
void init_test_uncertain_close(void);

#define S(n) ((uint64_t)(n) * P01_NS)
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define CHECK(expr) do { \
    ++checks; \
    if (!(expr)) { \
        fprintf(stderr, "%s:%d: %s: %s\n", __FILE__, __LINE__, test->name, #expr); \
        ++failures; \
    } \
} while (0)

/* Seconds except UINT64_MAX. After three samples, zero padding
 * repeats the last supplied value up to the hard read cap.
 * Read counts end at setup_backend return, including guarded closes. */
enum effect { OK, QUEUE_ERROR, THREAD_ERROR, CLOSE_ERROR, EARLIER_FAULT, EARLY_KILL, STOP };
struct scenario {
    const char *name;
    enum effect effect;
    uint64_t samples[5];
    enum p01_fault reason;
    unsigned tau, reads, creates, closes;
};
static const struct scenario suite[] = {
    {"monotone", OK, {190,200,201}, P01_FAULT_NONE, 0,3,1,0},
    {"equal", OK, {190,190,190}, P01_FAULT_NONE, 0,3,1,0},
    {"pre_zero", OK, {0}, P01_FAULT_CLOCK, 180,1,0,0},
    {"pre_max", OK, {UINT64_MAX}, P01_FAULT_CLOCK, 180,1,0,0},
    {"pre_rollback", OK, {179}, P01_FAULT_CLOCK, 180,1,0,0},
    {"pre_cutoff", OK, {220}, P01_FAULT_SETUP, 220,1,0,0},
    {"post_rollback", OK, {190,185,200,201}, P01_FAULT_CLOCK, 190,3,0,0},
    {"high_then_rollback", OK, {190,210,200,201}, P01_FAULT_CLOCK, 210,3,1,0},
    {"post_max", OK, {190,UINT64_MAX,200,201}, P01_FAULT_CLOCK, 190,3,0,0},
    {"post_expiry", OK, {190,230,200,201}, P01_FAULT_SETUP, 220,3,0,0},
    {"post_zero", OK, {190,0,191}, P01_FAULT_CLOCK, 190,24,0,11},
    {"post_cutoff", OK, {190,220,221}, P01_FAULT_SETUP, 220,24,0,11},
    {"launch_zero", OK, {190,200,0}, P01_FAULT_CLOCK, 200,3,1,0},
    {"launch_max", OK, {190,200,UINT64_MAX}, P01_FAULT_CLOCK, 200,3,1,0},
    {"launch_cutoff", OK, {190,200,220}, P01_FAULT_SETUP, 220,3,1,0},
    {"launch_expiry", OK, {190,200,230}, P01_FAULT_SETUP, 220,3,1,0},
    {"partial_init", QUEUE_ERROR, {190,200,201}, P01_FAULT_SETUP, 200,22,0,10},
    {"partial_expired", QUEUE_ERROR, {190,230,200}, P01_FAULT_SETUP, 220,3,0,0},
    {"thread_error", THREAD_ERROR, {190,200,201,202}, P01_FAULT_SETUP, 201,25,1,11},
    {"uncertain_close", CLOSE_ERROR, {190,220,221}, P01_FAULT_SETUP, 220,24,0,11},
    {"expiry_then_rollback", OK, {190,220,230,225}, P01_FAULT_SETUP, 220,3,0,0},
    {"post_close_expiry", OK, {190,220,221,230,225}, P01_FAULT_SETUP, 220,4,0,1},
    {"post_close_rollback", OK, {190,220,222,221,223}, P01_FAULT_SETUP, 220,4,0,1},
    {"earlier_shared", EARLIER_FAULT, {190,200,205}, P01_FAULT_INTERRUPTED, 195,3,0,0},
    {"kill_ceiling", EARLY_KILL, {190,220,226}, P01_FAULT_SETUP, 220,3,0,0},
    {"stop", STOP, {190,220,221}, P01_FAULT_SETUP, 220,3,0,0}
};

static const struct scenario *test;
static struct driver d;
static unsigned checks, failures, reads, init_calls, inside_ticks, creates;
static bool inside;
static uint64_t samples[32];

uint64_t init_test_clock(void)
{
    if (reads >= COUNT(samples)) {
        fprintf(stderr, "%s: exhausted bounded clock\n", test->name);
        _Exit(3);
    }
    if (inside) ++inside_ticks;
    if (reads == 2 && test->effect == EARLY_KILL)
        atomic_store(&d.backend.kill_started_ns, S(221));
    if (reads == 2 && test->effect == STOP)
        atomic_store(&d.backend.command, G1_BC_STOP);
    return samples[reads++];
}

static int observed_init(struct g1_backend *b, const struct g1_backend_config *config)
{
    int rc;
    ++init_calls;
    inside = true;
    rc = g1_backend_init(b, config);
    inside = false;
    CHECK(inside_ticks == 0);
    CHECK(rc == (test->effect == QUEUE_ERROR ? EMFILE : 0));
    CHECK(init_test_closes() == 0);
    if (test->effect == EARLIER_FAULT)
        controller_fault(&d, P01_FAULT_INTERRUPTED, S(195));
    return rc;
}

static int simulated_create(void *arg)
{
    ++creates;
    CHECK(arg == &d.backend);
    CHECK(atomic_load(&d.backend.state) == G1_BS_READY);
    CHECK(!atomic_load(&d.shared_first_fault_ns));
    CHECK(!atomic_load(&d.launch_ready));
    return test->effect == THREAD_ERROR ? EAGAIN : 0;
}

/* Give the live predicate otherwise successful synthetic publications.
 * A fault must defeat even this stronger, deliberately contradictory input. */
static void check_exit_latch(void)
{
    p01_control c;
    CHECK(p01_control_init(&c, S(100), 120) == 0);
    CHECK(p01_control_submit(&c, S(202), true) == 0);
    CHECK(p01_control_process_complete(&c, S(240), true, true) == 0);
    CHECK(p01_control_retained(&c, S(241), true) == 0);
    CHECK(p01_control_accepted(&c));
    if (!init_calls) {
        atomic_init(&d.backend.first_fault_ns, 0);
        atomic_init(&d.backend.done, false);
    }
    atomic_store(&d.backend_initialized, 1);
    atomic_store(&d.backend.done, true);
    atomic_store(&d.process_done, 1);
    atomic_store(&d.process_clean, 1);
    atomic_store(&d.packet_clean, 1);
    atomic_store(&d.retention_done, 1);
    atomic_store(&d.retention_clean, 1);
    atomic_store(&d.orchestration_done, 1);
    CHECK(process_exit_ready(&d, &c, S(241), S(242)) == !test->tau);
}

static void run_case(unsigned mode)
{
    static char *argv[] = {"synthetic", NULL}, *envp[] = {"LANG=C", NULL};
    uint64_t tau = S(test->tau);
    bool transferred, initialized = test->reads > 1;
    bool worker = test->creates && test->effect != THREAD_ERROR;
    unsigned i, boundary_reads, observed_reason;
    memset(&d, 0, sizeof(d));
    initialize_atomics(&d);
    atomic_init(&interrupted, 0);
    d.mode = d.request.mode = mode;
    d.orchestration_last_ns = S(180);
    atomic_store(&d.setup_start_ns, S(100));
    atomic_store(&d.setup_end_ns, S(220));
    atomic_store(&d.prepared, 1);
    d.backend_config = (struct g1_backend_config){
        "synthetic", argv, envp, "/", (const uint8_t *)"x", 1, 64
    };
    init_test_reset(test->effect == QUEUE_ERROR);
    if (test->effect == CLOSE_ERROR) init_test_uncertain_close();
    reads = init_calls = inside_ticks = creates = 0;
    for (i = 0; i < COUNT(samples); ++i) {
        uint64_t t = i < COUNT(test->samples) ? test->samples[i] : 0;
        samples[i] = i >= 3 && !t ? samples[i - 1] : t == UINT64_MAX ? t : S(t);
    }
    CHECK(g1_backend_clock_init() == 0);
    CHECK(!reads);
    transferred = setup_backend(&d);
    boundary_reads = reads;
    CHECK(transferred == worker);
    CHECK(reads == test->reads);
    CHECK(creates == test->creates);
    CHECK(init_calls == (unsigned)initialized);
    CHECK(!inside_ticks);
    CHECK(atomic_load(&d.backend_initialized) == (unsigned)initialized);
    CHECK(init_test_pipes() == (initialized ? 5u : 0u));
    CHECK(init_test_audits() == (!initialized ? 0u : test->effect == QUEUE_ERROR ? 1u : 2u));
    CHECK(init_test_closes() == test->closes);
    CHECK(atomic_load(&d.launch_ready) == !tau);
    CHECK(!atomic_load(&d.attempt_armed));
    CHECK(atomic_load(&d.shared_first_fault_ns) == tau);
    uint64_t observed = atomic_load(&d.shared_first_fault_ns);
    observed_reason = observed ? (unsigned)fault_reason(&d, observed) : P01_FAULT_NONE;
    if (initialized) {
        struct g1_backend *b = &d.backend;
        CHECK(!atomic_load(&b->start) && !atomic_load(&b->submitted));
        CHECK(atomic_load(&b->first_fault_ns) == tau);
        CHECK(atomic_load(&b->done) == !worker);
        if (tau) CHECK(atomic_load(&b->cleanup_deadline_ns) == tau + S(10));
        if (!worker) {
            bool complete = test->closes == (test->effect == QUEUE_ERROR ? 10u : 11u)
                            && test->effect != CLOSE_ERROR;
            CHECK(atomic_load(&b->state) == G1_BS_FINISHED);
            CHECK(b->result.all_parent_pipes_closed == complete);
            CHECK(b->result.final_close_ns == (complete ? d.orchestration_last_ns : 0));
            CHECK(b->result.close_uncertain == (test->effect == CLOSE_ERROR));
            if (test->effect == CLOSE_ERROR) CHECK(b->stdin_pipe[0] == -2);
            if (test->effect == EARLY_KILL || d.orchestration_last_ns >= tau + S(10))
                CHECK(b->result.cleanup_expired);
            g1_backend_abort_setup(b, setup_close_time, &d);
            CHECK(reads == test->reads && init_test_closes() == test->closes);
        }
    }
    if (tau) {
        p01_control c;
        CHECK(observed_reason == test->reason);
        CHECK(cleanup_deadline(&d, tau) == tau + S(10));
        /* Consume any supplied recovery tail, then a valid later sample.
         * Neither may reopen launch or move the permanent fault forward. */
        if (reads < COUNT(test->samples) && test->samples[reads])
            CHECK(worker_guard(&d, 0) != 0);
        samples[reads] = d.orchestration_last_ns + 1;
        CHECK(worker_guard(&d, 0) != 0);
        CHECK(atomic_load(&d.shared_first_fault_ns) == tau);
        CHECK(!atomic_load(&d.launch_ready));
        CHECK(init_test_closes() == test->closes);
        CHECK(p01_control_init(&c, S(100), 120) == 0);
        p01_control_fault(&c, test->reason, tau);
        CHECK(c.cleanup_end_ns == tau + S(10));
        CHECK(p01_control_submit(&c, tau + 1, true) != 0);
        CHECK(!c.attempts && !p01_control_accepted(&c));
        CHECK(p01_control_tick(&c, tau + S(10)) & P01_ACTION_STOP);
    } else {
        CHECK(d.orchestration_last_ns == samples[2]);
    }
    check_exit_latch();
    printf("%s mode=%u ticksInInit=%u boundaryReads=%u creates=%u closes=%u "
           "launch=%u tau=%llu reason=%u failures=%u\n",
           test->name, mode, inside_ticks, boundary_reads, creates, init_test_closes(),
           atomic_load(&d.launch_ready), (unsigned long long)observed,
           observed_reason, failures);
}

int main(void)
{
    for (size_t i = 0; i < COUNT(suite); ++i) {
        test = &suite[i];
        run_case(P01_MODE_QUALIFY);
        run_case(P01_MODE_CALL);
    }
    printf("init: %zu scenarios x 2 modes, %u checks, %u failures\n",
           COUNT(suite), checks, failures);
    return failures ? 1 : 0;
}
