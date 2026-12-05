# C01-R02 — resume the existing Capture 1.0.1 deployment

**Use the five preserved files already present at `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0`.** This procedure supersedes the earlier absent-deployment creation and direct-script launch steps. It adds a pinned inline launch procedure and read-only child prerequisites. The original capture release, manifest, single-link rules for ordinary files, admission schema, full selfcheck and P01 roster remain unchanged. C01-A/C01-B and P01 are already approved for the same Local Mac session; Local result publication and production execution remain separate.

## 1. Establish the authoritative source and current physical state

Read the current `Docs/AssemblyShadow/README.md` and `Handoff/WEB_TO_LOCAL.md`, this packet's [DIAGNOSIS.md](DIAGNOSIS.md), [SCOPE_DELTA.json](SCOPE_DELTA.json), [VERIFICATION.json](VERIFICATION.json) and publication/preservation receipts. Obtain the new inline source and `COMMANDS.json` from the exact resume-source commit identified by that handoff. Verify the containing handoff is its sole documentation-only child with the declared four-file delta. Use all four latest remote pins in the external handoff. Do not synchronize, checkout, fetch into, reset or otherwise change any inspected Mac repository.

Retained capture source is **`5d313a07b3713e9629b6bacc2f3f4de4e4eb93fb`**; the newly published resume source has its own commit identity. It does not replace the capture-source identity or qualify a new installed release. The capture's existing comparison baseline remains demo `d579a8893958b0031fc63ccd99579c1b2a8e4e08`; Original-S expects `fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b`. Existing roots are inspected as found.

Use the already trusted bounded source/read facility and genuine same-session provenance evidence. Reconcile `/usr/bin/env`, `/usr/bin/python3`, the actual installed CPython/standard library and selected `/usr/bin/git`. Support stays CPython 3.9–3.14, darwin arm64. The C01-R01 positive stable hard-link policy applies only to the two named launcher/Git paths, with separate role observations and independent installation evidence. Every other ordinary input remains single-link. An equal inode or source hash is not signature or installation provenance. No new bootstrap command, tool selection, installation or provenance assertion is supplied here.

Before the corrected invocation, recheck the existing deployment's canonical no-follow ancestry, named/held identities, exact roster, ownership, 0700 directory and 0600 regular/single-link files, plus lexical and physical separation from every protected source/history/runner/receipt/evidence role. Compare endpoints against opposite ancestors in both directions. Recheck that `LOCAL_ADMISSION.json`, `APPROVED_SCOPE.txt`, `verification` and the P01 sink are absent. This is reconciliation of the specific five files reported as deployed, not permission to adopt an unrelated directory. Any extra object, missing file, mismatch, changed identity, different session or uncertain separation stops the procedure. Preserve observed state.

| Existing file | Bytes | SHA-256 |
|---|---:|---|
| `RELEASE_MANIFEST.json` | 1500 | `438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c` |
| `p01_capture_fs.py` | 39914 | `34bd17cac8122ebdabd8ba7cf2772f741c0180143f6598f72b70e942afa7098a` |
| `p01_capture_process.py` | 15441 | `e651ddab5876033e61b2b605f011686acd467481ecaa6e0b2f2bfd6dad7a5683` |
| `p01_capture_selfcheck.py` | 25790 | `78b9417467c4213bf46003386b9f9482238e3b3524ceb237e7b33b71fbbe426d` |
| `p01_capture_v1.py` | 51565 | `b05da9035f9ea2a5d9ffecaacf008b9783cb8951ea5c808e37a752f9eb1e9f96` |

All five total **134,210 bytes**. External manifest pin is **`438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c`**. The deployment path suffix `1.0.0` intentionally remains unchanged for release **1.0.1**. Do not create a new deployment, recopy files, overwrite, rename, delete, stage a helper or choose a suffix. The inline reader repeats its exact five-file checks; independent separation and installation checks remain Local prerequisites.

## 2. Verify the literal inline command bytes

Repository source path: `Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/p01_resume_v1.py`.

- Bytes: **26008**.
- SHA-256: **`2eaefd8857a111133f14f1d5582d95e6c7a04a59e3e57ffc83193b307b8f6117`**.
- Git blob: **`6adb0607e1ac05a6b164871899680e5e52dbbaa1`**.
- Command record: `Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/COMMANDS.json`; **58774 bytes**, SHA-256 **`71292c8a94267c2e7cce3f017519f166356325f2867eeff24f09a4c119a4f3ef`**, Git blob **`046de634b0f16dfff44618b00d4bb67805c2aba1`**.

`COMMANDS.json` contains the complete source literally as `argv[10]` for both operations. Decode the JSON string, verify its exact UTF-8 bytes against the source pin, and pass the argument array directly through the existing session facility. Every line and final newline belongs to the pinned source. The source goes only in the `-c` argument: do not write it into the deployment or any other Mac file. Do not reconstruct it with shell substitutions, shell interpolation, a heredoc, source edits or a second Python launch.

