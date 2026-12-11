#define _POSIX_C_SOURCE 200809L
#include "driver.h"
#include "backend_darwin.h"
#include "control.h"
#include "fixture.h"
#include "hash.h"
#include "launch.h"
#include "packet.h"
#include "private_io.h"
#include "request.h"

#include <errno.h>
#include <pthread.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define P01_DRIVER_POLLS UINT64_C(1048576)
#define P01_DRIVER_FD_CEILING 4096u
#define P01_OBSERVE_HEADER_RESERVE 1024u
#define P01_OBSERVE_HEADER_BYTES 716u

enum driver_event {
    D_EVENT_SUBMITTED = 1,
    D_EVENT_FORK_RETURN,
    D_EVENT_SETUP,
    D_EVENT_EXEC,
    D_EVENT_INPUT_CLOSE,
    D_EVENT_STDOUT_EOF,
    D_EVENT_STDERR_EOF,
    D_EVENT_FIRST_FAULT,
    D_EVENT_TERM_CALL,
    D_EVENT_TERM_RETURN,
    D_EVENT_KILL_PHASE,
    D_EVENT_KILL_CALL,
    D_EVENT_KILL_RETURN,
    D_EVENT_REAP,
    D_EVENT_PIPES_CLOSED,
    D_EVENT_CAPTURE_SNAPSHOT,
    D_EVENT_PRIVATE_IO,
    D_EVENT_PRIVATE_CLOSE,
    D_EVENT_PRIVATE_BYTES,
    D_EVENT_REQUEST_BINDING
};

/* Process-lifetime storage: neither a deadline nor a lost reply frees it. */
struct driver {
    unsigned mode;
    char request_sha256[65];
    char invoked_executable[4096];
    _Atomic unsigned boot;
    _Atomic unsigned stop;
    _Atomic unsigned prepared;
    _Atomic unsigned backend_initialized;
    _Atomic unsigned launch_ready;
    _Atomic unsigned attempt_armed;
    _Atomic unsigned observe_ready;
    _Atomic unsigned observe_go;
    _Atomic unsigned observe_retained;
    _Atomic unsigned observe_clean;
    _Atomic unsigned process_done;
    _Atomic unsigned process_clean;
    _Atomic unsigned packet_clean;
    _Atomic unsigned retention_done;
    _Atomic unsigned retention_clean;
    _Atomic unsigned orchestration_done;
    _Atomic unsigned private_failure_reason;
    _Atomic uint64_t setup_start_ns;
    _Atomic uint64_t setup_end_ns;
    _Atomic uint64_t attempt_t0_ns;
    _Atomic uint64_t attempt_end_ns;
    _Atomic uint64_t observe_start_ns;
    _Atomic uint64_t observe_end_ns;
    _Atomic uint64_t observe_total_ns;
    _Atomic uint64_t observe_cleanup_ns;
    _Atomic uint64_t shared_first_fault_ns;
    _Atomic uint64_t orchestration_fault_ns;
    _Atomic unsigned orchestration_fault_reason;
    _Atomic uint64_t controller_fault_ns;
    _Atomic unsigned controller_fault_reason;
    _Atomic uint64_t kill_started_ns;
    uint64_t orchestration_last_ns;
    bool backend_timing_complete;
    struct p01_request request;
    unsigned char request_bytes[P01_REQUEST_MAX + 1u];
    unsigned char input[G1_INPUT_CAP + 1u];
    size_t input_length;
    unsigned char scratch[P01_OBS_FILE_BYTES + 1u];
    unsigned char observation_bytes[P01_OBS_RESULT_BYTES];
    struct p01_obs_result observation;
    struct p01_private_io_status private_status[4];
    uint64_t private_status_ns[4];
    bool private_status_present[4];
    struct p01_store store;
    struct p01_store_result prepare_result;
    struct p01_store_result finalize_result;
    struct p01_store_snapshot snapshot;
    struct g1_backend backend;
    struct g1_backend_config backend_config;
    p01_json packet;
    char fixture_case[3];
    char *fixture_argv[5];
    int store_descriptors[P01_STORE_FD_COUNT];
    pthread_t backend_thread;
};

static struct driver context;
static _Atomic unsigned interrupted;
static const struct timespec idle_delay = {0, 1000000};

static uint64_t add(uint64_t a, uint64_t b)
{
    return a > UINT64_MAX - b ? UINT64_MAX : a + b;
}

static uint64_t lesser(uint64_t a, uint64_t b)
{
    return a < b ? a : b;
}

static void min_nonzero(_Atomic uint64_t *target, uint64_t value)
{
    uint64_t old = atomic_load_explicit(target, memory_order_acquire);
    if (!value) value = 1;
    while ((!old || value < old) &&
           !atomic_compare_exchange_strong_explicit(target, &old, value,
               memory_order_acq_rel, memory_order_acquire)) {
    }
}

static uint64_t active_deadline(const struct driver *d)
{
    if (atomic_load_explicit(&d->observe_go, memory_order_acquire))
        return atomic_load_explicit(&d->observe_end_ns, memory_order_acquire);
    if (atomic_load_explicit(&d->attempt_armed, memory_order_acquire))
        return atomic_load_explicit(&d->attempt_end_ns, memory_order_acquire);
    return atomic_load_explicit(&d->setup_end_ns, memory_order_acquire);
}

static uint64_t cleanup_deadline(const struct driver *d, uint64_t fault)
{
    uint64_t allowance = 10 * P01_NS;
    uint64_t end, kill;
    if (d->mode == P01_MODE_OBSERVE &&
        atomic_load_explicit(&d->observe_go, memory_order_acquire))
        allowance = atomic_load_explicit(&d->observe_cleanup_ns,
                                         memory_order_acquire);
    end = add(fault, allowance);
    kill = atomic_load_explicit(&d->kill_started_ns, memory_order_acquire);
    if (d->mode != P01_MODE_OBSERVE && kill)
        end = lesser(end, add(kill, 5 * P01_NS));
    return end;
}

static enum p01_fault deadline_reason(const struct driver *d)
{
    return atomic_load_explicit(&d->attempt_armed, memory_order_acquire) ||
           atomic_load_explicit(&d->observe_go, memory_order_acquire)
        ? P01_FAULT_DEADLINE : P01_FAULT_SETUP;
}

static uint64_t clamp_fault(const struct driver *d, uint64_t when,
                            enum p01_fault *reason)
{
    uint64_t cutoff = active_deadline(d);
    if (!when || when == UINT64_MAX) when = 1;
    if (cutoff && when >= cutoff) {
        when = cutoff;
        *reason = deadline_reason(d);
    }
    return when;
}

/* Only orchestration writes its source slot; publish code before timestamp. */
static void orchestration_fault(struct driver *d, enum p01_fault reason,
                                uint64_t when)
{
    when = clamp_fault(d, when, &reason);
    if (!atomic_load_explicit(&d->orchestration_fault_ns, memory_order_relaxed)) {
        atomic_store_explicit(&d->orchestration_fault_reason, reason,
                              memory_order_relaxed);
        atomic_store_explicit(&d->orchestration_fault_ns, when, memory_order_release);
    }
    min_nonzero(&d->shared_first_fault_ns, when);
    if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire))
        (void)g1_backend_fault(&d->backend, G1_BF_EXTERNAL, when);
}

/* Only the main controller writes its source slot. No libc formatting or I/O. */
static void controller_fault(struct driver *d, enum p01_fault reason,
                             uint64_t when)
{
    when = clamp_fault(d, when, &reason);
    if (!atomic_load_explicit(&d->controller_fault_ns, memory_order_relaxed)) {
        atomic_store_explicit(&d->controller_fault_reason, reason,
                              memory_order_relaxed);
        atomic_store_explicit(&d->controller_fault_ns, when, memory_order_release);
    }
    min_nonzero(&d->shared_first_fault_ns, when);
    if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire))
        (void)g1_backend_fault(&d->backend, G1_BF_EXTERNAL, when);
}

