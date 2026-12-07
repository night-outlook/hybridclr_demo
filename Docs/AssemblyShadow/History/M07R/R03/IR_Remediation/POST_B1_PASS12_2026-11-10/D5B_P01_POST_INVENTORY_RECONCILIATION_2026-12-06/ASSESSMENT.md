# P01 preserved-record reconciliation decision

Date: 2026-12-06, America/Los_Angeles. Request: **D5B-P01-RECONCILIATION-R01**.

## Decision

**Reconcile the preserved inputs before changing the capture read policy.** Keep Capture 1.0.1 and the R04 continuation unchanged. The next Local action is the finite existing-record review in [RECONCILE_EXISTING.md](RECONCILE_EXISTING.md), with the fixed request in [EVIDENCE_REQUEST.json](EVIDENCE_REQUEST.json).

This packet records Primary's source review, decision and requested evidence projection. Its bounds are request constraints; they are not a claim that an installed reconciliation command implements them. It contains no Local validation report or newly observed Mac result. The Local return remains in the authorized Local channel pending a separate publication decision.

The request applies to the same approved Mac session with the release, admission, approval, verification and P01 evidence objects already preserved. Reconcile those preconditions with existing independent session records. If a required record or existing reader capability is missing, return the precise gap and stop. Do not recreate an earlier absent-object state.

## What the source establishes

### Inventory findings and archive completion are separate results

`Inventory.archive_files` selects `PartialOrBlockedPreliminaryInventory` whenever its findings list is nonempty. `Inventory.run` separately returns the writer's archive status; a complete archive can therefore retain a partial inventory. The CLI maps that preliminary disposition to exit 2. R04 can subsequently report the driver's nonzero result without invalidating an earlier passing verification or selfcheck. These statuses must remain separate in reconciliation.

All repository rows start with `qualifiedCleanWorktree: false`; a completed metadata row is `MetadataRecorded_NotCleanWorktreeQualification`. The recorded production flags remain closed. Neither a passing synthetic selfcheck nor a complete archive establishes clean worktrees, production qualification or Player coverage.

