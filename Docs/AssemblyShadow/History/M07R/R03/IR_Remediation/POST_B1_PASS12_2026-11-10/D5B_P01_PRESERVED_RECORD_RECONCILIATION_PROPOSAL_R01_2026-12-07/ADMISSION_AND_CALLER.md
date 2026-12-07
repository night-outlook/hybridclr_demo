# Proposed runtime admission and caller contract

## 1. Identity and present disposition

| Item | Value |
| --- | --- |
| Request | `D5B-P01-PRESERVED-RECORD-RECONCILIATION-PROPOSAL-R01` |
| Reviewed reader source P | `a9e0901e4675157a6bb5e19668aff215a9b8f31b` |
| R05 source-only pass / proposal base | `b03c3bad8f87c864298b6593f036578da3ed36e7` |
| Reader version / request | `1.0.3` / `D5B-P01-RECONCILIATION-READER-R05` |
| This document | Source-only proposal; admission and caller facts remain unestablished |
| Current Local assignment | None: no process, file read, file write, signal, probe, or retry |

The unchanged R05 source pass stands. The next checkpoint is completed private readiness evidence and a concrete Local scope decision for the exact proposed invocation. This document does not create another mandatory whole-source review round, approve an executable admission, or authorize a Local invocation. A new or missing runtime admission method or caller implementation requires its own bounded review before use.

The existing release, admission, approval, verification, and archive objects retain their identities and evidentiary limits. The prior capture admission and archived runtime declarations remain historical evidence; they do not independently admit the new reader process. R05 section 7 expressly leaves installed-runtime/stdlib provenance, actual prior-anchor origin, complete invocation capture, actual Mac archive contents, and physical filesystem qualification unestablished. [S5]

The following state remains unchanged:

| Gate | Retained state |
| --- | --- |
| Production | `CLOSED_NO_LOCAL_EXECUTION` |
| `D5BLocalExecution` / `D5LocalValidation` | `NotAuthorized` |
| `approvedEnvelopeGitBlob` | `null` |
| `independentlyReviewedExecutableAdmission` | `Pending` |
| `R03Accepted` / `H2Passed` / `ReadyForHumanReviewGate` | `false` |
| Native / Unity / Player | `NotRun` |
| 18 real Player cells | `NoCoverage` |

## 2. Independently evidenced runtime admission

Before a later scope decision can admit the one-shot process, a private readiness record must identify the existing independent evidence for the exact installed chain below. Every required binding must be established; a declaration of a path, a version string, or agreement between archived records does not supply that independent evidence.

| Required evidence | Binding required for this invocation |
| --- | --- |
| Launcher and resolution chain | The exact reviewed launcher, each resolution or dispatch step, the actual interpreter image, authenticated installation provenance, and current identities/pins sufficient to bind the selected objects to that evidence. |
| Interpreter | Exact installed CPython version within 3.9 through 3.14, actual interpreter identity, and compatibility with the reviewed startup flags and required APIs. The accepted source range does not establish a tested runtime matrix. |
| Startup and stdlib | The installation's startup code, import machinery, standard-library roots and search locations, and an authenticated finite inventory covering the startup/import dependency closure and provider-approved module-resolution forms. |
| Native dependencies | Native extension modules and relevant native loader dependencies used by that startup/import closure, with their installation provenance and current binding. |
| Required capabilities | The filesystem, descriptor, clock, stdin, decoding, JSON, and digest capabilities used by this exact reader and transport. |
| Custody and applicability | Evidence that the admitted installation is the one selected for the proposed launch, with no unresolved installation change or dependency substitution. Record the evidence's observation limits. |

An existing independent record may be reused only when it proves the same installation and its current binding to this invocation. Missing dependency evidence, an unresolved launcher-to-interpreter transition, missing current binding, or an unsuitable caller returns blocked readiness. This proposal assigns no new admission commands. In particular, it does not use an unadmitted Python process to print its version, enumerate its modules, validate its own installation, or produce the evidence that would admit that process.