/* Merge the timing origin, even when the diagnostic winner was later.
 * Its timestamp is sufficient while the winner is still publishing. */
static uint64_t backend_fault_time(const struct g1_backend *b)
{
    uint64_t first = atomic_load_explicit(&b->first_fault_ns, memory_order_acquire);
    if (!first) return 0;
    uint64_t earliest = atomic_load_explicit(&b->earliest_fault_ns, memory_order_acquire);
    return earliest ? lesser(first, earliest) : first;
}

static enum p01_fault fault_reason(const struct driver *d, uint64_t when)
{
    if (atomic_load_explicit(&d->controller_fault_ns, memory_order_acquire) == when)
        return (enum p01_fault)atomic_load_explicit(&d->controller_fault_reason,
                                                   memory_order_relaxed);
    if (atomic_load_explicit(&d->orchestration_fault_ns, memory_order_acquire) == when)
        return (enum p01_fault)atomic_load_explicit(&d->orchestration_fault_reason,
                                                   memory_order_relaxed);
    if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire) &&
        atomic_load_explicit(&d->backend.first_fault_ns, memory_order_acquire) == when) {
        unsigned reason = atomic_load_explicit(&d->backend.first_fault,
                                               memory_order_acquire);
        if (reason == G1_BF_TIMEOUT) return P01_FAULT_DEADLINE;
        if (reason == G1_BF_CLOCK) return P01_FAULT_CLOCK;
        return P01_FAULT_PROCESS;
    }
    return P01_FAULT_PROTOCOL; /* missing source attribution remains a fault */
}

static uint64_t store_clock(void *unused)
{
    (void)unused;
    return g1_backend_clock_ns();
}

static int worker_guard(void *opaque, int cleanup);

/* Consume this thread's fixed TLS record before another private-I/O call. */
static bool private_io_complete(struct driver *d, unsigned role, int result,
                                enum p01_fault fault)
{
    const struct p01_private_io_status *status;
    if (role >= 4) return false;
    p01_private_io_status_get(&d->private_status[role]);
    d->private_status_ns[role] = 0;
    d->private_status_present[role] = true;
    if (worker_guard(d, 1)) return false;
    d->private_status_ns[role] = d->orchestration_last_ns;
    status = &d->private_status[role];
    if (result || status->reason != P01_PRIVATE_IO_OK ||
        status->close_unknown_count || status->close_unknown_slots ||
        status->open_count || status->open_slots ||
        status->close_not_attempted_count || !status->closed_count) {
        unsigned absent = 0;
        unsigned reason = status->reason ? status->reason : P01_PRIVATE_IO_POLICY;
        (void)atomic_compare_exchange_strong_explicit(&d->private_failure_reason,
            &absent, reason, memory_order_release, memory_order_relaxed);
        orchestration_fault(d, fault, d->private_status_ns[role]);
        return false;
    }
    return true;
}

static int worker_guard(void *opaque, int cleanup)
{
    struct driver *d = opaque;
    uint64_t now, cutoff, fault;
    if (atomic_load_explicit(&d->stop, memory_order_acquire)) return -1;
    now = g1_backend_clock_ns();
    if (!now || now == UINT64_MAX || now < d->orchestration_last_ns) {
        orchestration_fault(d, P01_FAULT_CLOCK,
                            d->orchestration_last_ns ? d->orchestration_last_ns : 1);
        return -1;
    }
    d->orchestration_last_ns = now;
    cutoff = active_deadline(d);
    fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
    if (!cutoff || now >= cutoff) {
        if (!fault || (cutoff && cutoff < fault))
            orchestration_fault(d, deadline_reason(d), cutoff ? cutoff : now);
        fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
    }
    if (fault) {
        if (!cleanup) return -1;
        cutoff = cleanup_deadline(d, fault);
    }
    return !cutoff || now >= cutoff ? -1 : 0;
}

/* Fault-only observations share the same clock history and original cutoffs. */
static void orchestration_fault_now(struct driver *d, enum p01_fault reason)
{
    if (!worker_guard(d, 1))
        orchestration_fault(d, reason, d->orchestration_last_ns);
}

static uint32_t observer_stop(void *opaque, int cleanup)
{
    struct driver *d = opaque;
    uint64_t fault, cutoff;
    if (!worker_guard(d, cleanup)) return P01_OBS_OK;
    fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
    cutoff = cleanup && fault ? cleanup_deadline(d, fault) : active_deadline(d);
    return cutoff && d->orchestration_last_ns >= cutoff
        ? P01_OBS_DEADLINE : P01_OBS_CANCELLED;
}

static void observer_fault(void *opaque, uint32_t reason)
{
    struct driver *d = opaque;
    orchestration_fault_now(d,
        reason == P01_OBS_DEADLINE ? P01_FAULT_DEADLINE : P01_FAULT_SETUP);
}

static bool await_boot(struct driver *d)
{
    uint64_t polls;
    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        if (atomic_load_explicit(&d->boot, memory_order_acquire)) return true;
        if (atomic_load_explicit(&d->stop, memory_order_acquire)) return false;
        (void)nanosleep(&idle_delay, NULL);
    }
    return false;
}

static void *store_entry(void *opaque)
{
    struct driver *d = opaque;
    if (!await_boot(d)) return NULL;
    return p01_store_worker(&d->store);
}

static bool prepare_store(struct driver *d)
{
    uint64_t polls;
    int rc;
    if (worker_guard(d, 0)) return false;
    rc = p01_store_submit_prepare(&d->store, &d->request.store,
        atomic_load_explicit(&d->setup_end_ns, memory_order_acquire));
    if (rc != P01_STORE_OK) {
        orchestration_fault_now(d, P01_FAULT_STORAGE);
        return false;
    }
    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        if (p01_store_get_prepare(&d->store, &d->prepare_result)) {
            if (d->prepare_result.code != P01_STORE_OK ||
                !d->prepare_result.complete || !d->prepare_result.consumed ||
                d->prepare_result.close_unknown ||
                !p01_store_descriptors(&d->store, d->store_descriptors)) {
                if (d->prepare_result.failure_ns)
                    orchestration_fault(d, P01_FAULT_STORAGE,
                                        d->prepare_result.failure_ns);
                else
                    orchestration_fault_now(d, P01_FAULT_STORAGE);
                return false;
            }
            atomic_store_explicit(&d->prepared, 1, memory_order_release);
            return worker_guard(d, 0) == 0;
        }
        if (worker_guard(d, 0)) return false;
        (void)nanosleep(&idle_delay, NULL);
    }
    orchestration_fault_now(d, P01_FAULT_PROTOCOL);
    return false;
}

static bool backend_clean(const struct driver *d)
{
    const struct g1_backend_result *r = &d->backend.result;
    return !atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire) &&
        !atomic_load_explicit(&d->backend.first_fault_ns, memory_order_acquire) &&
        r->fork_returned && r->created && !r->late_creation && r->setup_proved &&
        r->exec_observed && r->control_eof && r->input_closed &&
        r->input_written == d->input_length && r->stdout_eof && r->stderr_eof &&
        r->stdout_complete && r->stderr_complete && r->stdout_len <= 32768u &&
        r->stderr_len == 0 && r->all_parent_pipes_closed && !r->close_uncertain &&
        r->signals_closed && r->reaped && !r->ownership_unresolved &&
        !r->cleanup_expired && WIFEXITED(r->wait_status);
}

/* Pure validation of the immutable backend's timed facts. An absent fact may
 * have no timestamp; a present fact may never borrow a later valid clock. */
