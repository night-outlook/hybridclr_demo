#if !defined(__APPLE__)
#error "G1 production backend requires Darwin; no alternate backend is selected"
#endif

#include "backend_darwin.h"

#include <errno.h>
#include <fcntl.h>
#include <libproc.h>
#include <limits.h>
#include <mach/mach_time.h>
#include <pthread.h>
#include <signal.h>
#include <string.h>
#include <sys/event.h>
#include <sys/proc_info.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define G1_NS_SECOND UINT64_C(1000000000)
#define G1_TERM_NS (UINT64_C(5) * G1_NS_SECOND)
#define G1_CLEANUP_NS (UINT64_C(10) * G1_NS_SECOND)
#define G1_ATTEMPT_NS (UINT64_C(300) * G1_NS_SECOND)
#define G1_CLEANUP_CALL_RESERVE UINT64_C(1024)
#define G1_EVENT_SLICE_NS UINT64_C(10000000)
#define G1_REPORT_MAGIC UINT32_C(0x47314331)
#define G1_REPORT_READY UINT32_C(1)
#define G1_REPORT_FAILURE UINT32_C(2)
#define G1_GO_BYTE UINT8_C(0x47)

enum child_stage {
    CHILD_SIGNALS = 1,
    CHILD_SESSION = 2,
    CHILD_CWD = 3,
    CHILD_DUP = 4,
    CHILD_CLOSE = 5,
    CHILD_READY = 6,
    CHILD_GO = 7,
    CHILD_EXEC = 8
};

struct child_report {
    uint32_t magic;
    uint32_t kind;
    uint32_t stage;
    int32_t error;
    int32_t pid;
};
_Static_assert(sizeof(struct child_report) == 20, "fixed child report encoding");
_Static_assert(NSIG <= 128, "re-review the finite child operation bound");

static atomic_uint clock_numer;
static atomic_uint clock_denom;

static uint64_t
add_saturating(uint64_t a, uint64_t b)
{
    return a > UINT64_MAX - b ? UINT64_MAX : a + b;
}

static uint64_t
minimum(uint64_t a, uint64_t b)
{
    return a < b ? a : b;
}

static void
atomic_min_nonzero(atomic_uint_fast64_t *value, uint64_t proposed)
{
    uint_fast64_t old = atomic_load_explicit(value, memory_order_acquire);
    if (proposed == 0) return;
    while ((old == 0 || proposed < old) &&
           !atomic_compare_exchange_strong_explicit(value, &old, proposed,
               memory_order_acq_rel, memory_order_acquire)) {
        /* Each failure requires a real earlier publication. In this driver:
         * one winning fault plus at most TERM/KILL/STOP deadline proposals. */
    }
}

static void
state_advance(struct g1_backend *b, unsigned state)
{
    unsigned old = atomic_load_explicit(&b->state, memory_order_relaxed);
    while (old < state &&
           !atomic_compare_exchange_strong_explicit(&b->state, &old, state,
               memory_order_release, memory_order_relaxed)) {
        /* At most the finite NEW..FINISHED monotone state transitions. */
    }
}

int
g1_backend_clock_init(void)
{
    mach_timebase_info_data_t info;
    if (mach_timebase_info(&info) != 0 || info.numer == 0 || info.denom == 0)
        return EINVAL;
    if (!atomic_is_lock_free(&clock_numer) ||
        !atomic_is_lock_free(&clock_denom)) return ENOTSUP;
    atomic_store_explicit(&clock_numer, info.numer, memory_order_relaxed);
    atomic_store_explicit(&clock_denom, info.denom, memory_order_release);
    return 0;
}

uint64_t
g1_backend_clock_ns(void)
{
    uint64_t denom = atomic_load_explicit(&clock_denom, memory_order_acquire);
    uint64_t numer = atomic_load_explicit(&clock_numer, memory_order_relaxed);
    uint64_t ticks, quotient, fraction;
    if (denom == 0 || numer == 0) return 0;
    ticks = mach_continuous_time();
    quotient = ticks / denom;
    fraction = ((ticks % denom) * numer) / denom;
    if (quotient > (UINT64_MAX - fraction) / numer) return 0;
    return quotient * numer + fraction;
}

bool
g1_backend_fault(struct g1_backend *b, enum g1_backend_fault reason,
                 uint64_t now_ns)
{
    uint_fast64_t absent = 0;
    uint64_t deadline;
    if (reason == G1_BF_NONE) reason = G1_BF_EXTERNAL;
    if (now_ns == 0) now_ns = 1; /* unavailable clock can never admit a run */
    deadline = atomic_load_explicit(&b->attempt_deadline_ns, memory_order_acquire);
    if (deadline != 0 && now_ns >= deadline) {
        now_ns = deadline;
        reason = G1_BF_TIMEOUT;
    }
    if (!atomic_compare_exchange_strong_explicit(&b->first_fault_ns, &absent,
            now_ns, memory_order_acq_rel, memory_order_acquire)) return false;
    atomic_store_explicit(&b->first_fault, (unsigned)reason, memory_order_release);
    atomic_min_nonzero(&b->cleanup_deadline_ns,
                       add_saturating(now_ns, G1_CLEANUP_NS));
    return true;
}