The exact source checks `sys.platform == "darwin"`, CPython with `(3, 9) <= version < (3, 15)`, isolated/no-site/no-bytecode state, matching positive real/effective UID, working directory `/`, and the sole application argument `--anchors-stdin`. The code name `ReaderRequiresAdmittedMacRuntime` is raised by a platform check; that check does not consult an independent admission record. The replacement environment and installed interpreter/import identities require caller and provenance evidence. [S4: `rc_runtime_preflight`]

The launch imports `sys` before its guarded transport body, then imports `base64`, `hashlib`, `json`, and `zlib` before checking the packed source. The standalone also directly imports `math`, `os`, `re`, `stat`, `time`, `errno`, and `select`. Startup imports and transitive Python/native dependencies must be covered by the admitted installation; this direct list is not the full closure. The evidence must account for provider-approved source, bytecode, archive-based, frozen/built-in, and native module resolution as applicable to that installation, including the selected bytes or authenticated containing image/archive and the search/selection rules. An unexplained resolution form blocks readiness. The `-I`/`-S`/`-B` flags do not authenticate those objects or make a source-only module inventory sufficient. Authentication of the packed source depends on already executing components. [S1: `argv[5]`; S3: imports; S2: filesystem import and `rc_read_anchor_stdin`]

The required filesystem capability predicates include POSIX operation, `O_DIRECTORY`, `O_NOFOLLOW`, `O_NONBLOCK`, directory-relative `os.open`/`os.stat`, and no-follow `os.stat`. The implementation also depends on descriptor reads/closes, `select`, a finite monotonic clock, SHA-256 and Git-blob SHA-1 calculation, and the reviewed base85/zlib/JSON behavior. Capability predicates and discrete identity observations do not establish physical filesystem qualification or continuous custody. [S2: `fs_CAPABLE`, `FileSetReader`, `pin_bytes`; S1: source transport]

The capture-identity projector explicitly retains `installationProvenanceAuthenticatedByTool=false`, independent installation and current OS provenance as `NotEstablished`, and provenance references as `RecordedDeclarationsOnly`. Historical runtime shape/admission agreement cannot replace new-process admission. [S2: `id_runtime`, `id_admission`, `id_project_identity`, `project_identity`]

## 3. Exact launch to be bound by the future decision

The caller must use the unchanged `LAUNCH_SPEC.json` argv vector directly. Its reviewed interface must demonstrate exact byte-for-byte transport of the 51,953-byte code argument, including its literal newlines and punctuation, without truncation, shell quoting, added escapes, or re-encoding changes. No shell, additional wrapper, alternative interpreter, added startup flag, rewritten source argument, or helper process is included. The existing admitted caller must supply supervision without adding another process to this scope. This document prescribes no shell command.

| Launch property | Proposed exact requirement |
| --- | --- |
| Executable and arguments | `/usr/bin/python3`, `-I`, `-S`, `-B`, `-c`, the complete literal reviewed source-transport argument, `--anchors-stdin`, in that order. |
| Working directory | `/`. |
| Replacement environment | Exactly three entries: `LANG=C`, `LC_ALL=C`, `PATH=/usr/bin:/bin:/usr/sbin:/sbin`. No inherited environment entries. |
| Stdin | Exact independently sourced prior-anchor JSON bytes, UTF-8, at most 4,096 bytes, delivered once and followed by EOF. The reader's overflow read ceiling is 4,097 bytes. |
| Process budget | Sole new Python process; no child/helper process, capture replay, selfcheck execution, repository synchronization, deployment change, or network action. |
| Process ownership | A proven owned private session/process group and a retained direct-child handle established by the existing reviewed caller. No inferred ownership or signalling of an unowned PID/group. |

The CLI accepts no root, UID, selected-record, or limit override. Internal test seams do not become Local launch options. The fixed archive/record selection remains part of the unchanged reader source. [S1; S4: `rc_reconcile_records`, `rc_runtime_preflight`]

