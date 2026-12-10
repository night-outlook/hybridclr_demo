#ifndef P01_DRIVER_SOURCE_HOST_TEST
#error "init_backend_test.c is test-only; never compile into the native supervisor"
#endif

/* Keep the production initializer, unwind and clock conversion intact. Rename
 * only their external dependencies, including the source-host declarations.
 * The driver test supplies init_test_clock for every tick. Section GC and the
 * linked symbol check exclude the backend worker and its process operations. */
#define mach_continuous_time init_test_clock
#define mach_timebase_info init_fake_timebase
#define proc_pidinfo init_fake_pidinfo
#define getpid init_fake_getpid
#define sigaction(...) init_fake_sigaction(__VA_ARGS__)
#define pipe init_fake_pipe
#define fcntl init_fake_fcntl
#define close init_fake_close
#define kqueue init_fake_kqueue
#include "backend_darwin.c"
#undef kqueue
#undef close
#undef fcntl
#undef pipe
#undef sigaction
#undef getpid
#undef proc_pidinfo
#undef mach_timebase_info
#undef mach_continuous_time

#include <assert.h>

/* One synchronous call per reset. Only the three standard descriptors, five
 * pipe pairs and one queue can exist. No host descriptor is inspected. */
enum { FAKE_PID = 42, QUEUE_FD = 13 };
static bool live[QUEUE_FD + 1];
static bool refuse_queue, uncertain_close;
static unsigned pipes, closes, audits;

void init_test_reset(int fail_kqueue)
{
    memset(live, 0, sizeof(live));
    live[0] = live[1] = live[2] = true;
    refuse_queue = fail_kqueue != 0;
    uncertain_close = false;
    pipes = closes = audits = 0;
}

unsigned init_test_pipes(void) { return pipes; }
unsigned init_test_closes(void) { return closes; }
unsigned init_test_audits(void) { return audits; }
void init_test_uncertain_close(void) { uncertain_close = true; }

int init_fake_timebase(mach_timebase_info_data_t *info)
{
    info->numer = info->denom = 1;
    return 0;
}

int init_fake_sigaction(int number, const struct sigaction *act,
                        struct sigaction *old)
{
    assert(number == SIGCHLD && act == NULL && old != NULL);
    memset(old, 0, sizeof(*old));
    old->sa_handler = SIG_DFL;
    return 0;
}

pid_t init_fake_getpid(void) { return FAKE_PID; }

int init_fake_pidinfo(int pid, int flavor, uint64_t arg, void *buf, int size)
{
    struct proc_fdinfo *entries = buf;
    int fd, count = 0;
    assert(pid == FAKE_PID && flavor == PROC_PIDLISTFDS && arg == 0);
    assert(size >= (int)((QUEUE_FD + 1) * sizeof(*entries)));
    for (fd = 0; fd <= QUEUE_FD; ++fd) {
        if (live[fd]) entries[count++] = (struct proc_fdinfo){.proc_fd = fd};
    }
    ++audits;
    return (int)(count * sizeof(*entries));
}

int init_fake_pipe(int pair[2])
{
    assert(pipes < 5);
    pair[0] = 3 + 2 * (int)pipes;
    pair[1] = pair[0] + 1;
    live[pair[0]] = live[pair[1]] = true;
    ++pipes;
    return 0;
}

int init_fake_fcntl(int fd, int command, ...)
{
    assert(fd >= 0 && fd <= QUEUE_FD && live[fd]);
    assert(command == F_GETFD || command == F_SETFD || command == F_GETFL ||
           command == F_SETFL || command == F_SETNOSIGPIPE);
    return 0;
}

int init_fake_kqueue(void)
{
    assert(pipes == 5 && !live[QUEUE_FD]);
    if (refuse_queue) {
        errno = EMFILE;
        return -1;
    }
    live[QUEUE_FD] = true;
    return QUEUE_FD;
}

int init_fake_close(int fd)
{
    assert(fd >= 3 && fd <= QUEUE_FD && live[fd]);
    live[fd] = false;
    ++closes;
    if (uncertain_close && closes == 1) {
        errno = EIO;
        return -1;
    }
    return 0;
}
