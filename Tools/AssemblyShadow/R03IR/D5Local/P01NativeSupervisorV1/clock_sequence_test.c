#ifndef P01_DRIVER_SOURCE_HOST_TEST
#error "clock_sequence_test.c is test-only; never compile into the native supervisor"
#endif

/* Primary regressions for G1-IR-01, not an independent review or native run.
 * Include the exact driver translation unit. Section GC removes the production
 * entry, backend, worker, fixture-entry, private-I/O and reader paths. Only
 * immutable constructed facts, real pure classifiers, and transport doubles
 * are used. No filesystem store implementation is linked or executed. */
#include "driver.c"
#include <stdio.h>

#define S(n) ((uint64_t)(n) * P01_NS)
#define ARRAY_COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define CHECK(expression) do { \
    ++checks; \
    if (!(expression)) { \
        ++failures; \
        fprintf(stderr, "%s:%d: %s: %s\n", __FILE__, __LINE__, case_name, #expression); \
    } \
} while (0)
#define PUB(field, value) atomic_store_explicit(&probe.field, value, memory_order_release)

enum operation { SNAPSHOT, FINISH, PRIVATE_IO, RETAIN, CLEANUP_10, CLEANUP_KILL_5 };
struct clock_case {
    const char *name;
    enum operation operation;
    uint64_t samples[4];
    size_t sample_count;
    uint64_t first_fault;
    enum p01_fault reason;
};

/* The first four sample lists are the published independent counterexamples.
 * A helper may return before consuming the full list; every read it does make
 * must consume the next listed value. Exhaustion is a hard test failure. */
static const struct clock_case cases[] = {
    {"snapshot_rollback", SNAPSHOT, {S(200), S(195), S(202)}, 3, S(200), P01_FAULT_CLOCK},
    {"finish_rollback", FINISH, {S(185), S(200), S(201), S(202)}, 4, S(190), P01_FAULT_CLOCK},
    {"finish_untracked_high", FINISH, {S(210), S(200), S(201), S(202)}, 4, S(210), P01_FAULT_CLOCK},
    {"finish_deadline", FINISH, {S(405), S(200), S(201), S(202)}, 4, S(400), P01_FAULT_DEADLINE},
    {"snapshot_monotone", SNAPSHOT, {S(200), S(201), S(202)}, 3, 0, P01_FAULT_NONE},
    {"finish_monotone", FINISH, {S(200), S(201), S(202), S(203)}, 4, 0, P01_FAULT_NONE},
    {"snapshot_guard_zero", SNAPSHOT, {0, S(201), S(202)}, 3, S(190), P01_FAULT_CLOCK},
    {"snapshot_guard_max", SNAPSHOT, {UINT64_MAX, S(201), S(202)}, 3, S(190), P01_FAULT_CLOCK},
    {"snapshot_terminal_zero", SNAPSHOT, {S(200), 0, S(202)}, 3, S(200), P01_FAULT_CLOCK},
    {"snapshot_terminal_max", SNAPSHOT, {S(200), UINT64_MAX, S(202)}, 3, S(200), P01_FAULT_CLOCK},
    {"snapshot_guard_deadline", SNAPSHOT, {S(400), S(401), S(402)}, 3, S(400), P01_FAULT_DEADLINE},
    {"snapshot_terminal_deadline", SNAPSHOT, {S(200), S(400), S(401)}, 3, S(400), P01_FAULT_DEADLINE},
    {"snapshot_terminal_late", SNAPSHOT, {S(200), S(405), S(406)}, 3, S(400), P01_FAULT_DEADLINE},
    {"finish_completion_zero", FINISH, {0, S(200), S(201), S(202)}, 4, S(190), P01_FAULT_CLOCK},
    {"finish_completion_max", FINISH, {UINT64_MAX, S(200), S(201), S(202)}, 4, S(190), P01_FAULT_CLOCK},
    {"finish_snapshot_zero", FINISH, {S(200), 0, S(201), S(202)}, 4, S(200), P01_FAULT_CLOCK},
    {"finish_snapshot_max", FINISH, {S(200), UINT64_MAX, S(201), S(202)}, 4, S(200), P01_FAULT_CLOCK},
    {"finish_snapshot_deadline", FINISH, {S(200), S(400), S(401), S(402)}, 4, S(400), P01_FAULT_DEADLINE},
    {"finish_terminal_rollback", FINISH, {S(200), S(201), S(195), S(202)}, 4, S(201), P01_FAULT_CLOCK},
    {"finish_terminal_zero", FINISH, {S(200), S(201), 0, S(202)}, 4, S(201), P01_FAULT_CLOCK},
    {"finish_terminal_max", FINISH, {S(200), S(201), UINT64_MAX, S(202)}, 4, S(201), P01_FAULT_CLOCK},
    {"finish_terminal_deadline", FINISH, {S(200), S(399), S(400), S(401)}, 4, S(400), P01_FAULT_DEADLINE},
    {"private_monotone", PRIVATE_IO, {S(200)}, 1, 0, P01_FAULT_NONE},
    {"private_zero", PRIVATE_IO, {0}, 1, S(190), P01_FAULT_CLOCK},
    {"private_max", PRIVATE_IO, {UINT64_MAX}, 1, S(190), P01_FAULT_CLOCK},
    {"private_rollback", PRIVATE_IO, {S(185)}, 1, S(190), P01_FAULT_CLOCK},
    {"private_deadline", PRIVATE_IO, {S(400)}, 1, S(400), P01_FAULT_DEADLINE},
    {"retain_monotone", RETAIN, {S(200), S(201)}, 2, 0, P01_FAULT_NONE},
    {"retain_rollback", RETAIN, {S(200), S(195), S(202)}, 3, S(200), P01_FAULT_CLOCK},
    {"retain_zero", RETAIN, {S(200), 0, S(202)}, 3, S(200), P01_FAULT_CLOCK},
    {"retain_max", RETAIN, {S(200), UINT64_MAX, S(202)}, 3, S(200), P01_FAULT_CLOCK},
    {"retain_deadline", RETAIN, {S(200), S(400), S(401)}, 3, S(400), P01_FAULT_DEADLINE},
    {"cleanup_first_fault_10", CLEANUP_10, {S(200), S(195), S(202)}, 3, S(200), P01_FAULT_CLOCK},
    {"cleanup_early_kill_5", CLEANUP_KILL_5, {S(200), S(195), S(202)}, 3, S(200), P01_FAULT_CLOCK}
};