| Reviewed byte identity | Value |
| --- | --- |
| Standalone bytes | `156028` |
| Standalone SHA-256 | `921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8` |
| Standalone Git blob | `fd28e4eacd3aa8548786c9594b7b34e2bb729265` |
| Launch-spec SHA-256 | `fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076` |
| Literal transport argument bytes | `51953` |
| Transport argument / decoded-source upper bounds | `65536` / `262144` bytes |

The transport checks the exact decoded length/SHA-256 and a complete single compressed stream before compilation. Archive and anchor data are not executable source. The source's `applicationWrites=0` describes application writes; process startup, interpreter/import reads, and possible filesystem access-time effects remain relevant. No whole-OS no-effects assertion is made. [S1: `source`, `sourceDelivery`, `effects`; S2: `fs_fingerprint`]

## 4. Existing caller identity and finite supervision

Readiness must name a concrete existing caller, its reviewed identity/version/pin, and the reviewed contract implementing every requirement below. Caller capability is not established by this document. An absent caller contract or a need to implement/modify one returns blocked readiness and requires its own bounded review. No caller code or executable wrapper is supplied here.

The following limits are proposed caller requirements. They are additional to the reader's existing internal deadlines and become operative only after a later concrete scope decision.

| Boundary | Proposed requirement |
| --- | --- |
| Total attempt deadline | 300 seconds on an admitted monotonic clock, starting immediately before process creation and including startup, stdin delivery/closure, reading, stdout/stderr drain, final EOF observations, and direct-child reap. |
| Invalid-attempt latch | Timeout, overflow, any interruption, capture failure, uncertain ownership, or uncertain cleanup permanently invalidates the attempt. A later complete JSON object or normal-looking exit cannot clear the latch. |
| Cleanup allowance | At most 10 additional seconds after an invalidating event: a TERM phase of at most 5 seconds, followed, if needed, by KILL plus reap and final drain within at most 5 seconds. |
| Ownership during cleanup | Use only the caller's established owned leader/group. An unavailable or uncertain handle is recorded as unresolved; it authorizes no broad process search or inferred signal target. |
| Completion | Both stream EOFs, the actual direct-child termination result, and caller-owned pipe closure/reap are evidenced before admission. |
| Retry | None. No automatic retry after any outcome, including timeout, refusal, or lost caller output. |

The source's anchor wait is 120 seconds after startup/imports; its archive deadline is a separate 120 seconds beginning at `FileSetReader` construction. Checks occur between operations and reads. Startup, blocking syscalls, output delivery, and close attempts require external supervision. These numbers do not promise hard kernel preemption. The finite caller cleanup interval limits its attempts and waiting; it cannot turn a blocked or unobserved termination into proven cleanup. Any unresolved state is returned as such with the attempt invalid. [S1: `limits`; S4: `rc_read_anchor_stdin`; S2: `FileSetReader._call`, `_open`, `read`, `close`, `__exit__`]

The reader attempts every owned descriptor close once and defers interruption until the remaining close attempts have been made. An exceptional close is uncertain and its descriptor number is not retried. During an earlier refusal, close failures may be suppressed to retain the original reader error. A reader packet consequently does not establish caller cleanup. No descendant-extinction or continuous process-custody claim is derived from reap, pipe EOF, a process-group action, or the source's declared child-process count. [S2: `FileSetReader._abort`, `close`, `__exit__`; `id_project_identity`]

## 5. Complete separate stream capture

The existing caller must drain stdout and stderr separately and concurrently from launch to both EOFs, within the total/cleanup bounds. It must preserve the raw byte sequences and the actual wait result. Line conversion, merged streams, terminal display excerpts, shell status translation, and a digest of only a retained prefix do not establish complete invocation capture.

