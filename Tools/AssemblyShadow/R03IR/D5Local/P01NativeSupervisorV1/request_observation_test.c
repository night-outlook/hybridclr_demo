#include "request.h"
#include "hash.h"
#include "launch.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Pure declaration data. The /usr paths and metadata below are NEVER read.
 * Digests identify synthetic labels, not actual PE-02 or installed objects. */
static struct p01_request request, decoded;
static unsigned char wire[P01_REQUEST_MAX], scratch[P01_REQUEST_MAX];
static unsigned checks, failures;

static void check(int condition, const char *name)
{
    ++checks;
    if (!condition) { ++failures; fprintf(stderr, "FAIL %s\n", name); }
}

static void pin(const char *label, char out[65])
{
    p01_sha256_hex(label, strlen(label), out);
}

static void make_request(void)
{
    static const char *const seeds[] = {
        "sys","base64","hashlib","json","zlib","math","os","re","stat","time","errno","select"
    };
    static const char *const ancestors[] = {"/", "/usr", "/usr/bin"};
    struct p01_obs_profile *p;
    struct p01_obs_plan *q;
    struct p01_store_scope *s;
    memset(&request, 0, sizeof request); memset(&decoded, 0, sizeof decoded);
    request.mode = P01_MODE_OBSERVE; request.setup_seconds = 120;
    pin("synthetic-root-decision-not-approval", request.root_decision_sha256);
    pin("synthetic-bootstrap-not-binding", request.bootstrap_sha256);
    pin("synthetic-future-observation-scope", request.decision_sha256);
    s = &request.store;
    strcpy(s->parent_path, "/synthetic/private"); s->parent.device = 1;
    s->parent.inode = 2; s->owner_uid = 501; s->fresh_scope_authorized = 1;
    s->execution_mode = P01_MODE_OBSERVE;
    pin("synthetic-stable-scope", s->stable_scope_sha256);
    pin("synthetic-release", s->release_sha256); pin("synthetic-session", s->session_sha256);
    pin("synthetic-approval-reference", s->approval_sha256);
    pin("synthetic-eligibility", s->eligibility_sha256);
    pin("synthetic-disjointness", s->disjointness_sha256);
    pin("synthetic-runtime-reference", s->runtime_sha256);
    strcpy(s->launch_sha256, P01_LAUNCH_SHA);
    pin("synthetic-observation-entry", s->actual_invocation_sha256);
    p = &request.profile; q = &request.plan;
    p->schema_version = 1; p->scope = P01_OBS_EXTERNAL_COMPARISON; p->direct_same_image = 1;
    pin("synthetic-evidence-not-PE02", p->pe02_evidence_sha256);
    pin("synthetic-installation", p->installation_sha256);
    pin("synthetic-capability-basis", p->capability_evidence_sha256);
    pin("synthetic-selection-basis", p->selection_evidence_sha256);
    pin("synthetic-inventory-basis", p->inventory_evidence_sha256);
    strcpy(p->reader_source_sha256, P01_READER_SOURCE_SHA);
    strcpy(p->reader_launch_sha256, P01_LAUNCH_SHA);
    strcpy(p->reader_literal_sha256, P01_LITERAL_SHA);
    strcpy(p->reader_argv_sha256, P01_ARGV_SHA);
    p->object_count = 1; p->ancestor_count = 3;
    p->component_count = 15; p->selection_count = 15;
    strcpy(p->objects[0].path, "/usr/bin/python3");
    pin("synthetic-ordinary-image-bytes", p->objects[0].expected_sha256);
    p->objects[0].expected_bytes = 3; p->objects[0].storage = P01_OBS_ORDINARY_IMAGE;
    p->objects[0].policy.uid = 0; p->objects[0].policy.gid = 0;
    p->objects[0].policy.mode = 0755; p->objects[0].policy.links = 1;
    for (unsigned i = 0; i < 3; ++i) {
        strcpy(p->ancestors[i].path, ancestors[i]);
        p->ancestors[i].policy.uid = 0; p->ancestors[i].policy.gid = 0;
        p->ancestors[i].policy.mode = 0755; p->ancestors[i].policy.links = 1;
    }
    for (unsigned i = 0; i < 15; ++i) {
        struct p01_obs_component *c = &p->components[i];
        struct p01_obs_selection *g = &p->selections[i];
        c->role = i == 0 ? P01_OBS_LAUNCHER : i == 1 ? P01_OBS_INTERPRETER :
                  i == 2 ? P01_OBS_STARTUP : P01_OBS_PYTHON_MODULE;
        strcpy(c->name, i == 0 ? "Launcher" : i == 1 ? "Interpreter" :
               i == 2 ? "Startup" : seeds[i - 3]);
        c->form = i < 3 ? P01_OBS_NATIVE_IMAGE : P01_OBS_BUILTIN;
        c->object = 0; c->selection = (uint16_t)i; c->coverage = P01_OBS_COVERAGE_ALL;
        if (i >= 3) {
            strcpy(c->member, seeds[i - 3]);
            pin("synthetic-containing-image-membership", c->membership_evidence_sha256);
        }
        g->rule = i < 3 ? P01_OBS_FIRST_PRESENT : P01_OBS_FIXED_MEMBER;
        g->count = 1; g->candidates[0].kind = P01_OBS_PRESENT_OBJECT;
        pin("synthetic-declared-selection-rule", g->rule_evidence_sha256);
    }
    p->components[0].root = 1; p->components[0].dependency_count = 1;
    p->components[0].dependencies[0] = 1; p->components[1].dependency_count = 13;
    for (unsigned i = 0; i < 13; ++i) p->components[1].dependencies[i] = (uint16_t)(i + 2);
    strcpy(q->expected_pe02_evidence_sha256, p->pe02_evidence_sha256);
    q->chunk_bytes = P01_OBS_CHUNK_BYTES; q->acquired_bytes_maximum = P01_OBS_ACQUIRED_BYTES;
    q->metadata_calls_maximum = P01_OBS_METADATA_CALLS; q->read_calls_maximum = P01_OBS_READ_CALLS;
    q->filesystem_calls_maximum = P01_OBS_FILESYSTEM_CALLS; q->private_result_bytes = P01_OBS_RESULT_BYTES;
    q->total_seconds = 30; q->cleanup_seconds = 5;
}

