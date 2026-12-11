/* Independent inert timing cases. Compile only with P's test dependencies.
 * No scheduler, native operations, driver entry or worker entry. */
#ifndef P01_DRIVER_SOURCE_HOST_TEST
#error "source-host cases only"
#endif
#define kill record_signal
#define kevent(...) record_poll(__VA_ARGS__)
#include "init_backend_test.c"
#undef kevent
#undef kill
#define sigaction(...) init_fake_sigaction(__VA_ARGS__)
#include "driver.c"
#undef sigaction
#include <stdio.h>
#include <inttypes.h>

#define S(n) ((uint64_t)(n)*P01_NS)
static uint64_t ticks[32];
static unsigned reads, cases, failures, signals_seen, polls_seen;
static int selection;
static long poll_ns;

uint64_t init_test_clock(void)
{
    assert(reads < 32);
    return ticks[reads++];
}

int record_signal(pid_t target, int sig)
{
    assert(target == FAKE_PID && signals_seen++ == 0);
    assert(sig == SIGTERM || sig == SIGKILL);
    selection = sig;
    return 0;
}

int record_poll(int q, const struct kevent *change, int count,
                struct kevent *events, int n, const struct timespec *timeout)
{
    assert(q == QUEUE_FD && !change && !count && events && n == 8);
    assert(!timeout->tv_sec && polls_seen++ == 0);
    poll_ns = timeout->tv_nsec;
    return 0;
}

static void reset(uint64_t tail)
{
    static char *args[] = {"inert", NULL}, *env[] = {NULL};
    static const uint8_t input[] = {1};
    struct g1_backend_config cfg = {"inert", args, env, "/", input, 1, 64};
    struct driver *d = &context;
    memset(d,0,sizeof(*d));
    initialize_atomics(d);
    atomic_init(&interrupted,0);
    d->mode = P01_MODE_CALL;
    atomic_store(&d->setup_start_ns,S(100));
    atomic_store(&d->setup_end_ns,S(220));
    atomic_store(&d->prepared,1);
    reads = signals_seen = polls_seen = 0;
    selection = 0;
    poll_ns = -1;
    for (unsigned i=0; i<32; ++i) ticks[i]=tail;
    init_test_reset(0);
    assert(!g1_backend_clock_init());
    assert(!g1_backend_init(&d->backend,&cfg));
    assert(!reads && init_test_pipes()==5 && init_test_audits()==2);
    atomic_store(&d->backend_initialized,1);
    atomic_store(&d->backend.worker_claimed,true);
    state_advance(&d->backend,G1_BS_WAIT_START);
    ++cases;
}

static const char *label(int sig)
{
    return sig==SIGTERM ? "TERM" : sig==SIGKILL ? "KILL" : "none";
}

/* Publish both faults before applying the real worker selector. Preserve
 * winning metadata. The earlier original time is also known to the driver. */
static void phase(const char *name, unsigned winner, bool earlier,
                  uint64_t now, int expected, long expected_span)
{
    struct driver *d = &context;
    struct g1_backend *b = &d->backend;
    struct worker_context w = {.b=b};
    reset(now);
    atomic_store(&d->attempt_t0_ns,S(200));
    atomic_store(&d->attempt_end_ns,S(500));
    atomic_store(&d->attempt_armed,1);
    assert(!g1_backend_start(b,S(200),S(500)));
    b->result.created=true;
    b->result.child_pid=FAKE_PID;
    state_advance(b,G1_BS_CHILD_CREATED);
    ticks[0]=S(winner);
    worker_fault_now(&w,G1_BF_CAPTURE);
    if (earlier) controller_fault(d,P01_FAULT_INTERRUPTED,S(220));
    assert(atomic_load(&b->first_fault)==G1_BF_CAPTURE);
    assert(atomic_load(&b->first_fault_ns)==S(winner));
    uint64_t tau=earlier ? S(220) : S(winner);
    assert(atomic_load(&b->cleanup_deadline_ns)==tau+S(10));
    if (expected_span>=0) poll_events(&w);
    else cleanup_signals(&w);
    bool ok = selection==expected && poll_ns==expected_span &&
              (now<tau+S(10) || (w.stopped && b->result.cleanup_expired));
    printf("%s winner=%u earliestNs=%"PRIu64" nowNs=%"PRIu64" endNs=%"PRIu64
           " selected=%s expected=%s pollNs=%ld expectedPollNs=%ld stopped=%d %s\n",
           name,winner,tau,now,(uint64_t)atomic_load(&b->cleanup_deadline_ns),label(selection),label(expected),
           poll_ns,expected_span,w.stopped,ok?"pass":"FAIL");
    failures+=!ok;
}

