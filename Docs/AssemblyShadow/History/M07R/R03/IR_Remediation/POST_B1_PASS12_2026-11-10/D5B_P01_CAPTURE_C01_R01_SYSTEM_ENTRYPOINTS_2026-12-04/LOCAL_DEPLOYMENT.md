# C01-R01 Local deployment and verification — release 1.0.1

**Apply this procedure only after reading the newly pinned canonical source handoff. C01-A/C01-B and the existing P01 approval are already in force for the same approved Mac session.** This procedure supersedes only the old release pins, the two installed-entrypoint single-link checks and the admission identity fields. Earlier proposal language remains historical; no new approval is requested for this correction. [AUTHORITY_AND_SCOPE.json](AUTHORITY_AND_SCOPE.json) records the current instruction and scope.

The latest returned state is a predeployment prerequisite block, with P01 NotRun. Primary has not inspected the Mac, created any Mac directory or published a Local report. Recheck actual absence and state before any write rather than inferring absence from that report.

## 1. Verify the authoritative source and existing installations

Read the current canonical `README.md` and `Handoff/WEB_TO_LOCAL.md`, then this packet's [CORRECTION.md](CORRECTION.md), [VERIFICATION.json](VERIFICATION.json), [manifest](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/RELEASE_MANIFEST.json) through its exact repository path, and [Local admission template](LOCAL_ADMISSION.template.json). Use the actual S1 commit and later documentation-head pins from that handoff. The source's comparison baseline remains demo d579a8893958b0031fc63ccd99579c1b2a8e4e08; the new publication does not authorize updating inspected checkouts.

Use the existing independently trusted bounded read/hash and source-transport facility. Reuse genuine same-session installation/provenance records when their observations still match. Verify `/usr/bin/env`, `/usr/bin/python3`, the actual CPython interpreter/standard library, and selected system Git provenance, actual paths, versions and hashes. Supported runtime remains installed CPython 3.9–3.14 on darwin arm64. Do not install, upgrade, select another tool or add bootstrap commands.

For exactly `/usr/bin/python3` and `/usr/bin/git`, the corrected prerequisite is a regular nonempty executable, root UID, no group/other write bits, canonical no-follow ancestry, and a positive observed link count stable across the opened/held/named checks. Record each name separately, including device/inode, mode, uid, gid, links, sizeBytes, mtimeNs and ctimeNs. The reported count 78 is not a required constant. Shared inode/hash alone does not establish either named role's installed origin or the tool reached through that launcher. Retain genuine independent Apple/installation provenance evidence and keep unknown facts unknown.

Every other ordinary file/executable still requires one hard link. In particular, do not apply the system-entrypoint exception to source, manifest, admission, approval, fixture, administrative or evidence files. A distinct actual interpreter uses the strict rule. If it resolves to `/usr/bin/python3`, the launcher observation covers that exact same path. A missing installation, first-launch prompt, unexpected alias, drift or inability to establish trusted transport remains a stop condition.

## 2. Admit the existing approved deployment location

The release version is 1.0.1. The sole approved directory remains:

`/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0`

The path suffix is intentionally unchanged. Its parent must already exist. Before any write, check canonical spelling, absent leaf, no symlink components, stable named/held ancestor identities, and lexical/physical separation from every protected P01 source/history/runner/receipt/evidence role. Compare endpoint identities to opposite ancestors in both directions. Missing protected leaves carry no invented identity. Do not create missing parents, adopt entries, synchronize repositories, choose a suffix, overwrite, delete or clean up.

Using the existing trusted exclusive-copy facility, create one fresh 0700 directory and these five flat 0600 regular single-link files directly from S1. No review ZIP, tests, source tree or staging directory is deployed.

| Deployment file | Exact bytes | SHA-256 |
|---|---:|---|
| `p01_capture_fs.py` | 39,914 | `34bd17cac8122ebdabd8ba7cf2772f741c0180143f6598f72b70e942afa7098a` |
| `p01_capture_process.py` | 15,441 | `e651ddab5876033e61b2b605f011686acd467481ecaa6e0b2f2bfd6dad7a5683` |
| `p01_capture_selfcheck.py` | 25,790 | `78b9417467c4213bf46003386b9f9482238e3b3524ceb237e7b33b71fbbe426d` |
| `p01_capture_v1.py` | 51,565 | `b05da9035f9ea2a5d9ffecaacf008b9783cb8951ea5c808e37a752f9eb1e9f96` |
| `RELEASE_MANIFEST.json` | 1,500 | `438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c` |