| Channel | Proposed limit and admission rule |
| --- | --- |
| Stdout | At most 32,768 bytes for an admissible record; acquire at most one additional byte to detect overflow. Byte 32,769 invalidates the attempt. |
| Stderr | Private diagnostic retention of at most 4,096 bytes plus one overflow-probe byte. Any stderr byte refuses invocation-result admission, even below the cap. |
| Stdin | At most 4,096 approved bytes, complete delivery and EOF evidenced. Failed/partial delivery or uncertain closure invalidates the attempt. |
| Stream completeness | Require both EOFs, no read failure, no truncation/overflow, and byte counts/digests covering the complete captured streams. |
| Raw termination | Retain the direct wait outcome, distinguishing numeric exit from signal termination. Do not normalize signal termination into an ordinary numeric reader exit. |

Upon an invalidating stream event, bounded concurrent draining may continue during cleanup. Any retained prefix remains explicitly incomplete; no complete-stream digest or accepted result is inferred. Raw streams stay separately in the existing admitted caller's private capture/transport. This scope provides no Mac-file spool, and raw stderr is never public output. Missing private capture capability blocks readiness rather than authorizing a new spool or capture helper.

For a valid protocol packet, stdout contains exactly one complete ASCII JSON object ending in LF, with no additional record or trailing material, the expected schema/version/request identity, source-consistent fields, and its matching numeric exit. Ordinary reader packets use compact sorted ASCII JSON. Transport fallback packets contain whitespace; their validity must follow their exact reviewed format rather than a universal compact-serialization requirement. [S3: `canonical_json`; S1: source-failure constants; S4: `main`]

## 6. Exit and result admission

The following mappings describe source behavior. Complete failure packets preserve a refusal; they do not establish successful reconciliation. A caller-invalidated attempt has no admitted invocation result regardless of the packet it retained.

| Numeric exit | Complete source-defined packet | Proposed interpretation |
| --- | --- | --- |
| `0` | `VerifiedSelectedRecords` / `Complete` | Generic code branch exists, but this exact R05 normal path cannot reach it. Treat an observed tuple as unexplained and stop. |
| `2` | `VerifiedSelectedRecords` / `Partial` | Expected verified selected-record outcome for unchanged R05, only with complete matching capture and all gaps retained. |
| `3` | `NotEstablished` / `StoppedRecordDiscrepancy` | Reader refusal or `ReaderUnexpectedFailure`; source transport may instead emit `ReaderSourceTransportInvalid`. |
| `4` | `NotEstablished` / `Unavailable` | Reader mapping is limited to `AnchorInputRequired` and `ReaderRequiresAdmittedMacRuntime`. |
| `130` | `NotEstablished` / `Unavailable` / `ReaderInterrupted`, or transport `NotEstablished` / `StoppedRecordDiscrepancy` / `ReaderSourceTransportInterrupted` | Interruption evidence only; the attempt is invalid. Other interruption timing may leave no record, a prefix, or a previously complete object. |
| `74` | No result packet is guaranteed. | Output/terminal-boundary failure. Preserve diagnostics and refuse result admission. |

`id_project_identity` unconditionally adds `WholeR04WrapperDigestNotRecorded`. `rc_reconcile_records` combines that gap and selects `Partial`; `main` consequently returns 2. The whole-wrapper gap must remain explicit. A `Complete`/0 requirement would misstate the unchanged release. [S2: `id_project_identity`; S4: `rc_reconcile_records`, `main`]

The bootstrap's permitted exact integer statuses are 0, 2, 3, 4, 74, and 130. Interpreter startup/finalization and OS termination remain outside that numeric sanitation boundary; the actual wait outcome governs. Anchor/archive deadline errors map to ordinary exit-3 discrepancies. [S1: `_source_status`, terminal boundary within `argv[5]`; S4: `main`]

Both output paths latch before their first write attempt. A late failure can leave a complete earlier object with a changed exit, but it must not append a second object. An empty stream, prefix, missing exit, nonempty stderr, additional record, signal termination, or exit/result mismatch refuses invocation admission. The source's no-second-record defense does not repair those outcomes. [S1: `_source_failure`; S4: `RC_OUTPUT_STARTED`, `main`; S5: section 7]