static enum p01_fault backend_timing_fault(const struct g1_backend_result *r,
                                           uint64_t t0, uint64_t snapshot,
                                           bool clean)
{
    const bool facts[] = {
        r->fork_returned, r->setup_proved, r->exec_observed, r->input_closed,
        r->stdout_eof, r->stderr_eof, r->term_attempted, r->term_attempted,
        r->kill_attempted, r->kill_attempted, r->reaped, r->all_parent_pipes_closed
    };
    const uint64_t times[] = {
        r->fork_return_ns, r->setup_observed_ns, r->exec_observed_ns,
        r->input_close_ns, r->stdout_eof_ns, r->stderr_eof_ns,
        r->term_call_ns, r->term_return_ns, r->kill_call_ns, r->kill_return_ns,
        r->reap_ns, r->final_close_ns
    };
    if (!t0 || !snapshot || snapshot == UINT64_MAX || snapshot < t0)
        return P01_FAULT_CLOCK;
    for (size_t i = 0; i < sizeof(times) / sizeof(times[0]); ++i) {
        if (facts[i] && (!times[i] || times[i] < t0 || times[i] > snapshot))
            return P01_FAULT_CLOCK;
        if (!facts[i] && times[i]) return P01_FAULT_PROTOCOL;
    }
    if ((r->created && (!r->fork_returned || r->child_pid <= 1)) ||
        (r->setup_proved && (!r->created || r->child_pgid != r->child_pid)) ||
        (r->exec_observed && !r->setup_proved) ||
        (r->input_written && !r->exec_observed) ||
        ((r->stdout_eof || r->stderr_eof || r->term_attempted ||
          r->kill_attempted) && !r->created) ||
        (r->reaped && (!r->created || !r->signals_closed)) ||
        (r->stdout_complete && !r->stdout_eof) ||
        (r->stderr_complete && !r->stderr_eof)) return P01_FAULT_PROTOCOL;
    if ((r->setup_proved && r->setup_observed_ns < r->fork_return_ns) ||
        (r->exec_observed && r->exec_observed_ns < r->setup_observed_ns) ||
        (r->input_closed && r->created && r->input_close_ns < r->fork_return_ns) ||
        (r->input_closed && r->exec_observed &&
         r->input_close_ns < r->exec_observed_ns) ||
        (r->stdout_eof && r->stdout_eof_ns < r->fork_return_ns) ||
        (r->stderr_eof && r->stderr_eof_ns < r->fork_return_ns) ||
        (r->term_attempted && (r->term_call_ns < r->fork_return_ns ||
                              r->term_return_ns < r->term_call_ns)) ||
        (r->kill_attempted && (r->kill_call_ns < r->fork_return_ns ||
                              r->kill_return_ns < r->kill_call_ns)) ||
        (r->term_attempted && r->kill_attempted &&
         r->kill_call_ns < r->term_return_ns) ||
        (r->reaped && (r->reap_ns < r->fork_return_ns ||
                      r->reap_ns < r->term_return_ns ||
                      r->reap_ns < r->kill_return_ns)) ||
        (r->all_parent_pipes_closed && r->reaped &&
         r->final_close_ns < r->reap_ns)) return P01_FAULT_PROTOCOL;
    if (clean && (!r->fork_returned || !r->created || !r->setup_proved ||
        !r->exec_observed || !r->input_closed || !r->stdout_eof ||
        !r->stderr_eof || !r->reaped || !r->all_parent_pipes_closed ||
        !r->signals_closed || r->reap_ns < r->input_close_ns ||
        r->reap_ns < r->stdout_eof_ns || r->reap_ns < r->stderr_eof_ns))
        return P01_FAULT_PROTOCOL;
    return P01_FAULT_NONE;
}

static void envelope_u32(unsigned char *out, size_t *offset, uint32_t value)
{
    for (unsigned i = 0; i < 4; ++i) out[(*offset)++] = (unsigned char)(value >> (8 * i));
}

static void envelope_u64(unsigned char *out, size_t *offset, uint64_t value)
{
    for (unsigned i = 0; i < 8; ++i) out[(*offset)++] = (unsigned char)(value >> (8 * i));
}

/* Pure wrapper. The raw observer encoding already occupies out+RESERVE. The
 * snapshot binds completed observation only, never subsequent flush/closure.
 * Nine ASCII pins: request, release, session, stable scope, decision, root
 * decision, bootstrap, profile, plan. All authority flags are literally zero. */
static bool encode_observation_envelope(const struct p01_request *request,
                                        const char request_sha256[65],
                                        uint64_t start, uint64_t snapshot,
                                        uint64_t deadline, uint64_t first_fault,
                                        uint64_t cleanup_cutoff,
                                        unsigned char *out, size_t capacity,
                                        size_t raw_bytes, size_t *length)
{
    if (!length) return false;
    *length = 0;
    if (!request || !request_sha256) return false;
    const char *pins[] = {
        request_sha256, request->store.release_sha256,
        request->store.session_sha256, request->store.stable_scope_sha256,
        request->decision_sha256, request->root_decision_sha256,
        request->bootstrap_sha256, request->profile.profile_sha256,
        request->profile.plan_sha256
    };
    char payload_sha256[65];
    size_t offset = 0;
    uint64_t duration = (uint64_t)request->plan.total_seconds * P01_NS;
    uint64_t cleanup = (uint64_t)request->plan.cleanup_seconds * P01_NS;
    if (!out || request->mode != P01_MODE_OBSERVE || !raw_bytes ||
        capacity > P01_OBS_RESULT_BYTES || capacity < P01_OBSERVE_HEADER_RESERVE ||
        raw_bytes > capacity - P01_OBSERVE_HEADER_RESERVE ||
        !start || !snapshot || snapshot == UINT64_MAX || snapshot < start ||
        !duration || duration > 600 * P01_NS || !cleanup ||
        cleanup > 30 * P01_NS || cleanup > duration ||
        start > UINT64_MAX - duration || deadline != start + duration ||
        (first_fault && (first_fault < start || first_fault > snapshot ||
                        first_fault > deadline || first_fault > UINT64_MAX - cleanup ||
                        cleanup_cutoff != first_fault + cleanup ||
                        snapshot >= cleanup_cutoff)) ||
        (!first_fault && (cleanup_cutoff || snapshot >= deadline))) return false;
    for (size_t i = 0; i < sizeof(pins) / sizeof(pins[0]); ++i)
        if (!p01_digest_valid(pins[i])) return false;
    p01_sha256_hex(out + P01_OBSERVE_HEADER_RESERVE, raw_bytes, payload_sha256);
    memcpy(out + offset, "P01OBE1\n", 8); offset += 8;
    envelope_u32(out, &offset, 1); /* schema */
    envelope_u32(out, &offset, P01_OBSERVE_HEADER_BYTES);
    envelope_u32(out, &offset, 1); /* evidence-only marker */
    envelope_u32(out, &offset, 0); /* admission/qualification/authority/provenance */
    envelope_u32(out, &offset, P01_MODE_OBSERVE);
    envelope_u32(out, &offset, 9);
    for (size_t i = 0; i < sizeof(pins) / sizeof(pins[0]); ++i) {
        memcpy(out + offset, pins[i], 64); offset += 64;
    }
    envelope_u64(out, &offset, start);
    envelope_u64(out, &offset, snapshot);
    envelope_u64(out, &offset, deadline);
    envelope_u64(out, &offset, first_fault);
    envelope_u64(out, &offset, cleanup_cutoff);
    envelope_u32(out, &offset, (uint32_t)raw_bytes);
    memcpy(out + offset, payload_sha256, 64); offset += 64;
    if (offset != P01_OBSERVE_HEADER_BYTES) return false;
    memmove(out + offset, out + P01_OBSERVE_HEADER_RESERVE, raw_bytes);
    *length = offset + raw_bytes;
    return true;
}

static void add_event(struct p01_store_snapshot *s, uint64_t when,
                      uint64_t code, uint64_t a, uint64_t b,
                      uint64_t c, uint64_t e)
{
    struct p01_store_event *event;
    if (!when) return;
    if (s->event_count == P01_STORE_EVENT_COUNT_MAX || when > s->snapshot_ns) {
        s->events_complete = 0;
        return;
    }
    event = &s->events[s->event_count++];
    event->sequence = 0;
    event->monotonic_ns = when;
    event->code = code;
    event->phase = s->first_fault_ns && when >= s->first_fault_ns ? P01_CLEANUP :
        (s->t0_ns && when >= s->t0_ns ? P01_ACTIVE : P01_SETUP);
    if (code == D_EVENT_CAPTURE_SNAPSHOT && !s->first_fault_ns)
        event->phase = P01_RETAIN;
    event->value0 = a; event->value1 = b; event->value2 = c; event->value3 = e;
}

