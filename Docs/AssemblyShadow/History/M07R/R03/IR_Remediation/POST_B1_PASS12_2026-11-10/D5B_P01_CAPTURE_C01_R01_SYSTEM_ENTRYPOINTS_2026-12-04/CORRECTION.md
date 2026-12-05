# C01-R01 — named system entrypoint link policy

**D5B P01 Capture 1.0.1 corrects the launcher/Git prerequisite. Actual Mac verification and P01 execution remain pending.** The user explicitly requested this source correction and a newly pinned handoff. Existing C01-A, C01-B and P01 approvals remain effective within their previously approved Mac session. Local result publication and production execution remain separate.

## Reported defect and source confirmation

The user-returned Local prerequisite report identifies `/usr/bin/python3` and `/usr/bin/git` as two names for an Apple-signed inode with 78 hard links. Primary did not inspect that Mac or authenticate its signature. The old capture source `4fbf6149fdf61bbe1cfdae505a2fb8c07812ccd3` routes both paths through `_read`, which requires exactly one link, so it rejects that reported launcher before selfcheck. The reported predeployment block leaves P01 NotRun; no successful facility verification is inferred.

[BASELINE_REPRODUCTION.json](BASELINE_REPRODUCTION.json) records a fresh reproduction using the exact old filesystem source and two real temporary Linux hardlinks. Both default hashes reject with `unsafe_read_target`. Its actual link count is 2. This establishes the reader's behavior, not the reported Mac count or installation provenance.

## Bounded correction

The new `hash_system_entrypoint` API admits only these exact role/path pairs:

| Role | Required pathname | Link policy |
|---|---|---|
| `python_launcher` | `/usr/bin/python3` | Positive actual count, stable at the checked points |
| `system_git` | `/usr/bin/git` | Positive actual count, stable at the checked points |

Each endpoint must be canonical, regular, nonempty, executable, root-owned and free of group/other write bits. The existing no-follow descriptor chain, ancestor checks, 4 GiB hash cap, 64 KiB chunks and 120-second between-read deadline remain. The original opened metadata, held descriptor and named endpoint must agree; UID/GID now join device/inode, kind/mode, link count, size and timestamps in metadata/fingerprints. The code neither expects exactly 78 links nor treats the count, root ownership or hash as Apple provenance.

The two names retain separate observations, paths and roles even if their inode and digest match. No installed executable is copied, unlinked, relinked, replaced or invoked under a different name by this correction. Git is still selected through the existing `shutil.which("git", path=os.defpath)` rule, and the selected result must be exactly `/usr/bin/git`; no fallback is added.

The driver applies this profile to the fixed launcher, runtime Git observation, collection Git selection and every before/after Git command hash. If the actual interpreter resolves to `/usr/bin/python3`, it uses that same launcher observation. Every distinct actual-interpreter path stays under the ordinary single-link executable reader. Host queries, Unity and resolved clang also keep the ordinary reader. An unsupported or multiply linked input outside these two names remains a factual prerequisite failure; this correction supplies no additional exception.

**Single-link checks remain in force for deployment source/manifest files, admission and approval originals, administrative reads, regular selfcheck fixtures, and every retained evidence/archive file.** Bootstrap checks, exclusive creation, ancestry/separation, modes, budgets and preservation after failure remain. UID/GID strengthen the shared file fingerprints without relaxing those rules.

## Admission and release identity

The completed Local admission now contains `runtime.launcherIdentity` and `git.identity`, each with the exact observed metadata fields and value types. Existing version/path/hash fields, provenance references, decision references and externally pinned admission remain. A missing identity, changed inode/count/owner/mode, or Boolean substituted for a numeric identity fails comparison. Git selection and each pre-launch observation must match the admitted identity. The full before/after executable comparison still occurs after genuine capture outcomes and originals have been retained.

No completed Local admission was reported created. Use the revised [template](LOCAL_ADMISSION.template.json); do not deploy an older template or copy its null values into actual admission. Independent installation provenance remains required, including the actual interpreter/standard library and the tool reached through each system entrypoint. The code does not authenticate signatures, install tools, satisfy first-launch prompts or prove continuous custody.