void
g1_backend_command(struct g1_backend *b, enum g1_backend_command command,
                   uint64_t cleanup_deadline_ns)
{
    unsigned old;
    uint64_t now;
    uint_fast64_t absent = 0;
    if (command < G1_BC_RUN || command > G1_BC_STOP) return;
    now = g1_backend_clock_ns();
    if (command != G1_BC_RUN)
        (void)g1_backend_fault(b, G1_BF_EXTERNAL, now);
    atomic_min_nonzero(&b->cleanup_deadline_ns, cleanup_deadline_ns);
    old = atomic_load_explicit(&b->command, memory_order_acquire);
    if (command == G1_BC_KILL && old < G1_BC_STOP) {
        if (now == 0) now = 1;
        (void)atomic_compare_exchange_strong_explicit(&b->kill_started_ns,
            &absent, now, memory_order_release, memory_order_relaxed);
    }
    while (old < (unsigned)command &&
           !atomic_compare_exchange_strong_explicit(&b->command, &old,
               (unsigned)command, memory_order_acq_rel, memory_order_acquire)) {
        /* At most RUN->TERM->KILL->STOP; no spurious retry is permitted. */
    }
}

/* The extra record refuses both an exactly-full result and truncation. */
static int
audit_descriptors(uint32_t ceiling)
{
    struct proc_fdinfo entries[G1_FD_ROSTER_CAP + 1u];
    int bytes;
    size_t count, i;
    if (ceiling < 3u || ceiling > G1_FD_CEILING_MAX) return EINVAL;
    bytes = proc_pidinfo(getpid(), PROC_PIDLISTFDS, 0, entries,
                        (int)sizeof(entries));
    if (bytes <= 0 || (size_t)bytes >= sizeof(entries) ||
        (size_t)bytes % sizeof(entries[0]) != 0) return EOVERFLOW;
    count = (size_t)bytes / sizeof(entries[0]);
    if (count > G1_FD_ROSTER_CAP) return EOVERFLOW;
    for (i = 0; i < count; ++i) {
        if (entries[i].proc_fd < 0 ||
            (uint32_t)entries[i].proc_fd >= ceiling) return EOVERFLOW;
    }
    for (i = 0; i < 3; ++i)
        if (fcntl((int)i, F_GETFD) < 0) return EBADF;
    return 0;
}

static int
configure_fd(int fd, bool nonblocking, bool suppress_sigpipe)
{
    int flags;
    if (fcntl(fd, F_SETFD, FD_CLOEXEC) < 0) return errno;
    if (nonblocking) {
        flags = fcntl(fd, F_GETFL);
        if (flags < 0 || fcntl(fd, F_SETFL, flags | O_NONBLOCK) < 0)
            return errno;
    }
    if (suppress_sigpipe && fcntl(fd, F_SETNOSIGPIPE, 1) < 0) return errno;
    return 0;
}

static int
make_pipe(int fd[2], bool read_nonblocking, bool write_nonblocking,
          bool suppress_sigpipe)
{
    int error;
    if (pipe(fd) < 0) return errno;
    error = configure_fd(fd[0], read_nonblocking, false);
    if (error == 0)
        error = configure_fd(fd[1], write_nonblocking, suppress_sigpipe);
    return error;
}

/* No backend thread exists on this path. Keep all time observations with
 * the setup owner; never enter worker polling or sample a second clock. */
void
g1_backend_abort_setup(struct g1_backend *b,
                       uint64_t (*checked_now)(void *), void *owner)
{
    int *fds[] = {
        &b->stdin_pipe[0], &b->stdin_pipe[1],
        &b->stdout_pipe[0], &b->stdout_pipe[1],
        &b->stderr_pipe[0], &b->stderr_pipe[1],
        &b->ready_pipe[0], &b->ready_pipe[1],
        &b->go_pipe[0], &b->go_pipe[1], &b->kq
    };
    size_t i;
    bool unclaimed = false;
    uint64_t completed = 0;
    if (!atomic_load_explicit(&b->first_fault_ns, memory_order_acquire) ||
        atomic_load_explicit(&b->submitted, memory_order_acquire) ||
        !atomic_compare_exchange_strong_explicit(&b->worker_claimed, &unclaimed,
            true, memory_order_acq_rel, memory_order_acquire)) return;
    state_advance(b, G1_BS_CLEANUP);
    for (i = 0; i < sizeof(fds) / sizeof(fds[0]); ++i) {
        if (*fds[i] >= 0) {
            if (!checked_now(owner)) break;
            if (close(*fds[i]) == 0) *fds[i] = -1;
            else {
                b->result.close_uncertain = true;
                b->result.close_errno = errno;
                *fds[i] = -2; /* never retry a close of uncertain disposition */
            }
            completed = checked_now(owner);
            if (!completed) break;
        }
    }
    if (i == sizeof(fds) / sizeof(fds[0]) && completed && !b->result.close_uncertain) {
        b->result.all_parent_pipes_closed = true;
        b->result.final_close_ns = completed;
    }
    state_advance(b, G1_BS_FINISHED);
    atomic_store_explicit(&b->done, true, memory_order_release);
}