Source: [driver](https://github.com/night-outlook/hybridclr_demo/blob/6fd50a677df0eccc6dc705d69458c4d42756e62e/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_v1.py), `Inventory.collect_git`, `archive_files`, `run`, `main`; [R04](https://github.com/night-outlook/hybridclr_demo/blob/6fd50a677df0eccc6dc705d69458c4d42756e62e/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/p01_resume_r04.py), run orchestration.

### Receipt-parent discovery must retain its limitation

`location_sample` records `ParentUnavailable_CandidateAbsenceNotEstablished` when the receipt parent is unavailable as a directory. Candidate lookup and capacity are then unavailable. This is an input-state finding; it is not permission to create the parent or a proof of candidate absence. Before/after role states and candidate dispositions are available in `LOCATION_OBSERVATIONS.json`.

### Git admission and source alignment require different decisions

`_simple_git_config` raises `GitConfigUnsupportedSection` at a recognized section header normalized to one of `include`, `includeif`, `extensions`, `filter` or `url`. The refusal occurs before the header's keys and values are evaluated. The code does not name the offending category in that error or establish whether its settings were active.

`admit_repository` checks the common-directory `config` and a present Git-directory `config.worktree`. It checks the latter even without first establishing that `extensions.worktreeConfig` activates it. Admission executes no Git. It runs initially and before and after each query. A generic refusal therefore does not establish that the first admission failed; use the repository row, admission-projection presence and global command records to reconstruct what was reached.

The row's `failure.stage` copies the last collector stage. Admission does not set a fresh stage, so an initial refusal may inherit a preceding location or repository stage. The row's fixed repository role identifies the affected repository; do not treat that stage string alone as exact admission timing.

Raw administrative config files are not archived. Successful admission retains a path, byte count, SHA-256 and parsed-key count. If admission raises before returning, the failing file's projection is not retained. A later fresh config read would be a later observation, not a reconstruction of P01-time bytes without an independent prior anchor. The generic wording in `SUMMARY.md` does not override this actual retention behavior.

Successful Git queries retain actual `head`, `tree`, `branch` and `sourceRef`. The collector compares head, source ref and branch independently. Recover those existing values before deciding the intended source tuple. Preserve both actual and expected identities; do not replace comparison pins with observed values or modify a checkout to force agreement.

The unchanged comparison tuple is:

| Role | P01 comparison commit |
|---|---|
| hybridclr_demo | d579a8893958b0031fc63ccd99579c1b2a8e4e08 |
| hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a |
| hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 |
| originalS | fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b |

These are historical capture expectations, distinct from the latest documentation commit. Source: [driver](https://github.com/night-outlook/hybridclr_demo/blob/6fd50a677df0eccc6dc705d69458c4d42756e62e/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_v1.py), constants, `_simple_git_config`, `admit_repository`, `collect_git`.

Git documents common and worktree configuration as different scopes. A possible future allowance for `extensions.worktreeConfig` would require explicit precedence and query-scope analysis: the current origin and sparse queries use `git config --local --no-includes`. Removing the whole `extensions` section refusal would not perform that analysis. See [Git worktree configuration](https://git-scm.com/docs/git-worktree#_configuration_file) and [Git config](https://git-scm.com/docs/git-config).

### The host executable rule has an exact boundary

`Inventory.query` adds an attempted command record before reading the executable. Host queries use ordinary `hash_executable`; only Git selects the special system-Git reader. Ordinary `read_file` requires a regular file with exactly one hard link and checks that condition before reading bytes. An executable-before refusal can therefore occur before `run_command` is called.

The global `READ_OUTCOMES.commands` can contain an attempted query that never reaches `HOST_METADATA.commands`, because the latter append occurs only after `query` returns. Reconcile both records. A missing capture record is not, by itself, a general proof of no launch; relate the failure to the source boundary and any independent existing observation.

The current special entrypoint allowlist is exactly `python_launcher` at `/usr/bin/python3` and `system_git` at `/usr/bin/git`. It requires a positive stable link count, root ownership, a regular executable, no group/other write bits, no-follow ancestry and full opened/held/named fingerprint comparisons. It does not include `/usr/bin/xcodebuild`, `/usr/bin/xcrun`, Unity, resolved clang or a distinct interpreter. Deployment inputs and evidence remain single-link.

An xcodeVersion refusal prevents the following host stages from being reached: xcodeLicense, SDK discovery, clang discovery, second machine/boot observations and unityAfter. Initial observations alone do not establish paired identity equality. The failing ordinary reader does not archive a rejected endpoint fingerprint; an independent stat observation has its own provenance.

Apple documents `/usr/bin` wrappers that select Xcode tools. That is relevant background, not proof of the installed file's identity, link topology or provenance. Any future path-specific allowance must bind the actual named endpoint and selected tool installation independently. See [Apple TN2339](https://developer.apple.com/library/archive/technotes/tn2339/_index.html).

Source: [driver](https://github.com/night-outlook/hybridclr_demo/blob/6fd50a677df0eccc6dc705d69458c4d42756e62e/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_v1.py), `HOST_QUERIES`, `Inventory.query`, `collect_host`; [filesystem](https://github.com/night-outlook/hybridclr_demo/blob/6fd50a677df0eccc6dc705d69458c4d42756e62e/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_fs.py), `read_file`, `hash_executable`, `hash_system_entrypoint`.

## Existing-state continuation

The creation-oriented operations cannot perform this reconciliation. R04 `verify-existing` requires exactly five release entries; `run-p01` requires those five plus admission and approval. Both rosters exclude the verification directory. The original selfcheck creates its verification objects; `Inventory.run` requires an absent evidence sink. The old commands remain historical source, but they are not the next action after those objects exist.

This request recognizes an existing deployment with eight top-level entries: five release files, `LOCAL_ADMISSION.json`, `APPROVED_SCOPE.txt` and the `verification` directory. Its exact fixed paths and optional existing selfcheck report are in the request. No recursive scan is needed. The verification fixture symlink is outside the read set.

The installed release exposes no archive-reconciliation CLI. Reuse only records already available with adequate integrity/provenance, or an already established private reader that can meet the request as it stands. A new inline interpreter, source composition, import-and-call shortcut, changed roster or copied helper would be a new operation and is not assigned here.

## Decision after the bounded return

Use the returned actual source identities to determine whether the intended inputs need reconciliation. Use specific recorded refusals and remaining evidence gaps to define any later diagnostic. [FUTURE_SCOPE_DECISIONS.md](FUTURE_SCOPE_DECISIONS.md) states the evidence and implementation requirements for a future parser or named-host exception. No policy candidate is selected without those facts, and no second inventory follows automatically.

Production remains **CLOSED_NO_LOCAL_EXECUTION**. P01 and C01 approvals retain their original same-session scope; this packet does not renew a consumed creation/run sequence or authorize Local result publication.