The release is **1.0.1**, using the existing approved directory **/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0**. The `1.0.0` text in that directory name is the unchanged approved location, not the release version. No new deployment location or cleanup is authorized. The current release manifest is 1,500 bytes, SHA-256 **`438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c`**, Git blob `0227b5228f1d33caa4040ced3d60215b7506d18d`. The five deployment release originals total **134,210 bytes**.

| Deployment file | Bytes | SHA-256 |
|---|---:|---|
| `p01_capture_fs.py` | 39,914 | `34bd17cac8122ebdabd8ba7cf2772f741c0180143f6598f72b70e942afa7098a` |
| `p01_capture_process.py` | 15,441 | `e651ddab5876033e61b2b605f011686acd467481ecaa6e0b2f2bfd6dad7a5683` |
| `p01_capture_selfcheck.py` | 25,790 | `78b9417467c4213bf46003386b9f9482238e3b3524ceb237e7b33b71fbbe426d` |
| `p01_capture_v1.py` | 51,565 | `b05da9035f9ea2a5d9ffecaacf008b9783cb8951ea5c808e37a752f9eb1e9f96` |
| `RELEASE_MANIFEST.json` | 1,500 | `438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c` |

## Verification and preservation

The fresh full capture suite passed **92 distinct test methods** on Linux x86_64 / Python 3.12.16: driver 27, filesystem 37, process 16, selfcheck 12. Eight source/test files passed Python 3.9 syntax parsing. These are source-host fixtures, not Mac coverage or a Python runtime matrix. [VERIFICATION.json](VERIFICATION.json) binds every tested input and original output; [TEST_STDERR.txt](TEST_STDERR.txt) retains the method results. Prior 76-method evidence remains an original for the old release and is not relabeled as execution of this correction.

The filesystem additions exercise real temporary hardlinks with an explicit test-only root/ownership model, role/path mismatches, symlinks, unsafe metadata, real link creation/removal, named/descriptor/ancestor drift, streaming bounds and deadlines. Driver additions cover the two actual-interpreter routes, admission identity/type drift before launch, retained completed output after Git after-hash failures, and strict deployment bootstrap refusal. The 64-query Git fixture now asserts all 129 selection/before/after hashes use the dedicated API, while the ordinary reader is unused in that Git-only exercise.

Collaborating-agent read-only review found no remaining material defect in the changed paths. It is source review, not formal project independent acceptance or a Local result. Both process/selfcheck source modules and their tests are byte-identical to the published base. The fixed command arrays, environments, source comparison pins, paths and capture/archive limits were compared structurally with the base and are unchanged.

The correction source publication S1 is a direct child of `126a184b5cac84ca639d6a43de8bc25fb3690a2c`. It changes only the five tool files and adds the eleven packet files enumerated in [PUBLICATION_PLAN.json](PUBLICATION_PLAN.json). Earlier C01/P01 packets and Local-owned records remain untouched. A subsequent documentation-only handoff child pins S1 and records exact remote readback; Local must read that authoritative handoff before use. No self-referential future commit is asserted here.

## Local continuation boundary

Follow [LOCAL_DEPLOYMENT.md](LOCAL_DEPLOYMENT.md) and the current canonical `WEB_TO_LOCAL.md`, using only the newly pinned S1 originals. Reuse genuine existing same-session provenance where it still applies and recheck the new source/installed identities. Verify the two entrypoints under this corrected rule before deployment. Admit the absent approved directory, exclusively copy the five pinned files, verify the release, complete and externally pin the revised admission, then run the unchanged bounded selfcheck/P01 sequence once if all prerequisites pass.

No Mac action is executed by Primary. The 30-second Git deadline, 45-second host deadline, 1 MiB cap per stream, 32 MiB total P01 evidence cap and private ioreg retention rules remain. Return factual Local outcomes through the authorized channel. Local report publication remains a separate decision. `CLOSED_NO_LOCAL_EXECUTION` continues to govern production; no D5B/D5Local execution, native/Unity/Player activity or acceptance gate is advanced.