static size_t prepare_and_encode(void)
{
    size_t length = 0;
    if (p01_request_observation_pins(&request, scratch, sizeof scratch) ||
        p01_request_encode(&request, wire, sizeof wire, &length)) {
        fprintf(stderr, "valid synthetic request preparation failed\n"); exit(2);
    }
    return length;
}

static size_t find_unique(const unsigned char *data, size_t size, const char *value)
{
    size_t length = strlen(value), found = size;
    for (size_t i = 0; i + length <= size; ++i)
        if (!memcmp(data + i, value, length)) {
            if (found != size) { fprintf(stderr, "test selector is not unique\n"); exit(2); }
            found = i;
        }
    if (found == size) { fprintf(stderr, "test selector absent\n"); exit(2); }
    return found;
}

static int decode(size_t length)
{
    char expected[65];
    p01_sha256_hex(wire, length, expected);
    return p01_request_decode(&decoded, wire, length, expected);
}

int main(void)
{
    size_t length, offset, ignored = 0;
    char original_profile[65], original_plan[65], request_hash[65];
    unsigned char saved;
    make_request(); length = prepare_and_encode();
    check(length <= P01_REQUEST_MAX && p01_digest_valid(request.profile.profile_sha256) &&
          p01_digest_valid(request.profile.plan_sha256), "bounded body pin preparation");
    check(!strcmp(request.profile.profile_sha256, request.plan.expected_profile_sha256) &&
          !strcmp(request.profile.plan_sha256, request.plan.expected_plan_sha256),
          "profile and plan binding metadata agree");
    check(!decode(length) && decoded.mode == P01_MODE_OBSERVE &&
          decoded.profile.scope == P01_OBS_EXTERNAL_COMPARISON &&
          decoded.profile.object_count == 1, "exact pure observation request round trip");
    strcpy(original_profile, request.profile.profile_sha256); strcpy(original_plan, request.profile.plan_sha256);
    check(!p01_request_observation_pins(&request, scratch, sizeof scratch) &&
          !strcmp(original_profile, request.profile.profile_sha256) &&
          !strcmp(original_plan, request.profile.plan_sha256), "pins are stable without self-reference");

    offset = find_unique(wire, length, request.profile.objects[0].expected_sha256);
    saved = wire[offset]; wire[offset] = saved == '0' ? '1' : '0';
    check(decode(length) != 0, "changed profile body refused even with recomputed request hash");
    wire[offset] = saved; check(!decode(length), "original body restores exact binding");
    check(wire[length - 4] == 30 && wire[length - 3] == 0,
          "known final plan total-seconds encoding");
    saved = wire[length - 4]; wire[length - 4] = 31;
    check(decode(length) != 0, "changed valid plan budget refused despite new request hash");
    wire[length - 4] = saved;
    p01_sha256_hex(wire, length, request_hash);
    request_hash[0] = request_hash[0] == '0' ? '1' : '0';
    check(p01_request_decode(&decoded, wire, length, request_hash) != 0,
          "wrong independently supplied outer request pin refuses");

    request.profile.objects[0].expected_sha256[0] =
        request.profile.objects[0].expected_sha256[0] == '0' ? '1' : '0';
    check(p01_request_encode(&request, wire, sizeof wire, &ignored) != 0,
          "encode rejects stale profile body pin");
    length = prepare_and_encode();
    check(strcmp(original_profile, request.profile.profile_sha256) &&
          strcmp(original_plan, request.profile.plan_sha256) && !decode(length),
          "review preparation repins changed profile and dependent plan");
    strcpy(original_profile, request.profile.profile_sha256); strcpy(original_plan, request.profile.plan_sha256);
    request.plan.total_seconds = 31;
    check(p01_request_encode(&request, wire, sizeof wire, &ignored) != 0,
          "encode rejects stale plan body pin");
    length = prepare_and_encode();
    check(!strcmp(original_profile, request.profile.profile_sha256) &&
          strcmp(original_plan, request.profile.plan_sha256) && !decode(length),
          "plan-only change leaves independent profile pin unchanged");

    request.plan.expected_profile_sha256[0] =
        request.plan.expected_profile_sha256[0] == '0' ? '1' : '0';
    check(p01_request_encode(&request, wire, sizeof wire, &ignored) != 0,
          "mismatched expected profile reference refuses");
    make_request(); (void)prepare_and_encode();
    request.plan.expected_plan_sha256[0] = request.plan.expected_plan_sha256[0] == '0' ? '1' : '0';
    check(p01_request_encode(&request, wire, sizeof wire, &ignored) != 0,
          "mismatched expected plan reference refuses");
    make_request(); (void)prepare_and_encode();
    request.plan.expected_pe02_evidence_sha256[0] =
        request.plan.expected_pe02_evidence_sha256[0] == '0' ? '1' : '0';
    check(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0,
          "repinning cannot erase mismatched external PE02 reference");
    make_request(); request.plan.acquired_bytes_maximum = 3;
    check(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0,
          "plan must reserve the overflow probe");
    make_request(); request.plan.metadata_calls_maximum = 21;
    check(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0,
          "plan must cover declared before-after metadata calls");
    make_request(); request.plan.total_seconds = 601;
    check(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0,
          "plan total-time ceiling is enforced");
    make_request(); request.plan.private_result_bytes = sizeof(struct p01_obs_result);
    check(p01_request_observation_pins(&request, scratch, sizeof scratch) != 0,
          "raw-only result budget refuses before effects because native envelope is required");
    make_request();
    check(p01_request_observation_pins(&request, scratch, 16) != 0,
          "undersized preparation buffer refuses");
    printf("request observation pure-data checks=%u failures=%u; no filesystem observations or PE02 authentication\n",
           checks, failures);
    return failures ? 1 : 0;
}
