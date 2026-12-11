/* Pure in-memory size controls against the real G1 request codec. The
 * deliberately wide strings test representation only, never a usable path. */
#define main unused_request_test
#include "request_observation_test.c"
#undef main

static void measure(const char *name, size_t expected)
{
    size_t n = 0, again = 0;
    if ((request.mode == P01_MODE_OBSERVE &&
         p01_request_observation_pins(&request, scratch, sizeof scratch)) ||
        p01_request_encode(&request, wire, sizeof wire, &n) || n != expected ||
        decode(n) || p01_request_encode(&decoded, scratch, sizeof scratch, &again) ||
        n != again || memcmp(wire, scratch, n)) {
        fprintf(stderr, "wire check failed %s (%zu vs %zu)\n", name, n, expected);
        exit(2);
    }
    printf("%s\t%zu\n", name, n);
}

static void wide(char path[4096])
{
    path[0] = '/';
    memset(path + 1, 'd', 4094);
    path[4095] = '\0';
}

static void populate(unsigned mode)
{
    make_request();
    request.mode = request.store.execution_mode = mode;
    wide(request.store.parent_path);
    request.store.forbidden_count = 64;
    for (unsigned i = 0; i < 64; ++i)
        request.store.forbidden[i] = (struct p01_store_identity){9, 100 + i};
    strcpy(request.runtime_admission_sha256, request.store.runtime_sha256);
    pin("dummy-caller", request.caller_qualification_sha256);
    pin("dummy-continuity", request.continuity_sha256);
    if (mode != P01_MODE_OBSERVE) {
        request.input_bytes = 10;
        pin("dummy data", request.input_sha256);
    }
    if (mode == P01_MODE_QUALIFY) {
        request.fixture_case = 1; request.self_bytes = 1;
        pin("dummy-image", request.self_sha256);
        wide(request.self_path);
    }
}

int main(void)
{
    make_request();
    measure("observe_builtin", 4419);
    for (unsigned i = 3; i < 15; ++i) {
        request.profile.components[i].form = P01_OBS_NATIVE_IMAGE;
        memset(request.profile.components[i].member, 0, P01_OBS_MEMBER_BYTES + 1);
        memset(request.profile.components[i].membership_evidence_sha256, 0, 65);
        request.profile.selections[i].rule = P01_OBS_FIRST_PRESENT;
    }
    measure("observe_whole", 3600);
    request.store.forbidden_count = 1;
    request.store.forbidden[0] = (struct p01_store_identity){9, 100};
    measure("observe_one_identity", 3616);
    populate(P01_MODE_OBSERVE);
    measure("observe_wide_common", 6181 + 3531);
    populate(P01_MODE_CALL);
    measure("call_wide", 6245);
    populate(P01_MODE_QUALIFY);
    measure("qualify_wide", 10404);
    return fflush(stdout) != 0;
}
