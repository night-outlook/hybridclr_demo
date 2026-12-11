/* Web source-host test only. Reuse G1's inert labels and pure wire helpers.
 * No argument, installation, observation, store, driver or launch interface. */
#define main unused_g1_fixture_main
#include "request_observation_test.c"
#undef main

static struct p01_obs_profile *const p = &request.profile;
static struct p01_obs_plan *const q = &request.plan;

/* Hash only the shared ordinary-image facts of the paired fixtures.
 * Deliberately exclude native-only facts like policy, selections and dispatch.
 * The test grammar has a fixed alphabet with no separators in the names. */
static void shared_facts(char hash[65])
{
    char data[4096];
    size_t used = 0;
#define ADD(...) do { \
    int n = snprintf(data + used, sizeof data - used, __VA_ARGS__); \
    if (n < 0 || (size_t)n >= sizeof data - used) exit(2); \
    used += (size_t)n; \
} while (0)
    ADD("%s\n%s\n%s\n%s\n", p->reader_source_sha256, p->reader_launch_sha256,
        p->reader_literal_sha256, p->reader_argv_sha256);
    for (unsigned i = 0; i < p->ancestor_count; ++i)
        ADD("A %s\n", p->ancestors[i].path);
    for (unsigned i = 0; i < p->object_count; ++i) {
        const struct p01_obs_object *o = &p->objects[i];
        if (o->storage != P01_OBS_ORDINARY_IMAGE) exit(2);
        ADD("F %s %u %s\n", o->path, (unsigned)o->expected_bytes, o->expected_sha256);
    }
    for (unsigned i = 0; i < p->component_count; ++i) {
        const struct p01_obs_component *c = &p->components[i];
        if (c->form != P01_OBS_NATIVE_IMAGE || c->coverage != 63 ||
            c->member[0] || c->membership_evidence_sha256[0]) exit(2);
        ADD("C %u %s %u %u", (unsigned)c->role, c->name,
            (unsigned)c->object, (unsigned)c->root);
        for (unsigned j = 0; j < c->dependency_count; ++j)
            ADD(" %u", (unsigned)c->dependencies[j]);
        ADD("\n");
    }
#undef ADD
    p01_sha256_hex(data, used, hash);
}

static void sample(const char *id, int paired, uint32_t reason, const char *label, int wire_ok)
{
    char facts[65] = "-";
    size_t length = 0, second = 0;
    if (paired) shared_facts(facts);

    /* Raw validation tests equality and syntax of declared pins. Preparation
     * separately derives the actual synthetic profile and dependent plan pins. */
    pin("placeholder-profile", p->profile_sha256);
    pin("placeholder-plan", p->plan_sha256);
    strcpy(q->expected_profile_sha256, p->profile_sha256);
    strcpy(q->expected_plan_sha256, p->plan_sha256);
    uint32_t actual = p01_observer_validate(p, q);
    int prepared = p01_request_observation_pins(&request, scratch, sizeof scratch) == 0;
    check(actual == reason && prepared == wire_ok, id);
    if (prepared) {
        if (p01_request_encode(&request, wire, sizeof wire, &length) ||
            decode(length) || decoded.mode != P01_MODE_OBSERVE ||
            decoded.profile.scope != P01_OBS_EXTERNAL_COMPARISON ||
            p01_request_encode(&decoded, scratch, sizeof scratch, &second) ||
            length != second || memcmp(wire, scratch, length)) {
            fprintf(stderr, "round trip failed %s\n", id);
            exit(2);
        }
    }
    if (actual != reason) fprintf(stderr, "%s actual reason %u\n", id, (unsigned)actual);
    printf("%s\t%s\t%s\t%s\t%zu\n", id, facts, actual == reason ? label : "FAIL",
           prepared ? "RoundTrip" : "Refused", length);
}

#define PAIR(id, reason) sample(id, 1, P01_OBS_##reason, #reason, P01_OBS_##reason == P01_OBS_OK)
#define TEST(id, reason) sample(id, 0, P01_OBS_##reason, #reason, P01_OBS_##reason == P01_OBS_OK)
#define RAW_ONLY(id) sample(id, 0, P01_OBS_OK, "OK", 0)

