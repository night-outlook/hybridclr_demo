#ifndef P01_DRIVER_SOURCE_HOST_TEST
#error "driver_test.c is test-only; never compile into the native supervisor"
#endif

/* Include the actual integration translation unit so its static pure helpers
 * are tested. Section GC drops the driver, bootstrap, worker, creation and I/O
 * paths. This test never calls those paths or supplies a production fallback. */
#include "driver.c"
#include <assert.h>
#include <stdio.h>

#define S(n) ((uint64_t)(n) * P01_NS)
#define CHECK(expression) do { ++checks; assert(expression); } while (0)
#define PUB(field, value) atomic_store_explicit(&test_driver.field, value, memory_order_release)

static struct driver test_driver;
static struct p01_private_io_status status_stub;
static unsigned char envelope_bytes[P01_OBS_RESULT_BYTES + 16u];
static uint64_t clock_stub, backend_fault_when;
static enum g1_backend_fault backend_fault_reason;
static unsigned backend_fault_calls, checks, families;

/* Transport-only test doubles: no native process, filesystem or thread API. */
uint64_t g1_backend_clock_ns(void) { return clock_stub; }
bool g1_backend_fault(struct g1_backend *b, enum g1_backend_fault reason,
                       uint64_t when)
{
    (void)b;
    ++backend_fault_calls;
    backend_fault_when = when;
    backend_fault_reason = reason;
    return true;
}
void p01_private_io_status_get(struct p01_private_io_status *out)
{
    *out = status_stub;
}

static void reset(unsigned mode)
{
    memset(&test_driver, 0, sizeof(test_driver));
    initialize_atomics(&test_driver);
    atomic_init(&test_driver.backend.done, false);
    atomic_init(&test_driver.backend.first_fault_ns, 0);
    atomic_init(&test_driver.backend.earliest_fault_ns, 0);
    atomic_init(&test_driver.backend.first_fault, G1_BF_NONE);
    atomic_init(&test_driver.backend.kill_started_ns, 0);
    atomic_init(&interrupted, 0);
    memset(&status_stub, 0, sizeof(status_stub));
    test_driver.mode = mode;
    test_driver.request.mode = mode;
    test_driver.orchestration_last_ns = S(100);
    PUB(setup_start_ns, S(100));
    PUB(setup_end_ns, S(220));
    clock_stub = S(100);
    backend_fault_when = 0;
    backend_fault_reason = G1_BF_NONE;
    backend_fault_calls = 0;
}

static void arm_process(p01_control *control)
{
    CHECK(!p01_control_init(control, S(100), 120));
    CHECK(!p01_control_submit(control, S(150), true));
    PUB(attempt_t0_ns, control->t0_ns);
    PUB(attempt_end_ns, control->attempt_end_ns);
    PUB(attempt_armed, 1);
}

static void arm_observation(void)
{
    PUB(observe_start_ns, S(200));
    PUB(observe_total_ns, S(600));
    PUB(observe_cleanup_ns, S(30));
    PUB(observe_end_ns, S(800));
    PUB(observe_go, 1);
}

static void publish_process(void)
{
    PUB(backend_initialized, 1);
    atomic_store_explicit(&test_driver.backend.done, true, memory_order_release);
    PUB(process_clean, 1);
    PUB(packet_clean, 1);
    PUB(process_done, 1);
    PUB(retention_clean, 1);
    PUB(retention_done, 1);
}

static void setup_deadline(void)
{
    enum p01_fault reason = P01_FAULT_STORAGE;
    reset(P01_MODE_CALL);
    CHECK(clamp_fault(&test_driver, S(219), &reason) == S(219));
    CHECK(reason == P01_FAULT_STORAGE);
    CHECK(clamp_fault(&test_driver, S(220), &reason) == S(220));
    CHECK(reason == P01_FAULT_SETUP);
    clock_stub = S(300);
    CHECK(worker_guard(&test_driver, 0) == -1);
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(220));
    CHECK(fault_reason(&test_driver, S(220)) == P01_FAULT_SETUP);
    CHECK(cleanup_deadline(&test_driver, S(220)) == S(230));
    CHECK(worker_guard(&test_driver, 1) == -1);
    controller_fault(&test_driver, P01_FAULT_STORAGE, S(400));
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(220));
    CHECK(cleanup_expired(&test_driver, S(300)));
    CHECK(!backend_fault_calls);
    ++families;
}