int
g1_backend_init(struct g1_backend *b,
                const struct g1_backend_config *config)
{
    int error;
    struct sigaction current;
    if (b == NULL || config == NULL) return EINVAL;
    memset(b, 0, sizeof(*b));
    b->stdin_pipe[0] = b->stdin_pipe[1] = -1;
    b->stdout_pipe[0] = b->stdout_pipe[1] = -1;
    b->stderr_pipe[0] = b->stderr_pipe[1] = -1;
    b->ready_pipe[0] = b->ready_pipe[1] = -1;
    b->go_pipe[0] = b->go_pipe[1] = -1;
    b->kq = -1;
    atomic_init(&b->worker_claimed, false);
    atomic_init(&b->submitted, false);
    atomic_init(&b->start, false);
    atomic_init(&b->done, false);
    atomic_init(&b->command, G1_BC_RUN);
    atomic_init(&b->state, G1_BS_NEW);
    atomic_init(&b->first_fault, G1_BF_NONE);
    atomic_init(&b->first_fault_ns, 0);
    atomic_init(&b->t0_ns, 0);
    atomic_init(&b->attempt_deadline_ns, 0);
    atomic_init(&b->cleanup_deadline_ns, 0);
    atomic_init(&b->kill_started_ns, 0);
    if (!atomic_is_lock_free(&b->start) || !atomic_is_lock_free(&b->done) ||
        !atomic_is_lock_free(&b->command) ||
        !atomic_is_lock_free(&b->first_fault_ns)) return ENOTSUP;
    if (config->path == NULL ||
        config->argv == NULL || config->argv[0] == NULL ||
        config->envp == NULL || config->cwd == NULL ||
        config->input == NULL || config->input_len == 0 ||
        config->input_len > G1_INPUT_CAP) return EINVAL;
    if (sigaction(SIGCHLD, NULL, &current) < 0) return errno;
    if (current.sa_handler != SIG_DFL || (current.sa_flags & SA_NOCLDWAIT))
        return EINVAL;
    error = audit_descriptors(config->fd_ceiling);
    if (error != 0) return error;
    b->config = *config;
    memcpy(b->input_bytes, config->input, config->input_len);
    b->config.input = b->input_bytes;
    error = make_pipe(b->stdin_pipe, false, true, true);
    if (error == 0) error = make_pipe(b->stdout_pipe, true, false, false);
    if (error == 0) error = make_pipe(b->stderr_pipe, true, false, false);
    if (error == 0) error = make_pipe(b->ready_pipe, true, false, false);
    if (error == 0) error = make_pipe(b->go_pipe, false, true, true);
    if (error == 0) {
        b->kq = kqueue();
        if (b->kq < 0) error = errno;
        else error = configure_fd(b->kq, false, false);
    }
    if (error == 0) error = audit_descriptors(config->fd_ceiling);
    if (error != 0) return error; /* caller retains partial setup for guarded abort */
    state_advance(b, G1_BS_READY);
    return 0;
}

int
g1_backend_start(struct g1_backend *b, uint64_t t0_ns,
                 uint64_t attempt_deadline_ns)
{
    bool absent = false;
    if (t0_ns == 0 || attempt_deadline_ns <= t0_ns ||
        attempt_deadline_ns - t0_ns > G1_ATTEMPT_NS) return EINVAL;
    if (!atomic_compare_exchange_strong_explicit(&b->submitted, &absent, true,
            memory_order_acq_rel, memory_order_acquire)) return EALREADY;
    if (atomic_load_explicit(&b->first_fault_ns, memory_order_acquire) != 0 ||
        atomic_load_explicit(&b->command, memory_order_acquire) != G1_BC_RUN)
        return ECANCELED;
    atomic_store_explicit(&b->t0_ns, t0_ns, memory_order_relaxed);
    atomic_store_explicit(&b->attempt_deadline_ns, attempt_deadline_ns,
                          memory_order_relaxed);
    atomic_store_explicit(&b->start, true, memory_order_release);
    return 0;
}

/* Everything called by child_main after fork is explicitly async-signal-safe. */
static bool
child_report_write(int fd, uint32_t kind, uint32_t stage, int error, pid_t pid)
{
    struct child_report report;
    const unsigned char *bytes = (const unsigned char *)&report;
    size_t offset = 0;
    unsigned calls;
    report.magic = G1_REPORT_MAGIC;
    report.kind = kind;
    report.stage = stage;
    report.error = error;
    report.pid = pid;
    for (calls = 0; calls < G1_CHILD_IO_CALL_CAP && offset < sizeof(report); ++calls) {
        ssize_t n = write(fd, bytes + offset, sizeof(report) - offset);
        if (n > 0) offset += (size_t)n;
        else if (n < 0 && errno == EINTR) continue;
        else break;
    }
    return offset == sizeof(report);
}

static _Noreturn void
child_fail(int report_fd, uint32_t stage, int error, pid_t pid)
{
    (void)child_report_write(report_fd, G1_REPORT_FAILURE, stage, error, pid);
    _exit(127);
}