static void sort_events(struct p01_store_snapshot *s)
{
    size_t i, j;
    for (i = 1; i < s->event_count; ++i) {
        struct p01_store_event item = s->events[i];
        j = i;
        while (j && s->events[j - 1].monotonic_ns > item.monotonic_ns) {
            s->events[j] = s->events[j - 1];
            --j;
        }
        s->events[j] = item;
    }
    for (i = 0; i < s->event_count; ++i) s->events[i].sequence = i;
}

static uint64_t digest_word(const char *hex)
{
    uint64_t value = 0;
    for (unsigned i = 0; i < 16; ++i) {
        unsigned digit = hex[i] <= '9' ? (unsigned)(hex[i] - '0') :
                                          (unsigned)(hex[i] - 'a' + 10);
        value = (value << 4) | digit;
    }
    return value;
}

/* Called only after backend completion, or proved pre-backend setup failure. */
static bool make_snapshot(struct driver *d, bool have_backend,
                           enum p01_packet packet)
{
    struct p01_store_snapshot *s = &d->snapshot;
    const struct g1_backend_result *r = have_backend ? &d->backend.result : NULL;
    uint64_t now;
    memset(s, 0, sizeof(*s));
    if (worker_guard(d, 1)) {
        s->first_fault_ns = atomic_load_explicit(&d->shared_first_fault_ns,
                                                memory_order_acquire);
        s->first_fault_code = s->first_fault_ns ? fault_reason(d, s->first_fault_ns) : 0;
        return false;
    }
    now = d->orchestration_last_ns;
    s->t0_ns = atomic_load_explicit(&d->attempt_t0_ns, memory_order_acquire);
    s->snapshot_ns = now;
    s->first_fault_ns = atomic_load_explicit(&d->shared_first_fault_ns,
                                            memory_order_acquire);
    s->kill_started_ns = atomic_load_explicit(&d->kill_started_ns,
                                             memory_order_acquire);
    s->first_fault_code = s->first_fault_ns ? fault_reason(d, s->first_fault_ns) : 0;
    s->input_bytes = d->input_length;
    memcpy(s->input_sha256, d->request.input_sha256, sizeof(s->input_sha256));
    s->events_complete = 1; /* Complete declared coarse event schema, not a syscall trace. */
    if (r) {
        enum p01_fault timing = backend_timing_fault(r, s->t0_ns, now,
            atomic_load_explicit(&d->process_clean, memory_order_relaxed) != 0);
        if (!d->backend_timing_complete || timing != P01_FAULT_NONE) {
            s->events_complete = 0;
            orchestration_fault(d, timing != P01_FAULT_NONE ? timing : P01_FAULT_CLOCK,
                                now);
            s->first_fault_ns = atomic_load_explicit(&d->shared_first_fault_ns,
                                                    memory_order_acquire);
            s->first_fault_code = fault_reason(d, s->first_fault_ns);
        }
    }
    add_event(s, d->private_status_ns[0], D_EVENT_REQUEST_BINDING,
        digest_word(d->request_sha256), digest_word(d->request_sha256 + 16),
        digest_word(d->request_sha256 + 32), digest_word(d->request_sha256 + 48));
    for (unsigned i = 0; i < 4; ++i) {
        const struct p01_private_io_status *status = &d->private_status[i];
        if (!d->private_status_present[i]) continue;
        if (!d->private_status_ns[i]) s->events_complete = 0;
        add_event(s, d->private_status_ns[i], D_EVENT_PRIVATE_IO, i,
            ((uint64_t)status->reason << 32) | status->failed_operation,
            status->operations, ((uint64_t)status->native_errno << 32) |
            ((uint64_t)status->guard_before_failed << 1) | status->guard_after_failed);
        add_event(s, d->private_status_ns[i], D_EVENT_PRIVATE_CLOSE, i,
            status->closed_count, status->open_slots, status->close_unknown_slots);
        add_event(s, d->private_status_ns[i], D_EVENT_PRIVATE_BYTES, i,
            status->acquired_bytes, status->written_bytes,
            status->close_not_attempted_count);
    }
    if (d->mode == P01_MODE_CALL) {
        if (packet == P01_PACKET_PARTIAL2) {
            s->reader_decision = P01_STORE_READER_SELECTED_PARTIAL_2;
            s->whole_wrapper_gap = 1;
        } else if (packet == P01_PACKET_REFUSAL) {
            s->reader_decision = P01_STORE_READER_REFUSAL;
        }
    }
    add_event(s, s->t0_ns, D_EVENT_SUBMITTED, d->mode, 1, d->input_length, 0);
    add_event(s, s->first_fault_ns, D_EVENT_FIRST_FAULT,
              s->first_fault_code, 0, 0, 0);
    add_event(s, s->kill_started_ns, D_EVENT_KILL_PHASE, 0, 0, 0, 0);
    if (r) {
        s->input_written = r->input_written;
        s->read_calls = r->read_calls; s->write_calls = r->write_calls;
        s->poll_calls = r->poll_calls;
        s->input_eof = r->setup_proved && r->input_closed;
        s->input_closed = r->input_closed;
        s->stdout_eof = r->stdout_eof; s->stderr_eof = r->stderr_eof;
        s->stdout_overflow = r->stdout_len > 32768u;
        s->stderr_overflow = r->stderr_len > 4096u;
        s->pipes_closed = r->all_parent_pipes_closed && !r->close_uncertain;
        s->direct_child_reaped = r->reaped;
        s->ownership_resolved = r->created && r->setup_proved && r->reaped &&
            r->signals_closed && !r->ownership_unresolved;
        s->stdout_len = r->stdout_len; s->stderr_len = r->stderr_len;
        memcpy(s->stdout_bytes, r->stdout_bytes, r->stdout_len);
        memcpy(s->stderr_bytes, r->stderr_bytes, r->stderr_len);
        if (r->reaped && WIFEXITED(r->wait_status)) {
            s->wait_kind = P01_STORE_WAIT_EXITED;
            s->wait_value = (uint32_t)WEXITSTATUS(r->wait_status);
        } else if (r->reaped && WIFSIGNALED(r->wait_status)) {
            s->wait_kind = P01_STORE_WAIT_SIGNALED;
            s->wait_value = (uint32_t)WTERMSIG(r->wait_status);
        }
        add_event(s, r->fork_return_ns, D_EVENT_FORK_RETURN, r->created,
                  (uint32_t)r->child_pid, (uint32_t)r->fork_errno, r->late_creation);
        add_event(s, r->setup_observed_ns, D_EVENT_SETUP,
                  (uint32_t)r->child_pgid, r->setup_proved, 0, 0);
        add_event(s, r->exec_observed_ns, D_EVENT_EXEC, r->exec_observed, 0, 0, 0);
        add_event(s, r->input_close_ns, D_EVENT_INPUT_CLOSE,
                  r->input_written, r->input_closed, 0, 0);
        add_event(s, r->stdout_eof_ns, D_EVENT_STDOUT_EOF, r->stdout_len, 0, 0, 0);
        add_event(s, r->stderr_eof_ns, D_EVENT_STDERR_EOF, r->stderr_len, 0, 0, 0);
        add_event(s, r->term_call_ns, D_EVENT_TERM_CALL,
                  (uint32_t)r->child_pid, r->setup_proved, 0, 0);
        add_event(s, r->term_return_ns, D_EVENT_TERM_RETURN,
                  (uint32_t)r->term_errno, 0, 0, 0);
        add_event(s, r->kill_call_ns, D_EVENT_KILL_CALL,
                  (uint32_t)r->child_pid, r->setup_proved, 0, 0);
        add_event(s, r->kill_return_ns, D_EVENT_KILL_RETURN,
                  (uint32_t)r->kill_errno, 0, 0, 0);
        add_event(s, r->reap_ns, D_EVENT_REAP,
                  (uint32_t)r->wait_status, s->wait_kind, s->wait_value, r->reaped);
        add_event(s, r->final_close_ns, D_EVENT_PIPES_CLOSED,
                  r->all_parent_pipes_closed, r->close_uncertain, 0, 0);
    }
    add_event(s, s->snapshot_ns, D_EVENT_CAPTURE_SNAPSHOT,
              s->read_calls, s->write_calls, s->poll_calls, have_backend);
    sort_events(s);
    if (!s->events_complete) {
        orchestration_fault(d, P01_FAULT_PROTOCOL, now);
        s->first_fault_ns = atomic_load_explicit(&d->shared_first_fault_ns,
                                                memory_order_acquire);
        s->first_fault_code = fault_reason(d, s->first_fault_ns);
    }
    if (worker_guard(d, 1) ||
        atomic_load_explicit(&d->shared_first_fault_ns,
                             memory_order_acquire) != s->first_fault_ns) {
        /* A later observation cannot be represented by this earlier snapshot. */
        s->events_complete = 0;
        s->first_fault_ns = atomic_load_explicit(&d->shared_first_fault_ns,
                                                memory_order_acquire);
        s->first_fault_code = s->first_fault_ns ? fault_reason(d, s->first_fault_ns) : 0;
        return false;
    }
    return true;
}

