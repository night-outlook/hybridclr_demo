# C01 — proposed P01 capture facility amendment

**Status: unpublished proposal; C01-A and C01-B await separate decisions.** This document makes the requested amendment concrete. It is not a formal Local execution handoff, a deployment approval, or a publication receipt. The existing approval for `D5B-PRELIMINARY-INVENTORY-20261204-P01` remains effective for the same current Local Validation Mac session. It already covers the named location, Git metadata and host reads, plus conditional creation of `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01` after absence, ancestry and separation checks. The current user handoff expressly excludes a new capture deployment and publication from that approval.

Local reported that no independently trusted capture facility was established and that it ran nothing. Primary cannot inspect the current Mac session. Existing-facility identity, actual interpreter, actual Git installation and current physical paths therefore remain unestablished. The original packet's pre-approval statements are historical planning records; this amendment preserves the later user approval without treating it as approval of these additions. The machine-readable proposal is [SCOPE_AMENDMENT.json](SCOPE_AMENDMENT.json).

## 1. Two decisions and their dependencies

| Decision | Proposed authority | Completion boundary |
|---|---|---|
| **C01-A — source publication** | Publish only the 20 new source, test, manifest and review/evidence files enumerated in [PUBLICATION_PLAN.json](PUBLICATION_PLAN.json), in `night-outlook/hybridclr_demo` on `codex/assembly-shadow-r01b-h1`, from expected base `d579a8893958b0031fc63ccd99579c1b2a8e4e08`. | Record the actual committed identity and verify the additions. No existing file, other repository, branch configuration or Local result is changed by this decision. |
| **C01-B — conditional deployment** | After the authoritative reviewed source and normal Primary handoff are established, authorize one bounded deployment and verification of this release on the same approved Mac, including the additional Git administrative reads below. | Proceed to the already-approved P01 inventory only after the installation, identity, admission and selfcheck prerequisites pass. Stop at the factual Local return. |

The publication roster places four source files, four test files and `RELEASE_MANIFEST.json` under `Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/`. Its eleven new review/evidence files, including `PUBLICATION_PLAN.json` itself, are under `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_CAPTURE_SCOPE_AMENDMENT_2026-12-04/`. `existingFileChanges` is empty. Existing canonical handoff files are outside C01-A's additions roster; preparing the normal subsequent Primary handoff must accurately state the actual committed pins and applicable authority. No further acceptance gate is introduced by this proposal.

