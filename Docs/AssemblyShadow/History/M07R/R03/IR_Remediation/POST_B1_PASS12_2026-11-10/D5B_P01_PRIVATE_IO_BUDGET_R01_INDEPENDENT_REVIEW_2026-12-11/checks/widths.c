/* Web-only synthetic tests. Include P's codec once for direct access to the
 * field walk, then separately exercise its public encode/decode operations. */
#define main submitted_wire_main
#include "request_observation_test.c"
#undef main
#include "request.c"

static void expect(int ok, const char *name)
{
    if (!ok) { fprintf(stderr, "unexpected result for %s\n", name); exit(2); }
}
static void passed(const char *name, size_t value)
{
    printf("%s\t%zu\n", name, value);
}
static void wide(char *s)
{
    s[0] = '/';
    memset(s+1, 'q', 4094);
    s[4095] = 0;
}
static void populate(unsigned mode)
{
    make_request();
    struct p01_store_scope *s = &request.store;
    request.mode = s->execution_mode = mode;
    s->forbidden_count = 64;
    for (unsigned i = 0; i < 64; ++i)
        s->forbidden[i] = (struct p01_store_identity){77, i+1};
    wide(s->parent_path);
    strcpy(request.runtime_admission_sha256, s->runtime_sha256);
    pin("caller", request.caller_qualification_sha256);
    pin("continuity", request.continuity_sha256);
    if (mode != P01_MODE_OBSERVE) {
        request.input_bytes = 1;
        pin("z", request.input_sha256);
    }
    if (mode == P01_MODE_QUALIFY) {
        request.fixture_case = request.self_bytes = 1;
        pin("v", request.self_sha256);
        wide(request.self_path);
    }
}
static void measure(const char *name, size_t predicted)
{
    size_t n = request.mode == P01_MODE_OBSERVE ? prepare_and_encode() : 0;
    if (!n) expect(!p01_request_encode(&request,wire,sizeof wire,&n),name);
    size_t m = 0;
    expect(n == predicted && !decode(n) &&
           !p01_request_encode(&decoded,scratch,sizeof scratch,&m) &&
           m == n && !memcmp(wire,scratch,n),name);
    passed(name, n);
}
static void invalid(const char *name)
{
    size_t n = 0;
    expect(p01_request_encode(&request, wire, sizeof wire, &n) != 0, name);
    passed(name, 1);
}

static void graph(unsigned edges, unsigned candidates)
{
    make_request();
    struct p01_obs_profile *p = &request.profile;
    p->absence_count = 15;
    for (unsigned i = 0; i < 15; i++)
        snprintf(p->absences[i].path, sizeof p->absences[i].path, "/a%02u", i);
    p->component_count = p->selection_count = 33;
    for (unsigned i = 0; i < 33; i++) {
        struct p01_obs_component *c = p->components + i;
        struct p01_obs_selection *s = p->selections + i;
        if (i >= 15) { *c = p->components[2]; *s = p->selections[2]; }
        c->selection = (uint16_t)i;
        c->dependency_count = edges > 16 ? 16 : (uint16_t)edges;
        edges -= c->dependency_count;
        for (unsigned k = 0; k < c->dependency_count; k++)
            c->dependencies[k] = (uint16_t)((i + 1 + k) % 33);
        s->rule = P01_OBS_FIRST_PRESENT;
        s->count = (uint16_t)(candidates - (32 - i) > 16 ? 16 : candidates - (32 - i));
        candidates -= s->count;
        for (unsigned j = 1; j < s->count; j++)
            s->candidates[j] = (struct p01_obs_candidate){P01_OBS_ABSENT_PATH, (uint16_t)(j - 1)};
    }
    expect(!edges && !candidates, "graph construction");
}

static void graph_rejected(unsigned edges, unsigned candidates, const char *name)
{
    graph(edges, candidates);
    expect(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0, name);
    expect(p01_observer_validate(&request.profile, &request.plan) == P01_OBS_BUDGET, name);
    passed(name, 1);
}

static void fill(char *field, size_t width)
{
    memset(field, 'a', width);
    field[width] = 0;
}