/* Store submit/tighten has this one producer only. Main never calls them. */
static void retain_snapshot(struct driver *d)
{
    uint64_t fault, deadline, polls;
    int rc;
    if (!atomic_load_explicit(&d->prepared, memory_order_acquire) ||
        worker_guard(d, 1)) return;
    fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
    deadline = fault ? cleanup_deadline(d, fault) : active_deadline(d);
    rc = p01_store_submit_finalize(&d->store, &d->snapshot, deadline);
    if (rc != P01_STORE_OK) {
        orchestration_fault_now(d, P01_FAULT_STORAGE);
        return;
    }
    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        if (p01_store_get_finalize(&d->store, &d->finalize_result)) {
            const struct p01_store_result *r = &d->finalize_result;
            bool clean = r->code == P01_STORE_OK && r->complete && r->consumed &&
                !r->close_unknown && !r->unresolved_descriptors &&
                (r->closed_descriptors & 255u) == 255u &&
                (r->durable_files & 63u) == 63u &&
                r->total_payload <= P01_STORE_PAYLOAD_MAX;
            if (!clean) {
                if (r->failure_ns)
                    orchestration_fault(d, P01_FAULT_STORAGE, r->failure_ns);
                else
                    orchestration_fault_now(d, P01_FAULT_STORAGE);
            }
            /* Cleanup permission does not make a late acknowledgement clean. */
            if (worker_guard(d, 1) ||
                atomic_load_explicit(&d->shared_first_fault_ns,
                                     memory_order_acquire)) clean = false;
            atomic_store_explicit(&d->retention_clean, clean, memory_order_relaxed);
            atomic_store_explicit(&d->retention_done, 1, memory_order_release);
            return;
        }
        if (worker_guard(d, 1)) return;
        fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
        if (fault) p01_store_tighten_deadline(&d->store, cleanup_deadline(d, fault));
        (void)nanosleep(&idle_delay, NULL);
    }
    orchestration_fault_now(d, P01_FAULT_PROTOCOL);
}

static void finish_process(struct driver *d, bool have_backend)
{
    enum p01_packet packet = P01_PACKET_INVALID;
    bool clean = false, classified = false, snapshot_ready;
    uint64_t fault, kill;
    if (have_backend) {
        const struct g1_backend_result *r = &d->backend.result;
        fault = backend_fault_time(&d->backend);
        if (fault) min_nonzero(&d->shared_first_fault_ns, fault);
        kill = atomic_load_explicit(&d->backend.kill_started_ns, memory_order_acquire);
        if (kill) min_nonzero(&d->kill_started_ns, kill);
        d->backend_timing_complete = false;
        if (!worker_guard(d, 1)) {
            uint64_t now = d->orchestration_last_ns;
            clean = backend_clean(d);
            enum p01_fault timing = backend_timing_fault(r,
                atomic_load_explicit(&d->attempt_t0_ns, memory_order_acquire),
                now, clean);
            d->backend_timing_complete = timing == P01_FAULT_NONE;
            if (!d->backend_timing_complete) {
                orchestration_fault(d, timing, now);
                clean = false;
            }
        }
        if (d->mode == P01_MODE_CALL) {
            if (r->stdout_complete && r->reaped) {
                int normal = WIFEXITED(r->wait_status);
                packet = p01_packet_classify(&d->packet, r->stdout_bytes,
                    r->stdout_len, normal, normal ? WEXITSTATUS(r->wait_status) : 0);
            }
            classified = packet == P01_PACKET_PARTIAL2;
        } else if (r->stdout_complete && r->reaped && WIFEXITED(r->wait_status)) {
            classified = p01_fixture_clean(d->request.fixture_case,
                r->stdout_bytes, r->stdout_len, WEXITSTATUS(r->wait_status)) != 0;
        }
    }
    if (!clean || !classified)
        orchestration_fault_now(d, clean ? P01_FAULT_PACKET : P01_FAULT_PROCESS);
    /* Provisional only for snapshot validation; process_done is still unset. */
    atomic_store_explicit(&d->process_clean, clean, memory_order_relaxed);
    snapshot_ready = make_snapshot(d, have_backend, packet);
    clean = clean && snapshot_ready && backend_clean(d);
    atomic_store_explicit(&d->process_clean, clean, memory_order_relaxed);
    atomic_store_explicit(&d->packet_clean, clean && classified, memory_order_relaxed);
    atomic_store_explicit(&d->process_done, 1, memory_order_release);
    if (snapshot_ready) retain_snapshot(d);
}

static void observe(struct driver *d)
{
    uint64_t polls, fault, snapshot;
    size_t bytes = 0, raw_bytes = 0;
    int io_result;
    struct p01_obs_callbacks callbacks = {
        observer_stop, observer_fault, p01_sha256_hex, d
    };
    atomic_store_explicit(&d->observe_total_ns,
        (uint64_t)d->request.plan.total_seconds * P01_NS, memory_order_relaxed);
    atomic_store_explicit(&d->observe_cleanup_ns,
        (uint64_t)d->request.plan.cleanup_seconds * P01_NS, memory_order_relaxed);
    atomic_store_explicit(&d->observe_ready, 1, memory_order_release);
    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        if (atomic_load_explicit(&d->observe_go, memory_order_acquire)) break;
        if (worker_guard(d, 0)) return;
        (void)nanosleep(&idle_delay, NULL);
    }
    if (polls == P01_DRIVER_POLLS || worker_guard(d, 0)) {
        orchestration_fault_now(d, P01_FAULT_PROTOCOL);
        return;
    }
    p01_observer_run(&d->request.profile, &d->request.plan, &callbacks,
                     d->scratch, sizeof(d->scratch), &d->observation);
    if (d->observation.reason != P01_OBS_OK || !d->observation.compared ||
        d->observation.close_uncertainties || d->observation.unresolved_descriptors)
        orchestration_fault_now(d, P01_FAULT_SETUP);
    if (worker_guard(d, 1)) return;
    if (d->request.plan.private_result_bytes <= P01_OBSERVE_HEADER_RESERVE ||
        d->request.plan.private_result_bytes > sizeof(d->observation_bytes) ||
        p01_observer_encode_result(&d->request.profile, &d->observation,
            d->observation_bytes + P01_OBSERVE_HEADER_RESERVE,
            d->request.plan.private_result_bytes - P01_OBSERVE_HEADER_RESERVE,
            &raw_bytes) != P01_OBS_OK) {
        orchestration_fault_now(d, P01_FAULT_PROTOCOL);
        return;
    }
    if (worker_guard(d, 1)) return;
    snapshot = d->orchestration_last_ns;
    fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
    if (!encode_observation_envelope(&d->request, d->request_sha256,
            atomic_load_explicit(&d->observe_start_ns, memory_order_acquire),
            snapshot, atomic_load_explicit(&d->observe_end_ns, memory_order_acquire),
            fault, fault ? cleanup_deadline(d, fault) : 0,
            d->observation_bytes, d->request.plan.private_result_bytes,
            raw_bytes, &bytes)) {
        orchestration_fault(d, P01_FAULT_PROTOCOL, snapshot);
        return;
    }
    io_result = p01_private_result(&d->request.store, d->observation_bytes, bytes,
                                   worker_guard, d);
    if (!private_io_complete(d, 3, io_result, P01_FAULT_STORAGE) ||
        d->private_status[3].written_bytes != bytes) {
        orchestration_fault_now(d, P01_FAULT_STORAGE);
        return;
    }
    atomic_store_explicit(&d->observe_clean,
        d->observation.reason == P01_OBS_OK && d->observation.compared &&
        !d->observation.close_uncertainties && !d->observation.unresolved_descriptors &&
        !atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire),
        memory_order_relaxed);
    atomic_store_explicit(&d->observe_retained, 1, memory_order_release);
}