static _Noreturn void
child_main(const struct g1_backend *b, const struct sigaction *defaults,
           const sigset_t *empty_mask)
{
    const int report_fd = b->ready_pipe[1];
    const int go_fd = b->go_pipe[0];
    pid_t pid = getpid();
    pid_t group;
    int fd, signal_number;
    unsigned calls;
    uint8_t token;
    ssize_t n;
    for (signal_number = 1; signal_number < NSIG; ++signal_number) {
        if (signal_number == SIGKILL || signal_number == SIGSTOP) continue;
        if (sigaction(signal_number, defaults, NULL) < 0)
            child_fail(report_fd, CHILD_SIGNALS, errno, pid);
    }
    group = setsid();
    if (group < 0 || group != pid)
        child_fail(report_fd, CHILD_SESSION, group < 0 ? errno : EINVAL, pid);
    if (chdir(b->config.cwd) < 0)
        child_fail(report_fd, CHILD_CWD, errno, pid);
    if (dup2(b->stdin_pipe[0], STDIN_FILENO) < 0 ||
        dup2(b->stdout_pipe[1], STDOUT_FILENO) < 0 ||
        dup2(b->stderr_pipe[1], STDERR_FILENO) < 0)
        child_fail(report_fd, CHILD_DUP, errno, pid);
    for (fd = 0; fd < 3; ++fd) {
        if (fcntl(fd, F_SETFD, 0) < 0)
            child_fail(report_fd, CHILD_DUP, errno, pid);
    }
    for (fd = 3; (uint32_t)fd < b->config.fd_ceiling; ++fd) {
        if (fd == report_fd || fd == go_fd) continue;
        if (close(fd) < 0 && errno != EBADF)
            child_fail(report_fd, CHILD_CLOSE, errno, pid);
    }
    if (sigprocmask(SIG_SETMASK, empty_mask, NULL) < 0)
        child_fail(report_fd, CHILD_SIGNALS, errno, pid);
    if (!child_report_write(report_fd, G1_REPORT_READY, CHILD_READY, 0, pid))
        _exit(127);
    n = -1;
    for (calls = 0; calls < G1_CHILD_IO_CALL_CAP; ++calls) {
        n = read(go_fd, &token, 1);
        if (!(n < 0 && errno == EINTR)) break;
    }
    if (n != 1 || token != G1_GO_BYTE)
        child_fail(report_fd, CHILD_GO, n < 0 ? errno : ECANCELED, pid);
    if (close(go_fd) < 0)
        child_fail(report_fd, CHILD_CLOSE, errno, pid);
    execve(b->config.path, b->config.argv, b->config.envp);
    child_fail(report_fd, CHILD_EXEC, errno, pid);
}

struct worker_context {
    struct g1_backend *b;
    bool proc_registered;
    bool go_sent;
    bool exit_observed;
    bool io_registered;
    bool stdin_registered;
    bool wait_failed;
    bool call_budget_exhausted;
    uint8_t report_bytes[sizeof(struct child_report) * 2u + 1u];
    size_t report_have;
    size_t reports_parsed;
};

/* Returns false without further work after STOP or an expired action budget. */
static bool
action_allowed(struct worker_context *w, uint64_t *now_out)
{
    struct g1_backend *b = w->b;
    uint64_t now = g1_backend_clock_ns();
    uint64_t fault, limit, supplied, kill_started, attempt_deadline;
    unsigned command = atomic_load_explicit(&b->command, memory_order_acquire);
    if (w->call_budget_exhausted) return false;
    if (now == 0) {
        (void)g1_backend_fault(b, G1_BF_CLOCK, 1);
        return false;
    }
    if (now_out != NULL) *now_out = now;
    if (command == G1_BC_STOP) return false;
    fault = atomic_load_explicit(&b->first_fault_ns, memory_order_acquire);
    attempt_deadline = atomic_load_explicit(&b->attempt_deadline_ns,
                                            memory_order_acquire);
    if (fault == 0 && now >= attempt_deadline) {
        (void)g1_backend_fault(b, G1_BF_TIMEOUT, attempt_deadline);
        fault = atomic_load_explicit(&b->first_fault_ns, memory_order_acquire);
    }
    if (fault != 0) {
        state_advance(b, G1_BS_CLEANUP);
        limit = add_saturating(fault, G1_CLEANUP_NS);
        supplied = atomic_load_explicit(&b->cleanup_deadline_ns,
                                        memory_order_acquire);
        if (supplied != 0) limit = minimum(limit, supplied);
        kill_started = atomic_load_explicit(&b->kill_started_ns,
                                            memory_order_acquire);
        if (kill_started != 0)
            limit = minimum(limit, add_saturating(kill_started, G1_TERM_NS));
        if (now >= limit) {
            b->result.cleanup_expired = true;
            return false;
        }
    }
    return true;
}

/*
 * Reserve a finite submission count. The last 1,024 calls of each class are
 * reserved for invalid-attempt cleanup. Exhaustion is an explicit unresolved
 * outcome; it never authorizes uncounted draining or an extended time budget.
 */
static bool
reserve_call(struct worker_context *w, uint64_t *count, uint64_t cap,
             bool allowed_during_cleanup)
{
    uint64_t fault = atomic_load_explicit(&w->b->first_fault_ns,
                                          memory_order_acquire);
    if (*count >= cap - G1_CLEANUP_CALL_RESERVE && fault == 0) {
        (void)g1_backend_fault(w->b, G1_BF_OPERATION_LIMIT,
                               g1_backend_clock_ns());
        fault = atomic_load_explicit(&w->b->first_fault_ns, memory_order_acquire);
    }
    if (*count >= cap) {
        w->call_budget_exhausted = true;
        return false;
    }
    if (fault != 0 && !allowed_during_cleanup) return false;
    ++*count;
    return true;
}

static bool
normal_action_allowed(struct worker_context *w)
{
    if (!action_allowed(w, NULL)) return false;
    return atomic_load_explicit(&w->b->first_fault_ns, memory_order_acquire) == 0
        && atomic_load_explicit(&w->b->command, memory_order_acquire) == G1_BC_RUN;
}

