# C01-R02 internal implementation review

Scope: the new inline resume source and its focused tests, the immutable Capture 1.0.1 interface, launch-boundary research, command records and existing-deployment continuation. This is Primary source review, not an independent executable-admission or Mac acceptance verdict.

## Findings and disposition

- The failed original exact-environment gate omitted the differing entry and tested a later boundary than `env -i` supplied. The inline source adds bounded key metadata, a narrow possible CF-extra rule, same-process exact replacement, and unchanged-driver execution. Unknown differences remain blockers.
- Parent replacement cannot prove child behavior. Read-only metadata probe and the unchanged original environment fixture must both pass before admission writes. The run path retains its original full selfcheck. Documentation explicitly records the separate procedural gate and the lack of continuous custody.
- Independent code review found decimal leading-zero ambiguity against Apple's base-zero number parsing. The final parser rejects ambiguous decimal forms for all three components and preserves uint32/current-UID checks. Focused regressions cover UID, script and region cases.
- Independent code review found that contradictory cleanup signals could pass a shape-only validator. The final completion gate requires normal successful cleanup for exit 0 and the unchanged process helper's completed nonzero cleanup shape for an exit-17 diagnostic. Failed/interrupted/unavailable signal states cannot become successful completion through an empty error list. Focused regressions cover both cases.
- Deployment input reads retain canonical no-follow ancestor descriptors, file/named identities, owner/mode/single-link/size/pin checks, exact five/seven rosters, bounded reads and read-only flags. Physical separation remains an independently required Local check; the original driver retains every write-stage gate.
- No raw environment values/value hashes or child streams are emitted. The literal diagnostic child contains no inventory or write command. The unchanged process helper supplies bounded streams, deadlines and owned-resource cleanup outcomes.
- The existing release version, five deployment hashes, four original test modules, manifest and all prior documentation are preserved. No alternate interpreter, fixture modification, environment proxy, driver function override or new Mac helper file is introduced.

## Fresh verification

[VERIFICATION.json](VERIFICATION.json) and original stdout/stderr record **32 passing distinct focused methods** on Linux x86_64 / Python 3.12.16. Real source-host child execution covers the new fixed metadata probe and the unchanged environment fixture. Synthetic negatives cover parent/child differences, original-gate refusal before normalization, filesystem shape/pin/drift, malformed diagnostic records, stream/capture incompleteness, interruption, cleanup inconsistency and preserved run exits. Two separate Python 3.9 syntax parses pass; they do not constitute a cross-version runtime matrix.

All nine retained capture source/test/manifest inputs were compared byte-for-byte before and after the fresh focused run. The earlier **92-method** Capture 1.0.1 evidence is reused at its exact source identity and was not rerun for this correction. Counts exclude subtest rows and child process counts. No Mac launch, signature verification, deployment write, admission, full Mac selfcheck, P01 inventory or Local result publication occurred in Primary.

New inline source pin: 26008 bytes, SHA-256 `2eaefd8857a111133f14f1d5582d95e6c7a04a59e3e57ffc83193b307b8f6117`, Git blob `6adb0607e1ac05a6b164871899680e5e52dbbaa1`. Source publication and complete remote readback must finish before this procedure becomes an authoritative handoff. Actual Mac key diagnosis and conditional validation remain Local work.