/* Orchestration still owns the setup descriptors. Respect any tighter
 * backend command as well as the shared fault and KILL ceilings. */
static uint64_t setup_close_time(void *opaque)
{
    struct driver *d = opaque;
    struct g1_backend *b = &d->backend;
    uint64_t limit, kill, fault;
    int denied = worker_guard(d, 1);
    fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
    limit = atomic_load_explicit(&b->cleanup_deadline_ns, memory_order_acquire);
    kill = atomic_load_explicit(&b->kill_started_ns, memory_order_acquire);
    if (!fault || !limit) return 0;
    limit = lesser(limit, cleanup_deadline(d, fault));
    if (kill) limit = lesser(limit, add(kill, 5 * P01_NS));
    if (d->orchestration_last_ns >= limit) {
        b->result.cleanup_expired = true;
        return 0;
    }
    if (denied || atomic_load_explicit(&b->command, memory_order_acquire) == G1_BC_STOP)
        return 0;
    return d->orchestration_last_ns;
}

/* Store idle with every output descriptor held. All path I/O is over.
 * True means a worker exists and must be observed even on launch refusal. */
static bool setup_backend(struct driver *d)
{
    int rc;
    uint64_t fault;
    if (worker_guard(d, 0)) return false;
    rc = g1_backend_init(&d->backend, &d->backend_config);
    atomic_store_explicit(&d->backend_initialized, 1, memory_order_release);
    if (!worker_guard(d, 0)) {
        if (rc) {
            orchestration_fault(d, P01_FAULT_SETUP, d->orchestration_last_ns);
        } else if (pthread_create(&d->backend_thread, NULL, g1_backend_worker,
                                  &d->backend) == 0) {
            if (!worker_guard(d, 0))
                atomic_store_explicit(&d->launch_ready, 1, memory_order_release);
            return true;
        } else {
            orchestration_fault_now(d, P01_FAULT_SETUP);
        }
    }
    /* A shared fault can predate backend_initialized. Transfer its original
     * time rather than starting another cleanup interval. */
    fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
    if (fault) {
        (void)g1_backend_fault(&d->backend, G1_BF_EXTERNAL, fault);
        g1_backend_abort_setup(&d->backend, setup_close_time, d);
    }
    return false;
}

static void process_attempt(struct driver *d)
{
    const unsigned char *synthetic;
    char invocation[65];
    uint64_t polls, fault;
    size_t synthetic_length;
    int rc;
    if (!p01_launch_verify() || worker_guard(d, 0)) {
        orchestration_fault_now(d, P01_FAULT_PROTOCOL);
        return;
    }
    if (d->mode == P01_MODE_CALL) {
        rc = p01_pipe_read(4, d->input, sizeof(d->input), &d->input_length,
                           worker_guard, d);
        if (!private_io_complete(d, 1, rc, P01_FAULT_SETUP) ||
            d->private_status[1].acquired_bytes != d->input_length ||
            d->input_length != d->request.input_bytes ||
            !p01_input_verify(d->input, d->input_length, d->request.input_sha256)) {
            orchestration_fault_now(d, P01_FAULT_SETUP);
            return;
        }
        d->backend_config.path = p01_launch_path();
        d->backend_config.argv = p01_launch_argv();
    } else {
        synthetic = p01_fixture_input(&synthetic_length);
        if (synthetic_length > G1_INPUT_CAP ||
            synthetic_length != d->request.input_bytes ||
            !p01_input_verify(synthetic, synthetic_length, d->request.input_sha256) ||
            strcmp(d->invoked_executable, d->request.self_path)) {
            orchestration_fault_now(d, P01_FAULT_SETUP);
            return;
        }
        rc = p01_self_compare(d->request.self_path, d->request.self_bytes,
                d->request.self_sha256, d->request.store.owner_uid,
                d->scratch, sizeof(d->scratch), worker_guard, d);
        if (!private_io_complete(d, 2, rc, P01_FAULT_SETUP) ||
            d->private_status[2].acquired_bytes != d->request.self_bytes) {
            orchestration_fault_now(d, P01_FAULT_SETUP);
            return;
        }
        memcpy(d->input, synthetic, synthetic_length);
        d->input_length = synthetic_length;
        if (d->request.fixture_case >= 10) {
            d->fixture_case[0] = '1';
            d->fixture_case[1] = (char)('0' + d->request.fixture_case - 10);
            d->fixture_case[2] = 0;
        } else {
            d->fixture_case[0] = (char)('0' + d->request.fixture_case);
            d->fixture_case[1] = 0;
        }
        d->fixture_argv[0] = d->request.self_path;
        d->fixture_argv[1] = "--g1-fixture";
        d->fixture_argv[2] = d->fixture_case;
        d->fixture_argv[3] = p01_launch_argv()[5];
        d->fixture_argv[4] = NULL;
        d->backend_config.path = d->request.self_path;
        d->backend_config.argv = d->fixture_argv;
    }
    d->backend_config.envp = p01_launch_environment();
    d->backend_config.cwd = "/";
    d->backend_config.input = d->input;
    d->backend_config.input_len = d->input_length;
    d->backend_config.fd_ceiling = P01_DRIVER_FD_CEILING;
    if (p01_invocation_pin(d->backend_config.argv, d->backend_config.envp,
            d->backend_config.cwd, invocation) ||
        strcmp(invocation, d->request.store.actual_invocation_sha256) ||
        worker_guard(d, 0)) {
        orchestration_fault_now(d, P01_FAULT_PROTOCOL);
        return;
    }
    if (!prepare_store(d)) {
        if (atomic_load_explicit(&d->prepared, memory_order_acquire))
            finish_process(d, false);
        return;
    }
    if (!setup_backend(d)) {
        bool initialized = atomic_load_explicit(&d->backend_initialized,
                                                 memory_order_acquire) != 0;
        if (initialized && !atomic_load_explicit(&d->backend.done, memory_order_acquire))
            return;
        finish_process(d, initialized);
        return;
    }
    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        if (atomic_load_explicit(&d->backend.done, memory_order_acquire)) break;
        fault = backend_fault_time(&d->backend);
        if (fault) min_nonzero(&d->shared_first_fault_ns, fault);
        if (worker_guard(d, 1)) return;
        (void)nanosleep(&idle_delay, NULL);
    }
    if (polls == P01_DRIVER_POLLS) {
        orchestration_fault_now(d, P01_FAULT_PROTOCOL);
        return;
    }
    finish_process(d, true);
}

