#ifndef G1_BACKEND_DARWIN_H
#define G1_BACKEND_DARWIN_H

#include <stdatomic.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <sys/types.h>

/* One source-selected Darwin backend. There is no production host fallback. */
#define G1_INPUT_CAP 4096u
#define G1_STDOUT_CAP 32769u
#define G1_STDERR_CAP 4097u
#define G1_FD_CEILING_MAX 4096u
#define G1_FD_ROSTER_CAP 128u
#define G1_READ_CALL_CAP UINT64_C(262144)
#define G1_WRITE_CALL_CAP UINT64_C(131072)
#define G1_POLL_CALL_CAP UINT64_C(65536)
#define G1_CHILD_IO_CALL_CAP 64u
#define G1_CHILD_OPERATION_CAP 4500u
#define G1_START_POLL_CAP 1048576u

enum g1_backend_fault {
    G1_BF_NONE = 0,
    G1_BF_EXTERNAL,
    G1_BF_TIMEOUT,
    G1_BF_INTERRUPTED,
    G1_BF_INIT,
    G1_BF_FD_ROSTER,
    G1_BF_FORK,
    G1_BF_LATE_CREATION,
    G1_BF_SETUP,
    G1_BF_CONTROL,
    G1_BF_KQUEUE,
    G1_BF_EXEC,
    G1_BF_INPUT,
    G1_BF_STDOUT_OVERFLOW,
    G1_BF_STDERR_PRESENT,
    G1_BF_STDERR_OVERFLOW,
    G1_BF_CAPTURE,
    G1_BF_SIGNAL,
    G1_BF_WAIT,
    G1_BF_CLOSE,
    G1_BF_CLEANUP_EXPIRED,
    G1_BF_CLOCK,
    G1_BF_OPERATION_LIMIT
};

enum g1_backend_command {
    G1_BC_RUN = 0,
    G1_BC_TERM = 1,
    G1_BC_KILL = 2,
    G1_BC_STOP = 3
};

enum g1_backend_state {
    G1_BS_NEW = 0,
    G1_BS_READY,
    G1_BS_WAIT_START,
    G1_BS_CREATING,
    G1_BS_CHILD_CREATED,
    G1_BS_SETUP_READY,
    G1_BS_EXEC_OBSERVED,
    G1_BS_CLEANUP,
    G1_BS_FINISHED
};

struct g1_backend_config {
    const char *path;
    char *const *argv;
    char *const *envp;
    const char *cwd;
    const uint8_t *input;
    size_t input_len;
    uint32_t fd_ceiling;
};

struct g1_backend_result {
    pid_t child_pid;
    pid_t child_pgid;
    int fork_errno;
    int setup_stage;
    int setup_errno;
    int exec_errno;
    int wait_status;
    int wait_errno;
    int term_errno;
    int kill_errno;
    int close_errno;
    size_t input_written;
    size_t stdout_len;
    size_t stderr_len;
    /* Parent-side read/write submissions, including the control pipes. */
    uint64_t read_calls;
    uint64_t write_calls;
    /* All kevent (registration included) and waitpid submissions. */
    uint64_t poll_calls;
    bool fork_returned;
    bool created;
    bool late_creation;
    bool setup_proved;
    bool exec_observed;
    bool control_eof;
    bool input_closed;
    bool stdout_eof;
    bool stderr_eof;
    bool stdout_complete;
    bool stderr_complete;
    bool term_attempted;
    bool kill_attempted;
    bool signals_closed;
    bool reaped;
    bool all_parent_pipes_closed;
    bool close_uncertain;
    bool ownership_unresolved;
    bool cleanup_expired;
    uint64_t fork_return_ns;
    uint64_t setup_observed_ns;
    uint64_t exec_observed_ns;
    uint64_t input_close_ns;
    uint64_t stdout_eof_ns;
    uint64_t stderr_eof_ns;
    uint64_t term_call_ns;
    uint64_t term_return_ns;
    uint64_t kill_call_ns;
    uint64_t kill_return_ns;
    uint64_t reap_ns;
    uint64_t final_close_ns;
    uint8_t stdout_bytes[G1_STDOUT_CAP];
    uint8_t stderr_bytes[G1_STDERR_CAP];
};

