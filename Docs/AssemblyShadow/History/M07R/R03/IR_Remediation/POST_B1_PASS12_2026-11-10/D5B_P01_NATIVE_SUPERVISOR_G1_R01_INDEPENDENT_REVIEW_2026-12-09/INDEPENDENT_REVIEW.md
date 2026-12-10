# Independent source review — native supervisor G1 R01

**Verdict: ReturnRequired**

**Request:** D5B-P01-NATIVE-SUPERVISOR-G1-R01  
**Review date:** 2026-12-09, America/Los_Angeles  
**Role:** Independently Review; return to Primary Implementation after this publication.

One material source finding requires correction: **G1-IR-01, unchecked orchestration clock samples can escape permanent invalidity.** The independently replayed published suite passed all 48 commands, but four additional pure driver probes failed the required refusal expectation. These results are compatible: the submitted integration tests use a fixed clock value during each helper call and do not cover the intervening read sequences that reproduce the defect.

No implementation was changed. This verdict blocks a G1 source pass and progression to G2 package preparation. It does not revoke the accepted R05, method, runtime-plan, invocation-data or project-owned proposal design passes. **BindingBlocked / provider adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION remain unchanged.** No trust root is adopted; all 25 actual RA/CQ requirements remain open and PE-02 remains independently required.

## 1. Exact reviewed publications

| Role | Commit | Tree |
| --- | --- | --- |
| Incoming Primary acceptance B | 98a239853fd32aadc8ef7eba27880bd51f817660 | 2eaa20c90059375c9132c60606ae9e1edf5521b4 |
| Exact implementation source P | 8fcfa02154d0d5337345923181415c7f328a8ce2 | 7db4aac82353a5b2327c0f6c14043f75c758748b |
| Evidence/handoff publication H | 6c507fd494e645fe458322ef633ef0cab53bdfde | 5a4f44d352af8e31741b1bfa6f9453c6a23bdbec |

GitHub Connector independently confirmed that P has B as its sole parent and H has P as its sole parent. B is the child of the accepted proposal review at `189af31a9da0d72fa0e212cca0ce40198101cb3a`. The repository is `night-outlook/hybridclr_demo`, branch `codex/assembly-shadow-r01b-h1`.

The source directory is `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/`. All 43 files were fetched at P and independently matched against their byte lengths, SHA-256 digests and framed Git blob hashes before execution. H preserves those source files. The 52 entries in SOURCE_CONTENT_MANIFEST plus the manifest itself exactly account for P's 53 added paths. H adds 102 evidence/document paths and modifies only the two prepend-only entry points. Every one of its 103 declared artifact pins, and all 112 packet/raw-file identities, matched independent readback. Full comparison records and computed pins are in [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json).

The review read README and WEB_TO_LOCAL first, then the requested packet, exact production/test sources, retained controlling methods/design, and primary native-mechanism references. Separate focused audits covered the backend, retention/private I/O, and observer/request/parser boundaries; the main review assessed the controller and reconciled all findings. This review uses immutable publications and fresh readbacks, without using chat to fill missing repository or admission state.

## 2. Material finding G1-IR-01

**Priority:** P2; material G1 source-contract blocker.  
**Category:** Completion-clock validation and permanent invalidity.  
**Locations:** [driver.c][driver], `make_snapshot` lines 562–566 and 670; `finish_process` lines 721–751. Related checked path: `worker_guard` lines 265–288. Coverage gap: [driver_test.c][driver-tests] line 24 and the snapshot/clock families.

### Required behavior

The review request explicitly requires assessment of rollback and permanent invalidity across the workers. SOURCE_RELEASE says observed setup/attempt expiry is clamped to the original deadline, and clock rollback or an invalid clock prevents a usable decision. The implemented `worker_guard` already treats a sample below `orchestration_last_ns` as a permanent clock fault. The two raw reads described below bypass that discipline. [Review request][request]; [SOURCE_RELEASE, Clocks and first fault][release]

### Snapshot counterexample