static void attempt_deadline(void)
{
    p01_control control;
    reset(P01_MODE_CALL);
    arm_process(&control);
    PUB(backend_initialized, 1);
    controller_fault(&test_driver, P01_FAULT_STORAGE, S(500));
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(450));
    CHECK(fault_reason(&test_driver, S(450)) == P01_FAULT_DEADLINE);
    CHECK(backend_fault_calls == 1 && backend_fault_when == S(450));
    CHECK(backend_fault_reason == G1_BF_EXTERNAL);
    clock_stub = S(455);
    CHECK(worker_guard(&test_driver, 0) == -1);
    CHECK(worker_guard(&test_driver, 1) == 0);
    clock_stub = S(460);
    CHECK(worker_guard(&test_driver, 1) == -1);
    CHECK(cleanup_expired(&test_driver, S(460)));
    orchestration_fault(&test_driver, P01_FAULT_STORAGE, S(440));
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(440));
    CHECK(cleanup_deadline(&test_driver, S(440)) == S(450));
    CHECK(fault_reason(&test_driver, S(440)) == P01_FAULT_STORAGE);
    CHECK(backend_fault_when == S(440));
    ++families;
}

static void monotone_cleanup(void)
{
    reset(P01_MODE_QUALIFY);
    controller_fault(&test_driver, P01_FAULT_INTERRUPTED, S(130));
    orchestration_fault(&test_driver, P01_FAULT_PROCESS, S(140));
    controller_fault(&test_driver, P01_FAULT_STORAGE, S(150));
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(130));
    CHECK(fault_reason(&test_driver, S(130)) == P01_FAULT_INTERRUPTED);
    CHECK(cleanup_deadline(&test_driver, S(130)) == S(140));
    min_nonzero(&test_driver.kill_started_ns, S(133));
    CHECK(cleanup_deadline(&test_driver, S(130)) == S(138));
    min_nonzero(&test_driver.kill_started_ns, S(135));
    CHECK(atomic_load(&test_driver.kill_started_ns) == S(133));
    min_nonzero(&test_driver.kill_started_ns, S(131));
    CHECK(cleanup_deadline(&test_driver, S(130)) == S(136));
    CHECK(!cleanup_expired(&test_driver, S(136) - 1));
    CHECK(cleanup_expired(&test_driver, S(136)));
    CHECK(add(UINT64_MAX - 5, 6) == UINT64_MAX);
    ++families;
}

static void observer_callbacks(void)
{
    reset(P01_MODE_OBSERVE);
    arm_observation();
    clock_stub = S(500);
    CHECK(observer_stop(&test_driver, 0) == P01_OBS_OK);
    observer_fault(&test_driver, P01_OBS_IO);
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(500));
    CHECK(cleanup_deadline(&test_driver, S(500)) == S(530));
    clock_stub = S(520);
    CHECK(observer_stop(&test_driver, 0) == P01_OBS_CANCELLED);
    CHECK(observer_stop(&test_driver, 1) == P01_OBS_OK);
    clock_stub = S(530);
    CHECK(observer_stop(&test_driver, 1) == P01_OBS_DEADLINE);
    clock_stub = S(900);
    observer_fault(&test_driver, P01_OBS_DEADLINE);
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(500));
    CHECK(cleanup_deadline(&test_driver, S(500)) == S(530));
    reset(P01_MODE_OBSERVE);
    arm_observation();
    clock_stub = S(810);
    observer_fault(&test_driver, P01_OBS_DEADLINE);
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(800));
    CHECK(cleanup_deadline(&test_driver, S(800)) == S(830));
    clock_stub = S(829);
    CHECK(observer_stop(&test_driver, 1) == P01_OBS_OK);
    clock_stub = S(830);
    CHECK(observer_stop(&test_driver, 1) == P01_OBS_DEADLINE);
    ++families;
}