static struct driver probe;
static struct p01_private_io_status status_stub;
static struct p01_store_result finalize_stub;
static const char *case_name;
static uint64_t script[8], trace[64], submitted_deadline;
static size_t script_count, script_used, clock_calls;
static unsigned checks, failures, backend_fault_calls;
static unsigned store_submit_calls, store_get_calls, store_tighten_calls;
static bool permit_store_transport;

/* Transport-only doubles. No process, filesystem, thread or reader API. */
uint64_t g1_backend_clock_ns(void)
{
    if (script_used == script_count || clock_calls == ARRAY_COUNT(trace)) {
        fprintf(stderr, "%s: finite clock script exhausted after %zu/%zu reads\n",
                case_name, script_used, clock_calls);
        _Exit(3);
    }
    trace[clock_calls++] = script[script_used];
    return script[script_used++];
}

bool g1_backend_fault(struct g1_backend *backend,
                      enum g1_backend_fault reason, uint64_t when)
{
    (void)backend; (void)reason; (void)when;
    ++backend_fault_calls;
    return true;
}

void p01_private_io_status_get(struct p01_private_io_status *out)
{
    *out = status_stub;
}

int p01_store_submit_finalize(struct p01_store *store,
                              const struct p01_store_snapshot *snapshot,
                              uint64_t deadline)
{
    (void)store; (void)snapshot;
    ++store_submit_calls;
    submitted_deadline = deadline;
    return permit_store_transport ? P01_STORE_OK : P01_STORE_BAD_STATE;
}

int p01_store_get_finalize(const struct p01_store *store,
                           struct p01_store_result *result)
{
    (void)store;
    ++store_get_calls;
    *result = finalize_stub;
    return 1; /* One constructed acknowledgement; no polling or store worker. */
}

void p01_store_tighten_deadline(struct p01_store *store, uint64_t deadline)
{
    (void)store; (void)deadline;
    ++store_tighten_calls;
}

static void set_script(const uint64_t *samples, size_t count)
{
    CHECK(count && count <= ARRAY_COUNT(script));
    memcpy(script, samples, count * sizeof(*samples));
    script_count = count;
    script_used = 0;
}

static void constant_script(uint64_t now)
{
    const uint64_t samples[] = {now, now, now, now, now, now, now, now};
    set_script(samples, ARRAY_COUNT(samples));
}

