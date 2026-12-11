# G1 native supervisor source release R05

Request **D5B-P01-NATIVE-SUPERVISOR-G1-R05** · 2026-12-10, America/Los_Angeles.

The R04 independent return `47dff8f73d2bea29ca4de2d4547c711f52f91aa2` (tree `297c523fa5f32478aa92fcc0912e150447c73ee9`) reviewed P `4e5d17ed0f33940a6ed84bc15326a53e4e783134` and H `b82e0bacc35ce939c20b5755b4933313156b1a9a`. It closed G1-IR-02 for worker clock history and terminal cleanup denial. G1-IR-01 remains closed for orchestration at source level and N-01 remains resolved. Primary corrected G1-IR-03 and G1-IR-04. Independent adjudication is pending. The accepted design at `189af31a9da0d72fa0e212cca0ce40198101cb3a` stands. G2 remains blocked.

The source package is `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/`. Publication identity is supplied by its containing Git commit and the later evidence/handoff child; this document does not contain a self-referential commit pin. Read `SOURCE_IDENTITY.json` and `SOURCE_HOST_EVIDENCE.md` in the published review packet for exact source and evidence bindings.

## Scope and preserved state

This increment supplies one native C implementation, one selected Darwin backend, finite interfaces and source-host checks. It implements separate Observe, Qualify and Call paths. No mode automatically enters another. No generic command, backend fallback, alternate interpreter, helper parent, automatic retry, archive repair or private-anchor discovery exists.

`BindingBlocked`, adapter `Unavailable`, and `CLOSED_NO_LOCAL_EXECUTION` remain unchanged. No T-01–T-05 premise is adopted. Actual runtime admission and caller qualification remain `NotEstablished`; the reader decision remains `NotReady`. PE-02 remains independently required. All 25 actual RA/CQ rows remain open: 20 Unknown and the five unchanged-R04-recipe-specific Unsupported labels. No source-host result changes those classifications. No Mac build, installed-runtime observation, Unity/Player validation, actual R05 invocation or private-anchor read occurred. There is no Local assignment.

## R05 correction and document precedence

Read CORRECTION.md for the earliest fault, phase and final accounting, command interface, controller checks and test boundaries. It supersedes earlier timing and command descriptions where changed. R03 setup and R04 worker refusal rules remain in effect. OBSERVER.md preserves N-01 verbatim. RETAINED_DOCUMENTS.json binds the five R01 specifications. SOURCE_HOST_EVIDENCE.md and the suite and two independent probe records in H govern this release.

## Implementation map

| Source | Implemented responsibility |
| --- | --- |
| `main.c`, `driver.c` | One-shot mode selection; private request/input acquisition in orchestration; controller/worker handovers; final live decision. |
| `backend_darwin.c` | Direct-parent `fork`/safe child setup/`execve`; READY→registered process filter→GO; exact-child wait; owned group cleanup; bounded pipes. |
| `control.c` | Pure 300-second/first-fault/early-KILL deadline reducer, one submission, no late resurrection. |
| `request.c` | Portable bounded wire decoding; exact request and observation body pins; explicit external evidence references. |
| `observer.c` | Finite expected roster, no-follow held/named comparisons, required absences and selection/role/dependency checks; no runtime authentication. |
| `private_io.c` | Private FIFO acquisition, bounded self-image comparison and separate observation-result storage; final path checks and explicit unresolved close state. |
| `store.c` | Durable pre-creation scope consumption; six fixed files; bounded raw retention; evidence-only conditional receipts; no reload acceptance or retry. |
| `launch.c`, `r05_literal.inc` | Unchanged 51,953-byte R05 literal; exact seven args, replacement environment and cwd; input binding. |
| `json.c`, `packet.c` | Bounded strict JSON and selected-result envelope classification against actual wait; source refusal vocabulary/exit pairing. |
| `fixture.c` | Twelve finite named native synthetic subjects; literal carried as inert data; distinct invocation identity and result meaning. |
| `hash.c` | Fixed-state SHA-256, tested against known vectors. |

The production Makefile names every translation unit explicitly. Test mains, fake clocks and declaration-only headers are excluded. All buffers have fixed capacities; there is no heap allocation in project production code. Native libraries, thread stacks, loader work, filesystem allocation and kernel resources still require the later exact build/effects package.

## Controller, workers and descriptor ownership

After bootstrap, the main thread is the timing controller. It uses initialized clock reads, lock-free atomics, fixed arithmetic and short sleeps. It performs no filesystem operation, JSON parse, storage submission, wait, process creation, mutex acquisition or thread join. Request decoding, observation, digesting, snapshot construction, storage submissions and cutoff tightening run in one orchestration worker. A storage worker owns Qualify/Call filesystem retention; Observe result persistence stays in orchestration. A fourth thread owns creation, stream I/O, signal decisions and exact-child wait for Qualify/Call. Observe has no process worker and creates no child.