static void private_status(void)
{
    reset(P01_MODE_CALL);
    clock_stub = S(110);
    status_stub.closed_count = 2;
    status_stub.operations = 9;
    status_stub.acquired_bytes = 32;
    CHECK(private_io_complete(&test_driver, 0, 0, P01_FAULT_SETUP));
    CHECK(test_driver.private_status_present[0]);
    CHECK(test_driver.private_status_ns[0] == S(110));
    CHECK(test_driver.private_status[0].operations == 9);
    CHECK(test_driver.private_status[0].acquired_bytes == 32);
    CHECK(!atomic_load(&test_driver.shared_first_fault_ns));
    for (unsigned scenario = 0; scenario < 8; ++scenario) {
        int result = 0;
        reset(P01_MODE_CALL);
        clock_stub = S(110);
        status_stub.closed_count = 2;
        switch (scenario) {
        case 0: status_stub.close_unknown_count = 1; break;
        case 1: status_stub.close_unknown_slots = UINT64_C(1) << 33; break;
        case 2: status_stub.open_count = 1; break;
        case 3: status_stub.open_slots = UINT64_C(1) << 33; break;
        case 4: status_stub.close_not_attempted_count = 1; break;
        case 5: status_stub.closed_count = 0; break;
        case 6: status_stub.reason = P01_PRIVATE_IO_GUARD; break;
        default: result = -1; break;
        }
        CHECK(!private_io_complete(&test_driver, 3, result, P01_FAULT_STORAGE));
        CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(110));
        CHECK(atomic_load(&test_driver.private_failure_reason) != 0);
        CHECK(fault_reason(&test_driver, S(110)) == P01_FAULT_STORAGE);
        CHECK(!memcmp(&test_driver.private_status[3], &status_stub, sizeof(status_stub)));
    }
    reset(P01_MODE_CALL);
    status_stub.closed_count = 1;
    clock_stub = 0;
    CHECK(!private_io_complete(&test_driver, 0, 0, P01_FAULT_SETUP));
    CHECK(fault_reason(&test_driver, S(100)) == P01_FAULT_CLOCK);
    ++families;
}

static void completion_handover(void)
{
    p01_control control;
    bool noted = false;
    reset(P01_MODE_CALL);
    arm_process(&control);
    note_completion(&test_driver, &control, &noted, S(160));
    CHECK(!noted && control.phase == P01_ACTIVE);
    publish_process();
    note_completion(&test_driver, &control, &noted, S(161));
    CHECK(noted && control.phase == P01_COMPLETE);
    CHECK(p01_control_accepted(&control));
    CHECK(!process_exit_ready(&test_driver, &control, S(161), S(162)));
    PUB(orchestration_done, 1);
    note_completion(&test_driver, &control, &noted, S(162));
    CHECK(process_exit_ready(&test_driver, &control, S(161), S(162)));
    CHECK(!process_exit_ready(&test_driver, &control, S(161), S(450)));
    CHECK(!process_exit_ready(&test_driver, &control, S(162), S(161)));
    atomic_store(&test_driver.backend.first_fault_ns, S(155));
    CHECK(!process_exit_ready(&test_driver, &control, S(161), S(162)));
    atomic_store(&test_driver.backend.first_fault_ns, 0);
    atomic_store(&interrupted, 1);
    CHECK(!process_exit_ready(&test_driver, &control, S(161), S(162)));
    ++families;
}

static void late_completion(void)
{
    p01_control control;
    bool noted = false;
    reset(P01_MODE_QUALIFY);
    arm_process(&control);
    publish_process();
    PUB(orchestration_done, 1);
    note_completion(&test_driver, &control, &noted, S(450));
    CHECK(noted && control.phase == P01_CLEANUP);
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(450));
    CHECK(!process_exit_ready(&test_driver, &control, S(449), S(450)));
    CHECK(cleanup_expired(&test_driver, S(460)));

    reset(P01_MODE_CALL);
    arm_process(&control);
    noted = false;
    note_completion(&test_driver, &control, &noted, S(160));
    publish_process();
    PUB(orchestration_done, 1);
    note_completion(&test_driver, &control, &noted, S(161));
    CHECK(process_exit_ready(&test_driver, &control, S(160), S(161)));
    controller_fault(&test_driver, P01_FAULT_STORAGE, S(180));
    p01_control_fault(&control, P01_FAULT_STORAGE, S(180));
    CHECK(control.phase == P01_COMPLETE);
    CHECK(!process_exit_ready(&test_driver, &control, S(180), S(181)));
    CHECK(!cleanup_expired(&test_driver, S(190) - 1));
    CHECK(cleanup_expired(&test_driver, S(190)));
    ++families;
}

