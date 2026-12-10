/* Independent pure source-host counterexample. Includes the exact reviewed
 * driver translation unit; native entry/worker paths are removed by section GC.
 * No production driver, native backend, filesystem store or reader is run. */
#include "driver.c"
#include <stdio.h>

#define SECOND(n) ((uint64_t)(n) * P01_NS)
static struct driver probe;
static uint64_t sequence[8];
static unsigned sequence_count, clock_calls, transport_fault_calls, store_calls;

uint64_t g1_backend_clock_ns(void)
{
    unsigned i = clock_calls++;
    return sequence[i < sequence_count ? i : sequence_count - 1];
}

bool g1_backend_fault(struct g1_backend *backend,
                      enum g1_backend_fault reason, uint64_t when)
{
    ++transport_fault_calls;
    atomic_store(&backend->first_fault, reason);
    atomic_store(&backend->first_fault_ns, when);
    return true;
}

int p01_store_submit_finalize(struct p01_store *store,
                              const struct p01_store_snapshot *snapshot,
                              uint64_t deadline)
{
    (void)store; (void)snapshot; (void)deadline; ++store_calls;
    return P01_STORE_BAD_STATE;
}

int p01_store_get_finalize(const struct p01_store *store,
                           struct p01_store_result *result)
{
    (void)store; (void)result; ++store_calls; return 0;
}

void p01_store_tighten_deadline(struct p01_store *store, uint64_t deadline)
{
    (void)store; (void)deadline; ++store_calls;
}

static void initialize(void)
{
    static const char output[] =
        "{\"kind\":\"SyntheticNativeObservation\",\"inputBytes\":10,"
        "\"runtimeAdmitted\":false,\"callerQualified\":false}\n";
    struct g1_backend_result *r;
    memset(&probe, 0, sizeof(probe));
    initialize_atomics(&probe);
    atomic_init(&probe.backend.done, true);
    atomic_init(&probe.backend.first_fault, G1_BF_NONE);
    atomic_init(&probe.backend.first_fault_ns, 0);
    atomic_init(&probe.backend.kill_started_ns, 0);
    atomic_init(&interrupted, 0);
    probe.mode = P01_MODE_QUALIFY;
    probe.request.mode = P01_MODE_QUALIFY;
    probe.request.fixture_case = 1;
    probe.input_length = 10;
    memset(probe.request_sha256, 'a', 64);
    memset(probe.request.input_sha256, 'b', 64);
    probe.private_status_present[0] = true;
    probe.private_status_ns[0] = SECOND(105);
    probe.orchestration_last_ns = SECOND(190);
    probe.backend_timing_complete = true;
    atomic_store(&probe.setup_start_ns, SECOND(90));
    atomic_store(&probe.setup_end_ns, SECOND(210));
    atomic_store(&probe.attempt_t0_ns, SECOND(100));
    atomic_store(&probe.attempt_end_ns, SECOND(400));
    atomic_store(&probe.attempt_armed, 1);
    atomic_store(&probe.backend_initialized, 1);
    atomic_store(&probe.process_clean, 1);
    r = &probe.backend.result;
    r->child_pid = r->child_pgid = 42;
    r->fork_returned = r->created = r->setup_proved = true;
    r->exec_observed = r->control_eof = r->input_closed = true;
    r->stdout_eof = r->stderr_eof = true;
    r->stdout_complete = r->stderr_complete = true;
    r->signals_closed = r->reaped = r->all_parent_pipes_closed = true;
    r->input_written = 10;
    r->wait_status = 2 << 8;
    r->fork_return_ns = SECOND(110); r->setup_observed_ns = SECOND(120);
    r->exec_observed_ns = SECOND(130); r->input_close_ns = SECOND(140);
    r->stdout_eof_ns = SECOND(150); r->stderr_eof_ns = SECOND(151);
    r->reap_ns = SECOND(160); r->final_close_ns = SECOND(170);
    r->stdout_len = sizeof(output) - 1;
    memcpy(r->stdout_bytes, output, sizeof(output) - 1);
}

int main(int argc, char **argv)
{
    bool make_ok = true, expect_fault, observed_fault, coherent, matched;
    bool finish_case;
    unsigned expected_calls;
    if (argc != 2) return 64;
    finish_case = !strcmp(argv[1], "finish_rollback") ||
        !strcmp(argv[1], "finish_untracked_high") ||
        !strcmp(argv[1], "finish_deadline");
    expect_fault = finish_case || !strcmp(argv[1], "snapshot_rollback");
    if (!expect_fault && strcmp(argv[1], "monotone_control")) return 64;
    initialize();
    if (finish_case) {
        sequence[0] = !strcmp(argv[1], "finish_deadline") ? SECOND(405) :
            !strcmp(argv[1], "finish_untracked_high") ? SECOND(210) : SECOND(185);
        sequence[1] = SECOND(200);
        sequence[2] = SECOND(201); sequence[3] = SECOND(202);
        sequence_count = expected_calls = 4;
        finish_process(&probe, true);
    } else {
        sequence[0] = SECOND(200);
        sequence[1] = expect_fault ? SECOND(195) : SECOND(201);
        sequence[2] = SECOND(202);
        sequence_count = expected_calls = 3;
        make_ok = make_snapshot(&probe, true, P01_PACKET_INVALID);
    }
    observed_fault = atomic_load(&probe.shared_first_fault_ns) != 0;
    coherent = clock_calls > 0 && clock_calls <= expected_calls && store_calls == 0;
    matched = coherent && (expect_fault ? observed_fault :
        make_ok && probe.snapshot.events_complete && !observed_fault);
    printf("{\"case\":\"%s\",\"initialLastNs\":%llu,\"clockCalls\":%u,"
           "\"snapshotNs\":%llu,\"finalLastNs\":%llu,\"snapshotBuilt\":%s,"
           "\"eventsComplete\":%u,\"firstFaultNs\":%llu,\"processClean\":%u,"
           "\"packetClean\":%u,\"processDone\":%u,\"backendFaultCalls\":%u,"
           "\"storeCalls\":%u,\"expectedClockFault\":%s,"
           "\"expectationMatched\":%s}\n",
           argv[1], (unsigned long long)SECOND(190), clock_calls,
           (unsigned long long)probe.snapshot.snapshot_ns,
           (unsigned long long)probe.orchestration_last_ns,
           make_ok ? "true" : "false", probe.snapshot.events_complete,
           (unsigned long long)atomic_load(&probe.shared_first_fault_ns),
           atomic_load(&probe.process_clean), atomic_load(&probe.packet_clean),
           atomic_load(&probe.process_done), transport_fault_calls, store_calls,
           expect_fault ? "true" : "false",
           matched ? "true" : "false");
    return matched ? 0 : 1;
}