Start with valid synthetic backend facts ending at 170 seconds, `t0=100`, deadline 400, checked orchestration time 190, complete backend timing, and no fault. Script the next three clock returns as **200, 195, 202**:

| Step | Actual source behavior |
| --- | --- |
| `worker_guard` at line 562 reads 200 | Accepts it and records `orchestration_last_ns=200`. |
| Raw read at line 563 returns 195 | Installs `snapshot_ns=195` without comparing it with 200 or updating the tracked history. |
| Backend timing validator | Accepts 195 because it is after t0 and all backend facts. It does not receive the worker's last checked time. |
| Event construction | Remains complete because the recorded events are at or before 195; the guard's 200 is not an event. |
| Final guard at line 670 reads 202 | Compares 202 with 200 and succeeds. |

The exact helper returned a built snapshot with `events_complete=1`, `first_fault_ns=0`, and no shared fault. The thread directly observed **200 → 195**, yet the later 202 sample hid the regression. This is an observed-sample defect, rather than an assertion about unobserved time between clock calls. The raw output is retained in [snapshot_rollback.stdout.txt](probes/snapshot_rollback.stdout.txt).

### Completion counterexamples

`finish_process` takes another unchecked raw clock sample at line 723. Its timing validator compares that value with backend facts, but neither checks it against nor advances `orchestration_last_ns`. Three sequences were confirmed with the same valid facts and checked time 190:

| Probe | Scripted samples, seconds | Observed result |
| --- | --- | --- |
| `finish_rollback` | 185, 200, 201, 202 | The initial 190 → 185 regression is lost. |
| `finish_untracked_high` | 210, 200, 201, 202 | The 210 sample never becomes the tracked last value; the following 200 is accepted against the older 190. |
| `finish_deadline` | 405, 200, 201, 202 | The raw completion sample is beyond the 400 deadline, but no deadline/clock fault survives the recovered samples. |

Each case left `process_clean=1`, `packet_clean=1`, `process_done=1`, `events_complete=1` and `shared_first_fault_ns=0`. No backend fault transport was invoked. The probe used Qualify-mode synthetic completed facts and the real pure fixture classifier; it did not invoke a fixture process, the production driver, storage worker, Darwin backend or R05. These observations show a missing permanent fault and clean completion publication. **They are not an observed native exit-0 acceptance or an actual failing Mach clock.** [Probe results](probes/PROBE_RESULTS.json)

In the retained probe JSON, `snapshotBuilt` captures the direct `make_snapshot` return only for the snapshot and control cases. The completion cases call the void `finish_process` function, so that field retains its initialized value. Their evidence is the populated snapshot, complete-event flag, clean completion publications and zero fault latch described above; the finding does not rely on that field for completion cases.

The selected continuous-clock premise and later platform qualification limit claims about whether the modeled anomaly occurs on the eventual host. They do not satisfy the separately promised source behavior when the same orchestration thread actually receives a decreasing or expired sample. Downstream checks cannot reconstruct a discarded observation from the clean publications and zero fault latch.

### Required correction and regressions

Use a checked sampling path for orchestration timestamps that affect completion, evidence or deadlines. Validate the sample, advance the same-thread last time, apply the original cutoff and preserve any first fault. `make_snapshot` can use the fresh time already validated by its initial guard, as the Observe path does, instead of reading again unchecked. Apply the same discipline to `finish_process`.

A cleanup-capable guard may permit invalid-attempt retention after it latches a fault. That permission must not be mistaken for fault-free completion: recompute the clean decision against the updated fault state before publishing it.

Add finite scripted-clock regressions for the four sequences above, a monotone positive control, and no resurrection after later valid samples. Require a permanent appropriate clock/deadline fault, no clean acceptance after it, and preservation of original cleanup timing. Freeze a corrected source identity, rerun the bounded suite and new regressions with complete streams/statuses, and resubmit for independent source review before G2. The current report does not perform or authorize the implementation correction. [FINDINGS.json](FINDINGS.json)