The five originals total **134,210 bytes**. Independently verify the external manifest digest **`438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c`** and each source size/hash, then named/held final-file identities. Source hashes must come from the authoritative pinned handoff, not merely the program's own assertions.

The unchanged combined deployment-input ceiling is **2,097,152 bytes**, including those five files and the two later completed records: `LOCAL_ADMISSION.json` at most 65,536 bytes and `APPROVED_SCOPE.txt` at most 32,768 bytes. Reserve their space; do not create unfinished records.

## 3. Observe the deployed release and runtime

Only after independent source and installation checks, use this exact argument record, cwd `/`, EOF stdin, and the existing session facility for bounded status output. Do not add output redirections or transcript files.

```json
{
  "argv": [
    "/usr/bin/env",
    "-i",
    "PATH=/usr/bin:/bin:/usr/sbin:/sbin",
    "LANG=C",
    "LC_ALL=C",
    "/usr/bin/python3",
    "-I",
    "-S",
    "-B",
    "/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/p01_capture_v1.py",
    "verify-deployment",
    "--manifest-sha256",
    "438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c"
  ],
  "cwd": "/",
  "stdin": "closed/EOF"
}
```

`-I -S -B` requires isolation, no site initialization and no bytecode writes. This operation creates no fixture or inventory evidence. Expected successful status is `DeploymentBytesAndRuntimeObserved_ProvenanceStillRequiresLocalReview`, with `toolVersion` 1.0.1 and the exact manifest pin.

Compare the observed runtime and installation evidence. `runtime.launcher` must report path `/usr/bin/python3`, role `python_launcher`, and `linkPolicy` `stable_positive_system_entrypoint`; `runtime.selectedGit` must separately report `/usr/bin/git`, role `system_git`, and that same policy. Matching inode/hash values are permitted, and the names remain distinct. Verify actual interpreter, version, base prefix, standard library, selected Git and provenance as before. These observations do not authenticate an installation or signature.

## 4. Complete the revised admission once

Use [LOCAL_ADMISSION.template.json](LOCAL_ADMISSION.template.json), not the earlier template. Retain the exact schema/kind, scope/amendment, real session/operator and decision references, runtime/Git provenance references, and one to sixteen genuine bootstrap evidence records with their actual SHA-256 pins.

Copy `runtime.launcher.identity` into admission `runtime.launcherIdentity`, and `runtime.selectedGit.identity` into admission `git.identity`. Both contain exactly `device`, `inode`, `kind`, `mode`, `uid`, `gid`, `links`, `sizeBytes`, `mtimeNs`, `ctimeNs`. Preserve JSON integer types and the `regular_file` kind. Also retain the existing admitted runtime version/path/hash fields and Git path/hash/selection path. Do not substitute a hardcoded link count, equal hash alone, null, Boolean or assumed Mac value.

Complete `LOCAL_ADMISSION.json` and `APPROVED_SCOPE.txt` bytes before writing. Recheck deployment paths and both absent leaves, then exclusively create each complete 0600 regular single-link file once. Independently read back and hash admission, and retain its actual lowercase 64-character SHA-256 externally. The template is not executable admission; no actual Mac admission digest is supplied by Primary. Later in-place completion, replacement and alternate locations remain outside this operation.

## 5. Run the unchanged bounded verification/inventory sequence

After the above prerequisites pass, replace only the marked admission digest in this record with the actual independently obtained value. The record is not executable as printed. Every other argument remains fixed.

```json
{
  "argv": [
    "/usr/bin/env",
    "-i",
    "PATH=/usr/bin:/bin:/usr/sbin:/sbin",
    "LANG=C",
    "LC_ALL=C",
    "/usr/bin/python3",
    "-I",
    "-S",
    "-B",
    "/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/p01_capture_v1.py",
    "run-p01",
    "--manifest-sha256",
    "438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c",
    "--admission-sha256",
    "<ACTUAL_LOCAL_ADMISSION_SHA256>"
  ],
  "cwd": "/",
  "stdin": "closed/EOF"
}
```

