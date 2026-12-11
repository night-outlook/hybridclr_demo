/* Additional synthetic declarations. The fixture paths are inert strings. */
#define main fixture_main_unused
#include "request_observation_test.c"
#undef main

static void expect(const char *id, unsigned reason, int prepare)
{
    struct p01_obs_profile *profile = &request.profile;
    struct p01_obs_plan *plan = &request.plan;
    pin("IR-placeholder", profile->profile_sha256);
    pin("IR-plan", profile->plan_sha256);
    strcpy(plan->expected_profile_sha256, profile->profile_sha256);
    strcpy(plan->expected_plan_sha256, profile->plan_sha256);
    unsigned got = p01_observer_validate(profile, plan);
    int ok = p01_request_observation_pins(&request, scratch, sizeof scratch) == 0;
    check(got == reason && ok == prepare, id);
    if (ok) {
        size_t n, m;
        if (p01_request_encode(&request, wire, sizeof wire, &n) || decode(n) ||
            p01_request_encode(&decoded, scratch, sizeof scratch, &m) ||
            n != m || memcmp(scratch, wire, n)) exit(2);
    }
    printf("%s\t%u\t%d\n", id, got, ok);
}

static void distinct(unsigned who)
{
    struct p01_obs_profile *x = &request.profile;
    make_request();
    x->object_count = 2;
    x->objects[1] = x->objects[0];
    strcpy(x->objects[1].path, "/usr/bin/second");
    pin("IR-other", x->objects[1].expected_sha256);
    x->components[who].object = 1;
    x->selections[who].candidates[0].index = 1;
}

int main(void)
{
    struct p01_obs_profile *x = &request.profile;
    struct p01_obs_plan *b = &request.plan;
    struct p01_obs_selection *s = &x->selections[1];

    make_request();
    x->scope = P01_OBS_SOURCE_HOST;
    expect("host_scope_unchanged_launcher", P01_OBS_OK, 0);
    make_request();
    strcpy(x->objects[0].path, "/usr/bin/other");
    expect("external_changed_launcher", P01_OBS_UNSUPPORTED_DISPATCH, 0);
    make_request();
    b->private_result_bytes = sizeof(struct p01_obs_result);
    expect("raw_exact", P01_OBS_OK, 0);
    make_request();
    b->private_result_bytes = sizeof(struct p01_obs_result) + 1025;
    expect("envelope_plus_one", P01_OBS_OK, 1);

    distinct(2);
    expect("startup_different_digest", P01_OBS_OK, 1);
    distinct(1);
    expect("interpreter_different_digest", P01_OBS_UNSUPPORTED_DISPATCH, 0);
    distinct(1);
    x->components[1].object = 0;
    s->candidates[0].index = 0;
    s->count = 2;
    s->candidates[1] = (struct p01_obs_candidate){P01_OBS_PRESENT_OBJECT, 1};
    expect("interpreter_later_only", P01_OBS_OK, 1);
    s->selected = 1;
    s->candidates[0].index = 1;
    s->candidates[1].index = 0;
    expect("same_alternative_earlier", P01_OBS_SELECTION, 0);

    make_request();
    x->objects[0].policy.links = 0;
    expect("file_zero", P01_OBS_PATH, 0);
    make_request();
    x->ancestors[1].policy.links = 2;
    expect("directory_two", P01_OBS_OK, 1);
    make_request();
    pin("IR-unverified-membership", x->components[4].membership_evidence_sha256);
    expect("opaque_member_reference", P01_OBS_OK, 1);
    x->components[4].membership_evidence_sha256[0] = 0;
    expect("remove_only_member_reference", P01_OBS_UNSUPPORTED_REPRESENTATION, 0);

    make_request();
    b->metadata_calls_maximum = 22;
    b->read_calls_maximum = 3;
    b->acquired_bytes_maximum = 4;
    b->filesystem_calls_maximum = 33;
    expect("extra_read_with_room", P01_OBS_OK, 1);
    b->chunk_bytes = 1;
    expect("three_payload_reads_plus_probe", P01_OBS_BUDGET, 0);
    b->read_calls_maximum = 4;
    b->filesystem_calls_maximum = 34;
    expect("four_reads_with_room", P01_OBS_OK, 1);
    return failures || checks != 15 || fflush(stdout) != 0;
}