## 3. Independent execution evidence

The reviewed runner was invoked once after identity verification:

```text
python -I -B Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/test_source_host.py --evidence-dir <new absolute scratch directory> --sanitizers
```

The exact absolute argv, cwd, source pins, host facts and wrapper result are retained in [replay/COMMAND.json](replay/COMMAND.json) and [replay/RESULT.json](replay/RESULT.json). The placeholder above describes the reusable interface; it is not the retained actual command. The run finished normally with exit 0, empty outer stderr, no outer timeout, **48/48 expected command outcomes**, and unchanged source. Every command's complete separate stdout/stderr, byte length, digest and status was checked. The Primary's 48-command evidence and all 96 submitted raw streams also matched their published pins. [Independent SUMMARY](replay/source_host/SUMMARY.json); [integrity checks](INTEGRITY_CHECKS.json)

| Suite or check | Independent replay result |
| --- | --- |
| Core | 12 families, 125 assertions passed |
| Pure included driver helpers | 12 families, 817 assertions passed |
| Observer | 30 checks, zero failures |
| Request/observation codec | 21 checks, zero failures |
| Packet refusal vocabulary | 49 checks, zero failures |
| Store | 22 cases passed, using 28 bounded synthetic contexts |
| Private I/O | 17 cases passed |
| Pure backend helpers | Five families passed; no process APIs exercised |
| Short native subjects | Nine synthetic subjects matched exact streams/statuses; cases 10–12 were not run |
| ASan/UBSan | Core, observer, store and private-I/O suites passed without diagnostic stderr; leak detection disabled |
| Strict/declaration/symbol checks | Expected outcomes matched; handwritten Darwin declarations are not an SDK build |

The source host reported Linux 6.18.64 x86_64, glibc 2.41, Python 3.12.16 and `/usr/bin/cc`. Its `/tmp` mode was 0755, recorded without modification. Linux temporary-file/pipe tests and synthetic processes are source-host effects; they do not qualify the native Darwin caller. The embedded R05 literal was data only.

The independent clock harness includes the unchanged `driver.c`, supplies a finite clock sequence and inert transport stubs, and uses section garbage collection to remove the production entry/worker paths. Its undefined symbols were inspected: no process, filesystem-store, thread-creation or native clock API remained. There were **seven recorded probe commands**: compile, symbol inspection, one passing monotone control and four failing refusal expectations. Each negative probe exited 1 against expected 0, with empty stderr. The wrapper completed evidence collection; its success is not a claim that those four expectations passed. Probe source, commands, raw streams and outcomes are all retained under [probes/](probes/).

## 4. Other required review dispositions

The following assessments found no additional material source issue within the reviewed scope. They do not constitute separate operational passes or cure G1-IR-01.

### Creation, handover and ownership

The selected implementation keeps one supervisor as direct parent. The worker has one claim/start path and one `fork` submission. The prepared application child path performs the listed native setup operations, establishes its session/group, maps descriptors, reports READY and waits for GO. The parent registers the process filter before GO; input additionally requires proved setup, observed exec, control EOF, no observed exit and no fault. EOF alone is insufficient. [backend_darwin.c][backend], lines 305–411, 535–694 and 860–930; [BACKEND.md][backend-doc]

The sole backend worker owns signalling and exact-child waiting. It targets the owned child before setup and the established group after READY. Signal decisions close permanently before any potentially reaping wait. After reap there is no later group signal, process search, reattachment or retry. Close uncertainty discards the descriptor number without retry; unfinished creation/ownership remains unresolved. Backend result buffers are consumed only after acquire-observing the worker's release publication of completion. [backend], lines 498–512, 705–785 and 930–969; [driver], lines 917–929

The named atfork/runtime, loader, descriptor-quiescence, clock and shutdown dependencies remain actual-build obligations. Pinned Apple sources support the conditional process/group lifetime and event-registration argument, while the packet correctly avoids claiming installed-kernel applicability or controller independence merely from placing fork in a worker. [PUBLIC_REFERENCES.json](PUBLIC_REFERENCES.json); [BUILD_AND_DEPENDENCIES.md][build]