/* Exact driver.c lines 1175-1291. Two iterations instead of the full cap.
 * Replace the terminal decision by a return. No real sleep, cancel or exit. */
#undef P01_DRIVER_POLLS
#define P01_DRIVER_POLLS 2u
#define stop_and_exit(ptr) return 1
#define _Exit(code) return 2
#define nanosleep(delay,remaining) 0
static int two_ticks(struct driver *d)
{
    p01_control control;
    unsigned mode=d->mode;
    uint64_t now, last=S(100), polls, fault, backend_fault, kill, cutoff;
    bool process_noted=false;
    assert(!p01_control_init(&control,last,120));
#include "loop.inc"
    return 0;
}
#undef stop_and_exit
#undef _Exit
#undef nanosleep

static void controller(const char *name, bool arm, uint64_t a, uint64_t b,
                       uint64_t c, uint64_t tail, int expected)
{
    struct driver *d=&context;
    struct worker_context w={.b=&d->backend};
    reset(tail);
    atomic_store(&d->launch_ready,arm);
    ticks[0]=a; ticks[1]=b; ticks[2]=c;
    int decision=two_ticks(d);
    unsigned observed=reads;
    assert(decision!=2);
    /* Schedule a first pre-start close only following actual fault, no
     * start and no terminal decision. Never retry or reverse a STOP. */
    if (!decision && atomic_load(&d->backend.first_fault_ns) &&
        !atomic_load(&d->backend.start))
        (void)close_owned(&w,&d->backend.stdin_pipe[0]);
    bool ok=decision==expected;
    printf("%s samples=%u ticksNs=",name,observed);
    for (unsigned i=0;i<observed;++i)
        printf("%s%"PRIu64,i?",":"",ticks[i]);
    printf(" faultNs=%"PRIu64" endNs=%"PRIuFAST64" command=%u stop=%d expectedStop=%d closes=%u %s\n",
           atomic_load(&d->shared_first_fault_ns),
           atomic_load(&d->backend.cleanup_deadline_ns),atomic_load(&d->backend.command),
           decision,expected,init_test_closes(),ok?"pass":"FAIL");
    failures+=!ok;
}

int main(void)
{
    phase("single_later",225,false,S(226),SIGTERM,-1);
    phase("single_earlier",220,false,S(226),SIGKILL,-1);
    phase("before_boundary",224,true,S(225)-1,SIGTERM,-1);
    phase("at_boundary",225,true,S(225),SIGKILL,-1);
    phase("after_boundary",225,true,S(226),SIGKILL,-1);
    phase("at_final",225,true,S(230),0,-1);
    phase("single_poll",220,false,S(225)-1,0,1);
    phase("competing_poll",224,true,S(225)-1,0,1);
    controller("ordinary_arm",true,S(218),S(219),S(220),S(220),0);
    controller("setup_timeout",true,S(219),S(220),S(221),S(221),0);
    controller("loop_rollback",false,S(219),S(218),S(221),S(221),1);
    controller("loop_expiry",false,S(220),S(221),S(230),S(230),1);
    controller("arm_expiry",true,S(219),S(230),S(221),S(221),1);
    controller("arm_regression",true,S(219),S(218),S(219),S(219),1);
    controller("arm_unavailable",true,S(219),0,S(219),S(219),1);
    controller("command_expiry",false,S(220),S(230),S(221),S(221),1);
    controller("command_regression",false,S(220),S(222),S(221),S(221),1);
    controller("command_unavailable",false,S(220),0,S(221),S(221),1);
    printf("cases=%u failed=%u\n",cases,failures);
    return failures ? 1 : 0;
}
