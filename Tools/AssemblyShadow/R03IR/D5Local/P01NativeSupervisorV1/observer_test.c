#define _POSIX_C_SOURCE 200809L
#include "observer.h"
#include "hash.h"

#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

static struct p01_obs_profile profile;
static struct p01_obs_plan plan;
static struct p01_obs_result result;
static unsigned char scratch[P01_OBS_FILE_BYTES + 1], encoded[P01_OBS_RESULT_BYTES];
static char directory[128], image_path[256], saved_path[256], absent_path[256], archive_path[256];
static int failures, checks, fault_notifications, stop_mode, mutation_done;
static int hash_mutation;

static void check(int condition, const char *name)
{
    ++checks;
    if (!condition) { ++failures; fprintf(stderr, "FAIL %s\n", name); }
}

static void fixture_write(const char *path, const char *data, size_t length, mode_t mode)
{
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0600);
    if (fd < 0 || write(fd, data, length) != (ssize_t)length || close(fd) != 0 ||
        chmod(path, mode) != 0) {
        perror("synthetic fixture"); exit(2);
    }
}

static void policy_for(const char *path, struct p01_obs_policy *p)
{
    struct stat s;
    if (lstat(path, &s)) { perror("fixture stat"); exit(2); }
    p->uid = s.st_uid; p->gid = s.st_gid; p->links = s.st_nlink;
    p->mode = (uint32_t)s.st_mode & 07777u;
}

static void digest_label(const char *label, char out[65])
{
    p01_sha256_hex(label, strlen(label), out);
}

static void base_profile(void)
{
    static const char *const seeds[] = {
        "sys","base64","hashlib","json","zlib","math","os","re","stat","time","errno","select"
    };
    unsigned i;
    char ancestor[256];
    size_t n;
    memset(&profile, 0, sizeof profile); memset(&plan, 0, sizeof plan);
    memset(&result, 0, sizeof result);
    fault_notifications = stop_mode = mutation_done = hash_mutation = 0;
    (void)unlink(image_path); (void)unlink(saved_path);
    (void)unlink(absent_path); (void)unlink(archive_path);
    fixture_write(image_path, "abc", 3, 0700);
    profile.schema_version = 1; profile.scope = P01_OBS_SOURCE_HOST;
    profile.direct_same_image = 1;
    digest_label("synthetic-profile-not-PE02", profile.profile_sha256);
    digest_label("synthetic-plan", profile.plan_sha256);
    digest_label("synthetic-only-evidence", profile.pe02_evidence_sha256);
    digest_label("synthetic-installation", profile.installation_sha256);
    digest_label("synthetic-capabilities", profile.capability_evidence_sha256);
    digest_label("synthetic-selection", profile.selection_evidence_sha256);
    digest_label("synthetic-inventory", profile.inventory_evidence_sha256);
    strcpy(profile.reader_source_sha256, "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8");
    strcpy(profile.reader_launch_sha256, "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076");
    strcpy(profile.reader_literal_sha256, "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc");
    strcpy(profile.reader_argv_sha256, "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2");
    profile.object_count = 1; profile.component_count = 15; profile.selection_count = 15;
    strcpy(profile.objects[0].path, image_path);
    profile.objects[0].storage = P01_OBS_ORDINARY_IMAGE;
    profile.objects[0].expected_bytes = 3;
    p01_sha256_hex("abc", 3, profile.objects[0].expected_sha256);
    policy_for(image_path, &profile.objects[0].policy);
    strcpy(profile.ancestors[0].path, "/");
    policy_for("/", &profile.ancestors[0].policy); profile.ancestor_count = 1;
    n = strlen(directory);
    for (i = 1; i <= n; ++i) {
        if (directory[i] == '/' || i == n) {
            unsigned a = profile.ancestor_count++;
            memcpy(ancestor, directory, i); ancestor[i] = 0;
            strcpy(profile.ancestors[a].path, ancestor);
            policy_for(ancestor, &profile.ancestors[a].policy);
        }
    }
    for (i = 0; i < 15; ++i) {
        struct p01_obs_component *c = &profile.components[i];
        struct p01_obs_selection *s = &profile.selections[i];
        c->role = i == 0 ? P01_OBS_LAUNCHER : i == 1 ? P01_OBS_INTERPRETER :
                  i == 2 ? P01_OBS_STARTUP : P01_OBS_PYTHON_MODULE;
        strcpy(c->name, i == 0 ? "Launcher" : i == 1 ? "Interpreter" :
               i == 2 ? "Startup" : seeds[i - 3]);
        c->form = P01_OBS_NATIVE_IMAGE; c->object = 0; c->selection = (uint16_t)i;
        c->coverage = P01_OBS_COVERAGE_ALL;
        s->rule = P01_OBS_FIRST_PRESENT; s->count = 1;
        s->candidates[0].kind = P01_OBS_PRESENT_OBJECT;
        digest_label("synthetic-rule", s->rule_evidence_sha256);
    }
    profile.components[0].root = 1;
    profile.components[0].dependency_count = 1; profile.components[0].dependencies[0] = 1;
    profile.components[1].dependency_count = 13;
    for (i = 0; i < 13; ++i) profile.components[1].dependencies[i] = (uint16_t)(i + 2);
    strcpy(plan.expected_profile_sha256, profile.profile_sha256);
    strcpy(plan.expected_plan_sha256, profile.plan_sha256);
    strcpy(plan.expected_pe02_evidence_sha256, profile.pe02_evidence_sha256);
    plan.chunk_bytes = P01_OBS_CHUNK_BYTES;
    plan.acquired_bytes_maximum = P01_OBS_ACQUIRED_BYTES;
    plan.metadata_calls_maximum = P01_OBS_METADATA_CALLS;
    plan.read_calls_maximum = P01_OBS_READ_CALLS;
    plan.filesystem_calls_maximum = P01_OBS_FILESYSTEM_CALLS;
    plan.private_result_bytes = P01_OBS_RESULT_BYTES;
    plan.total_seconds = 10; plan.cleanup_seconds = 2;
}