### Controller, launch, input, capture and wait

The running main controller uses clock/atomic/arithmetic/sleep operations and does not perform file I/O, storage submissions, creation, wait or joins. Bootstrap initialization and final native shutdown are explicitly outside its internal timing guarantee. Setup has a 120-second source maximum; the attempt is armed before creation submission with a 300-second limit. The reducer preserves first-fault 5+5 cleanup and the early-KILL cap. Blocking operations may remain pending, and the source does not claim hard kernel cancellation or guaranteed physical cleanup. The completion sampling exception is G1-IR-01 above. [driver], lines 1070–1225; [control.c][control]; [backend-doc]

Fresh reader/launch bytes and decoded literal/argv pins match the accepted R05 state. The generated native literal equals the exact launch `argv[5]` plus one terminator. Call preserves the seven arguments, exact replacement environment and cwd `/`; it performs no shell reconstruction or PATH dispatch. Input is 1–4096 approved UTF-8 bytes, delivered through one increasing offset with closure/EOF handling. Stdout/stderr retain the asymmetric 32769/4097 acquisition ceilings, overflow probes and separate EOF facts. Actual normal exit versus signal comes from direct-child wait. [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json); [driver], lines 817–887; [backend]

The C packet classifier is intentionally an envelope and critical-invariant classifier, not a second implementation of every nested R05 semantic rule. Its accepted tuple binds selected Partial/2 to actual normal exit 2, the wrapper gap and non-promotion flags; incomplete, malformed, interrupted or inconsistent results refuse. Full nested facts still depend on the exact reader under an actually admitted runtime. Synthetic vectors and Qualify subjects do not become observed R05 outcomes. [packet.c][packet]; [SOURCE_RELEASE][release]

### Finite observer, request pins and PE-02

The request codec bounds the wire data, hashes the exact original request and domain-separated profile/plan bodies, rejects trailing data, and checks mode-specific references. The observer validates the declared role/dependency/selection/absence/ancestry graph, supports only its stated ordinary-file/direct-image subset, performs bounded no-follow held/named comparisons and once-only close handling, and emits bounded results with zero authority flags. P01OBE1 additionally binds request/release/session/scope/decision/bootstrap/profile/plan references and the observation interval. [request.c][request-code]; [observer.c][observer]; [PROTOCOL.md][protocol]; [driver], lines 448–505 and 754–815

None of those comparisons authenticates the expected runtime inventory or its completeness. Independent PE-02 still supplies origin, exact-build selection, startup/import/native closure, alternate representations, precedence/absence and capabilities. The 1 MiB per-file and 16 MiB aggregate limits are explicit; no actual current Mac profile has been shown to fit. Unsupported forms remain a G3 gap, with no alternate interpreter or automatic bound expansion. [OBSERVER.md][observer-doc]; [COVERAGE_AND_LIMITS.md][coverage]

**Nonblocking N-01:** OBSERVER.md lines 121–122 describes identity checking after each read. The implementation checks after a complete file acquisition, including the EOF probe, and again after all file acquisitions (`observer.c` lines 498–526 and 607–610). The seven-metadata-call budget and tests agree with that implementation. Clarify the prose accordingly; this note does not independently require a source return. [FINDINGS.json](FINDINGS.json)

### Stable consumption, bounded retention and conditional receipt

The stable-scope name excludes changing release/session values. Exclusive creation, six fixed private files, no-follow named/held checks, durable attempt consumption and directory acknowledgement precede launch readiness. Existing, partial or unreadable attempt state refuses without overwrite, suffix search, reopen, cleanup, reuse or retry. Storage-loss/rollback and ambiguous absence remain external no-reset custody requirements. Finalization stays relative to the held approved parent; the packet explicitly requires later ancestry/relocation/retrieval custody rather than claiming continuous absolute-path identity. [store.c][store], lines 271–479 and 690–785; [RETENTION.md][retention]

