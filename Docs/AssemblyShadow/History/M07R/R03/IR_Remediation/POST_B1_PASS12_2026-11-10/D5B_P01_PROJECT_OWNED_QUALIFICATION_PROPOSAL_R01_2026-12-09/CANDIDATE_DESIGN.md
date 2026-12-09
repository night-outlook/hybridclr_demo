# Candidate design — one project-owned native supervisor

This document specifies the proposed subject and its proof obligations. **No implementation, build, deployed identity or operational capability is claimed.** All interfaces below are requirements for a later exact-source candidate. The current provider adapter remains Unavailable.

## 1. Components and phase boundaries

The proposed implementation unit is one small native C executable, with separately reviewable finite-plan observation, process supervision, bounded record storage and decision logic. C is proposed to avoid making admission depend on candidate Python, Node, a shell interpreter or a package manager. Native code still depends on its compiler, loader, system libraries and OS; those are enumerated T-01/T-02 dependencies, not removed dependencies.

The candidate has three distinct, explicitly scoped entry modes:

1. **Observe:** consume a pre-reviewed finite runtime profile and compare only its allowed objects/selection metadata. It does not start candidate Python or the reader.
2. **Qualify:** exercise exact reviewed synthetic subjects and cases under a later finite plan. It never reads the preserved archive or private anchors. Any Python diagnostic requires prior runtime admission; native subjects also need their own reviewed source/build/admission basis.
3. **Call:** consume a separately approved one-attempt request bound to completed runtime and caller evidence. It creates exactly the unchanged R05 child once.

Success in one mode never automatically enters the next. The observation-to-call link names the same runtime profile, supervisor release, scope and session, with explicit current-applicability checks. There is no discover-and-run mode, generic command facility, recursive scan, package installation, alternate interpreter or automatic budget expansion.

Primary would publish the source, build recipe, interface specification, source-host tests and evidence. An independent reviewer reviews that exact release. A later Local scope binds its build, bootstrap, actual APIs, storage and session. The architecture is a proposed candidate; it is not CandidateBound.

## 2. Observation phase

The observer takes independently authenticated expected runtime data from PE-02. Its input must enumerate the complete finite launcher/dispatch/interpreter/startup/import/native roster, representations and containing images, selection precedence, required absences, capability basis, exact identities and numeric limits. Unknown paths, lengths, selection branches or native dependencies are returned as gaps before the observation plan is usable.

For ordinary files, the proposed backend implements descriptor-relative no-follow traversal, separate named and held identity observations, bounded chunk acquisition, expected digest/length comparison, final identity comparison, and explicit close uncertainty. Each named role stays distinct even if objects share an inode or digest. Existing archive single-link/owner/mode requirements and the historical named-system-entrypoint exception are not broadened. A provider-approved container/seal path needs its own enumerated evaluator/API dependency and exact coverage; an unresolved representation is refused.

The observer cannot derive runtime authenticity from hashes it collects, execute Python to obtain its initial import closure, use a signature-valid top-level executable to excuse uncovered resources, or replace a complete selection profile with a successful trace. A finite authenticated superset is permitted under the accepted runtime method, with precedence and absence coverage preserved. Its later observation plan must freeze object/count/byte/chunk/time/cleanup/result limits before any Mac observation.

Potentially blocking file, verifier and close operations must not block the supervisory decision path without a bounded unresolved outcome. A source design or nonblocking flag is not proof that every filesystem/kernel operation can be preempted. Failures retain completed observations and fixed reason codes; no fallback tool, changed policy or resumed observation is implicit.

## 3. Native process boundary

The proposed supervisor remains the reader's **direct parent**. One controller owns the first-fault state, clocks, input/capture accounting and the one-attempt state. Creation runs in an isolated worker path so a pending creation call cannot prevent the controller from recording timeout and uncertain ownership. Worker concurrency, locks, completion handover and native shutdown must be part of source review; merely adding a thread is not evidence of bounded behavior.

A reviewed native pre-exec setup establishes the child's private session/process group, exact descriptor mapping, signal state, cwd and replacement environment. All argument bytes are prepared and pinned before creation. The setup preserves the final seven-element R05 vector and executes it directly. There is no shell expansion, `system`/`popen`, PATH search, injected interpreter option or reconstructing the literal from a command string.

The initial candidate API plan is a direct native creation/exec path with explicit pipe I/O, monotonic clock, exact-child wait and owned signalling. **The precise supported Darwin APIs, SDK/build, threading/pre-exec safety and ownership mechanism are release-blocking implementation inputs.** They cannot be borrowed from Linux test behavior or assumed from an API name. A fork-based implementation must independently demonstrate its pre-exec safety and creation handover; a spawn-based implementation must demonstrate equivalent session, descriptor, environment, cwd and uncertain-creation behavior. No alternate backend is silently selected during an attempt.