static bool
close_owned(struct worker_context *w, int *fd)
{
    int old;
    if (*fd == -1) return true;
    if (*fd < 0) return false;
    if (!action_allowed(w, NULL)) return false;
    old = *fd;
    if (close(old) == 0) {
        *fd = -1;
        (void)action_allowed(w, NULL);
        return true;
    }
    w->b->result.close_uncertain = true;
    w->b->result.close_errno = errno;
    *fd = -2;
    (void)g1_backend_fault(w->b, G1_BF_CLOSE, g1_backend_clock_ns());
    return false;
}

static void
close_all(struct worker_context *w)
{
    struct g1_backend *b = w->b;
    int *fds[] = {
        &b->stdin_pipe[0], &b->stdin_pipe[1],
        &b->stdout_pipe[0], &b->stdout_pipe[1],
        &b->stderr_pipe[0], &b->stderr_pipe[1],
        &b->ready_pipe[0], &b->ready_pipe[1],
        &b->go_pipe[0], &b->go_pipe[1], &b->kq
    };
    size_t i;
    bool all_closed = true;
    for (i = 0; i < sizeof(fds) / sizeof(fds[0]); ++i) {
        if (*fds[i] >= 0) (void)close_owned(w, fds[i]);
        if (*fds[i] != -1) all_closed = false;
    }
    b->result.all_parent_pipes_closed = all_closed && !b->result.close_uncertain;
    if (b->result.all_parent_pipes_closed)
        b->result.final_close_ns = g1_backend_clock_ns();
}

static bool
register_event(struct worker_context *w, uintptr_t ident, int16_t filter,
               uint32_t fflags)
{
    struct kevent change, receipt;
    struct timespec zero = {0, 0};
    int n;
    if (!action_allowed(w, NULL)) return false;
    EV_SET(&change, ident, filter, EV_ADD | EV_CLEAR | EV_RECEIPT,
           fflags, 0, NULL);
    if (!reserve_call(w, &w->b->result.poll_calls, G1_POLL_CALL_CAP, true))
        return false;
    n = kevent(w->b->kq, &change, 1, &receipt, 1, &zero);
    if (n != 1 || !(receipt.flags & EV_ERROR) || receipt.data != 0 ||
        receipt.ident != ident || receipt.filter != filter) {
        (void)g1_backend_fault(w->b, G1_BF_KQUEUE, g1_backend_clock_ns());
        return false;
    }
    return action_allowed(w, NULL);
}

static void
read_reports(struct worker_context *w)
{
    struct g1_backend *b = w->b;
    ssize_t n;
    if (b->ready_pipe[0] < 0 || !action_allowed(w, NULL) ||
        !reserve_call(w, &b->result.read_calls, G1_READ_CALL_CAP, true)) return;
    n = read(b->ready_pipe[0], w->report_bytes + w->report_have,
             sizeof(w->report_bytes) - w->report_have);
    if (n < 0) {
        if (errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR)
            (void)g1_backend_fault(b, G1_BF_CONTROL, g1_backend_clock_ns());
        return;
    }
    if (n == 0) {
        b->result.control_eof = true;
        if (w->report_have % sizeof(struct child_report) != 0 ||
            !b->result.setup_proved)
            (void)g1_backend_fault(b, G1_BF_CONTROL, g1_backend_clock_ns());
        (void)close_owned(w, &b->ready_pipe[0]);
        return;
    }
    w->report_have += (size_t)n;
    if (w->report_have == sizeof(w->report_bytes)) {
        (void)g1_backend_fault(b, G1_BF_CONTROL, g1_backend_clock_ns());
        (void)close_owned(w, &b->ready_pipe[0]);
        return;
    }
    while ((w->reports_parsed + 1u) * sizeof(struct child_report) <=
           w->report_have) {
        struct child_report report;
        memcpy(&report, w->report_bytes +
               w->reports_parsed * sizeof(report), sizeof(report));
        ++w->reports_parsed;
        if (report.magic != G1_REPORT_MAGIC ||
            report.pid != b->result.child_pid ||
            (report.kind != G1_REPORT_READY && report.kind != G1_REPORT_FAILURE)) {
            (void)g1_backend_fault(b, G1_BF_CONTROL, g1_backend_clock_ns());
            continue;
        }
        if (report.kind == G1_REPORT_READY) {
            if (w->reports_parsed != 1 || report.stage != CHILD_READY ||
                report.error != 0 || b->result.setup_proved) {
                (void)g1_backend_fault(b, G1_BF_CONTROL, g1_backend_clock_ns());
            } else {
                b->result.setup_proved = true;
                b->result.child_pgid = b->result.child_pid;
                b->result.setup_observed_ns = g1_backend_clock_ns();
                state_advance(b, G1_BS_SETUP_READY);
            }
        } else {
            b->result.setup_stage = (int)report.stage;
            b->result.setup_errno = report.error;
            if (report.stage == CHILD_EXEC) b->result.exec_errno = report.error;
            (void)g1_backend_fault(b,
                report.stage == CHILD_EXEC ? G1_BF_EXEC : G1_BF_SETUP,
                g1_backend_clock_ns());
        }
    }
}

