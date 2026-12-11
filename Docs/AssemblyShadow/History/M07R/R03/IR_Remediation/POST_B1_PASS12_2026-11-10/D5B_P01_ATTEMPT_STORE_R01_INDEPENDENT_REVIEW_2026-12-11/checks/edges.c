/* Independent Linux schedules using P's in-memory fixtures. store.c remains a
 * separate unmodified translation unit with all ten operations substituted. */
#define main submitted_model_main
#define sim_write original_write
#define sim_fsync original_fsync
#define sim_close original_close
#define sim_nanosleep original_sleep
#include "store_model.c"
#undef main
#undef sim_write
#undef sim_fsync
#undef sim_close
#undef sim_nanosleep

#define HIGH UINT64_C(10000000000000000000)
static unsigned sync_count, close_count, width, interrupted[6], calls[6], tick;
static uint64_t cut_time, deadline, final_time, prepare_deadline;
static int posted;
static struct p01_store_result prepared;

int sim_fsync(int fd)
{
    int p = ROOT + (int)m.depth;
    int seq[] = {BASE, DIR, p, BASE+1, BASE+2, BASE+3, BASE+4, BASE+5, DIR, p};
    CHECK(sync_count < 10 && fd == seq[sync_count]);
    ++sync_count;
    return original_fsync(fd);
}

int sim_close(int fd)
{
    unsigned k = close_count++;
    if (k < m.depth) CHECK(fd == ROOT+(int)k);
    else {
        k -= m.depth;
        CHECK(k < 8 && fd == (k < 6 ? BASE+(int)k : k == 6 ? DIR : ROOT+(int)m.depth));
    }
    return original_close(fd);
}

ssize_t sim_write(int fd, const void *b, size_t n)
{
    live(fd);
    CHECK(fd >= BASE && fd < BASE+6 && n && n <= 4096);
    unsigned i = (unsigned)(fd-BASE);
    ++calls[i];
    if (interrupted[i] && (!is("eintr_mid") || calls[i] > 1)) {
        --interrupted[i];
        ++m.writes;
        CHECK(!step(P01_STORE_OP_WRITE));
        errno = EINTR;
        return -1;
    }
    if (width && n > width) n = width;
    return original_write(fd,b,n);
}

static uint64_t sample(void *arg)
{
    CHECK(arg == &m && !atomic_load(&store.active_operation));
    ++m.clocks;
    if (m.clocks == tick) {
        if (is("tighten_late")) {
            p01_store_tighten_deadline(&store, 211);
            p01_store_tighten_deadline(&store, 900);
            CHECK(atomic_load(&store.cutoff_ns) == 211);
        }
        if (is("fault_after_close")) atomic_store(&fault, 205);
        if (is("cancel_after_close")) p01_store_cancel(&store);
        return cut_time;
    }
    return m.submitted ? final_time : 100;
}

int sim_nanosleep(const struct timespec *delay, struct timespec *left)
{
    CHECK(!left && delay->tv_sec == 0 && delay->tv_nsec == 1000000);
    ++m.sleeps;
    CHECK(m.sleeps <= IDLE);
    if (is("submit_on_last_sleep")) {
        if (m.sleeps == IDLE) submit();
    } else if (is("cancel_idle")) {
        if (m.sleeps == 3) p01_store_cancel(&store);
    } else if (is("cancel_last_sleep")) {
        if (m.sleeps == IDLE) p01_store_cancel(&store);
    } else {
        int fd[8];
        CHECK(p01_store_get_prepare(&store,&prepared));
        CHECK(prepared.complete && prepared.consumed && prepared.durable_files == 1);
        CHECK(prepared.unresolved_descriptors == 255 && prepared.operations == m.ops);
        CHECK(p01_store_descriptors(&store,fd) && !m.submitted);
        CHECK(p01_store_submit_prepare(&store,&scope,1000) == P01_STORE_BAD_STATE);
        for (int i=0; i<8; ++i) live(fd[i]);
        atomic_store(&fault,is("mismatch") ? 151 : snap.first_fault_ns);
        posted = p01_store_submit_finalize(&store,&snap,deadline);
        if (posted == P01_STORE_OK) {
            CHECK(!p01_store_descriptors(&store,fd));
            CHECK(p01_store_submit_finalize(&store,&snap,deadline) == P01_STORE_BAD_STATE);
            m.submitted = 1;
            if (is("cancel_queued")) p01_store_cancel(&store);
            if (is("shared_changed")) atomic_store(&fault, 140);
            if (is("frozen")) {
                snap.stdout_bytes[0] ^= 1;
                snap.events[0].value3 = 0;
            }
        } else {
            CHECK(posted == P01_STORE_BAD_ARGUMENT);
            p01_store_cancel(&store);
        }
    }
    errno = EINTR;
    return -1;
}

