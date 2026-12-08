# Independent runtime-admission method subreview

## Disposition and scope

**Runtime subreview: supports `PassRuntimeCallerQualificationDesignOnly`. No material runtime-method correction is required.** This is a review of the method and its proof obligations. The actual observer, installation, selection state and current binding remain unestablished. It is not an installed-runtime admission or permission to make a Local observation.

Reviewed publication: `night-outlook/hybridclr_demo@9ec18ac9503249047291d1e5248dc9d94769aaa7`, tree `2a70734b7ac3414b845bbeaed9e3eadee87310fa`, source/context basis `af262395408c161f154af91c81b34f55e87bcbc3`. Exact originals were supplied by the coordinating review through GitHub Connector and materialized in the source-host review directory. This subreview does not independently assert the coordinating review's complete Git delta; that proof is separate.

Packet shorthand below means `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/`. Reader shorthand means `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/`. Source line references are to the exact originals.

The established R05 `PassPreservedRecordReaderSourceOnly` verdict is preserved. This is not another R05 implementation review. The user-established same-session objects and five prior anchors are carried forward with their private attribution. Only the separate prior index byte length may be null; this review did not inspect, reconstruct or publish private values.

## Source cross-checks

I inspected the complete runtime method, profile, facility template and runtime planned-case rows; the actual R05 standalone and literal launch; the R04 continuation's runtime checks; and the prior deployment/continuation and admission/caller requirements. No fetched source was imported or executed.

| Source fact | Actual source evidence | Method treatment |
| --- | --- | --- |
| Twelve direct import seeds | Standalone imports at lines 10–17, 51 and 2570; literal `argv[5]` imports at lines 1 and 27 | Runtime method lines 53–55 lists exactly the union and explicitly requires a separate startup/transitive/conditional/native closure. |
| Runtime preflight is a platform/configuration predicate | Reader `rc_runtime_preflight`, lines 2591–2598, checks Darwin, CPython 3.9–3.14, isolation/no-site/no-bytecode, positive matching UID, cwd and argument list. It reads no admission record. | Runtime method lines 112–118 accurately distinguishes those predicates from independent admission. |
| R04 and R05 architecture predicates differ | R04 `resume/p01_resume_r04.py:112–119` explicitly requires `platform.machine() == "arm64"`; R05 preflight has no architecture predicate. | Runtime method line 113 states this difference; lines 43, 67 and 71 require exact build/architecture/OS applicability in the external profile. No architecture admission is inferred from R05. |
| Filesystem support has more semantics than a version string | Reader `fs_CAPABLE:67–73`, `fs_fingerprint:88–93`, `FileSetReader:108–385` | Runtime method lines 105–110 requires exact-build semantics, descriptor-relative/no-follow behavior, stable identities, bounded reads/close and finite monotonic time. `O_CLOEXEC` remains correctly optional. |
| Stdin is a separate timed input boundary | Reader `rc_read_anchor_stdin:2567–2588` uses `select`, bounded `os.read`, positive content and EOF; acceptance is 4,096 bytes with a 4,097-byte detection ceiling. | Runtime method line 111 covers these dependencies; it does not convert the reader's timer into an external admission observation budget. |
| Packed-source authentication occurs after interpreter startup/imports | Launch literal imports `sys`, then `base64/hashlib/json/zlib`, before unpacking and authenticating the reader. | Runtime method lines 45, 53 and 115 covers startup/transport dependencies. Executed candidate self-report cannot bootstrap their trust. |
| Historical capture admission is declarative evidence | Reader `id_runtime:2000–2036` requires `installationProvenanceAuthenticatedByTool == False`; `id_admission:2039–2067` checks retained shape/agreement; `id_project_identity:2254–2295` keeps historical provenance limitations. | Runtime method lines 9, 97, 118 and 142 preserves that distinction and historical objects. |

The inert audit script parses source and literal ASTs, compares their import union with the profile, checks explicit template states and runtime case attribution, and records exact byte/SHA-256/Git-blob identities. Its results are in [runtime_method_audit.json](../static/RUNTIME_METHOD_AUDIT.json). Its assertions passed. This is newly performed static review evidence, not a fixture, runtime test, installation observation or reuse of a prior test execution as current qualification.

## Proof obligations assessed

### Independent trust and subject identity

The method does not assume that a path called `/usr/bin/python3`, a provider name, root ownership, a version string or a successful historical probe establishes a trusted current installation. Lines 26–34 require the real provider identity/build/API, independently authenticated provenance and trust root, bounded observation semantics, private evidence channel and cleanup behavior. A new helper or service becomes a separately identified dependency; the candidate interpreter cannot admit itself.

The facility template supports that boundary rather than silently filling it. Its `runtimeObserver` is `Unbound`, `runtimeInstallation` is `NotEstablished`, and `runtimeObservationPlan` is `NotPrepared`; `unknownFieldsPermitExecution` is false. The independent evaluator closure and current session binding have separate required references. These are deliberately missing actual inputs, not claims that the method has completed qualification.