Apple's archived `execve` documentation describes explicit argv/envp arrays and descriptor inheritance. Its archived `waitpid` documentation distinguishes exact-child selection and exit-versus-signal status. These support the proposed mechanism only; they do not authenticate current Darwin behavior, this Mac, or a concrete implementation. [A1, A2]

Source review must settle the following ownership invariants before a release can be submitted for candidate qualification:

- Parent/child relation and private group creation are established by the reviewed native path, not by a PID supplied from outside.
- Input is released only after the actual creation/setup handover establishes the owned child and correct descriptor path. Pre-exec failures and an EOF on a control pipe are not by themselves evidence of successful execution.
- The controller retains a valid ownership anchor through every possible signal decision. It must not reap a leader and later signal a potentially reused numeric group ID. A numeric PID/PGID or a group lookup alone is insufficient.
- Actual direct-child wait status is retained distinctly from reader JSON, shell-style status and synthetic trace events. Reap happens once and is evidenced.
- No process search, inferred target, reattachment, PID guessing or broad signal is permitted after uncertain creation or lost ownership. Unknown means invalid and unresolved.

An implementation that cannot satisfy these invariants on its exact platform is rejected. A later proposal to add a separate helper process or weaken ownership is another effect/design delta; this proposal does not preapprove it.

## 4. Time, capture and terminal behavior

The 300-second attempt clock is armed **immediately before creation submission**, including in-flight creation, startup, input, reader execution, both EOFs and direct-child reap. The first timeout, interruption, overflow, input/capture fault or uncertain ownership/cleanup permanently invalidates the attempt. A later complete-looking packet cannot restore validity.

Cleanup starts at that first invalidation: at most 5 seconds TERM, then at most 5 seconds KILL/reap/final drain, with no reset and no borrowing unused attempt time. If the first fault is at tau and KILL starts at kappa, the KILL phase ends by min(kappa + 5 seconds, tau + 10 seconds); early escalation cannot lengthen that phase. Only proved owned targets are signalled. Any remaining child, pending creation, missing EOF, failed wait, uncertain close or persistence fault remains explicit. A responsive controller may report bounded uncertainty; the design makes no guarantee of kernel-call cancellation, OS scheduling, descendant extinction or a successful reap under a stalled kernel. The later qualification plan must distinguish a controller decision deadline from observed process completion and report delay, including suspend/resume behavior of the admitted clock.

Prepare the raw buffers and ownership ledger before submission. Drive nonblocking short writes and separate concurrent binary reads without line conversion. Private input is nonempty UTF-8, at most 4,096 bytes, approved as exact bytes, sent once and followed by an evidenced EOF. An input digest records what the caller handled, not the authority of the anchors. Pipe write completion establishes acceptance by the input path; it does not independently prove that the child consumed the bytes. The private channel supplying the bytes is part of T-03/T-05 and the future concrete scope.

Stdout acquires at most 32,769 bytes, stderr at most 4,097. The last possible byte in each is only an overflow probe. Any stderr byte invalidates acceptance. No complete-stream digest is assigned to a prefix whose EOF or completeness is unproved. Once an acquisition ceiling is reached, the caller cannot keep reading uncounted discarded bytes under the label of cleanup. Closing or stopping that stream is an explicit invalid-attempt event; cleanup and any missing EOF remain separate recorded facts.

Admission requires two complete separate streams, actual wait, all owned pipes closed, direct-child reap, no first fault and no deadline violation. For a successful attempt, receipt/raw-object/final-manifest persistence must also complete before t0 + 300 seconds. For an invalid attempt, retention work shares the already running cleanup allowance; it cannot extend tau + 10 seconds or a KILL phase beyond its own five seconds. There is no unbounded write/flush/join after claimed completion. Source review must place potentially blocking persistence outside the sole timing context. Missing or uncertain durable retention prevents acceptance even when the child completed normally. A later recovery of partial records would require a separate scope and would never permit a retry or retroactively meet the deadline.

The result parser preserves reviewed refusal formats, including whitespace-bearing terminal fallback output. It recognizes **VerifiedSelectedRecords / Partial / exit 2** with **WholeR04WrapperDigestNotRecorded** as the only normal selected-record outcome of this release. Complete/0, signal, exit 74, exit 130, extra records, mismatched exit/packet, partial capture or any caller fault cannot become successful reconciliation. A parser implementation/port would need its own source review; the pure invocation-data comparator does not adjudicate receipts.

## 5. Private retention and one-attempt accounting