struct g1_backend {
    /* Immutable after init; pointed-to argv/env/cwd storage must stay alive. */
    struct g1_backend_config config;
    uint8_t input_bytes[G1_INPUT_CAP];
    /* Single owner: setup until transfer to worker. Read after acquire(done). */
    struct g1_backend_result result;
    int stdin_pipe[2];
    int stdout_pipe[2];
    int stderr_pipe[2];
    int ready_pipe[2];
    int go_pipe[2];
    int kq;
    /* Controller/worker communication; no mutex, allocation, or join. */
    atomic_bool worker_claimed;
    atomic_bool submitted;
    atomic_bool start;
    atomic_bool done;
    atomic_uint command;
    atomic_uint state;
    atomic_uint first_fault;
    atomic_uint_fast64_t first_fault_ns;
    atomic_uint_fast64_t t0_ns;
    atomic_uint_fast64_t attempt_deadline_ns;
    /* Independent of winning diagnostics and supplied final caps. */
    atomic_uint_fast64_t earliest_fault_ns;
    atomic_uint_fast64_t cleanup_deadline_ns;
    atomic_uint_fast64_t kill_started_ns;
};

/* Initialize once before timing threads; 0 is success. */
int g1_backend_clock_init(void);
/* Continuous time in ns, including system sleep. Zero means unavailable. */
uint64_t g1_backend_clock_ns(void);

/*
 * Run in the bounded setup worker. All other descriptor/signal owners must be
 * quiescent. A timing controller may already exist. The caller must have set
 * SIGCHLD to SIG_DFL without SA_NOCLDWAIT, and must neither wait nor change it.
 * No open/dup/descriptor reuse is permitted from successful init through done.
 * Held output FDs may be written, but not concurrently closed before fork and
 * child setup complete. Config/argv/env/cwd are frozen and lifetime-pinned
 * until done or process termination, including after a controller deadline.
 * The bounded own-FD roster is rechecked immediately before fork. The setup
 * owner must guard time before and after this clock-free call. For non-null
 * arguments even an error leaves all acquired slots with that owner: abort
 * setup once on failure, or transfer to one worker on success.
 */
int g1_backend_init(struct g1_backend *b,
                    const struct g1_backend_config *config);

/* Only after permanent fault, before creating any worker or submitting start.
 * checked_now returns a checked cleanup timestamp, or zero to stop closing. */
void g1_backend_abort_setup(struct g1_backend *b,
                            uint64_t (*checked_now)(void *), void *owner);

/* Release once, immediately after the controller arms the attempt clock. */
int g1_backend_start(struct g1_backend *b, uint64_t t0_ns,
                     uint64_t attempt_deadline_ns);

/*
 * first_fault_ns is the permanent invalidity latch. Its winning writer then
 * release-publishes first_fault; NONE can briefly coexist with a nonzero time.
 * No observer waits for that publication. Returns true only for the winner.
 * All proposals reduce TERM and final limits using original fault times.
 */
bool g1_backend_fault(struct g1_backend *b,
                      enum g1_backend_fault reason, uint64_t now_ns);

/*
 * Monotone command. cleanup_deadline_ns is an absolute final stop deadline;
 * zero leaves the previously set deadline unchanged. Supplied deadlines only
 * shorten the first-fault+10s ceiling. TERM lasts at most 5s; KILL plus wait/
 * final drain lasts at most 5s from the first KILL phase, never reset.
 * phase_ns is the checked dispatch time for TERM or original checked phase
 * start for KILL. Commands never read time. STOP needs no valid time.
 * STOP prohibits any subsequent new syscall action when next observed.
 */
void g1_backend_command(struct g1_backend *b,
                         enum g1_backend_command command,
                         uint64_t cleanup_deadline_ns, uint64_t phase_ns);

/* pthread entry. Exactly one worker; never cancel or join on a deadline. */
void *g1_backend_worker(void *opaque);

#endif