static uint32_t stop_callback(void *context, int cleanup)
{
    (void)context;
    if (cleanup) return P01_OBS_OK;
    if (stop_mode == 1) return P01_OBS_DEADLINE;
    if (stop_mode == 2 && result.read_calls >= 1) return P01_OBS_DEADLINE;
    if (stop_mode == 4 && result.matched_ancestors == profile.ancestor_count)
        return P01_OBS_DEADLINE;
    if (stop_mode == 3 && result.objects[0].opened && !result.read_calls && !mutation_done) {
        int fd;
        mutation_done = 1;
        fd = open(image_path, O_WRONLY | O_APPEND);
        if (fd < 0 || write(fd, "!", 1) != 1 || close(fd)) exit(2);
    }
    return P01_OBS_OK;
}

static void first_fault_callback(void *context, uint32_t reason)
{
    (void)context; (void)reason; ++fault_notifications;
}

static void hash_callback(const void *data, size_t length, char out[65])
{
    p01_sha256_hex(data, length, out);
    if (hash_mutation == 1 && !mutation_done) {
        mutation_done = 1;
        if (rename(image_path, saved_path) || symlink(saved_path, image_path)) exit(2);
    } else if (hash_mutation == 2 && !mutation_done) {
        mutation_done = 1;
        fixture_write(absent_path, "new", 3, 0600);
    }
}

static void run(void)
{
    struct p01_obs_callbacks cb = {
        stop_callback, first_fault_callback, hash_callback, NULL
    };
    p01_observer_run(&profile, &plan, &cb, scratch, sizeof scratch, &result);
}

static void declared_absence(void)
{
    struct p01_obs_selection *s = &profile.selections[0];
    profile.absence_count = 1;
    strcpy(profile.absences[0].path, absent_path);
    s->count = 2; s->selected = 1;
    s->candidates[0].kind = P01_OBS_ABSENT_PATH; s->candidates[0].index = 0;
    s->candidates[1].kind = P01_OBS_PRESENT_OBJECT; s->candidates[1].index = 0;
}

#ifdef P01_OBSERVER_TEST_WRAP
static int fail_next_close, close_failures, failed_descriptor = -1, retried_close;
int __real_close(int fd);
int __wrap_close(int fd)
{
    int status;
    if (fd == failed_descriptor) ++retried_close;
    status = __real_close(fd);
    if (fail_next_close) {
        fail_next_close = 0; failed_descriptor = fd; ++close_failures;
        errno = EINTR; return -1; /* Simulate close uncertainty after actual release. */
    }
    return status;
}
#endif