static void observation_completion(void)
{
    p01_control control;
    bool noted = false;
    reset(P01_MODE_OBSERVE);
    CHECK(!p01_control_init(&control, S(100), 120));
    arm_observation();
    PUB(observe_retained, 1);
    PUB(observe_clean, 1);
    CHECK(!observation_exit_ready(&test_driver, S(300), S(301)));
    PUB(orchestration_done, 1);
    CHECK(observation_exit_ready(&test_driver, S(300), S(301)));
    CHECK(!observation_exit_ready(&test_driver, S(799), S(800)));
    CHECK(!observation_exit_ready(&test_driver, S(301), S(300)));
    note_completion(&test_driver, &control, &noted, S(301));
    CHECK(!noted && control.phase == P01_SETUP && !control.attempts);
    CHECK(!process_exit_ready(&test_driver, &control, S(300), S(301)));
    PUB(shared_first_fault_ns, S(290));
    CHECK(!observation_exit_ready(&test_driver, S(300), S(301)));
    ++families;
}

static struct g1_backend_result timed_result(void)
{
    struct g1_backend_result result;
    memset(&result, 0, sizeof(result));
    result.child_pid = 42; result.child_pgid = 42;
    result.fork_returned = result.created = result.setup_proved = true;
    result.exec_observed = result.control_eof = result.input_closed = true;
    result.stdout_eof = result.stderr_eof = true;
    result.stdout_complete = result.stderr_complete = true;
    result.signals_closed = result.reaped = result.all_parent_pipes_closed = true;
    result.input_written = 10;
    result.wait_status = 2 << 8;
    result.fork_return_ns = S(110); result.setup_observed_ns = S(120);
    result.exec_observed_ns = S(130); result.input_close_ns = S(140);
    result.stdout_eof_ns = S(150); result.stderr_eof_ns = S(151);
    result.reap_ns = S(160); result.final_close_ns = S(170);
    return result;
}

static void backend_timing(void)
{
    struct g1_backend_result r = timed_result();
    uint64_t *times[] = {
        &r.fork_return_ns, &r.setup_observed_ns, &r.exec_observed_ns,
        &r.input_close_ns, &r.stdout_eof_ns, &r.stderr_eof_ns,
        &r.term_call_ns, &r.term_return_ns, &r.kill_call_ns, &r.kill_return_ns,
        &r.reap_ns, &r.final_close_ns
    };
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_NONE);
    r.term_attempted = r.kill_attempted = true;
    r.term_call_ns = S(141); r.term_return_ns = S(142);
    r.kill_call_ns = S(143); r.kill_return_ns = S(144);
    CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_NONE);
    for (size_t i = 0; i < sizeof(times) / sizeof(times[0]); ++i) {
        uint64_t saved = *times[i];
        *times[i] = 0;
        CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_CLOCK);
        *times[i] = S(99);
        CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_CLOCK);
        *times[i] = S(201);
        CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_CLOCK);
        *times[i] = saved;
    }
    r.term_attempted = false;
    CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_PROTOCOL);
    r = timed_result(); r.setup_observed_ns = S(109);
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_PROTOCOL);
    r = timed_result(); r.exec_observed_ns = S(119);
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_PROTOCOL);
    r = timed_result(); r.input_close_ns = S(129);
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_PROTOCOL);
    r = timed_result(); r.stdout_eof_ns = S(109);
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_PROTOCOL);
    r = timed_result(); r.stdout_eof_ns = S(115);
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_NONE);
    r = timed_result(); r.reap_ns = S(149);
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_PROTOCOL);
    CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_NONE);
    r = timed_result(); r.final_close_ns = S(159);
    CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_PROTOCOL);
    r = timed_result(); r.term_attempted = true;
    r.term_call_ns = S(145); r.term_return_ns = S(144);
    CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_PROTOCOL);
    r = timed_result(); r.kill_attempted = true;
    r.kill_call_ns = S(159); r.kill_return_ns = S(161);
    CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_PROTOCOL);
    memset(&r, 0, sizeof(r));
    CHECK(backend_timing_fault(&r, S(100), S(200), false) == P01_FAULT_NONE);
    CHECK(backend_timing_fault(&r, S(100), S(200), true) == P01_FAULT_PROTOCOL);
    CHECK(backend_timing_fault(&r, 0, S(200), false) == P01_FAULT_CLOCK);
    ++families;
}