The observed remote heads are recorded in [REMOTE_STATE.json](REMOTE_STATE.json): demo `d579a8893958b0031fc63ccd99579c1b2a8e4e08`, hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de`, and il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. These are remote observations and comparison leads. They establish no physical checkout state and authorize no synchronization. Recheck the expected publication base and new-path absence before publishing; an unexpected delta requires reconciliation. The future capture-source publication commit is **unset**, not the existing demo base.

## 2. Exact proposed release

The facility is **D5B P01 Capture 1.0.0**, amendment `D5B-P01-CAPTURE-C01`. Its sole deployment root is `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0`; its entry is `p01_capture_v1.py` directly beneath that root.

`RELEASE_MANIFEST.json` is **1,412 bytes**, SHA-256 **`5384dd2c48fe21b97dd726312902b3ec6b9b99d169fceb72ed334696e7b72b26`**, Git blob `a3486aee72663e229afaa096a3464b5862b7ffe0`. Its four executable-source originals are:

| File | Bytes | SHA-256 |
|---|---:|---|
| `p01_capture_v1.py` | 50,431 | `efa2d4b476cfad3f7c65fb2c05fd61ea02361561c60fa22fa838509bec8f6e62` |
| `p01_capture_process.py` | 15,441 | `e651ddab5876033e61b2b605f011686acd467481ecaa6e0b2f2bfd6dad7a5683` |
| `p01_capture_fs.py` | 37,430 | `f61385a488f5ae53d09e2afcee0fecc19f079071b49be9b219d74b357bb684cb` |
| `p01_capture_selfcheck.py` | 25,790 | `78b9417467c4213bf46003386b9f9482238e3b3524ceb237e7b33b71fbbe426d` |

Source totals **129,092 bytes**; source plus manifest totals **130,504 bytes**. [VERIFICATION.json](VERIFICATION.json) binds these same originals and supplies their Git blob identities. External source provenance and approval must establish the manifest pin before deployment; the program's own matching hashes cannot authenticate their origin.

## 3. Installed-runtime admission and new writes

The proposed launcher is exactly `/usr/bin/python3 -I -S -B`, with cwd `/`, closed stdin, and replacement environment `PATH=/usr/bin:/bin:/usr/sbin:/sbin`, `LANG=C`, `LC_ALL=C`. Supported admission is an already installed CPython **3.9–3.14** on `darwin`/`arm64`. Its existence and suitability have not been observed on this Mac. There is no installation, upgrade, interpreter replacement, user-PATH search or fallback.

Before trusting the package, Local must establish the installed launcher/interpreter/standard-library provenance independently and inspect the relevant actual path chains, ownership and permissions. The proposed deployment check observes version, `sys.executable`, resolved interpreter identity/hash, `sys.base_prefix`, standard-library root, loaded-module origins and launcher identity/hash. It also selects Git using exactly `shutil.which("git", path=os.defpath)` and records the actual result and selection path. A developer-tool installation or first-launch requirement is a stop condition.

The externally pinned `LOCAL_ADMISSION.json` binds the observed Python fields and Git path/hash/selection path, references the existing P01 decision and new deployment decision, and binds `APPROVED_SCOPE.txt`. Textual provenance references remain declarations; the program does not authenticate an operator, institution, clock or installation. Local must make the independent trust assessment before those references are admitted. [SCOPE_AMENDMENT.json](SCOPE_AMENDMENT.json) and [C01_DEPLOYMENT.md](C01_DEPLOYMENT.md) define this conditional procedure.

| Write area | Exact allowance and ceiling |
|---|---|
| Deployment root | Fresh 0700 directory under its existing verified parent; the four pinned source files, manifest, `LOCAL_ADMISSION.json` and `APPROVED_SCOPE.txt`, with 0600 regular files. Installation/admission files total at most **2 MiB / 2,097,152 bytes**. Admission and approval text are individually capped at 65,536 and 32,768 bytes. |
| `verification` beneath deployment | Fresh fixture subtree, independently capped at **4 MiB / 4,194,304 bytes**. The fixed reservation is **525,500 bytes**: 1,196 fixture-file bytes, 16 symlink-target bytes and a 524,288-byte report allowance. |
| Existing approved P01 sink | Fresh 0700 directory, flat exclusively created regular evidence files, **32 MiB / 33,554,432 bytes total**, including indexes and metadata. Ordinary original streams are additionally capped at **28 MiB / 29,360,128 bytes**. |

The exact fixture entries are in [FIXTURE_ROSTER.json](FIXTURE_ROSTER.json): eight fixed Python fixtures, two small data files, `nofollow-link` targeting `read_fixture.bin`, and `results/selfcheck_report.json`. The budget-refusal fixture must remain absent on successful verification. Fixture children use the admitted observed interpreter with `-I -S -B`, closed stdin, cwd `/` and their fixed replacement environment; they invoke no Mac inventory tool.

Before deployment, validate the existing named parent and ancestors, leaf absence without following it, and separation from the source/history, receipt, runner and inventory locations. Existing or ambiguous deployment/verification objects stop this attempt. Create no missing parent, adopt no existing result, overwrite nothing and select no alternative suffix. Preserve partial files and failed fixtures for read-only reconciliation. The verification subtree is the expressly permitted nested-write exception; the P01 evidence sink stays flat.

## 4. Added Git administrative reads

These new reads make the startup assumptions explicit. They apply only to the four source roots beneath `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/`—`hybridclr_demo`, `hybridclr`, `hybridclr_unity`, `il2cpp_plus`—and historical Original-S at `/Users/ah/GitHub/hybridclr/r03-local-validation/OriginalS-20261026-fc55-oneuse`. They do not turn other histories, the workspace, a receipt directory or the future runner into repositories.

| Direct administrative input | Maximum per read |
|---|---:|
| Root `.git`, when it is a regular pointer file | 4,096 bytes |
| Optional `<gitDir>/commondir` | 4,096 bytes |
| `<gitDir>/gitdir`, required backlink for a pointer-based worktree | 4,096 bytes |
| `<gitDir>/HEAD` | 4,096 bytes |
| `<commonDir>/config` and optional `<gitDir>/config.worktree` | 262,144 bytes each |

A directory `.git` supplies `gitDir` directly. Otherwise accept a single bounded `gitdir: ` pointer, resolve an absolute target or a relative target against the owning root, and normalize it. Resolve `commondir` against `gitDir` when present; otherwise use `gitDir`. Both referents must remain strict descendants of `/Users/ah/GitHub/hybridclr`, exist as directories, and pass no-follow ancestry/descriptor checks. A linked-worktree backlink must normalize to the exact owning root's `.git`. Symlinked components, unsupported objects and ambiguous reads reject admission.

The direct file reader requires regular files with one hard link and checks byte limits and observed stability, using 64 KiB blocks and a 120-second between-read deadline. HEAD must match the admitted bounded text shape. Configuration must pass the conservative UTF-8 syntax subset: NUL, backslash, carriage return and unsupported syntax reject; `include`, `includeif`, `extensions`, `filter` and `url` sections reject; worktree redirection, bare/ambiguous configuration and partial-clone declarations reject. At least one configuration original must be available. These checks repeat before and after each fixed Git query, retaining only digests, byte counts and admitted path/identity projections—not complete configuration originals. See `admit_repository` and `_simple_git_config` in the manifest-bound driver, and [SCOPE_AMENDMENT.json](SCOPE_AMENDMENT.json).

The original P01 Git command allowlist, prefix and replacement environment remain fixed. In particular, `--no-includes` on configuration queries is not presented as general startup isolation. This admission does **not** confine every read Git may perform: objects, refs and alternate object locations still depend on the independently admitted Git installation and operating system. It proves neither complete configuration qualification nor continuous immutability. No recursive checkout/history scan or unrestricted configuration dump is added.

## 5. Capture, retention and completion

The original protocol's named location/ancestor reads, six B1 child-pair comparisons, before/after sampling and fixed eight host queries remain the inventory. Git commands have a **30-second** command deadline; host commands have **45 seconds**. Each stdout/stderr stream is capped in flight at **1 MiB**, with a separate shared cleanup-wait allowance of **five seconds**. Cleanup targets the query's owned process group and records direct-child reaping, pipe closure and uncertainty; it does not claim verified descendant extinction. A stalled kernel call or unavailable scheduling cannot be preempted by these Python deadlines.

Executable hashes require canonical regular executable files, one hard link, nonzero size at most **4 GiB**, 64 KiB reads and a **120-second between-read deadline**. Unity and clang are not launched. Sequential identity checks do not establish continuous custody, namespace exclusion or filename-equivalence rules. These limits preserve the fixed protocol's trust in installed tools and the OS.

For each `ioreg` sample, both raw streams remain in private bounded memory. Retain only permitted stream metadata and one valid selected UUID after complete success, exactly one key occurrence and one matching field. Duplicate, malformed, missing, truncated or failed samples cannot supply a selected UUID. Never retain raw/base64 `ioreg` streams in files or a transcript. Other acquired originals retain their hashes and capture scope; a failed launch produces no invented empty original. Credential-bearing origin URLs remain private while repository equivalence is projected safely.

The final archive includes the eight named P01 records and only needed `STREAM-...` files. Unsafe sink creation returns sanitized completed-stage/capture facts through the authorized Local channel; original streams are not redirected elsewhere. Late failures and interruptions retain truthful attempted/completed and cleanup facts, and preserve created objects. Missing parents remain distinct from candidate absence; a candidate symlink is a collision and can prevent separation. Expected outcomes remain `PreliminaryInventoryRecorded_NoProductionQualification` or `PartialOrBlockedPreliminaryInventory`.

## 6. Evidence and proposed approval wording

[VERIFICATION.json](VERIFICATION.json) records **76 passing methods**: 21 driver, 27 filesystem, 16 process and 12 selfcheck. Execution was Linux x86_64 with **Python 3.12.16** only. Eight Python 3.9 syntax checks passed; those checks are not runtime coverage for Python 3.9–3.14. [INTERNAL_REVIEW.md](INTERNAL_REVIEW.md) records collaborating-agent source review with no remaining blocking defect in the reviewed paths. Neither record establishes Mac capability or formal project independent acceptance.

Suggested separate decisions, to be adopted only by the user:

> **C01-A:** I approve source-only publication of the exact new-file roster in `PUBLICATION_PLAN.json` to the named demo branch from the stated base. This decision authorizes no existing-file changes, Mac deployment or Local-result publication.

> **C01-B:** After the authoritative reviewed source and normal Primary handoff are established, I approve the specified one-time deployment, runtime/Git admission checks, confined fixture verification and added bounded administrative reads on the same approved Local Mac session. If every prerequisite passes, Local may continue the already-approved P01 inventory and return its facts. This decision authorizes no installation, fallback, retry, cleanup, checkout repair or Local-result publication.

The decisions can be made together while remaining separately scoped. Actual deployed/runtime identities must still be observed. Local-report publication remains a later evidence-only decision. `WEB_TO_LOCAL` remains `CLOSED_NO_LOCAL_EXECUTION` in the current canonical record; D5B execution and D5 Local validation remain unauthorized. Production admission stays pending; R03/H2/human-review acceptance remain false, and native/Unity/Player work remains unperformed with all 18 real Player cells retaining `NoCoverage`.