static void shared_base(void)
{
    make_request();
    /* Avoid claiming that a generic sealed container maps to a native file.
     * The paired graph is artificial. Every role uses a whole native image. */
    for (unsigned i = 3; i < p->component_count; ++i) {
        p->components[i].form = P01_OBS_NATIVE_IMAGE;
        memset(p->components[i].member, 0, sizeof p->components[i].member);
        memset(p->components[i].membership_evidence_sha256, 0, 65);
        p->selections[i].rule = P01_OBS_FIRST_PRESENT;
    }
}

static void add_second(void)
{
    p->object_count = 2;
    p->objects[1] = p->objects[0];
    strcpy(p->objects[1].path, "/usr/bin/other");
}

static void paired_cases(void)
{
    shared_base(); PAIR("direct", OK);
    shared_base(); p->objects[0].policy.links = 78; PAIR("links78", PATH);
    shared_base(); p->direct_same_image = 0; PAIR("indirect", UNSUPPORTED_DISPATCH);
    shared_base(); p->objects[0].policy.mode = 0644; PAIR("no_exec", METADATA);
    shared_base(); p->pe02_evidence_sha256[0] = 0; PAIR("no_pe02", UNBOUND_PREREQUISITE);

    shared_base(); add_second();
    p->components[1].object = 1; p->selections[1].candidates[0].index = 1;
    PAIR("split_equal", UNSUPPORTED_DISPATCH);
    shared_base(); add_second();
    p->components[1].object = 1; p->selections[1].candidates[0].index = 1;
    pin("synthetic-distinct-image", p->objects[1].expected_sha256);
    PAIR("split_other", UNSUPPORTED_DISPATCH);
    shared_base(); add_second();
    p->components[2].object = 1; p->selections[2].candidates[0].index = 1;
    PAIR("startup_other", OK);
    shared_base(); add_second();
    p->selections[0].count = 2;
    p->selections[0].candidates[1] = (struct p01_obs_candidate){P01_OBS_PRESENT_OBJECT, 1};
    PAIR("later_candidate", OK);
    shared_base(); add_second(); PAIR("unused", REFERENCE);

    shared_base(); strcpy(p->objects[0].path, "/usr/bin/other");
    PAIR("wrong_path", UNSUPPORTED_DISPATCH);
    shared_base(); p->objects[0].expected_bytes = 0; PAIR("empty", SCHEMA);
    shared_base(); p->objects[0].expected_bytes = 1048576; PAIR("max_file", OK);
    shared_base(); p->objects[0].expected_bytes = 1048577; PAIR("over_file", SCHEMA);
    shared_base();
    p->component_count = 16; p->components[15] = p->components[0];
    strcpy(p->components[15].name, "Extra");
    PAIR("two_launchers", COVERAGE);
}

static void aggregate(uint32_t last_length)
{
    make_request();
    p->object_count = 16;
    p->objects[0].expected_bytes = 1048576;
    p->selections[0].count = 16;
    for (unsigned i = 1; i < 16; ++i) {
        p->objects[i] = p->objects[0];
        snprintf(p->objects[i].path, sizeof p->objects[i].path, "/usr/bin/candidate%u", i);
        p->selections[0].candidates[i] =
            (struct p01_obs_candidate){P01_OBS_PRESENT_OBJECT, (uint16_t)i};
    }
    p->objects[15].expected_bytes = last_length;
}

static void minimum(void)
{
    make_request();
    q->acquired_bytes_maximum = 4;
    q->read_calls_maximum = 2;
    q->metadata_calls_maximum = 22;
    q->filesystem_calls_maximum = 32;
}