This invocation validates the full admission, runs the fixed synthetic selfcheck in `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/verification`, then performs P01 only if the selfcheck returns Passed. The original [fixture roster](../D5B_P01_CAPTURE_SCOPE_AMENDMENT_2026-12-04/FIXTURE_ROSTER.json) is byte-unchanged: eight Python fixture files, `read_fixture.bin`, `exclusive_fixture.bin`, the specified `nofollow-link`, and `results/selfcheck_report.json`. Directories are 0700, regular files 0600/single-link; the sole fixture symlink remains its explicit original exception. The reservation is 525,500 bytes under the separate **4,194,304-byte** ceiling. `budget-refusal` must remain absent. No fixture subprocess raw streams are retained.

Selfcheck children keep their admitted interpreter, `-I -S -B`, cwd `/`, EOF stdin, fixed replacement environments, 256-byte stream caps, five-second command deadlines except the 0.25-second timeout fixture, and up to five seconds cleanup. Expected negative fixtures pass only on their specified refusal. Any other failure/interruption preserves actual effects and stops progression; no retry or cleanup is added.

## 6. Preserve the fixed P01 protocol and retention limits

The [P01 inventory protocol](../D5B_PRELIMINARY_PHYSICAL_SCOPE_2026-12-04/PRELIMINARY_INVENTORY.md) and C01's bounded administrative admission still apply. The four source roots and Original-S are inspected as found. Direct `.git` pointer, `commondir`, backlink and HEAD reads remain capped at 4,096 bytes; config/config.worktree at 262,144 bytes; these are digest-projected, contained and rechecked around fixed Git queries. No remote Git command, broad configuration dump or checkout repair is added.

Git command deadlines remain **30 seconds**; host command deadlines **45 seconds**; each stdout/stderr stream **1 MiB**. Fixed arguments, replacement environments, cwd `/` and closed stdin are unchanged. Cleanup retains actual exit, timeout, truncation, interruption, pipe/reaping outcomes and uncertainty, with up to five additional seconds. File hashing remains bounded to 4 GiB, 64 KiB chunks and a 120-second between-read deadline. These deadlines cannot preempt a stalled kernel call or unavailable scheduling.

Both `ioreg` samples retain raw stdout/stderr only in private bounded memory. Retain only permitted metadata and one uniquely valid selected UUID after complete success. Raw streams, including encoded forms, must stay out of transcripts and files. Failed, duplicate, malformed, truncated or incomplete samples provide no selected UUID. Preserve ordinary genuine stream originals and partial outcomes under the approved private sink only.

The only P01 sink is **/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01**, absent and separate before its exclusive creation, with at most **33,554,432 bytes** total and **29,360,128 bytes** reserved for normal stream originals. Its eight fixed records are APPROVED_SCOPE.txt, CAPTURE_IDENTITY.json, LOCATION_OBSERVATIONS.json, GIT_METADATA.json, HOST_METADATA.json, READ_OUTCOMES.json, ORIGINALS_INDEX.json and SUMMARY.md; ordinary originals use needed flat STREAM-* files. No child directory is created in the evidence sink.

## 7. Return factual outcomes and stop

Return release/runtime/admission verification, actual selfcheck status, and factual P01 findings through the authorized Local channel. Expected inventory outcomes remain `PreliminaryInventoryRecorded_NoProductionQualification` or `PartialOrBlockedPreliminaryInventory`; archive failure can be `PartialEvidenceArchive`. If a prerequisite fails, report its real stage/code, retained earlier outcomes and effects/cleanup uncertainty. Do not convert NotRun, missing state or a partial observation into Passed.

Preserve all created objects after failure or interruption. If the sink cannot safely be created, return sanitized stage/capture facts without redirecting raw originals elsewhere. No Local source fix, extra executable exception, installation, alternate tool, retry, suffix, deletion, missing-parent creation, new runner/candidate, grant/claim/dispatch, native build or Unity/Player operation is assigned.

Local report publication is a separate decision: do not edit or publish LOCAL_VALIDATION.md, RETURN_TO_WEB.md, inspected repositories, or raw originals for this continuation. This specific user boundary takes precedence over a generic role-template publication sentence. Production remains `CLOSED_NO_LOCAL_EXECUTION`; D5BLocalExecution and D5LocalValidation are NotAuthorized, executable admission is Pending, envelope is null, R03/H2/HumanReview are false, and all 18 real Player cells remain NoCoverage/NotRun.