static void execute(void)
{
    struct p01_store_result p, f;
    atomic_store(&fault,0);
    CHECK(p01_store_init(&store,&fault,sample,&m) == P01_STORE_OK);
    if (!is("submit_on_last_sleep") && !is("cancel_idle") && !is("cancel_last_sleep"))
        CHECK(!p01_store_submit_prepare(&store,&scope,prepare_deadline));
    CHECK(!p01_store_worker(&store) && atomic_load(&store.worker_exited));
    int have_p = p01_store_get_prepare(&store,&p);
    int have_f = p01_store_get_finalize(&store,&f);
    CHECK(have_p || have_f);
    if (have_p && p.complete) {
        CHECK(have_f && p.operations == prepared.operations && p.total_payload == prepared.total_payload);
        CHECK(p.unresolved_descriptors == 255 && p.durable_files == 1 && !p.closed_descriptors);
    }
    const struct p01_store_result *r = have_f ? &f : &p;
    CHECK(r->operations == m.ops && r->total_payload == m.used);
    CHECK(!atomic_load(&store.active_operation) && !p01_store_descriptors(&store,(int[8]){0}));
    CHECK(r->complete == (r->code == 0));
    CHECK(!r->complete || (have_f && r->durable_files == 63 && r->closed_descriptors == 255));
    CHECK(!r->complete || (sync_count == 10 && close_count == 8 + m.depth));
    CHECK(p01_store_submit_prepare(&store,&scope,1000) == P01_STORE_BAD_STATE);
    char hash[65];
    p01_sha256_hex(output,m.used,hash);
    printf("%s\t%c\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u\t%u",
        m.name,have_f ? 'F':'P',r->code,r->native_errno,m.ops,m.clocks,m.sleeps,m.created,
        r->durable_files,r->closed_descriptors,r->close_unknown,r->unresolved_descriptors,
        r->consumed,r->complete,m.peak,m.writes);
    for (int i=0; i<6; ++i) {
        CHECK(m.length[i] == r->bytes_written[i]);
        printf("\t%u",m.length[i]);
    }
    printf("\t%u\t%s\t%d\t%" PRIu64 "\t%" PRIu64 "\t%" PRIu64 "\t%" PRIu64
           "\t%u\t%u\t%s\n",m.used,hash,posted,have_p ? p.operations : 0,
           r->completed_ns,r->failure_ns,r->observed_failure_ns,sync_count,close_count,
           r->manifest_sha256[0] ? r->manifest_sha256 : "-");
}

static void start(const char *label)
{
    prepare_fixture(label,4);
    memset(interrupted,0,sizeof interrupted);
    memset(calls,0,sizeof calls);
    width = tick = sync_count = close_count = 0;
    cut_time = 0;
    final_time = 210;
    deadline = prepare_deadline = 1000;
    posted = -1;
}

static void at(const char *label,unsigned clock_index,uint64_t value)
{
    start(label); tick = clock_index; cut_time = value; execute();
}

static void faulted(void)
{
    snap.first_fault_ns = 150;
    snap.first_fault_code = 42;
    snap.kill_started_ns = 170;
}