Clock initialization, signal installation, initial thread creation and initial process loading precede the internal setup clock. Workers wait for the boot handover before request or filesystem effects. These bootstrap operations and final `_Exit` are explicit native platform/bootstrap dependencies; the internal controller does not claim to time its own loader or cancel the kernel. Dynamic binding, atfork handlers, scheduling, signal delivery and the no-other-FD-owner assumption must be established for the actual build. Native initialization is not hidden inside a source-host success claim.

Orchestration alone is the store command producer. Main may only latch fault/cancellation. After durable prepare the storage worker is idle with parent, attempt directory and all six files held. Backend initialization creates its pipes and kqueue, then audits the bounded own-FD roster. No other thread opens, duplicates, closes or reuses descriptors until backend completion. Finalization starts only after acquire-observing backend `done`; worker-owned buffers and counters are not read while it is pending. The exact build must also satisfy this policy in its runtime/atfork path.

The caller checks the setup clock before and after the synchronous, clock-free initializer, including on errors. Until successful thread creation, setup owns the result and all acquired descriptor slots, including partial setup on failure. With a permanent fault and no worker, only `g1_backend_abort_setup` can claim this cleanup; each close is checked before and after by orchestration. A successful thread creation transfers exclusive result ownership even if the launch guard fails. No pre-start failure publishes start or creates a new cleanup budget.

The child uses the selected safe pre-exec path, creates its session/group, fixes descriptors/cwd/signals, sends READY and waits for GO. Parent registers `NOTE_EXEC | NOTE_EXIT` before GO; private input additionally requires observed exec, setup success, control EOF, no observed exit and no first fault. EOF alone does not prove exec. Native exec transition is not Python admission or reader completion. See `BACKEND.md` for source-based ownership reasoning and API dependencies.

Only the backend worker signals and waits. It never reaps before permanently ending all future signal decisions. The unreaped direct child, native session setup, sole wait ownership and default SIGCHLD policy provide the selected ownership model. After reap there is no group signal, process search or numeric-ID reattachment. An uncertain or pending creation remains invalid and unresolved, with no later retry authority.

## Clocks and first fault

Setup is at most 120 seconds and may be tightened by the exact request. The attempt starts immediately before the sole creation submission and lasts at most 300 seconds, including creation, startup, input, both EOFs, reap and all final persistence. A timestamp observed after the setup/attempt limit is clamped to that original limit before entering cleanup. Clock rollback, zero/invalid conversion and overflow refuse a usable decision. A late observation cannot obtain fresh cleanup time.

Orchestration completion/evidence timestamps use a shared checked sampling discipline: validate the value and monotone watermark, advance that watermark for every valid sample, enforce the original active cutoff, and preserve permanent faults. Snapshot construction reuses its initial checked sample; a new terminal fault invalidates the snapshot. Cleanup permission is separate from clean-completion eligibility. Source regression clocks model received samples; no actual Darwin clock regression is claimed.

After transfer, the claimed worker checks its own observations against its last valid sample and the armed start at first use. Worker clock anomalies, observed cleanup expiry, STOP or an exhausted operation budget stop further submissions by that worker. A timeout alone permits only the remaining cleanup period. Completed actions with invalid timing retain their known dispositions and have no usable completion time. A faulted or unresolved outcome cannot become clean.

The first published backend diagnostic is permanent. Both phases use the earliest applicable original fault time. Cleanup lasts at most five seconds TERM, then five seconds KILL/reap/final drain; early KILL ends at `min(tau + 10 seconds, kappa + 5 seconds)`. Store and process workers share that same deadline. A blocked operation may outlive the responsive controller's decision. Pending work is not joined, is not relabelled complete, and cannot clear a fault. No hard real-time, syscall cancellation, descendant extinction or guaranteed reap claim is made.

Observe uses its separately frozen total budget (at most 600 seconds) and cleanup budget (at most 30 seconds), including its separate private result. It does not consume an R05 attempt or automatically schedule one. All effects still require the later specific scope.

## Launch, streams and selected-result meaning

Call uses `/usr/bin/python3`, `-I`, `-S`, `-B`, `-c`, the exact accepted literal, and `--anchors-stdin`; environment is exactly LANG=C, LC_ALL=C and PATH=/usr/bin:/bin:/usr/sbin:/sbin; cwd is `/`. The literal is compiled as inert bytes from the accepted launch specification, verified at runtime, and never evaluated in source-host tests. Call input is 1–4096 approved UTF-8 bytes from private FD4, checked against exact length/digest, delivered through one increasing write offset, then closed. Pipe acceptance does not prove child consumption.