The common argument prefix is `/usr/bin/env`, `-i`, `PATH=/usr/bin:/bin:/usr/sbin:/sbin`, `LANG=C`, `LC_ALL=C`, `/usr/bin/python3`, `-I`, `-S`, `-B`, `-c`, followed by the complete literal source. Both operations require cwd `/` and closed/EOF stdin. Use the existing bounded status facility with at most 1 MiB per stdout/stderr stream; add no transcript file or redirection. Each resume status record is capped at 32,768 ASCII bytes. An outer interruption or truncated status cannot become a pass; preserve the actual result and effects.

## 3. Run `verify-existing` once

Execute the exact `verifyExisting.argv` record. It has no substitutions. The first diagnostic reports only counts and names of missing, changed or extra environment entries. At most sixteen extra names are shown; malformed names are redacted and counts remain explicit. No raw value or value digest is emitted.

PATH, LANG and LC_ALL must already have their prescribed values. The sole permitted extra is `__CF_USER_TEXT_ENCODING` with at most 32 characters and exactly three unsigned numeric components: UID, script, region. Each is `0`, unambiguous nonzero decimal, or explicit `0x` hexadecimal, within uint32; leading-zero decimals, signs, whitespace and trailing data reject. UID must equal the current user. The numeric form recognizes a possible CoreFoundation encoding cache, not its origin. Missing/changed expected values or any other extra remain blockers.

After bounded read-only revalidation of the five originals, the procedure clears and replaces the Python environment with exactly the original three entries. It executes the captured, hash-verified original driver bytes in that same interpreter, as the actual `__main__`, with the original fixed file path and `verify-deployment` argv/manifest pin. It changes no capture function, constant, fixture, identity, flags or `sys.executable`. File reads use 64 KiB chunks, a 120-second between-read deadline and the existing 2 MiB aggregate input ceiling; blocked kernel calls cannot be preempted by that deadline.

The original verifier must return exit 0 with `DeploymentBytesAndRuntimeObserved_ProvenanceStillRequiresLocalReview`, tool version 1.0.1 and the external manifest pin. Compare its actual runtime/Git identities and hashes with independent installation evidence. Its successful status alone is **insufficient** to proceed.

The inline procedure then makes at most two read-only child launches using the verified unchanged private modules:

1. A fixed metadata-only Python child with the original selfcheck four-entry replacement environment, original `sys.executable -I -S -B -c`, cwd `/`, EOF stdin, **5-second command deadline**, **16,384 bytes per stream**, and up to **5 seconds cleanup**. It reports key differences and cwd/EOF predicates without normalizing its own environment. Raw streams remain private and are not printed or retained. Exit 17 describes a fully captured contract mismatch; timeout, truncation, interruption, incomplete or contradictory cleanup remains a distinct refusal.
2. Only after that probe passes, the **unchanged original environment fixture** once, using its original four-entry environment, 256-byte per-stream cap, 5-second deadline and up to 5 seconds cleanup. This creates no fixture file and is not the full selfcheck.

Proceed only when the final `P01ResumeOutcome` has **`result=ExistingDeploymentAndEnvironmentPreflightPassed`**, **`exitCode=0`**, `driverPassed=true`, `childProbe.result=Passed` and `fixturePreflight.result=Passed`, and the actual process exit is 0 with complete status capture. `resumeWritesFiles=false` reports the inline procedure's own behavior; for this operation `captureMayWriteFiles=false` too. Verify no admission, verification or P01 sink was created. Retain the actual key-level observations and prerequisite outcomes in the already authorized session record, without inventing any missing key or value.

If the parent or child reports another difference, stop before admission. The parent correction does not repair a new child's startup. Preserve the five originals and return the exact failure stage, key metadata, exit and timeout/truncation/cleanup facts. No repeated invocation, alternate interpreter, relaxed fixture, extra environment allowance or capture-file replacement is authorized as an automatic response.

## 4. Complete the existing admission only after the whole verification passes