static void initialize(const struct clock_case *test)
{
    static const char output[] =
        "{\"kind\":\"SyntheticNativeObservation\",\"inputBytes\":10,"
        "\"runtimeAdmitted\":false,\"callerQualified\":false}\n";
    struct g1_backend_result *r = &probe.backend.result;
    memset(&probe, 0, sizeof(probe));
    initialize_atomics(&probe);
    atomic_init(&probe.backend.done, true);
    atomic_init(&probe.backend.first_fault, G1_BF_NONE);
    atomic_init(&probe.backend.first_fault_ns, 0);
    atomic_init(&probe.backend.earliest_fault_ns, 0);
    atomic_init(&probe.backend.kill_started_ns, 0);
    atomic_init(&interrupted, 0);
    probe.mode = probe.request.mode = P01_MODE_QUALIFY;
    probe.request.fixture_case = 1;
    probe.input_length = 10;
    memset(probe.request_sha256, 'a', 64);
    memset(probe.request.input_sha256, 'b', 64);
    probe.private_status_present[0] = true;
    probe.private_status_ns[0] = S(105);
    probe.orchestration_last_ns = S(190);
    probe.backend_timing_complete = true;
    PUB(setup_start_ns, S(90)); PUB(setup_end_ns, S(210));
    PUB(attempt_t0_ns, S(100)); PUB(attempt_end_ns, S(400));
    PUB(attempt_armed, 1); PUB(backend_initialized, 1); PUB(process_clean, 1);
    r->child_pid = r->child_pgid = 42;
    r->fork_returned = r->created = r->setup_proved = true;
    r->exec_observed = r->control_eof = r->input_closed = true;
    r->stdout_eof = r->stderr_eof = true;
    r->stdout_complete = r->stderr_complete = true;
    r->signals_closed = r->reaped = r->all_parent_pipes_closed = true;
    r->input_written = 10; r->wait_status = 2 << 8;
    r->fork_return_ns = S(110); r->setup_observed_ns = S(120);
    r->exec_observed_ns = S(130); r->input_close_ns = S(140);
    r->stdout_eof_ns = S(150); r->stderr_eof_ns = S(151);
    r->reap_ns = S(160); r->final_close_ns = S(170);
    r->stdout_len = sizeof(output) - 1;
    memcpy(r->stdout_bytes, output, sizeof(output) - 1);
    memset(&status_stub, 0, sizeof(status_stub));
    status_stub.closed_count = 1;
    status_stub.written_bytes = 16;
    memset(&finalize_stub, 0, sizeof(finalize_stub));
    finalize_stub.code = P01_STORE_OK;
    finalize_stub.consumed = finalize_stub.complete = 1;
    finalize_stub.closed_descriptors = 255u;
    finalize_stub.durable_files = 63u;
    if (test->operation == PRIVATE_IO) {
        probe.mode = probe.request.mode = P01_MODE_OBSERVE;
        PUB(attempt_armed, 0); PUB(observe_go, 1);
        PUB(observe_start_ns, S(100)); PUB(observe_end_ns, S(400));
        PUB(observe_total_ns, S(300)); PUB(observe_cleanup_ns, S(30));
    } else if (test->operation == RETAIN) {
        PUB(prepared, 1);
        permit_store_transport = true;
    }
    set_script(test->samples, test->sample_count);
}

static void check_fault(const struct clock_case *test)
{
    CHECK(atomic_load(&probe.shared_first_fault_ns) == test->first_fault);
    if (test->first_fault) {
        CHECK(fault_reason(&probe, test->first_fault) == test->reason);
        CHECK(backend_fault_calls != 0);
    } else {
        CHECK(backend_fault_calls == 0);
    }
    CHECK(active_deadline(&probe) == S(400));
}

static void check_snapshot(bool returned, const struct clock_case *test)
{
    if (test->first_fault) {
        CHECK(!returned || probe.snapshot.first_fault_ns == test->first_fault);
        CHECK(!returned || probe.snapshot.first_fault_code == (uint32_t)test->reason);
        CHECK(!(returned && probe.snapshot.events_complete &&
                !probe.snapshot.first_fault_ns));
    } else {
        CHECK(returned);
        CHECK(probe.snapshot.events_complete);
        CHECK(!probe.snapshot.first_fault_ns);
        CHECK(probe.snapshot.snapshot_ns >= S(190));
        CHECK(probe.snapshot.snapshot_ns <= probe.orchestration_last_ns);
    }
}

static void check_finished(bool clean)
{
    CHECK(atomic_load(&probe.process_done) == 1);
    CHECK(atomic_load(&probe.process_clean) == (unsigned)clean);
    CHECK(atomic_load(&probe.packet_clean) == (unsigned)clean);
}

/* An otherwise accepted, independently constructed controller and late clean
 * publications cannot erase the driver's permanent fault. This is a pure exit
 * predicate check, not evidence of a production exit or admission decision. */