int main(void)
{
    paired_cases();
    make_request(); TEST("builtin_base", OK);
    make_request(); p->objects[0].policy.links = 2; TEST("links2", PATH);
    make_request(); p->ancestors[2].policy.links = 78; TEST("directory78", OK);
    make_request(); p->ancestors[2].policy.links = 0; TEST("directory0", PATH);
    make_request(); p->direct_same_image = 2; TEST("invalid_direct", SCHEMA);
    make_request(); p->objects[0].policy.links = 78; p->direct_same_image = 0;
    TEST("indirect_and_links78", UNSUPPORTED_DISPATCH);
    make_request(); p->objects[0].storage = P01_OBS_SHARED_CACHE;
    TEST("cache", UNSUPPORTED_REPRESENTATION);
    make_request(); p->objects[0].storage = P01_OBS_OPAQUE_CONTAINER;
    TEST("opaque", UNSUPPORTED_REPRESENTATION);
    make_request(); p->components[3].membership_evidence_sha256[0] = 0;
    TEST("no_member_basis", UNSUPPORTED_REPRESENTATION);
    make_request(); p->selections[0].rule_evidence_sha256[0] = 0;
    TEST("no_rule_basis", SELECTION);
    make_request(); pin("other-evidence", q->expected_pe02_evidence_sha256);
    TEST("different_pe02", UNBOUND_PREREQUISITE);
    make_request(); pin("other-argv", p->reader_argv_sha256);
    TEST("different_reader", UNBOUND_PREREQUISITE);
    make_request(); p->installation_sha256[0] = 0; TEST("no_installation", UNBOUND_PREREQUISITE);
    make_request(); p->inventory_evidence_sha256[0] = 0; TEST("no_inventory", UNBOUND_PREREQUISITE);
    make_request(); p->capability_evidence_sha256[0] = 0; TEST("no_capability", UNBOUND_PREREQUISITE);
    make_request(); p->selection_evidence_sha256[0] = 0; TEST("no_selection", UNBOUND_PREREQUISITE);

    make_request(); p->absence_count = 1;
    strcpy(p->absences[0].path, "/usr/bin/earlier");
    p->selections[1].count = 2; p->selections[1].selected = 1;
    p->selections[1].candidates[1] = p->selections[1].candidates[0];
    p->selections[1].candidates[0].kind = P01_OBS_ABSENT_PATH;
    TEST("earlier_absent", OK);
    make_request(); add_second();
    p->selections[1].count = 2; p->selections[1].selected = 1;
    p->selections[1].candidates[1] = p->selections[1].candidates[0];
    p->selections[1].candidates[0].index = 1;
    TEST("earlier_present", SELECTION);
    make_request(); add_second(); p->objects[1].policy.links = 2;
    p->selections[1].count = 2;
    p->selections[1].candidates[1] = (struct p01_obs_candidate){P01_OBS_PRESENT_OBJECT, 1};
    TEST("later_links2", PATH);

    minimum(); TEST("minimum", OK);
    minimum(); --q->acquired_bytes_maximum; TEST("short_bytes", BUDGET);
    minimum(); --q->metadata_calls_maximum; TEST("short_metadata", BUDGET);
    minimum(); --q->read_calls_maximum; TEST("short_reads", BUDGET);
    minimum(); --q->filesystem_calls_maximum; TEST("short_filesystem", BUDGET);
    minimum(); ++q->read_calls_maximum; TEST("extra_read_no_room", BUDGET);
    aggregate(1048560); TEST("exact_aggregate", OK);
    aggregate(1048561); TEST("over_aggregate", BUDGET);
    aggregate(1048576); TEST("sixteen_max", BUDGET);

    make_request(); p->scope = P01_OBS_SOURCE_HOST;
    strcpy(p->objects[0].path, "/usr/bin/other"); RAW_ONLY("host_path");
    make_request(); q->private_result_bytes = sizeof(struct p01_obs_result) - 1;
    TEST("below_raw", BUDGET);
    make_request(); q->private_result_bytes = sizeof(struct p01_obs_result) + 1023;
    RAW_ONLY("below_envelope");
    make_request(); q->private_result_bytes = sizeof(struct p01_obs_result) + 1024;
    TEST("exact_envelope", OK);
    return failures || checks != 47 || fflush(stdout) != 0;
}