Use the unchanged [C01-R01 admission template](../D5B_P01_CAPTURE_C01_R01_SYSTEM_ENTRYPOINTS_2026-12-04/LOCAL_ADMISSION.template.json) and its [admission procedure](../D5B_P01_CAPTURE_C01_R01_SYSTEM_ENTRYPOINTS_2026-12-04/LOCAL_DEPLOYMENT.md#4-complete-the-revised-admission-once). Fill every required value from genuine same-session observations and decision/provenance records. Copy the original verifier's runtime launcher identity and separately selected Git identity, including current link counts; do not infer identity from equal hashes. Preserve the exact schema and field sets.

Within the existing one-to-sixteen `bootstrapEvidence` records, additionally bind the exact immutable resume-source reference and its SHA-256 above, plus a genuine reference/digest for the actual complete `verify-existing` outcome in the existing session facility. Bind the command record if recorded separately. These are references to already available source/session evidence; do not create a new Mac evidence file for this purpose. If a trustworthy outcome reference/digest is unavailable, return that admission prerequisite as unavailable. References remain declared provenance, not cryptographic authentication by the driver.

Complete `LOCAL_ADMISSION.json` (at most 65,536 bytes) and `APPROVED_SCOPE.txt` (at most 32,768 bytes) in memory first. After fresh named/descriptor, absence and separation checks, use the previously approved exclusive-creation procedure to create each complete 0600 regular/single-link file once. The five originals plus these records remain below the 2,097,152-byte input ceiling. Independently verify the completed admission SHA-256. No unfinished template, fabricated value, later in-place completion or overwrite is allowed.

The verify → admission → run sequence is a **procedural prerequisite** bound by the genuine admission evidence. The inline `run-p01` path does not attest that a prior process passed or rerun these read-only child probes. Original runtime/admission revalidation and the full selfcheck still apply at run time. A session/runtime change invalidates the prior observation and requires a factual return; no continuous-custody guarantee is claimed.

## 5. Invoke the original run sequence once through the same pinned source

After all preceding conditions pass, use `runP01.argv` in `COMMANDS.json`, replacing only `<ACTUAL_LOCAL_ADMISSION_SHA256>` with the independently verified lowercase 64-hex value. This is an explicitly marked future observed input, not a supplied admission pin. All other arguments, source bytes, cwd and stdin remain fixed.

The inline reader now requires exactly the original five release files plus the two completed admission/approval records; `verification` must still be absent. It checks all original release pins and the actual admission pin, applies the same parent-environment rule, then executes the captured unchanged driver's `run-p01` once. The original driver validates the complete admission, creates and runs its fixed full selfcheck, and reaches P01 only on the original required selfcheck result.

Original selfcheck location is `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/verification`: 525,500-byte reservation under its separate 4,194,304-byte ceiling, original fixed roster and sole specified fixture-symlink exception. Other files remain regular/single-link. Original selfcheck command deadlines are 5 seconds except the 0.25-second timeout fixture; stream caps remain 256 bytes each, cleanup up to 5 seconds. Read-only preflight does not replace this selfcheck or guarantee a later child's behavior.

The wrapper preserves a nonzero driver exit and reports `captureMayWriteFiles=true` whenever the run driver was attempted. `resumeWritesFiles=false` never means that a run left no capture artifacts. Read the original capture result independently: `CaptureDriverCompleted` only says the driver exited 0 and is not a new P01 or production acceptance verdict. Preserve every created object after any failure or interruption; no retry, cleanup, overwrite or alternate destination follows.

## 6. Keep the P01 protocol and return boundary

The original [fixed P01 protocol](../D5B_PRELIMINARY_PHYSICAL_SCOPE_2026-12-04/PRELIMINARY_INVENTORY.md) and C01 bounded administrative reads remain in force. No command roster or inventory target changes. Git deadlines remain **30 seconds**, host deadlines **45 seconds**, stdout/stderr **1 MiB each**, fixed arguments/replacement environments, cwd `/` and closed stdin. Retain actual exit, timeout, truncation, interruption and cleanup outcomes. No direct-child cleanup result proves descendant extinction or uninterrupted custody.

The sole P01 sink remains **`/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01`**, absent and separate before exclusive creation. Its **33,554,432-byte** total ceiling includes originals and metadata; ordinary stream reservation is **29,360,128 bytes**. Preserve the original eight records and needed flat `STREAM-*` originals; no sink child directory is added. Raw `ioreg` streams stay in private bounded memory, never in transcripts or retained files, including encoded forms. Retain only permitted stream metadata and a uniquely valid selected UUID after complete success; no failed or incomplete sample provides an invented UUID.

Return bounded factual verification/admission/selfcheck/P01 results through the authorized Local channel. Inventory dispositions remain `PreliminaryInventoryRecorded_NoProductionQualification`, `PartialOrBlockedPreliminaryInventory`, or `PartialEvidenceArchive` where applicable. Missing, Blocked, NotRun and partial states stay distinct. Report which objects exist after any failure without printing raw environment values, raw `ioreg` streams or private identifiers.

No Local result publication is authorized: do not edit `LOCAL_VALIDATION.md`, `RETURN_TO_WEB.md`, inspected repositories or publish raw originals. No Local source fix is assigned. Production remains **CLOSED_NO_LOCAL_EXECUTION**; D5BLocalExecution/D5LocalValidation NotAuthorized, envelope null, executable admission Pending, R03/H2/HumanReview false, Native/Unity/Player NotRun and all 18 real Player cells NoCoverage.