static void
read_stream(struct worker_context *w, bool standard_error)
{
    struct g1_backend *b = w->b;
    int *fd = standard_error ? &b->stderr_pipe[0] : &b->stdout_pipe[0];
    uint8_t *bytes = standard_error ? b->result.stderr_bytes : b->result.stdout_bytes;
    size_t *length = standard_error ? &b->result.stderr_len : &b->result.stdout_len;
    const size_t cap = standard_error ? G1_STDERR_CAP : G1_STDOUT_CAP;
    ssize_t n;
    if (*fd < 0 || !action_allowed(w, NULL)) return;
    if (*length >= cap) return; /* never acquire or discard an uncounted byte */
    if (!reserve_call(w, &b->result.read_calls, G1_READ_CALL_CAP, true)) return;
    n = read(*fd, bytes + *length, cap - *length);
    if (n < 0) {
        if (errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR)
            (void)g1_backend_fault(b, G1_BF_CAPTURE, g1_backend_clock_ns());
        return;
    }
    if (n == 0) {
        if (standard_error) {
            b->result.stderr_eof = true;
            b->result.stderr_eof_ns = g1_backend_clock_ns();
        } else {
            b->result.stdout_eof = true;
            b->result.stdout_eof_ns = g1_backend_clock_ns();
        }
        (void)close_owned(w, fd);
        return;
    }
    *length += (size_t)n;
    if (standard_error)
        (void)g1_backend_fault(b, G1_BF_STDERR_PRESENT, g1_backend_clock_ns());
    if (*length == cap) {
        (void)g1_backend_fault(b,
            standard_error ? G1_BF_STDERR_OVERFLOW : G1_BF_STDOUT_OVERFLOW,
            g1_backend_clock_ns());
        (void)close_owned(w, fd);
    }
}

static void
send_go(struct worker_context *w)
{
    struct g1_backend *b = w->b;
    uint8_t token = G1_GO_BYTE;
    ssize_t n;
    if (w->go_sent || !w->proc_registered || !b->result.setup_proved ||
        !normal_action_allowed(w)) return;
    if (!reserve_call(w, &b->result.write_calls, G1_WRITE_CALL_CAP, false)) return;
    n = write(b->go_pipe[1], &token, 1);
    if (n == 1) {
        w->go_sent = true;
        (void)close_owned(w, &b->go_pipe[1]);
    } else if (!(n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK ||
                          errno == EINTR))) {
        (void)g1_backend_fault(b, G1_BF_CONTROL, g1_backend_clock_ns());
    }
}

static void
write_input(struct worker_context *w)
{
    struct g1_backend *b = w->b;
    ssize_t n;
    if (b->stdin_pipe[1] < 0 || !b->result.setup_proved ||
        !b->result.exec_observed || !b->result.control_eof ||
        w->exit_observed || !normal_action_allowed(w)) return;
    if (!w->stdin_registered) {
        w->stdin_registered = register_event(w, (uintptr_t)b->stdin_pipe[1],
                                             EVFILT_WRITE, 0);
        if (!w->stdin_registered || !normal_action_allowed(w)) return;
    }
    if (b->result.input_written < b->config.input_len) {
        if (!reserve_call(w, &b->result.write_calls, G1_WRITE_CALL_CAP, false)) return;
        n = write(b->stdin_pipe[1], b->input_bytes + b->result.input_written,
                  b->config.input_len - b->result.input_written);
        if (n > 0) b->result.input_written += (size_t)n;
        else if (!(n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK ||
                            errno == EINTR)))
            (void)g1_backend_fault(b, G1_BF_INPUT, g1_backend_clock_ns());
    }
    if (b->result.input_written == b->config.input_len &&
        normal_action_allowed(w)) {
        b->result.input_closed = close_owned(w, &b->stdin_pipe[1]);
        if (b->result.input_closed)
            b->result.input_close_ns = g1_backend_clock_ns();
    }
}

static void
cleanup_signals(struct worker_context *w)
{
    struct g1_backend *b = w->b;
    uint64_t now, fault;
    unsigned command;
    int signal_number, result, signal_error;
    pid_t target;
    uint_fast64_t absent = 0;
    if (b->result.signals_closed || !b->result.created || b->result.reaped ||
        !action_allowed(w, &now)) return;
    fault = atomic_load_explicit(&b->first_fault_ns, memory_order_acquire);
    if (fault == 0) return;
    command = atomic_load_explicit(&b->command, memory_order_acquire);
    if (command >= G1_BC_KILL || now >= add_saturating(fault, G1_TERM_NS)) {
        (void)atomic_compare_exchange_strong_explicit(&b->kill_started_ns,
            &absent, now, memory_order_release, memory_order_relaxed);
        if (!action_allowed(w, NULL)) return;
        if (b->result.kill_attempted) {
            b->result.signals_closed = true;
            return;
        }
        signal_number = SIGKILL;
    } else {
        if (b->result.term_attempted) return;
        signal_number = SIGTERM;
    }
    if (b->result.child_pid <= 1) {
        b->result.ownership_unresolved = true;
        b->result.signals_closed = true;
        (void)g1_backend_fault(b, G1_BF_SIGNAL, now);
        return;
    }
    target = b->result.setup_proved ? -b->result.child_pid : b->result.child_pid;
    if (signal_number == SIGTERM) {
        b->result.term_attempted = true;
        b->result.term_call_ns = now;
    } else {
        b->result.kill_attempted = true;
        b->result.kill_call_ns = now;
    }
    result = kill(target, signal_number);
    signal_error = result < 0 ? errno : 0;
    if (signal_number == SIGTERM) b->result.term_return_ns = g1_backend_clock_ns();
    else b->result.kill_return_ns = g1_backend_clock_ns();
    if (result < 0) {
        if (signal_number == SIGTERM) b->result.term_errno = signal_error;
        else b->result.kill_errno = signal_error;
        (void)g1_backend_fault(b, G1_BF_SIGNAL, g1_backend_clock_ns());
    }
    /* This worker is the only signal caller. No pending call remains here. */
    if (signal_number == SIGKILL) b->result.signals_closed = true;
    (void)action_allowed(w, NULL);
}