static void incomplete_timing_snapshot(void)
{
    reset(P01_MODE_CALL);
    PUB(attempt_t0_ns, S(100)); PUB(attempt_end_ns, S(400)); PUB(attempt_armed, 1);
    PUB(backend_initialized, 1);
    test_driver.backend.result = timed_result();
    test_driver.backend.result.exec_observed_ns = 0;
    test_driver.input_length = 10;
    memset(test_driver.request_sha256, 'a', 64);
    memset(test_driver.request.input_sha256, 'b', 64);
    test_driver.private_status_present[0] = true;
    test_driver.private_status_ns[0] = S(105);
    clock_stub = S(190);
    CHECK(make_snapshot(&test_driver, true, P01_PACKET_INVALID));
    CHECK(!test_driver.snapshot.events_complete);
    CHECK(test_driver.snapshot.first_fault_ns == S(190));
    CHECK(test_driver.snapshot.first_fault_code == P01_FAULT_CLOCK);
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(190));
    test_driver.backend.result.exec_observed_ns = S(130);
    clock_stub = S(195);
    CHECK(make_snapshot(&test_driver, true, P01_PACKET_INVALID));
    CHECK(!test_driver.snapshot.events_complete);
    CHECK(test_driver.snapshot.first_fault_ns == S(190));
    ++families;
}

static uint32_t little32(const unsigned char *bytes)
{
    uint32_t value = 0;
    for (unsigned i = 0; i < 4; ++i) value |= (uint32_t)bytes[i] << (8 * i);
    return value;
}
static uint64_t little64(const unsigned char *bytes)
{
    uint64_t value = 0;
    for (unsigned i = 0; i < 8; ++i) value |= (uint64_t)bytes[i] << (8 * i);
    return value;
}
static void pin(char out[65], char digit)
{
    memset(out, digit, 64); out[64] = 0;
}