static void largest_walk(void)
{
    populate(P01_MODE_OBSERVE);
    wide(request.self_path);
    fill(request.self_sha256, 64);
    fill(request.input_sha256, 64);
    struct p01_obs_profile *p = &request.profile;
    p->object_count = 64;
    p->component_count = p->selection_count = p->ancestor_count = p->absence_count = 128;
    for (unsigned i = 0; i < 64; i++) {
        fill(p->objects[i].path, 1024);
        fill(p->objects[i].expected_sha256, 64);
    }
    for (unsigned i = 0; i < 128; i++) {
        fill(p->components[i].name, 64);
        fill(p->components[i].member, 256);
        fill(p->components[i].membership_evidence_sha256, 64);
        p->components[i].dependency_count = 16;
        fill(p->selections[i].rule_evidence_sha256, 64);
        p->selections[i].count = 16;
        fill(p->ancestors[i].path, 1024);
        fill(p->absences[i].path, 1024);
    }
    /* First walk prepares both body pins, including their expected copies. */
    struct wire bind = {scratch, NULL, sizeof scratch, 0, 0, 1};
    expect(!walk(&bind, &request), "bind walk");
    struct wire out = {wire, NULL, sizeof wire, 0, 0, 0};
    expect(!walk(&out, &request) && out.pos == 422770, "full walk");
    memset(&decoded, 0, sizeof decoded);
    struct wire in = {NULL, wire, out.pos, 0, 0, 0};
    expect(!walk(&in, &decoded) && in.pos == out.pos, "read walk");
    struct wire short_buffer = {scratch, NULL, out.pos - 1, 0, 0, 0};
    expect(walk(&short_buffer, &request) != 0, "short buffer");
    expect(decode(out.pos) != 0, "public decoder validates after the walk");
    passed("walk_only_round_trip", out.pos);
    passed("walk_one_short_refused", 1);
    passed("unvalidated_walk_public_decode_refused", 1);
}

int main(void)
{
    graph(511, 511); measure("graph_511_511", 9233);
    graph(512, 512); measure("graph_512_512", 9239);
    graph_rejected(513, 512, "extra_dependency_refused");
    graph_rejected(512, 513, "extra_candidate_refused");
    make_request(); request.profile.components[0].dependency_count = 17;
    expect(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0, "dependency width");
    passed("row_dependency_17_refused", 1);
    make_request(); request.profile.selections[0].count = 17;
    expect(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0, "candidate width");
    passed("row_candidate_17_refused", 1);
    populate(P01_MODE_CALL);
    request.store.forbidden_count = 63;
    measure("call_63", 6229);
    request.store.forbidden_count = 65; invalid("roster_65_refused");
    populate(P01_MODE_CALL); strcpy(request.self_path, "/x"); invalid("call_self_refused");
    populate(P01_MODE_OBSERVE); pin("extra", request.input_sha256); invalid("observe_input_refused");
    populate(P01_MODE_QUALIFY); request.self_path[0] = 0; invalid("qualify_empty_self_refused");
    populate(P01_MODE_CALL);
    size_t n = 0, m = 0;
    char digest[65];
    expect(!p01_request_encode(&request, wire, sizeof wire, &n), "call");
    pin("runtime only", request.store.reviewed_request_sha256);
    expect(!p01_request_encode(&request, scratch, sizeof scratch, &m) &&
           m == n && !memcmp(wire, scratch, n), "runtime field excluded");
    p01_sha256_hex(wire, n, digest);
    expect(!decode(n) && !strcmp(decoded.store.reviewed_request_sha256, digest), "runtime field supplied");
    passed("runtime_pin_excluded_and_restored", n);
    wire[n] = 0;
    expect(decode(n+1) != 0, "trailing byte");
    passed("trailing_byte_refused", 1);
    expect(!p01_request_encode(&request, wire, n, &m) &&
           p01_request_encode(&request, wire, n-1, &m) != 0, "buffer limits");
    passed("call_exact_capacity", n);
    largest_walk();
    return fflush(stdout) != 0;
}