static void
collect_wait(struct worker_context *w)
{
    struct g1_backend *b = w->b;
    pid_t result;
    int status;
    if (!b->result.created || b->result.reaped || w->wait_failed ||
        !b->result.signals_closed || !action_allowed(w, NULL)) return;
    if (!reserve_call(w, &b->result.poll_calls, G1_POLL_CALL_CAP, true)) return;
    result = waitpid(b->result.child_pid, &status, WNOHANG);
    if (result == b->result.child_pid) {
        b->result.wait_status = status;
        if (WIFEXITED(status) || WIFSIGNALED(status)) {
            b->result.reaped = true;
            b->result.reap_ns = g1_backend_clock_ns();
            if (WIFSIGNALED(status))
                (void)g1_backend_fault(b, G1_BF_WAIT, b->result.reap_ns);
        } else {
            b->result.ownership_unresolved = true;
            w->wait_failed = true;
            (void)g1_backend_fault(b, G1_BF_WAIT, g1_backend_clock_ns());
        }
    } else if (result < 0 && errno != EINTR) {
        b->result.wait_errno = errno;
        b->result.ownership_unresolved = true;
        w->wait_failed = true;
        (void)g1_backend_fault(b, G1_BF_WAIT, g1_backend_clock_ns());
    } else if (result > 0) {
        b->result.ownership_unresolved = true;
        w->wait_failed = true;
        (void)g1_backend_fault(b, G1_BF_WAIT, g1_backend_clock_ns());
    }
    (void)action_allowed(w, NULL);
}

static void
poll_events(struct worker_context *w)
{
    struct g1_backend *b = w->b;
    struct kevent events[8];
    struct timespec timeout;
    uint64_t now, end, fault, kill_started, supplied, span;
    int n, i;
    if (!action_allowed(w, &now)) return;
    end = atomic_load_explicit(&b->attempt_deadline_ns, memory_order_acquire);
    fault = atomic_load_explicit(&b->first_fault_ns, memory_order_acquire);
    if (fault != 0) {
        end = add_saturating(fault, G1_CLEANUP_NS);
        supplied = atomic_load_explicit(&b->cleanup_deadline_ns, memory_order_acquire);
        if (supplied != 0) end = minimum(end, supplied);
        kill_started = atomic_load_explicit(&b->kill_started_ns, memory_order_acquire);
        if (kill_started != 0) end = minimum(end, add_saturating(kill_started, G1_TERM_NS));
        else if (now < add_saturating(fault, G1_TERM_NS))
            end = minimum(end, add_saturating(fault, G1_TERM_NS));
    }
    if (end <= now) return;
    span = minimum(end - now, G1_EVENT_SLICE_NS);
    timeout.tv_sec = 0;
    timeout.tv_nsec = (long)span;
    if (!reserve_call(w, &b->result.poll_calls, G1_POLL_CALL_CAP, true)) return;
    n = kevent(b->kq, NULL, 0, events, 8, &timeout);
    if (n < 0) {
        if (errno != EINTR)
            (void)g1_backend_fault(b, G1_BF_KQUEUE, g1_backend_clock_ns());
        return;
    }
    for (i = 0; i < n; ++i) {
        if (events[i].flags & EV_ERROR) {
            (void)g1_backend_fault(b, G1_BF_KQUEUE, g1_backend_clock_ns());
            continue;
        }
        if (events[i].filter == EVFILT_PROC &&
            events[i].ident == (uintptr_t)b->result.child_pid) {
            if (events[i].fflags & NOTE_EXEC) {
                if (!w->go_sent || !b->result.setup_proved)
                    (void)g1_backend_fault(b, G1_BF_EXEC, g1_backend_clock_ns());
                else {
                    b->result.exec_observed = true;
                    b->result.exec_observed_ns = g1_backend_clock_ns();
                    state_advance(b, G1_BS_EXEC_OBSERVED);
                }
            }
            if (events[i].fflags & NOTE_EXIT) {
                w->exit_observed = true;
                if (!b->result.exec_observed ||
                    b->result.input_written != b->config.input_len ||
                    !b->result.input_closed)
                    (void)g1_backend_fault(b, G1_BF_INPUT, g1_backend_clock_ns());
            }
        }
    }
    (void)action_allowed(w, NULL);
}

