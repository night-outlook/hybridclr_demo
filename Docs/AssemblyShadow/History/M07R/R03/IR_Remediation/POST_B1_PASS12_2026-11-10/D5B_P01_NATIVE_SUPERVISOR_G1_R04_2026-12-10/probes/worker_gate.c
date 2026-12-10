/* Independent finite source-host probe. Compile with the P test-only
 * declarations, section GC and the P initialization nm gate before use.
 * No entry to a production thread, child or native descriptor operation. */
#include "init_backend_test.c"
#include <stdio.h>
#include <inttypes.h>

static unsigned samples, first, second, rest, failures;
uint64_t init_test_clock(void)
{
    unsigned pos = samples++;
    assert(pos < 32);
    return G1_NS_SECOND * (pos == 0 ? first : pos == 1 ? second : rest);
}

static void setup(struct g1_backend *b, unsigned a, unsigned z, unsigned tail)
{
    static char *args[] = {"inert", NULL}, *env[] = {NULL};
    static const uint8_t input[] = {1};
    struct g1_backend_config cfg = {"inert", args, env, "/", input, 1, 64};
    samples = 0;
    first = a; second = z; rest = tail;
    init_test_reset(0);
    assert(g1_backend_clock_init() == 0);
    assert(g1_backend_init(b, &cfg) == 0);
    assert(samples == 0 && init_test_pipes() == 5 && init_test_audits() == 2);
    /* Model successful transfer and the sole worker claim at WAIT_START. */
    atomic_store(&b->worker_claimed, true);
    state_advance(b, G1_BS_WAIT_START);
}

static void gate(const char *name, unsigned z, bool expected)
{
    struct g1_backend b;
    struct worker_context w = {.b = &b};
    setup(&b, 250, z, z);
    /* Reproduce the post-start fields without submitting any work. */
    atomic_store(&b.submitted, true);
    atomic_store(&b.t0_ns, 200 * G1_NS_SECOND);
    atomic_store(&b.attempt_deadline_ns, 500 * G1_NS_SECOND);
    atomic_store(&b.start, true);
    bool a = normal_action_allowed(&w);
    bool next = normal_action_allowed(&w);
    uint64_t fault = atomic_load(&b.first_fault_ns);
    bool ok = a && next == expected && (expected ? !fault : !!fault);
    printf("%s ticks=250,%u gate1=%d gate2=%d expectedGate2=%d faultNs=%" PRIu64
           " checks=%s\n", name, z, a, next, expected, fault, ok ? "pass" : "FAIL");
    failures += !ok;
}

static void cleanup(const char *name, unsigned a, unsigned z, unsigned tail,
                    unsigned kill_s, unsigned expected)
{
    struct g1_backend b;
    struct worker_context w = {.b = &b};
    setup(&b, a, z, tail);
    /* Failure after transfer but before start. The owner sees the fault
     * before any later controller STOP. Use real fault and final close code. */
    assert(g1_backend_fault(&b, G1_BF_EXTERNAL, 220 * G1_NS_SECOND));
    assert(atomic_load(&b.cleanup_deadline_ns) == 230 * G1_NS_SECOND);
    if (kill_s) {
        atomic_store(&b.kill_started_ns, kill_s * G1_NS_SECOND);
        atomic_store(&b.command, G1_BC_KILL);
    }
    assert(!atomic_load(&b.start) && !atomic_load(&b.submitted));
    close_all(&w);
    uint64_t fault = atomic_load(&b.first_fault_ns);
    unsigned n = init_test_closes();
    bool ok = n == expected && fault == 220 * G1_NS_SECOND &&
              (expected == 11 ? b.result.all_parent_pipes_closed :
               b.result.cleanup_expired && !b.result.all_parent_pipes_closed &&
               !b.result.final_close_ns);
    printf("%s ticks=%u,%u,then%u limit=%u samples=%u closes=%u expectedCloses=%u "
           "fd0=%d fd1=%d expired=%d allClosed=%d finalNs=%" PRIu64
           " faultNs=%" PRIu64 " checks=%s\n", name, a, z, tail,
           kill_s ? kill_s + 5 : 230, samples, n, expected, b.stdin_pipe[0],
           b.stdin_pipe[1], b.result.cleanup_expired, b.result.all_parent_pipes_closed,
           b.result.final_close_ns, fault, ok ? "pass" : "FAIL");
    failures += !ok;
}

int main(void)
{
    gate("valid", 251, true);
    gate("rollback", 249, false);
    cleanup("within", 221, 222, 223, 0, 11);
    cleanup("expired", 230, 230, 230, 0, 0);
    cleanup("pre_expiry_then_lower", 230, 225, 225, 0, 0);
    cleanup("post_expiry_then_lower", 229, 230, 225, 0, 1);
    cleanup("kill_expiry_then_lower", 226, 224, 224, 221, 0);
    printf("cases=7 failed=%u\n", failures);
    return failures ? 1 : 0;
}