static void *orchestration_entry(void *opaque)
{
    struct driver *d = opaque;
    size_t request_length = 0;
    uint64_t requested_end;
    int io_result;
    if (!await_boot(d)) goto done;
    io_result = p01_pipe_read(3, d->request_bytes, sizeof(d->request_bytes),
                              &request_length, worker_guard, d);
    if (!private_io_complete(d, 0, io_result, P01_FAULT_SETUP) ||
        d->private_status[0].acquired_bytes != request_length ||
        p01_request_decode(&d->request, d->request_bytes, request_length,
                           d->request_sha256) ||
        d->request.mode != d->mode || d->request.store.owner_uid == 0 ||
        d->request.store.owner_uid != (uint64_t)getuid() ||
        d->request.store.owner_uid != (uint64_t)geteuid()) {
        orchestration_fault_now(d, P01_FAULT_SETUP);
        goto done;
    }
    requested_end = add(atomic_load_explicit(&d->setup_start_ns, memory_order_acquire),
                       (uint64_t)d->request.setup_seconds * P01_NS);
    min_nonzero(&d->setup_end_ns, requested_end);
    if (worker_guard(d, 0)) goto done;
    if (d->mode == P01_MODE_OBSERVE) observe(d);
    else process_attempt(d);
done:
    atomic_store_explicit(&d->orchestration_done, 1, memory_order_release);
    return NULL;
}

static void interruption_handler(int signal_number)
{
    (void)signal_number;
    atomic_store_explicit(&interrupted, 1, memory_order_relaxed);
}

static int initialize_signals(void)
{
    struct sigaction action;
    sigset_t all;
    const int notices[] = {SIGINT, SIGTERM, SIGHUP, SIGQUIT};
    size_t i;
    memset(&action, 0, sizeof(action));
    if (sigemptyset(&action.sa_mask) || sigfillset(&all) ||
        pthread_sigmask(SIG_SETMASK, &all, NULL)) return -1;
    action.sa_handler = SIG_DFL;
    if (sigaction(SIGCHLD, &action, NULL)) return -1;
    action.sa_handler = interruption_handler;
    for (i = 0; i < sizeof(notices) / sizeof(notices[0]); ++i)
        if (sigaction(notices[i], &action, NULL)) return -1;
    return 0;
}

static void initialize_atomics(struct driver *d)
{
#define A(name, value) atomic_init(&d->name, value)
    A(boot, 0); A(stop, 0); A(prepared, 0); A(backend_initialized, 0);
    A(launch_ready, 0); A(attempt_armed, 0); A(observe_ready, 0); A(observe_go, 0);
    A(observe_retained, 0); A(observe_clean, 0); A(process_done, 0);
    A(process_clean, 0); A(packet_clean, 0); A(retention_done, 0);
    A(retention_clean, 0); A(orchestration_done, 0);
    A(private_failure_reason, 0);
    A(setup_start_ns, 0); A(setup_end_ns, 0); A(attempt_t0_ns, 0);
    A(attempt_end_ns, 0); A(observe_start_ns, 0); A(observe_end_ns, 0);
    A(observe_total_ns, 0); A(observe_cleanup_ns, 0); A(shared_first_fault_ns, 0);
    A(orchestration_fault_ns, 0); A(orchestration_fault_reason, P01_FAULT_NONE);
    A(controller_fault_ns, 0); A(controller_fault_reason, P01_FAULT_NONE);
    A(kill_started_ns, 0);
#undef A
}

static void publish_stop(struct driver *d)
{
    atomic_store_explicit(&d->stop, 1, memory_order_release);
    if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire))
        g1_backend_command(&d->backend, G1_BC_STOP, 0, 0);
    p01_store_cancel(&d->store);
}

static _Noreturn void stop_and_exit(struct driver *d)
{
    publish_stop(d);
    _Exit(70);
}

static bool cleanup_expired(const struct driver *d, uint64_t now)
{
    uint64_t fault = atomic_load_explicit(&d->shared_first_fault_ns,
                                          memory_order_acquire);
    return fault && now >= cleanup_deadline(d, fault);
}

/* The main thread owns one watermark from bootstrap through exit. Update
 * it even when an arm is abandoned or a dispatch must change phase. The
 * original cutoff used for attribution never replaces the observed time.
 * A zero result always goes straight to STOP/cancel, without another read. */
static uint64_t controller_sample(struct driver *d, uint64_t *last)
{
    uint64_t now = g1_backend_clock_ns();
    uint64_t cutoff, fault, kill, limit;
    if (!now || now == UINT64_MAX || now < *last) {
        controller_fault(d, P01_FAULT_CLOCK, *last);
        return 0;
    }
    *last = now;
    if (atomic_load_explicit(&interrupted, memory_order_relaxed))
        controller_fault(d, P01_FAULT_INTERRUPTED, now);
    cutoff = active_deadline(d);
    if (now >= cutoff) controller_fault(d, deadline_reason(d), cutoff);
    if (atomic_load_explicit(&d->backend_initialized, memory_order_acquire)) {
        const struct g1_backend *b = &d->backend;
        limit = atomic_load_explicit(&b->cleanup_deadline_ns, memory_order_acquire);
        fault = backend_fault_time(b);
        if (fault) min_nonzero(&d->shared_first_fault_ns, lesser(fault, cutoff));
        kill = atomic_load_explicit(&b->kill_started_ns, memory_order_acquire);
        if (kill) min_nonzero(&d->kill_started_ns, kill);
        if ((limit && now >= limit) ||
            atomic_load_explicit(&b->command, memory_order_acquire) == G1_BC_STOP)
            return 0;
    }
    return cleanup_expired(d, now) ? 0 : now;
}

/* Pure integration of immutable worker publications into the controller. */
static void note_completion(struct driver *d, p01_control *control,
                             bool *process_noted, uint64_t now)
{
    if (d->mode == P01_MODE_OBSERVE) return;
    if (!*process_noted &&
        atomic_load_explicit(&d->process_done, memory_order_acquire)) {
        *process_noted = true;
        (void)p01_control_process_complete(control, now,
            atomic_load_explicit(&d->process_clean, memory_order_relaxed) != 0,
            atomic_load_explicit(&d->packet_clean, memory_order_relaxed) != 0);
    }
    if (control->phase == P01_RETAIN &&
        atomic_load_explicit(&d->retention_done, memory_order_acquire))
        (void)p01_control_retained(control, now,
            atomic_load_explicit(&d->retention_clean, memory_order_relaxed) != 0);
    if (control->first_fault_ns)
        min_nonzero(&d->shared_first_fault_ns, control->first_fault_ns);
}

static bool process_exit_ready(const struct driver *d, const p01_control *control,
                                uint64_t previous_clock, uint64_t fresh_clock)
{
    return d->mode != P01_MODE_OBSERVE && p01_control_accepted(control) &&
        atomic_load_explicit(&d->orchestration_done, memory_order_acquire) &&
        atomic_load_explicit(&d->backend_initialized, memory_order_acquire) &&
        atomic_load_explicit(&d->backend.done, memory_order_acquire) &&
        !atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire) &&
        !atomic_load_explicit(&d->backend.first_fault_ns, memory_order_acquire) &&
        !atomic_load_explicit(&interrupted, memory_order_relaxed) &&
        atomic_load_explicit(&d->process_done, memory_order_acquire) &&
        atomic_load_explicit(&d->process_clean, memory_order_relaxed) &&
        atomic_load_explicit(&d->packet_clean, memory_order_relaxed) &&
        atomic_load_explicit(&d->retention_done, memory_order_acquire) &&
        atomic_load_explicit(&d->retention_clean, memory_order_relaxed) &&
        fresh_clock >= previous_clock && fresh_clock < control->attempt_end_ns;
}

static bool observation_exit_ready(const struct driver *d, uint64_t previous_clock,
                                    uint64_t fresh_clock)
{
    return d->mode == P01_MODE_OBSERVE &&
        atomic_load_explicit(&d->observe_go, memory_order_acquire) &&
        atomic_load_explicit(&d->orchestration_done, memory_order_acquire) &&
        !atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire) &&
        !atomic_load_explicit(&interrupted, memory_order_relaxed) &&
        atomic_load_explicit(&d->observe_retained, memory_order_acquire) &&
        atomic_load_explicit(&d->observe_clean, memory_order_relaxed) &&
        fresh_clock >= previous_clock && fresh_clock < active_deadline(d);
}