static void observation_envelope(void)
{
    struct p01_request *request = &test_driver.request;
    unsigned char raw[70];
    char payload_sha256[65];
    size_t length = 0;
    reset(P01_MODE_OBSERVE);
    request->plan.total_seconds = 600;
    request->plan.cleanup_seconds = 30;
    pin(test_driver.request_sha256, '1'); pin(request->store.release_sha256, '2');
    pin(request->store.session_sha256, '3'); pin(request->store.stable_scope_sha256, '4');
    pin(request->decision_sha256, '5'); pin(request->root_decision_sha256, '6');
    pin(request->bootstrap_sha256, '7'); pin(request->profile.profile_sha256, '8');
    pin(request->profile.plan_sha256, '9');
    for (unsigned i = 0; i < sizeof(raw); ++i) raw[i] = (unsigned char)(3 * i);
    memcpy(raw, "P01OBS1", 8);
    p01_sha256_hex(raw, sizeof(raw), payload_sha256);
    memset(envelope_bytes, 0xa5, sizeof(envelope_bytes));
    memcpy(envelope_bytes + P01_OBSERVE_HEADER_RESERVE, raw, sizeof(raw));
    CHECK(encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(300), S(800), 0, 0, envelope_bytes, P01_OBS_RESULT_BYTES,
        sizeof(raw), &length));
    CHECK(length == P01_OBSERVE_HEADER_BYTES + sizeof(raw));
    CHECK(!memcmp(envelope_bytes, "P01OBE1\n", 8));
    CHECK(little32(envelope_bytes + 8) == 1);
    CHECK(little32(envelope_bytes + 12) == 716);
    CHECK(little32(envelope_bytes + 16) == 1);
    CHECK(little32(envelope_bytes + 20) == 0);
    CHECK(little32(envelope_bytes + 24) == P01_MODE_OBSERVE);
    CHECK(little32(envelope_bytes + 28) == 9);
    for (unsigned p = 0; p < 9; ++p)
        for (unsigned byte = 0; byte < 64; ++byte)
            CHECK(envelope_bytes[32 + p * 64 + byte] == (unsigned char)('1' + p));
    CHECK(little64(envelope_bytes + 608) == S(200));
    CHECK(little64(envelope_bytes + 616) == S(300));
    CHECK(little64(envelope_bytes + 624) == S(800));
    CHECK(little64(envelope_bytes + 632) == 0);
    CHECK(little64(envelope_bytes + 640) == 0);
    CHECK(little32(envelope_bytes + 648) == sizeof(raw));
    CHECK(!memcmp(envelope_bytes + 652, payload_sha256, 64));
    CHECK(!memcmp(envelope_bytes + P01_OBSERVE_HEADER_BYTES, raw, sizeof(raw)));
    CHECK(!encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(800), S(800), 0, 0, envelope_bytes, P01_OBS_RESULT_BYTES,
        sizeof(raw), &length));
    CHECK(!length);
    CHECK(encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(810), S(800), S(800), S(830), envelope_bytes,
        P01_OBS_RESULT_BYTES, sizeof(raw), &length));
    CHECK(little64(envelope_bytes + 632) == S(800));
    CHECK(little64(envelope_bytes + 640) == S(830));
    CHECK(!encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(830), S(800), S(800), S(830), envelope_bytes,
        P01_OBS_RESULT_BYTES, sizeof(raw), &length));
    CHECK(!encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(810), S(800), S(800), S(831), envelope_bytes,
        P01_OBS_RESULT_BYTES, sizeof(raw), &length));
    CHECK(!encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(300), S(800), 0, 0, envelope_bytes,
        P01_OBSERVE_HEADER_RESERVE + sizeof(raw) - 1, sizeof(raw), &length));
    CHECK(!encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(300), S(800), 0, 0, envelope_bytes,
        P01_OBS_RESULT_BYTES + 1, sizeof(raw), &length));
    request->store.release_sha256[0] = 'x';
    CHECK(!encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(300), S(800), 0, 0, envelope_bytes,
        P01_OBS_RESULT_BYTES, sizeof(raw), &length));
    pin(request->store.release_sha256, '2');
    memset(envelope_bytes + P01_OBSERVE_HEADER_RESERVE, 0x5a,
           P01_OBS_RESULT_BYTES - P01_OBSERVE_HEADER_RESERVE);
    CHECK(encode_observation_envelope(request, test_driver.request_sha256,
        S(200), S(300), S(800), 0, 0, envelope_bytes, P01_OBS_RESULT_BYTES,
        P01_OBS_RESULT_BYTES - P01_OBSERVE_HEADER_RESERVE, &length));
    CHECK(length == P01_OBS_RESULT_BYTES - P01_OBSERVE_HEADER_RESERVE +
                    P01_OBSERVE_HEADER_BYTES);
    CHECK(envelope_bytes[length - 1] == 0x5a);
    for (unsigned i = P01_OBS_RESULT_BYTES; i < sizeof(envelope_bytes); ++i)
        CHECK(envelope_bytes[i] == 0xa5);
    ++families;
}

static void clock_and_stop(void)
{
    reset(P01_MODE_CALL);
    clock_stub = S(110);
    CHECK(worker_guard(&test_driver, 0) == 0);
    clock_stub = S(109);
    CHECK(worker_guard(&test_driver, 0) == -1);
    CHECK(atomic_load(&test_driver.shared_first_fault_ns) == S(110));
    CHECK(fault_reason(&test_driver, S(110)) == P01_FAULT_CLOCK);
    reset(P01_MODE_CALL);
    clock_stub = UINT64_MAX;
    CHECK(worker_guard(&test_driver, 0) == -1);
    CHECK(fault_reason(&test_driver, S(100)) == P01_FAULT_CLOCK);
    reset(P01_MODE_CALL);
    PUB(stop, 1);
    CHECK(worker_guard(&test_driver, 1) == -1);
    CHECK(!atomic_load(&test_driver.shared_first_fault_ns));
    ++families;
}

int main(void)
{
    setup_deadline();
    attempt_deadline();
    monotone_cleanup();
    observer_callbacks();
    private_status();
    completion_handover();
    late_completion();
    observation_completion();
    backend_timing();
    incomplete_timing_snapshot();
    observation_envelope();
    clock_and_stop();
    printf("PASS: %u integration families, %u assertions; pure source-host helpers only\n",
           families, checks);
    return 0;
}