### Closure and current selection

Lines 42–59 require an exact-version/build-specific installation profile, a finite object roster, every applicable dispatch step and selection input, ordered import locations, alternate forms, native dependencies, ancestor and absence observations, and concrete numeric operation/byte/time/result limits. An authenticated superset is permitted only if it is dependency-complete and selection-complete.

The method explicitly accounts for source, selectable bytecode, archive members, built-in/frozen code and native images. It binds containing images or archives when independent per-module files do not exist. Authentication of a top-level executable is not extended by implication to external resources. Lines 67–89 require the expected authority/requirement, applicable architecture and current container membership, including transitive native loader choices. Unclosed dynamic-selection branches stop admission.

Lines 83–95 separately require bounded current observations and continued applicability at a later possible launch. A stale manifest, unresolved developer-directory change or dependency substitution invalidates readiness. Before/after snapshots are expressly not continuous custody. The eventual concrete provider plan must establish how its current binding remains applicable; this design review does not supply that plan or presume it succeeds.

### Finite observations and policy preservation

Lines 57–59 require numeric roster/metadata counts, per-object and aggregate acquired bytes, chunks, total externally supervised duration, cleanup allowance and private result bound before an observation decision. Unknown sizes or selection paths do not permit exploratory scans, extra tools or automatic scope/budget expansion. Admission verification has one attempt and no automatic retry.

Lines 77–79 preserve the historical link-count exception only for its named system entrypoints, retain the strict distinct-interpreter rule and distinguish runtime resolution from unchanged archive policies. Reader admission introduces neither `/usr/bin/env` nor `/usr/bin/git` simply because older capture procedures used them. Any actual provider dependency has to be separately bound and admitted.

### Source requirements and evidence levels

The capability table derives checks from actual source symbols and states its limits. It covers filesystem/descriptors/metadata, clock and stdin, UID/cwd/flags, JSON/encoding/digests, unpacking and output operations. It does not substitute a source predicate for an installed-runtime proof, or claim physical filesystem qualification.

All nine runtime cases (`RA-01`–`RA-09`) remain `PlannedReviewCase_NotExecuted`; each requires source/provider evidence and actual current Mac binding (`S`, `M`). Each states that a conforming condition alone does not authenticate real evidence. The public profile has no completed runtime claim. The later actual candidate must supply authenticated evidence and a separately decided finite observation plan before any Local work.

## Reasoned counterexamples

These are inert source/design scenarios, not executed fixtures or actual Mac events. Each is already rejected by the published obligations; none is a new unresolved finding.

| Scenario | Published refusing obligation |
| --- | --- |
| Candidate Python prints its own path and hashes to establish its first trust decision. | Lines 28, 32, 53 and 146; RA-01. Independent observer/trust basis missing. |
| A matching launcher or signed executable is presented without the installation resources selected at startup. | Lines 30, 67–71 and 85–89; RA-02, RA-06. Origin/closure incomplete. |
| Trusted launcher bytes remain identical while a developer-directory selection changes. | Lines 44, 75 and 95; RA-03. Actual selected interpreter and current applicability remain unbound. |
| Only the twelve direct modules or a successful `sys.modules` snapshot are supplied. | Lines 45, 51 and 53; RA-04. Startup, conditional, refusal/finalization or transitive closure is not established. |
| A trusted `.py` file exists later in the search order while selectable bytecode or an archive earlier in that order is unverified. | Lines 51, 55 and 85; RA-05. Selection completeness fails. |
| A top-level native extension is authentic, but a transitive dependency is selected from an uncovered location. | Lines 46, 71 and 87–89; RA-06. Native closure remains unestablished. |
| A prior R04 identity observation is reused without establishing current applicability to R05. | Lines 9, 93–97 and 148; RA-07. Historical evidence cannot substitute for the new binding. |
| `fs_CAPABLE` is true in an unadmitted interpreter and used as evidence that the interpreter and operating semantics are trustworthy. | Lines 101–118; RA-08. Self-reported capability predicates are insufficient. |
| A missing roster member triggers recursive discovery, an unreviewed helper or automatic byte/time expansion. | Lines 34 and 57–59; RA-09. Concrete finite plan is incomplete; stop before observation. |

## Remaining actual inputs and stopping point

The independently trusted observer/provider identity, admitted evaluator closure, real API contract, authenticated exact-build installation manifest, complete selection/closure evidence, concrete finite read/metadata plan, current binding/change controls and later decision remain necessary. The design does not claim those inputs exist. It also does not establish actual caller qualification, which belongs to the separate caller subreview.

No Mac path was inspected. No target runtime, reader, fixture, capture, selfcheck or project test was executed. No private anchor was acquired. No implementation or repository original was changed by this subreview. Both Local-owned canonical records and prior evidence remain outside its mutation scope. `CLOSED_NO_LOCAL_EXECUTION`, `NotAuthorized` Local gates, pending executable admission and null approved envelope remain in force.