static void high_width(int failed)
{
    start(failed ? "width_fault":"width_clean");
    scope.execution_mode = 2;
    snap.t0_ns = HIGH; snap.snapshot_ns = HIGH+80;
    final_time = HIGH+90; deadline = HIGH+880;
    snap.whole_wrapper_gap = 0;
    snap.wait_value = failed ? UINT32_MAX : 255;
    snap.read_calls = snap.write_calls = snap.poll_calls = UINT64_MAX;
    snap.input_bytes = snap.input_written = 4096;
    snap.stdout_len = failed ? 32769 : 32768;
    snap.stderr_len = failed ? 4097 : 0;
    snap.event_count = 256;
    memset(snap.stdout_bytes,0xab,snap.stdout_len);
    memset(snap.stderr_bytes,0xcd,snap.stderr_len);
    for (size_t i=0; i<256; ++i)
        snap.events[i] = (struct p01_store_event){i,HIGH+3,4,5,6,7,8,UINT64_MAX-i};
    if (failed) {
        snap.first_fault_ns = HIGH+30; snap.first_fault_code = UINT32_MAX;
        snap.kill_started_ns = HIGH+50;
        snap.input_eof = snap.input_closed = snap.stdout_eof = snap.stderr_eof = 0;
        snap.pipes_closed = snap.direct_child_reaped = snap.ownership_resolved = snap.events_complete = 0;
    }
    execute();
}

int main(void)
{
    start("split_257"); width = 257; execute();
    start("eintr_mid"); width = 509;
    for (unsigned i=0; i<6; ++i) interrupted[i] = i+1;
    execute();
    start("both_stages_exact"); interrupted[0]=50000; interrupted[4]=80934; execute();
    start("both_stages_short"); interrupted[0]=50000; interrupted[4]=80935; execute();
    start("prep_last_op"); interrupted[0]=LIMIT-65; execute();
    start("prep_before_limit"); interrupted[0]=LIMIT-64; execute();
    start("prep_late"); prepare_deadline = 100+P01_STORE_PREPARE_NS+1; execute();
    start("prep_max"); prepare_deadline = 100+P01_STORE_PREPARE_NS; execute();
    at("zero_enter",1,0);
    at("max_enter",1,UINT64_MAX);
    at("zero_after_close",280,0);
    at("max_at_finish",281,UINT64_MAX);
    at("regress_at_finish",281,209);
    at("just_in_time",281,999);
    at("strictly_late",281,1001);
    at("tighten_late",281,215);
    at("fault_after_close",281,220);
    at("cancel_after_close",281,220);
    at("prior_close_late",15,1002);
    at("prep_last_guard",132,1001);
    at("late_finalize_entry",133,1001);
    start("cancel_queued"); execute();
    start("cancel_idle"); execute();
    start("cancel_last_sleep"); execute();
    start("submit_on_last_sleep"); execute();
    start("wrong_wait"); snap.wait_value=0; execute();
    start("wrong_decision"); snap.reader_decision=1; execute();
    start("wrong_gap"); snap.whole_wrapper_gap=0; execute();
    start("stderr_byte"); snap.stderr_len=1; execute();
    start("missing_eof"); snap.stdout_eof=0; execute();
    start("sequence_gap"); snap.events[0].sequence=1; execute();
    start("bad_deadline"); deadline=snap.snapshot_ns; execute();
    start("mismatch"); faulted(); execute();
    start("shared_changed"); faulted(); execute();
    start("fault_at_max"); faulted(); snap.kill_started_ns=0; deadline=150+P01_STORE_CLEANUP_NS; execute();
    start("fault_too_far"); faulted(); snap.kill_started_ns=0; deadline=151+P01_STORE_CLEANUP_NS; execute();
    start("kill_at_max"); faulted(); deadline=170+P01_STORE_KILL_NS; execute();
    start("kill_too_far"); faulted(); deadline=171+P01_STORE_KILL_NS; execute();
    start("active_at_max"); deadline=120+P01_STORE_ATTEMPT_NS; execute();
    start("active_too_far"); deadline=121+P01_STORE_ATTEMPT_NS; execute();
    start("snapshot_fault"); faulted(); execute();
    start("changed_binding"); memset(scope.actual_invocation_sha256,'c',64); execute();
    start("changed_event"); snap.events[0].value2=UINT64_C(0x123456789abcdef0); execute();
    start("frozen"); execute();
    start("empty_call"); snap.stdout_len=0; snap.event_count=0; execute();
    high_width(0); high_width(1);
    return fflush(stdout) != 0;
}