static void check_exit_gate(const struct clock_case *test)
{
    p01_control control;
    uint64_t now = probe.orchestration_last_ns;
    CHECK(!p01_control_init(&control, S(90), 120));
    CHECK(!p01_control_submit(&control, S(100), true));
    CHECK(!p01_control_process_complete(&control, S(180), true, true));
    CHECK(!p01_control_retained(&control, S(181), true));
    CHECK(p01_control_accepted(&control));
    PUB(process_done, 1); PUB(process_clean, 1); PUB(packet_clean, 1);
    PUB(retention_done, 1); PUB(retention_clean, 1); PUB(orchestration_done, 1);
    PUB(observe_clean, 1); PUB(observe_retained, 1);
    if (test->operation == PRIVATE_IO) {
        CHECK(observation_exit_ready(&probe, now, now) == !test->first_fault);
        /* A pre-cutoff fresh pair isolates the permanent-fault gate even if
         * the scripted recovery has already crossed the original cutoff. */
        CHECK(observation_exit_ready(&probe, S(190), S(191)) == !test->first_fault);
    } else {
        CHECK(process_exit_ready(&probe, &control, now, now) == !test->first_fault);
        CHECK(process_exit_ready(&probe, &control, S(190), S(191)) == !test->first_fault);
    }
    check_fault(test);
}

static void recovery(const struct clock_case *test)
{
    uint64_t now = probe.orchestration_last_ns;
    uint64_t cutoff = cleanup_deadline(&probe, test->first_fault);
    if (now < test->first_fault) now = test->first_fault;
    now += S(1);
    constant_script(now);
    CHECK(worker_guard(&probe, 0) == -1);
    check_fault(test);
    CHECK(cleanup_deadline(&probe, test->first_fault) == cutoff);
    constant_script(now + S(1));
    if (test->operation == PRIVATE_IO) {
        (void)private_io_complete(&probe, 3, 0, P01_FAULT_STORAGE);
    } else if (test->operation == RETAIN) {
        retain_snapshot(&probe);
        CHECK(!atomic_load(&probe.retention_clean));
    } else {
        check_snapshot(make_snapshot(&probe, true, P01_PACKET_INVALID), test);
        constant_script(now + S(2));
        finish_process(&probe, true);
        check_finished(false);
    }
    check_fault(test);
    CHECK(cleanup_deadline(&probe, test->first_fault) == cutoff);
}

static void check_cleanup_limits(const struct clock_case *test)
{
    uint64_t cutoff = S(210);
    CHECK(cleanup_deadline(&probe, S(200)) == cutoff);
    if (test->operation == CLEANUP_KILL_5) {
        min_nonzero(&probe.kill_started_ns, S(201));
        atomic_store(&probe.backend.kill_started_ns, S(201));
        cutoff = S(206);
        CHECK(cleanup_deadline(&probe, S(200)) == cutoff);
        min_nonzero(&probe.kill_started_ns, S(203));
        CHECK(atomic_load(&probe.kill_started_ns) == S(201));
    }
    constant_script(S(201));
    CHECK(worker_guard(&probe, 0) == -1);
    CHECK(worker_guard(&probe, 1) == 0);
    constant_script(S(202));
    finish_process(&probe, true);
    check_finished(false);
    controller_fault(&probe, P01_FAULT_STORAGE, S(203));
    orchestration_fault(&probe, P01_FAULT_PROCESS, S(204));
    check_fault(test);
    CHECK(cleanup_deadline(&probe, S(200)) == cutoff);
    constant_script(cutoff - 1);
    CHECK(worker_guard(&probe, 1) == 0);
    CHECK(!cleanup_expired(&probe, cutoff - 1));
    constant_script(cutoff);
    CHECK(worker_guard(&probe, 1) == -1);
    CHECK(cleanup_expired(&probe, cutoff));
    constant_script(cutoff + S(1));
    CHECK(worker_guard(&probe, 1) == -1);
    constant_script(cutoff + S(2));
    CHECK(!make_snapshot(&probe, true, P01_PACKET_INVALID));
    constant_script(cutoff + S(3));
    finish_process(&probe, true);
    check_finished(false);
    check_fault(test);
    CHECK(cleanup_deadline(&probe, S(200)) == cutoff);
}