void *
g1_backend_worker(void *opaque)
{
    struct g1_backend *b = opaque;
    struct worker_context w;
    struct sigaction defaults;
    sigset_t blocked, empty;
    struct timespec idle = {0, 1000000};
    pid_t pid;
    uint64_t now;
    int error;
    bool unclaimed = false;
    unsigned start_polls;
    if (!atomic_compare_exchange_strong_explicit(&b->worker_claimed, &unclaimed,
            true, memory_order_acq_rel, memory_order_acquire)) {
        (void)g1_backend_fault(b, G1_BF_EXTERNAL, g1_backend_clock_ns());
        return NULL;
    }
    memset(&w, 0, sizeof(w));
    w.b = b;
    state_advance(b, G1_BS_WAIT_START);
    for (start_polls = 0; start_polls < G1_START_POLL_CAP; ++start_polls) {
        if (atomic_load_explicit(&b->start, memory_order_acquire)) break;
        if (atomic_load_explicit(&b->command, memory_order_acquire) == G1_BC_STOP ||
            atomic_load_explicit(&b->first_fault_ns, memory_order_acquire) != 0)
            goto finish;
        (void)nanosleep(&idle, NULL);
    }
    if (start_polls == G1_START_POLL_CAP) {
        (void)g1_backend_fault(b, G1_BF_OPERATION_LIMIT, g1_backend_clock_ns());
        goto finish;
    }
    if (!normal_action_allowed(&w)) goto finish;
    memset(&defaults, 0, sizeof(defaults));
    defaults.sa_handler = SIG_DFL;
    sigemptyset(&defaults.sa_mask);
    sigemptyset(&empty);
    sigfillset(&blocked);
    error = pthread_sigmask(SIG_SETMASK, &blocked, NULL);
    if (error != 0) {
        (void)g1_backend_fault(b, G1_BF_SETUP, g1_backend_clock_ns());
        goto finish;
    }
    error = audit_descriptors(b->config.fd_ceiling);
    if (error != 0) {
        (void)g1_backend_fault(b, G1_BF_FD_ROSTER, g1_backend_clock_ns());
        goto finish;
    }
    if (!normal_action_allowed(&w)) goto finish;
    state_advance(b, G1_BS_CREATING);
    pid = fork();
    if (pid == 0) child_main(b, &defaults, &empty);
    error = errno;
    b->result.fork_return_ns = g1_backend_clock_ns();
    b->result.fork_returned = true;
    if (pid < 0) {
        b->result.fork_errno = error;
        (void)g1_backend_fault(b, G1_BF_FORK, g1_backend_clock_ns());
        goto finish;
    }
    b->result.created = true;
    b->result.child_pid = pid;
    state_advance(b, G1_BS_CHILD_CREATED);
    if (!normal_action_allowed(&w)) {
        b->result.late_creation = true;
        (void)g1_backend_fault(b, G1_BF_LATE_CREATION, g1_backend_clock_ns());
    }
    /* No GO can be released before the registered process filter and READY. */
    (void)close_owned(&w, &b->stdin_pipe[0]);
    (void)close_owned(&w, &b->stdout_pipe[1]);
    (void)close_owned(&w, &b->stderr_pipe[1]);
    (void)close_owned(&w, &b->ready_pipe[1]);
    (void)close_owned(&w, &b->go_pipe[0]);
    if (!action_allowed(&w, NULL)) goto finish;
    w.proc_registered = register_event(&w, (uintptr_t)pid, EVFILT_PROC,
                                       NOTE_EXEC | NOTE_EXIT);
    if (!action_allowed(&w, NULL)) goto finish;
    w.io_registered = register_event(&w, (uintptr_t)b->stdout_pipe[0], EVFILT_READ, 0)
        && register_event(&w, (uintptr_t)b->stderr_pipe[0], EVFILT_READ, 0)
        && register_event(&w, (uintptr_t)b->ready_pipe[0], EVFILT_READ, 0);
    for (;;) {
        if (!action_allowed(&w, &now)) break;
        read_reports(&w);
        read_stream(&w, false);
        read_stream(&w, true);
        if (!action_allowed(&w, NULL)) break;
        if (atomic_load_explicit(&b->first_fault_ns, memory_order_acquire) != 0) {
            /* EOF/cancellation of GO cannot grant a late child permission. */
            (void)close_owned(&w, &b->go_pipe[1]);
            if (b->stdin_pipe[1] >= 0) {
                b->result.input_closed = close_owned(&w, &b->stdin_pipe[1]);
                if (b->result.input_closed)
                    b->result.input_close_ns = g1_backend_clock_ns();
            }
            cleanup_signals(&w);
        } else {
            send_go(&w);
            write_input(&w);
        }
        /*
         * Before the sole reap, permanently disable all future signalling.
         * A leader exit alone is insufficient while a stream remains open.
         */
        if (!b->result.signals_closed && w.exit_observed &&
            b->result.stdout_eof && b->result.stderr_eof &&
            b->result.control_eof && b->result.input_closed)
            b->result.signals_closed = true;
        collect_wait(&w);
        if (b->result.reaped && b->stdout_pipe[0] < 0 &&
            b->stderr_pipe[0] < 0 && b->ready_pipe[0] < 0) break;
        poll_events(&w);
    }
finish:
    /* No operation, including close or wait, is newly started past the gate. */
    close_all(&w);
    if (b->result.created && !b->result.reaped)
        b->result.ownership_unresolved = true;
    b->result.stdout_complete = b->result.stdout_eof &&
                               b->result.stdout_len < G1_STDOUT_CAP;
    b->result.stderr_complete = b->result.stderr_eof &&
                               b->result.stderr_len < G1_STDERR_CAP;
    state_advance(b, G1_BS_FINISHED);
    atomic_store_explicit(&b->done, true, memory_order_release);
    return NULL;
}