Stdout acquires at most 32,769 bytes (32,768 plus one overflow probe); stderr at most 4,097 (4,096 plus probe). Any stderr invalidates. EOF is observed only by a zero read, and no uncounted cleanup draining occurs. Wait kind and value come from exact native wait, not the JSON or a shell exit convention. When the frozen snapshot already contains a first fault, retention labels raw objects Prefix and withholds complete-stream hashes even if EOF was observed. A fault arising during subsequent persistence can leave earlier success-shaped bytes on disk; those bytes remain evidence-only and cannot satisfy the live acceptance condition.

The sole selected tuple is `VerifiedSelectedRecords / Partial / actual normal exit 2` with the mandatory `WholeR04WrapperDigestNotRecorded` gap and preserved closed flags. Complete/0, signal, 74, 130, extra records, incomplete streams or any caller fault cannot qualify. Whitespace-bearing refusal output remains parseable. The C classifier verifies the bounded envelope and critical pinned invariants; it is **not a second semantic implementation of all nested reader inventory/reconciliation rules**. Those facts remain outputs of the exact reviewed R05 source under an actually admitted runtime. Synthetic envelope vectors intentionally do not represent observed R05 results.

Qualify invokes the same native binary's finite fixture entry. Its actual argv differs from Call and carries the literal only as data. Its actual invocation pin is separate from the target R05 launch reference. Even a clean Qualify normal exit 0 means only retained synthetic observation. Negative fixtures intentionally produce invalid attempt observations; later independent qualification must judge exact retained evidence, not turn a negative fixture into caller acceptance.

## Retention and decision authority

Each Qualify/Call scope exclusively creates `p01-<stable_scope_sha256>` under an explicitly approved owner-private parent. The stable key must identify the externally approved attempt scope independently of session, release or a fresh nonce. An existing, incomplete, unreadable or corrupt directory refuses; there is no suffix search, overwrite, cleanup, resume or retry. Storage loss, rollback or hostile recreation cannot be solved by exclusive-create alone: eligibility/no-reset custody is an external T-03/T-05 prerequisite. A digest-shaped reference is not evidence that the prerequisite exists.

Six exact files total at most 73,730 payload bytes: attempt.json 4,096; stdout.bin 32,769; stderr.bin 4,097; events.bin 16,384; caller_receipt.json 8,192; manifest.json 8,192. Directories are 0700, files ordinary/single-link/0600, with owner, no-follow, disjointness and named/held checks. Metadata overhead and deployment/observation/qualification objects are separate future capacity/effects decisions. The attempt record and directories are flushed and acknowledged before creation submission. See `RETENTION.md` for exact encodings and native durability limits. Store preparation checks absolute ancestry; thereafter finalization stays anchored to the held approved parent and named/held attempt/files. It does not re-resolve the original absolute ancestor chain. The later custody/disjointness basis must cover parent relocation, ancestry changes and continued retrieval throughout retention; successful storage alone proves none of those namespace-continuity facts.

**Every persisted record is Unadjudicated, EvidenceOnly, and refuses reload acceptance/launch.** A Call receipt may contain a ConditionalCandidate, whose condition requires the active fault-free controller's timely clean acknowledgement and that same supervisor's actual normal exit 0. A file written or flushed late cannot satisfy that condition by itself. No standalone reload/deserializer path grants acceptance or retry. The manifest describes its immutable snapshot; its final self-hash/durability is a live acknowledgement, not a self-assertion embedded in the manifest.

This is the explicit implementation interpretation of the accepted private receipt/decision obligation. Independent source review must assess it directly. A successful writer cannot retroactively prove the controller observed timely completion. If that interpretation is insufficient, return a concrete correction before G2; do not promote the stored candidate field to final authority.

## Supported observation scope and remaining gates

The observer supports ordinary files with finite exact byte lengths; direct same-image launcher/interpreter dispatch; source, bytecode and ordinary native images; and BuiltIn/Frozen/ArchiveMember roles mapped through ordinary containing files plus independently authenticated membership evidence. It hashes the full containing file and never claims to authenticate its member mapping. Limit: 1 MiB per file, 16 MiB aggregate acquisition including probes, 64 objects, 128 components/ancestors/absences/selections, 512 candidate/dependency edges, bounded operations and result. Larger objects, shims, unresolved dispatch, opaque seals and shared caches are explicitly refused. This is a finite supported subset; no current Mac profile is shown to fit it. See `OBSERVER.md` and `PROTOCOL.md`.

Independent source review is the next stopping point. A pass would cover this exact source/evidence only. G2 still requires a concrete build/bootstrap/effects package and separate root-adoption decision. G3 still requires actual binding plus independently authenticated PE-02 and a finite admitted current comparison. G4 still requires separately authorized actual candidate/API synthetic cases. G5 remains a later separate at-most-once R05 decision. Nothing in this publication assigns Local work.