## 7. Separate bounded caller receipt

The proposed caller receipt is separate private evidence, separate from both raw streams, and at most 8,192 ASCII bytes (8 KiB). It is never appended to reader stdout. The reader's stdout bound remains 32,768 bytes (32 KiB), with its existing maximum of one record. The receipt contains bounded metadata and fixed reason codes, never raw stderr, exception text, raw anchors, or the 51,953-byte source argument. The exact launch is identified by its admitted specification and digest.

| Receipt field group | Required evidence |
| --- | --- |
| Identity | Proposal request, reader version/request, reviewed source/launch pins, admitted caller identity, runtime-admission reference, and later concrete scope-decision reference. |
| Actual invocation binding | Exact argv-vector match and digest, code-argument byte count/digest and exact-transport evidence, exact replacement-environment/cwd match, approved stdin byte count/digest, input-completion/EOF state, and owned process/session/group binding. |
| Capture | Separate stdout/stderr counts and digests, EOF states, complete/truncated/overflow flags, and bounded private raw-stream references. |
| Termination and time | Actual wait outcome with exit/signal distinction, finite monotonic duration, timeout/interruption state, and the permanently invalid flag. |
| Cleanup | TERM/KILL actions if any, their bounded outcomes, direct-child reap, pipe closures, and any ownership/cleanup uncertainty. |
| Decision | Source-consistent packet tuple or a fixed refusal reason, with retained closed production/Local gate state. |

A complete receipt cannot substitute for missing raw-stream completeness or missing independent runtime/caller evidence. If the receipt cannot fit its bound without omitting mandatory evidence, readiness/attempt admission stops; it is not silently truncated. No public report reproduces private stderr or expands a historical declaration into current provenance.

## 8. Readiness return and stopping point

The next checkpoint requires a finite set of private records: exact unchanged release/launch binding; independently authenticated current runtime/import/native dependency admission; the actual independently sourced prior-anchor bytes and origin evidence; the concrete existing reviewed caller contract; and a concrete Local scope decision covering this single launch, private capture, supervision, and result limits. Existing records may satisfy those requirements only with their exact applicability and current binding established.

Any missing or contradictory item returns blocked readiness with the item identified. It assigns no command, probe, replacement runtime, new caller, capture replay, configuration repair, Xcode action, or retry. A newly needed admission method/caller implementation receives its own bounded review; the unchanged R05 source-only pass remains intact.

No admission/caller readiness fact is established here. No Local invocation, Local file/process operation, or Local handoff is currently assigned. Stop after this proposal documentation and its readiness/decision checklist. Even a later fully captured `VerifiedSelectedRecords` / `Partial` / 2 remains selected preserved-record reconciliation evidence; its output retains closed production gates, false acceptance/review flags, no fresh all-original verification, and no promotion of historical observations to current qualification. [S4: `rc_reconcile_records`; S5: section 7]

## Source references

- **[S1]** `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/LAUNCH_SPEC.json`: exact `argv`, embedded source transport and terminal handlers, `environment`, `cwd`, `effects`, `limits`, `output`, `source`, `sourceDelivery`, `stdin`, and source-review-only status.
- **[S2]** `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/p01_reconcile_v1.py`: `fs_CAPABLE`; `fs_fingerprint`; `FileSetReader` construction, deadline, read, close and context-exit methods; `id_runtime`; `id_admission`; `id_project_identity`; `project_identity`; standalone imports and entry point.
- **[S3]** `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/parts/common.py`: imports, `pin_bytes`, and `canonical_json`.
- **[S4]** `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/parts/entry.py`: `validate_anchors`; `rc_reconcile_records`; `rc_read_anchor_stdin`; `rc_runtime_preflight`; `rc_public_failure`; `RC_OUTPUT_STARTED`; and `main`.
- **[S5]** `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RECONCILIATION_READER_R05_INDEPENDENT_REVIEW_2026-12-07/INDEPENDENT_REVIEW.md`, section 7, “Remaining assumptions and stopping point.”