_Noreturn void p01_driver_run(unsigned mode, const char *request_sha256,
                             const char *invoked_executable)
{
    struct driver *d = &context;
    p01_control control;
    pthread_t orchestration_thread, storage_thread;
    sigset_t empty;
    uint64_t now, last, polls, fault, backend_fault, kill, cutoff;
    bool process_noted = false;
    size_t path_length;
    if (mode < P01_MODE_OBSERVE || mode > P01_MODE_CALL ||
        !request_sha256 || !p01_digest_valid(request_sha256) ||
        !invoked_executable) _Exit(70);
    path_length = strnlen(invoked_executable, sizeof(d->invoked_executable));
    if (!path_length || path_length == sizeof(d->invoked_executable)) _Exit(70);
    memset(d, 0, sizeof(*d));
    initialize_atomics(d);
    atomic_init(&interrupted, 0);
    d->mode = mode;
    memcpy(d->request_sha256, request_sha256, sizeof(d->request_sha256));
    memcpy(d->invoked_executable, invoked_executable, path_length + 1);
    if (!atomic_is_lock_free(&d->shared_first_fault_ns) ||
        !atomic_is_lock_free(&d->stop) || !atomic_is_lock_free(&interrupted) ||
        g1_backend_clock_init() || initialize_signals() ||
        p01_store_init(&d->store, &d->shared_first_fault_ns, store_clock, d)) _Exit(70);
    /* Bootstrap work precedes the controller clock; no worker effects before boot. */
    if (pthread_create(&storage_thread, NULL, store_entry, d)) _Exit(70);
    if (pthread_create(&orchestration_thread, NULL, orchestration_entry, d)) _Exit(70);
    if (sigemptyset(&empty) || pthread_sigmask(SIG_SETMASK, &empty, NULL)) _Exit(70);
    now = g1_backend_clock_ns();
    if (p01_control_init(&control, now, 120)) {
        controller_fault(d, P01_FAULT_CLOCK, 1);
        stop_and_exit(d);
    }
    atomic_store_explicit(&d->setup_start_ns, now, memory_order_relaxed);
    atomic_store_explicit(&d->setup_end_ns, control.setup_end_ns, memory_order_release);
    atomic_store_explicit(&d->boot, 1, memory_order_release);
    last = now;

    /* Running controller: fixed arithmetic, atomics, clock and nanosleep only. */
    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {
        unsigned actions;
        now = controller_sample(d, &last);
        if (!now) stop_and_exit(d);
        fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
        if (mode == P01_MODE_OBSERVE &&
            atomic_load_explicit(&d->observe_go, memory_order_acquire)) {
            if (fault && now >= cleanup_deadline(d, fault)) stop_and_exit(d);
            if (atomic_load_explicit(&d->orchestration_done, memory_order_acquire)) {
                uint64_t fresh = controller_sample(d, &last);
                if (!fresh) stop_and_exit(d);
                if (observation_exit_ready(d, now, fresh)) _Exit(0);
                stop_and_exit(d);
            }
            (void)nanosleep(&idle_delay, NULL);
            continue;
        }

        cutoff = atomic_load_explicit(&d->setup_end_ns, memory_order_acquire);
        if (cutoff < control.setup_end_ns) control.setup_end_ns = cutoff;
        if (fault) p01_control_fault(&control, fault_reason(d, fault), fault);
        kill = atomic_load_explicit(&d->kill_started_ns, memory_order_acquire);
        if (kill) p01_control_kill_started(&control, kill);
        actions = p01_control_tick(&control, now);
        if (control.first_fault_ns)
            min_nonzero(&d->shared_first_fault_ns, control.first_fault_ns);
        if (actions & P01_ACTION_STOP) stop_and_exit(d);
        if (actions & P01_ACTION_KILL)
            min_nonzero(&d->kill_started_ns, control.kill_ns);
        if ((actions & (P01_ACTION_TERM | P01_ACTION_KILL)) &&
            atomic_load_explicit(&d->backend_initialized, memory_order_acquire)) {
            /* A delayed TERM can already be KILL or STOP. Import a fault
             * that raced the sample, including a pre-initialization fault. */
            now = controller_sample(d, &last);
            if (!now) stop_and_exit(d);
            backend_fault = atomic_load_explicit(&d->shared_first_fault_ns,
                                                  memory_order_acquire);
            p01_control_fault(&control, fault_reason(d, backend_fault), backend_fault);
            kill = atomic_load_explicit(&d->kill_started_ns, memory_order_acquire);
            if (kill) p01_control_kill_started(&control, kill);
            if (p01_control_tick(&control, now) & P01_ACTION_STOP) stop_and_exit(d);
            (void)g1_backend_fault(&d->backend, G1_BF_EXTERNAL, control.first_fault_ns);
            if (control.kill_issued) {
                min_nonzero(&d->kill_started_ns, control.kill_ns);
                g1_backend_command(&d->backend, G1_BC_KILL, control.cleanup_end_ns,
                                   control.kill_ns);
            } else {
                g1_backend_command(&d->backend, G1_BC_TERM, control.cleanup_end_ns, now);
            }
        }

        if (control.phase == P01_SETUP && !control.first_fault_ns &&
            !atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire) &&
            (mode == P01_MODE_OBSERVE
                ? atomic_load_explicit(&d->observe_ready, memory_order_acquire)
                : atomic_load_explicit(&d->launch_ready, memory_order_acquire))) {
            now = controller_sample(d, &last);
            if (!now) stop_and_exit(d);
            fault = atomic_load_explicit(&d->shared_first_fault_ns, memory_order_acquire);
            if (fault) {
                if (now >= cleanup_deadline(d, fault)) stop_and_exit(d);
                continue;
            }
            if (mode == P01_MODE_OBSERVE) {
                uint64_t duration = atomic_load_explicit(&d->observe_total_ns,
                                                        memory_order_relaxed);
                atomic_store_explicit(&d->observe_start_ns, now, memory_order_relaxed);
                atomic_store_explicit(&d->observe_end_ns, add(now, duration),
                                      memory_order_relaxed);
                atomic_store_explicit(&d->observe_go, 1, memory_order_release);
                continue; /* Even an immediately completed observation uses its own branch. */
            }
            if (p01_control_submit(&control, now,
                    atomic_load_explicit(&d->prepared, memory_order_acquire) != 0)) {
                if (control.phase == P01_INVALID) {
                    controller_fault(d, P01_FAULT_CLOCK, now);
                    stop_and_exit(d);
                }
                controller_fault(d, P01_FAULT_PROTOCOL, now);
            } else {
                atomic_store_explicit(&d->attempt_t0_ns, now, memory_order_relaxed);
                atomic_store_explicit(&d->attempt_end_ns, control.attempt_end_ns,
                                      memory_order_relaxed);
                atomic_store_explicit(&d->attempt_armed, 1, memory_order_release);
                if (g1_backend_start(&d->backend, now, control.attempt_end_ns))
                    controller_fault(d, P01_FAULT_PROTOCOL, now);
            }
        }
        note_completion(d, &control, &process_noted, now);
        if (atomic_load_explicit(&d->orchestration_done, memory_order_acquire)) {
            uint64_t fresh = controller_sample(d, &last);
            if (!fresh) stop_and_exit(d);
            /* Re-read publications after done: completion may race this loop. */
            note_completion(d, &control, &process_noted, fresh);
            if (process_exit_ready(d, &control, now, fresh)) _Exit(0);
            stop_and_exit(d);
        }
        (void)nanosleep(&idle_delay, NULL);
    }
    controller_fault(d, P01_FAULT_PROTOCOL, last);
    stop_and_exit(d);
}