Memory-only buffers are insufficient for the required retained raw evidence. The alternative therefore proposes an explicit, later-reviewed addition to the old no-spool effects envelope: **one new private attempt directory with at most six named ordinary files and at most 73,730 payload bytes** for the future R05 caller. Filesystem metadata overhead is additional and must be included in the later capacity decision. This limit is a proposed ceiling, not a request to create these objects now.

| Proposed object | Maximum bytes | Meaning |
| --- | ---: | --- |
| `attempt.json` | 4,096 | Exclusive, durable pre-creation consumption record; scope/release/session and approval references; no raw input. |
| `stdout.bin` | 32,769 | Exact complete stdout or explicitly incomplete acquired prefix. |
| `stderr.bin` | 4,097 | Private exact stderr or explicitly incomplete acquired prefix. Never public. |
| `events.bin` | 16,384 | Bounded private native operation/clock/ownership events; no raw anchors, stderr or literal. |
| `caller_receipt.json` | 8,192 | Separate ASCII receipt with fixed reason codes and exact references, never appended to stdout. |
| `manifest.json` | 8,192 | Final binding of these records, lengths/digests, completion state and observation limits; no self-authentication claim. |

The exact future parent/path, scope identity, file encodings, record formats, storage API/durability assumptions, record-count ceiling and all setup/observation/result time limits must be bound in a reviewed release and concrete scope. They are **NotBound** here. No path is discovered or created from a placeholder. This attempt-directory ceiling does not authorize supervisor deployment files, runtime-admission records or qualification fixtures; each needs its own finite effects plan.

All future new paths must be proven disjoint from the preserved deployment, admission, approval, verification and archive/evidence objects, including existing partial attempts. Use exclusive creation, 0700 directory/0600 files, current owner, no-follow and named/held identity checks, and single-link ordinary-file policy. Any pre-existing destination or ambiguous identity stops; no overwrite, alternate suffix search, cleanup or reuse. A failed or partial attempt stays preserved.

The one-attempt record is durably consumed before any creation submission. A failed creation, interruption, lost reply, late child, process crash, missing receipt or failed evidence commit does not restore a launchable state. Restart cannot automatically launch. An existing, unreadable, corrupt or ambiguously absent consumption record is a stop condition; proving eligibility after lost storage is outside this attempt. Do not claim that exclusive-create alone provides exactly-once behavior across storage failure or hostile changes. Durability and no-reset custody depend on the explicitly adopted root and later tested implementation.

The receipt is a factual projection from the reviewed native path and retained evidence under that root. It is not independent proof of those operations. A hash or manifest emitted by the same process does not authenticate the process or establish a second authority. Original anchor values are held only in the approved private input path; this design requests no new public or private copy of the anchor record itself.

## 6. Required source counterexamples

These are **planned review/qualification cases, not executed tests**:

| Case | Required refusal or preserved distinction |
| --- | --- |
| Creation blocks or returns a handle after invalidation | No unbounded controller wait, no cleared invalidity, no inferred cleanup target or retry. |
| Private session/group setup is unknown or ownership anchor would be released before signalling ends | No input release or accepted run; no signalling a recycled identifier. |
| Reader prints valid Partial/2 JSON then dies by signal | Actual wait wins; attempt invalid. |
| Stdout 32,768 versus 32,769; stderr 0, 1, 4,096, 4,097 | Exact capacities, one-byte probes, any-stderr refusal and honest prefix labels. |
| Short input write, close uncertainty, missing EOF or repeated delivery | Invalid; input is never resent as a new attempt. |
| Early fault, repeated faults, stalled drain/reap/close | Cleanup starts at the first fault, stays within its allowance; unresolved stays unresolved. |
| Leader reaped while a group signal may still be needed | Ownership invariant violation; no later numeric group signal. |
| Crash after durable attempt consumption but before/after creation | Restart refuses; no regenerated scope token to evade consumption. |
| Truncated event log, receipt overflow or failed raw-object persistence | No accepted result and no complete-evidence claim. |
| Existing destination or a path overlapping preserved objects | Stop before new effects; preserve every existing object. |
| Expected runtime hashes are derived only from current observed bytes | PE-02 unestablished; observer does not admit runtime. |
| Opaque service still controls private capture/retention | Trust dependency remains explicit; alternative not bound without its declared resolution. |

## 7. Public mechanism references and limits

- **A1:** Apple, archived Mac OS X `execve(2)` manual, <https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/execve.2.html>.
- **A2:** Apple, archived Mac OS X `waitpid(2)` manual, <https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/waitpid.2.html>.

Primary read these public pages on 2026-12-09. They are mechanism references only; they are not PE records, exact-build capability evidence or evidence of installed objects. The target Darwin API and concurrency proof obligations remain open. No external account lookup, provider API operation or provider contact was performed.