static uint32_t little32(const unsigned char *p)
{
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 |
           (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

int main(void)
{
    size_t length = 0;
    strcpy(directory, "/tmp/p01-observer-source-host-XXXXXX");
    if (!mkdtemp(directory)) { perror("mkdtemp"); return 2; }
    snprintf(image_path, sizeof image_path, "%s/image", directory);
    snprintf(saved_path, sizeof saved_path, "%s/image-saved", directory);
    snprintf(absent_path, sizeof absent_path, "%s/earlier", directory);
    snprintf(archive_path, sizeof archive_path, "%s/archive", directory);

    base_profile();
    check(p01_observer_validate(&profile, &plan) == P01_OBS_OK, "valid synthetic declarations");
    run();
    check(result.reason == P01_OBS_OK && result.compared && result.objects[0].closed &&
          result.objects[0].eof_observed && result.objects[0].digest_complete &&
          result.component_compared[0] && result.component_compared[1] &&
          !result.provenance_authenticated && !result.runtime_admitted &&
          !result.caller_qualified && !result.invocation_authorized, "real finite file compare without admission");
    check(result.acquired_bytes == 3 && result.read_calls == 2 &&
          result.metadata_calls == 5u * profile.ancestor_count + 7u, "exact acquired and call counts");
    check(p01_observer_encode_result(&profile, &result, encoded, sizeof encoded, &length) == P01_OBS_OK &&
          length <= P01_OBS_RESULT_BYTES && !memcmp(encoded, "P01OBS1", 7) &&
          little32(encoded + 12) == length && little32(encoded + 16) == P01_OBS_OK,
          "portable bounded evidence framing");
    check(p01_observer_encode_result(&profile, &result, encoded, 32, &length) == P01_OBS_BUDGET &&
          length == 0, "result overflow refuses without usable prefix");
    {
        char original = profile.profile_sha256[0];
        profile.profile_sha256[0] = original == '0' ? '1' : '0';
        check(p01_observer_encode_result(&profile, &result, encoded, sizeof encoded, &length) ==
              P01_OBS_SCHEMA && length == 0, "result cannot be rebound to another profile");
        profile.profile_sha256[0] = original;
    }
    result.runtime_admitted = 1;
    check(p01_observer_encode_result(&profile, &result, encoded, sizeof encoded, &length) ==
          P01_OBS_SCHEMA && length == 0, "encoder rejects authority promotion");

    base_profile(); profile.pe02_evidence_sha256[0] = 0; run();
    check(result.reason == P01_OBS_UNBOUND_PREREQUISITE && !result.filesystem_calls,
          "missing independent prerequisite stops before filesystem");
    base_profile(); profile.objects[0].storage = P01_OBS_SHARED_CACHE; run();
    check(result.reason == P01_OBS_UNSUPPORTED_REPRESENTATION && !result.filesystem_calls,
          "shared cache not reinterpreted as ordinary file");
    base_profile(); profile.direct_same_image = 0; run();
    check(result.reason == P01_OBS_UNSUPPORTED_DISPATCH && !result.filesystem_calls,
          "unresolved dispatch stops before filesystem");
    base_profile(); strcpy(profile.components[3].name, "uncovered"); run();
    check(result.reason == P01_OBS_COVERAGE && !result.filesystem_calls,
          "missing import seed fails declared coverage");
    base_profile(); --profile.ancestor_count; run();
    check(result.reason == P01_OBS_PATH && !result.filesystem_calls,
          "missing ancestor refuses rather than discovering path");
    base_profile(); declared_absence(); run();
    check(result.compared && result.absence_observed[0] == 2 &&
          result.matched_absences == 1, "earlier candidate absence checked twice");
    base_profile(); declared_absence();
    profile.selections[0].candidates[0].kind = P01_OBS_PRESENT_OBJECT; run();
    check(result.reason == P01_OBS_SELECTION && !result.filesystem_calls,
          "earlier present candidate cannot be skipped");

    base_profile(); profile.components[3].form = P01_OBS_BUILTIN;
    strcpy(profile.components[3].member, "sys");
    digest_label("synthetic-membership-only", profile.components[3].membership_evidence_sha256);
    profile.selections[3].rule = P01_OBS_FIXED_MEMBER; run();
    check(result.compared && result.matched_objects == 1 && !result.provenance_authenticated,
          "builtin mapping binds containing bytes without self-authentication");
    profile.components[3].form = P01_OBS_FROZEN; run();
    check(result.compared, "frozen mapping uses ordinary containing image");
    profile.components[3].membership_evidence_sha256[0] = 0; run();
    check(result.reason == P01_OBS_UNSUPPORTED_REPRESENTATION && !result.filesystem_calls,
          "missing container member authority refuses before effects");

    base_profile();
    fixture_write(archive_path, "xyz", 3, 0600);
    policy_for(directory, &profile.ancestors[profile.ancestor_count - 1].policy);
    profile.object_count = 2; strcpy(profile.objects[1].path, archive_path);
    profile.objects[1].storage = P01_OBS_ORDINARY_ARCHIVE;
    profile.objects[1].expected_bytes = 3; p01_sha256_hex("xyz", 3, profile.objects[1].expected_sha256);
    policy_for(archive_path, &profile.objects[1].policy);
    profile.components[6].form = P01_OBS_ARCHIVE_MEMBER;
    profile.components[6].object = 1; strcpy(profile.components[6].member, "json.py");
    digest_label("synthetic-archive-mapping", profile.components[6].membership_evidence_sha256);
    profile.selections[6].candidates[0].index = 1;
    run();
    check(result.compared && result.matched_objects == 2 && result.component_compared[6],
          "archive mapping compares complete ordinary archive without loading members");

    base_profile(); profile.objects[0].expected_sha256[0] =
        profile.objects[0].expected_sha256[0] == '0' ? '1' : '0'; run();
    check(result.reason == P01_OBS_DIGEST && result.objects[0].digest_complete &&
          result.objects[0].closed && !result.compared && fault_notifications == 1,
          "wrong authenticated expected digest is not replaced with observation");
    base_profile(); profile.objects[0].expected_bytes = 4; run();
    check(result.reason == P01_OBS_LENGTH && !result.read_calls,
          "pre-read length mismatch refuses without acquisition");
    base_profile(); stop_mode = 3; run();
    check(result.reason == P01_OBS_LENGTH && result.acquired_bytes == 4 &&
          !result.objects[0].digest_complete && !result.objects[0].observed_sha256[0],
          "one byte overflow probe and no complete-prefix hash");
    base_profile(); hash_mutation = 1; run();
    check(result.reason == P01_OBS_IDENTITY_CHANGED && !result.compared &&
          result.objects[0].closed, "named replacement detected against held original");
    base_profile(); declared_absence(); hash_mutation = 2; run();
    check(result.reason == P01_OBS_NOT_ABSENT && !result.compared,
          "new earlier candidate invalidates final absence");
    base_profile();
    if (rename(image_path, saved_path) || symlink(saved_path, image_path)) return 2;
    policy_for(directory, &profile.ancestors[profile.ancestor_count - 1].policy);
    run();
    check(result.reason == P01_OBS_KIND && !result.read_calls && !result.objects[0].opened,
          "unexpected symlink is observed without following or reading");
    base_profile();
    if (link(image_path, saved_path)) return 2;
    policy_for(directory, &profile.ancestors[profile.ancestor_count - 1].policy);
    run();
    check(result.reason == P01_OBS_METADATA && !result.read_calls,
          "ordinary single-link policy is not broadened");
    base_profile(); stop_mode = 1; run();
    check(result.reason == P01_OBS_DEADLINE && !result.filesystem_calls &&
          fault_notifications == 1, "deadline before first observation");
    base_profile(); stop_mode = 2; run();
    check(result.reason == P01_OBS_DEADLINE && result.acquired_bytes == 3 &&
          !result.objects[0].eof_observed && !result.objects[0].digest_complete &&
          result.objects[0].closed && fault_notifications == 1,
          "mid-read deadline preserves partial evidence and bounded cleanup");
    check(p01_observer_encode_result(&profile, &result, encoded, sizeof encoded, &length) ==
          P01_OBS_OK && little32(encoded + 16) == P01_OBS_DEADLINE,
          "failed observation retains a framed non-success record");
    base_profile(); stop_mode = 4; run();
    check(result.reason == P01_OBS_DEADLINE && result.objects[0].closed &&
          !result.unresolved_descriptors && fault_notifications == 1,
          "first close deadline enters cleanup without skipping owned descriptor");

#ifdef P01_OBSERVER_TEST_WRAP
    base_profile(); fail_next_close = 1; run();
    check(result.reason == P01_OBS_CLOSE_UNCERTAIN && !result.compared &&
          result.close_uncertainties == 1 && close_failures == 1 &&
          !retried_close && fault_notifications == 1, "uncertain close is never retried");
    failed_descriptor = -1;
#endif
    (void)unlink(image_path); (void)unlink(saved_path);
    (void)unlink(absent_path); (void)unlink(archive_path);
    if (rmdir(directory)) { perror("fixture cleanup"); return 2; }
    printf("observer source-host checks=%d failures=%d; no runtime admission or Mac evidence\n",
           checks, failures);
    return failures ? 1 : 0;
}
