/* Additional synthetic cases. Reuse P's in-memory models and no target operations. */
#define main submitted_io_main
#define model_poll base_poll
#include "io_cases.c"
#undef model_poll
#undef main

static unsigned fatal_poll;
int model_poll(struct pollfd *fds, nfds_t n, int timeout)
{
    int rc = base_poll(fds, n, timeout);
    if (fatal_poll && m.polls == fatal_poll) { errno = EIO; return -1; }
    return rc;
}

static void sample(void)
{
    int rc;
    size_t length = 0;
    struct p01_private_io_status s;
    if (m.kind == FIFO) {
        length = 1234567; /* distinguish failure reset from the caller's initial value */
        rc = p01_pipe_read(4, scratch, 4097, &length, guard, &m);
    } else if (m.kind == IMAGE) {
        char sha[65];
        p01_sha256_hex(data, m.size, sha);
        rc = p01_self_compare("/d/image", m.size, sha, UID, scratch, sizeof scratch, guard, &m);
    } else {
        struct p01_store_scope scope = {0};
        strcpy(scope.parent_path, "/d");
        scope.fresh_scope_authorized = 1;
        scope.parent.device = 1; scope.parent.inode = ROOT + 1;
        scope.owner_uid = UID;
        p01_sha256_hex("model", 5, scope.stable_scope_sha256);
        rc = p01_private_result(&scope, data, m.size, guard, &m);
    }
    p01_private_io_status_get(&s);
    require(s.operations == m.operations && s.open_slots == m.live);
    require(s.closed_count == m.closed && s.close_unknown_slots == m.unknown);
    require(s.close_unknown_count == !!m.unknown && s.close_not_attempted_count == s.open_count);
    require(!(m.live & m.unknown) && m.transferred == s.acquired_bytes + s.written_bytes);
    unsigned live = 0;
    for (uint64_t slots = m.live; slots; slots >>= 1) live += slots & 1;
    require(live == s.open_count);
    require(m.kind == RESULT || !memcmp(data, scratch, m.transferred));
    printf("%s\t%d\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%" PRIu64 "\t%" PRIu64
           "\t%zu\t%u\t%" PRIu64 "\t%" PRIu64 "\t%u\t%u\t%u\t%u\n",
           m.name, rc, s.reason, s.failed_operation, s.operations, m.reads, m.polls,
           m.writes, m.syncs, s.acquired_bytes, s.written_bytes, length,
           s.closed_count, s.open_slots, s.close_unknown_slots, m.guard_calls,
           s.guard_before_failed, s.guard_after_failed, s.native_errno);
}

int main(void)
{
    const char *roles[] = {"pipe", "self", "result"};
    const unsigned calls[] = {12, 44, 46};
    char id[64];
    memset(data, 0x53, sizeof data);
    for (int role = FIFO; role <= RESULT; ++role) {
        for (unsigned k = 0; k <= calls[role]; ++k) {
            snprintf(id, sizeof id, "%s_guard_%u", roles[role], k);
            setup(id, role, role == FIFO ? 4 : 2, role == RESULT ? 4097 : 7);
            m.stop_at = k;
            sample();
        }
    }
    setup("pipe_joint_close", FIFO, 4, 7); m.close_error_fd = 4; m.stop_at = 12; sample();
    setup("self_joint_close", IMAGE, 2, 7); m.close_error_fd = ROOT + 1; m.stop_at = 42; sample();
    setup("result_joint_close", RESULT, 2, 4097); m.close_error_fd = ROOT; m.stop_at = 46; sample();
    setup("pipe_read_failed", FIFO, 4, 7); m.retries = 1; m.syscall_error = EIO; sample();
    setup("pipe_joint_read", FIFO, 4, 7); m.retries = 1; m.syscall_error = EIO; m.stop_at = 8; sample();
    setup("self_joint_eintr", IMAGE, 2, 7); m.retries = 1; m.stop_at = 22; sample();
    setup("write_joint_zero", RESULT, 2, 4097); m.step = 0; m.stop_at = 22; sample();
    setup("write_failed", RESULT, 2, 4097); m.retries = 1; m.syscall_error = EAGAIN; sample();
    setup("write_last_short", RESULT, 2, 4097); m.retries = 65535; sample();
    setup("write_final_ok", RESULT, 2, 4097); m.retries = 65534; sample();
    setup("final_eof_uncertain", FIFO, 4, 0); m.retries = READ_LIMIT - 1; m.close_error_fd = 4; sample();
    setup("final_poll_interrupted", FIFO, 4, 0); m.retries = READ_LIMIT; m.poll_interrupt = 1; sample();
    setup("final_poll_refused", FIFO, 4, 0); m.retries = READ_LIMIT; m.stop_at = 4194309; sample();
    setup("final_poll_failed", FIFO, 4, 0); m.retries = READ_LIMIT; fatal_poll = READ_LIMIT; sample();
    setup("final_poll_joint", FIFO, 4, 0); m.retries = READ_LIMIT; m.stop_at = 4194310; sample();
    return fflush(stdout) != 0;
}