int main(int argc, char **argv)
{
    const struct clock_case *test = NULL;
    bool returned = false;
    size_t initial_calls;
    uint64_t initial_fault, initial_last, initial_snapshot, initial_snapshot_fault;
    unsigned initial_events, initial_process_clean, initial_packet_clean;
    unsigned initial_process_done, initial_retention_clean, initial_retention_done;
    if (argc != 2) return 64;
    for (size_t i = 0; i < ARRAY_COUNT(cases); ++i)
        if (!strcmp(argv[1], cases[i].name)) test = &cases[i];
    if (!test) return 64;
    case_name = test->name;
    initialize(test);
    switch (test->operation) {
    case FINISH:
        finish_process(&probe, true);
        check_finished(!test->first_fault);
        break;
    case PRIVATE_IO:
        returned = private_io_complete(&probe, 3, 0, P01_FAULT_STORAGE);
        CHECK(probe.private_status_present[3]);
        if (!test->first_fault) CHECK(returned);
        if (test->reason == P01_FAULT_CLOCK) CHECK(!returned);
        break;
    case RETAIN:
        retain_snapshot(&probe);
        CHECK(store_submit_calls == 1 && store_get_calls == 1);
        CHECK(submitted_deadline == S(400));
        CHECK(atomic_load(&probe.retention_done) == 1);
        CHECK(atomic_load(&probe.retention_clean) == (unsigned)!test->first_fault);
        break;
    default:
        returned = make_snapshot(&probe, true, P01_PACKET_INVALID);
        check_snapshot(returned, test);
        break;
    }
    initial_calls = clock_calls;
    initial_fault = atomic_load(&probe.shared_first_fault_ns);
    initial_last = probe.orchestration_last_ns;
    initial_snapshot = probe.snapshot.snapshot_ns;
    initial_snapshot_fault = probe.snapshot.first_fault_ns;
    initial_events = probe.snapshot.events_complete;
    initial_process_clean = atomic_load(&probe.process_clean);
    initial_packet_clean = atomic_load(&probe.packet_clean);
    initial_process_done = atomic_load(&probe.process_done);
    initial_retention_clean = atomic_load(&probe.retention_clean);
    initial_retention_done = atomic_load(&probe.retention_done);
    CHECK(initial_calls && initial_calls <= test->sample_count);
    check_fault(test);
    if (test->operation == CLEANUP_10 || test->operation == CLEANUP_KILL_5)
        check_cleanup_limits(test);
    else if (test->first_fault)
        recovery(test);
    CHECK(!store_tighten_calls);
    if (test->operation != RETAIN)
        CHECK(!store_submit_calls && !store_get_calls);
    check_exit_gate(test);
    printf("{\"case\":\"%s\",\"initialLastNs\":%llu,\"scriptNs\":[",
           case_name, (unsigned long long)S(190));
    for (size_t i = 0; i < test->sample_count; ++i)
        printf("%s%llu", i ? "," : "", (unsigned long long)test->samples[i]);
    printf("],\"initialClockCalls\":%zu,\"initialFinalLastNs\":%llu,"
           "\"initialFirstFaultNs\":%llu,\"expectedFirstFaultNs\":%llu,"
           "\"initialSnapshotNs\":%llu,\"initialSnapshotFirstFaultNs\":%llu,"
           "\"initialEventsComplete\":%u,\"initialProcessClean\":%u,"
           "\"initialPacketClean\":%u,\"initialProcessDone\":%u,"
           "\"initialRetentionClean\":%u,\"initialRetentionDone\":%u,"
           "\"helperReturned\":%s,\"finalFirstFaultNs\":%llu,"
           "\"finalCleanupDeadlineNs\":%llu,\"clockTraceNs\":[",
           initial_calls, (unsigned long long)initial_last,
           (unsigned long long)initial_fault, (unsigned long long)test->first_fault,
           (unsigned long long)initial_snapshot, (unsigned long long)initial_snapshot_fault,
           initial_events, initial_process_clean, initial_packet_clean, initial_process_done,
           initial_retention_clean, initial_retention_done,
           test->operation == FINISH || test->operation == RETAIN ? "null" :
               returned ? "true" : "false",
           (unsigned long long)atomic_load(&probe.shared_first_fault_ns),
           (unsigned long long)(test->first_fault ?
               cleanup_deadline(&probe, test->first_fault) : 0));
    for (size_t i = 0; i < clock_calls; ++i)
        printf("%s%llu", i ? "," : "", (unsigned long long)trace[i]);
    printf("],\"backendFaultCalls\":%u,\"storeTransportSubmitCalls\":%u,"
           "\"storeTransportGetCalls\":%u,\"storeTransportTightenCalls\":%u,"
           "\"checks\":%u,\"failures\":%u,\"passed\":%s}\n",
           backend_fault_calls, store_submit_calls, store_get_calls, store_tighten_calls,
           checks, failures, failures ? "false" : "true");
    return failures ? 1 : 0;
}