The six payload maxima total 73730 bytes. Record formatting, event count/encoding and filesystem-operation counts are bounded; incomplete/faulted snapshots do not receive complete-stream hashes. File/flush/close failures and late acknowledgements prevent clean retention. The persistence worker cannot make late bytes become a timely controller observation. [store], lines 102–219 and 488–670; [retention]

The conditional receipt interpretation is acceptable as a source design: every persisted record remains Unadjudicated/EvidenceOnly and refuses reload acceptance/launch. A Call ConditionalCandidate requires timely live clean acknowledgement **and that same current supervisor's actual normal exit 0**, bound by the later bootstrap to the request and evidence. A disk record, old exit status or reconstructed acknowledgement cannot satisfy it. There is no durable acceptance token or reload path. This is consistent with the accepted decision-binding obligation while avoiding promotion of a late success-looking manifest. It supplies no actual CQ-14 evidence; G1-IR-01 still needs correction before trusting the live clean decision logic. [store], lines 131–145 and 515–619; [retention]; [protocol]

## 5. Preservation and authority

Both complete incoming entry-point suffixes are preserved. README is 532623 incoming bytes plus a 1906-byte prefix; WEB_TO_LOCAL is 664477 incoming bytes plus a 6701-byte prefix. Twelve retained state objects/fields compare equal with the incoming Primary acceptance, including binding, accepted passes, historical private evidence, requirement dispositions, the provider evidence route and gates. Both Local-owned record identities/sizes match fresh H metadata. Existing source/history outside the declared additions and prefixes is unchanged. [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json)

Historical private-anchor facts remain established as previously reported by Local. No private value or current Mac object was inspected. Only the separate prior-index byte length retains its nullable status. All 25 actual rows remain open: 20 Unknown and five Unsupported only for the unchanged R04 recipe, CQ-03/05/06/09/10. Runtime/caller remain NotEstablished; reader decision remains NotReady. No PE-01/PE-02/PE-03 dependency is closed by these S/H results. [STATE.json][state]

This review performed no Mac access/synchronization/build/observation, actual selected-backend/API qualification, private-anchor/archive read, provider outreach, operational cleanup/reuse, Local publication or reader attempt. The controlled Linux replay and pure probes are separately recorded source-host effects. No implementation or existing Local-owned record was edited.

## 6. Publication and return

The independent directory was absent at H. This publication adds only the report, machine-readable review/integrity/findings/reference records, complete independent replay evidence and the focused probe source/results under that fresh directory. It preserves all existing paths, including README and WEB_TO_LOCAL. A verified same-session Connector write proof was freshly read back; no new smoke mutation or cleanup was performed. The final external readback supplies the containing review commit/tree, exact additive delta, file-content identities and four feature-branch heads without embedding a self-referential commit hash.

**Return to Primary Implementation for G1-IR-01 correction and a new exact-source review submission. G2 remains blocked by this source verdict.** N-01 can be clarified with the same ordinary documentation maintenance. No repeated Stage 1 discovery or Local assignment follows. Stop after this independent publication.

[driver]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c
[driver-tests]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver_test.c
[backend]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c
[control]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/control.c
[packet]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/packet.c
[request-code]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/request.c
[observer]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/observer.c
[store]: https://github.com/night-outlook/hybridclr_demo/blob/8fcfa02154d0d5337345923181415c7f328a8ce2/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store.c
[request]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/INDEPENDENT_REVIEW_REQUEST.md
[release]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/SOURCE_RELEASE.md
[backend-doc]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/BACKEND.md
[build]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/BUILD_AND_DEPENDENCIES.md
[protocol]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/PROTOCOL.md
[observer-doc]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/OBSERVER.md
[coverage]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/COVERAGE_AND_LIMITS.md
[retention]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/RETENTION.md
[state]: https://github.com/night-outlook/hybridclr_demo/blob/6c507fd494e645fe458322ef633ef0cab53bdfde/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/STATE.json
