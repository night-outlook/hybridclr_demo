# Independent source review — native supervisor G1 R02

**Verdict: ReturnRequired**

**Request:** D5B-P01-NATIVE-SUPERVISOR-G1-R02  
**Review date:** 2026-12-09, America/Los_Angeles  
**Role:** Independently Review; return to Primary Implementation and stop.

**G1-IR-01 remains open for one residual unchecked orchestration clock sample in synchronous backend initialization.** R02 correctly fixes the four published completion counterexamples and strengthens snapshot, private-I/O and retained-acknowledgement checks. The independently replayed submitted suite matched **120/120** expected outcomes; the unchanged independent R01 harness also passed its control and all four original refusal expectations on P. Those passing results do not exercise the remaining initialization call path.

The remaining issue is a source-level control-flow counterexample, not an executed backend/actual-API result. The g1_backend_init initialization path, native Darwin backend, production driver and reader were not executed. The portable backend helper suite includes clock initialization with a fake Mach-time interface. No actual Mach-clock regression or production exit-0 acceptance was demonstrated. No implementation was changed.

N-01 is resolved by the R02 observer wording. G2 remains blocked by this source verdict. BindingBlocked / provider adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION remain unchanged, no trust root is adopted, all 25 actual RA/CQ rows remain open, and PE-02 remains independently required.

## 1. Exact reviewed identities and scope

| Role | Commit | Tree |
| --- | --- | --- |
| Incoming R01 independent return B | 3ea26709728167277e271d2e1703eb03187e8ad3 | 57c60f50f287ecf419147250b658da11c6307b34 |
| Corrected source P | 52e4229133b5685d3eae750990b0395087f24c7a | 45856fe83379661d379cf660a9cac4b79fc0f3c3 |
| Evidence/handoff H | adb6d3e274e9b12b79649598aa7c3df05d70fb76 | ed19fd4b30ac3ed54734cd5c3e02fe0f0629af20 |

GitHub Connector independently confirmed P's sole parent B and H's sole parent P. All four repository identities, feature-branch heads and read/push permissions matched the incoming handoff. The complete README and WEB_TO_LOCAL were retrieved first; their current prefixes define this review assignment. The review then read the R02 packet, the retained R01 independent findings/probe, all exact P source, and the pinned unchanged architecture documents. Separate read-only audits examined clock control, related retention/private-I/O boundaries, and regression/evidence methods.

Source P has exactly eight added paths and two modified paths: the new clock test, seven R02 documents/manifest, and changes to driver.c and test_source_host.py. Of 43 existing source files, 41 are unchanged. The complete corrected source has 44 files. H adds 253 documentation/evidence paths and modifies only README and WEB_TO_LOCAL by prepending content. Complete comparisons contain no deletion or rename. [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json)

All 44 source byte lengths, SHA-256 values and framed Git blob hashes matched fresh Connector reconstruction before execution and remained unchanged afterwards. The 50 source/document manifest entries plus the manifest itself matched; all 254 declared H artifact pins and all 260 submitted packet-file identities matched. The report distinguishes these source/publication integrity results from behavioral correctness.

## 2. G1-IR-01 closure assessment

**Disposition: Open — targeted completion paths corrected; orchestration call-graph omission remains.**  
**Priority: P2; material source-contract blocker.**  
**Location:** [driver.c][driver] lines 925–946; [backend_darwin.c][backend] lines 238–295, especially 266.

### What R02 corrects

The production delta confines clock-policy changes to driver.c. The checked guard rejects zero, UINT64_MAX and rollback, advances valid same-thread samples, applies the original active cutoff, and distinguishes cleanup permission from clean eligibility (lines 262–285).

| Boundary | Independent assessment |
| --- | --- |
| Snapshot | Clears prior state before sampling; uses the initial guard's validated timestamp; invalidates events and refreshes fault metadata if the terminal guard fails or the shared first-fault timestamp changes (560–595, 680–690). |
| Process completion | Checks completion time before backend timing validation; recomputes process/packet cleanliness after snapshot checks; releases process_done only after those publications (737–783). |
| Private-I/O completion | Records only the checked timestamp after consuming the same-thread status record (237–259). Cleanup-capable success still requires separate fault-free eligibility. |
| Observe completion | Requires the shared permanent-fault latch to remain empty before publishing observe_clean (841–846). |
| Retained acknowledgement | Checks the acquired storage result, then a fresh guarded orchestration sample and empty fault latch before releasing clean retention completion (708–726). |
| Fault-only timestamps | The new orchestration_fault_now uses the checked guard (288–293). Storage-worker failure timestamps remain explicitly foreign-thread facts. |
| Original cleanup | The unchanged reducer and driver arithmetic retain tau+10 and min(tau+10,kappa+5), with Observe's separately frozen allowance. Later valid samples cannot clear an already latched fault. |

The final live process/Observe predicates still require empty fault latches, actual completion publications, a fresh nonregressing sample and time strictly before the original active cutoff. A provisional process_clean flag is not a released process_done publication. These corrected paths are supported by source inspection and the independent execution evidence below.

### Remaining unchecked initializer read

The corrected driver calls `g1_backend_init` synchronously at line 930, between checked guards at lines 925 and 932. The backend worker thread is created only afterwards at line 939. Thus the initializer's clock read belongs to the orchestration thread; its placement in backend_darwin.c does not make it a separately owned backend-worker observation.

At backend_darwin.c line 266, the initializer calls `g1_backend_clock_ns()` and checks only whether the value is zero. Every nonzero sample is discarded. It neither compares nor advances the orchestration watermark, checks the original setup cutoff, nor retains the sample in a result/fault. The clock conversion function itself maintains no monotonic history (106–116). When the other initialization checks/operations succeed, the initializer reaches READY and returns zero (294–295).

### Concrete unexecuted source trace

Assume an otherwise valid, prepared setup with start 100 seconds, original setup cutoff 220, and no shared/backend fault. Assume the unrelated initialization operations succeed. The following received-sample sequence follows the actual source control flow:

| Step | Sample, seconds | Inferred source consequence |
| --- | ---: | --- |
| Pre-initialization guard, driver.c:925 | 190 | Saves checked watermark 190. |
| Synchronous initializer, backend_darwin.c:266 | **230** | Nonzero condition passes; observed setup expiry is discarded. |
| Initializer completes | — | Returns zero with READY state. |
| Post-initialization guard, driver.c:932 | **200** | Compares with stale watermark 190 and cutoff 220; no fault is latched. |
| Guard before launch publication, driver.c:945 | 201 | Allows launch_ready publication at line 946. |
| Main controller's later arm sample | 202 | If its own intervening samples remain valid and below 220, the arm path can start the attempt (1217–1242). |

The source contract requires the received 230 to invalidate the setup permanently and attribute expiry to the original cutoff 220. The guards surrounding initialization cannot reconstruct that discarded observation. The controller is not guaranteed to have sampled the same anomalous value.

Three further nonzero variants have the same cause:

| Initializer sample after checked 190 | Next checked sample | Missed obligation |
| --- | ---: | --- |
| 185 | 200 | Immediate rollback below the same-thread watermark. |
| 210 | 200 | The valid higher sample should advance the watermark, exposing the later rollback. |
| UINT64_MAX | 200 | Invalid sentinel should refuse. |

Zero is different: the current initializer rejects it. These four nonzero cases are **source reasoning only**. Backend initialization and its native operations were not executed, mocked, or simulated by a new executable in this review. The detailed preconditions and inferred transitions are retained in [SOURCE_TRACES.json](SOURCE_TRACES.json).

The omission predates R02; it is not a new regression introduced by the delta. It remains material to the requested closure because the R02 review request requires all relevant orchestration samples to preserve validity, watermark, cutoff and permanent-fault behavior. CORRECTION.md identifies worker_guard as the sole orchestration raw sampler, while SOURCE_RELEASE requires observed setup expiry/rollback/invalidity to refuse a usable decision. The synchronous initializer contradicts those claims. [Review request][request], line 16; [CORRECTION.md][correction], line 21; [SOURCE_RELEASE.md][release], lines 51–55.

The selected continuous-clock premise limits actual-platform claims. It does not discharge the separately promised source behavior for a value received on this thread. Later corrected completion checks can see only recovered samples and empty latches; they cannot recover this discarded initialization sample.

### Narrow required correction

Eliminate the unnecessary unchecked initialization read, or route its actual received value through the orchestration sampling discipline. Checking before and after a discarded intervening read is insufficient. Preserve separate ownership of the real backend worker and storage-worker clocks.

Add finite pure regressions for the selected corrected interface: a monotone control, zero/MAX handling, immediate rollback, a higher sample followed by rollback, and setup expiry followed by recovery. If the redundant read is removed, verify that the initializer no longer contains a hidden orchestration clock read and that surrounding observed samples receive the required checks. If a checked interface remains, exercise its real sampling boundary using inert operations; do not stub away the read being tested. Assert permanent invalidity, blocked clean launch/completion eligibility, and the original cleanup cutoff.

Freeze a corrected source/evidence pair and resubmit for independent review before G2. No source fix or G2 preparation is performed by this publication. [FINDINGS.json](FINDINGS.json)

## 3. Independent execution evidence

### Full submitted suite

After exact identity verification, the pinned source-host runner was invoked once with `-I -B`, a new absolute evidence directory and `--sanitizers`. Exact argv/cwd, host and pre-run source pins are in [replay/COMMAND.json](replay/COMMAND.json). The outer result is in [replay/RESULT.json](replay/RESULT.json).

It exited normally with **0**, no timeout, complete separate outer streams, **132 stdout bytes and zero stderr bytes**, and unchanged source. All **120/120** expected command outcomes matched. All 240 per-command raw stream lengths/digests and all 44 post-run source pins matched. The observed elapsed duration was approximately 21.77 seconds.

| Evidence | Result |
| --- | --- |
| Scripted clock suite, normal | 34 cases / 1,310 checks passed |
| Scripted clock suite, ASan/UBSan | Same 34 cases / 1,310 checks passed |
| Existing core and constant-clock driver | 12/125 and 12/817 families/assertions passed |
| Observer, request codec, packet refusal | 30, 21 and 49 checks passed |
| Store, private I/O, pure backend | 22 cases, 17 cases and five families passed |
| Short synthetic native subjects | Cases 1–9 matched exact streams/statuses; cases 10–12 NotRun |
| Original sanitizer suites | Core, observer, store and private I/O passed |
| Compilation, declarations and symbol checks | Expected gates passed; handwritten declarations are not a Darwin SDK build |

The host reported Linux 6.18.64 x86_64, glibc 2.41, Python 3.12.16 and /usr/bin/cc. The source-host /tmp mode was recorded as 0755 without changing it. Leak detection was disabled; no LeakSanitizer pass is claimed. Matching a negative synthetic subject's status does not mean a clean caller outcome. The R05 literal was inert data. [replay/source_host/SUMMARY.json](replay/source_host/SUMMARY.json)

### Unchanged independent R01 harness on corrected P

The exact previously published harness, Git blob `cf8e0010f5d0bba6c6269109940962f83238a399`, was freshly retrieved and compiled against corrected P. Its source and expectations were unchanged. Compilation and full-symbol inspection passed before any cases ran; no production driver/backend initializer/worker, process/thread, filesystem-store or native clock API remained in the reachable test program.

All seven recorded commands matched expected exit 0: compile, symbol inspection, one monotone control and four original refusal expectations. All 14 separate streams matched their lengths/digests; source remained unchanged. The snapshot rollback now refuses with incomplete events and first fault at 200 seconds. The completion-deadline case now latches the original 400-second cutoff and publishes no clean process/packet completion. [probes/PROBE_RESULTS.json](probes/PROBE_RESULTS.json)

Two preserved harness labels have limited meaning: snapshotBuilt is a captured helper return only in the direct snapshot/control cases; it is initialized true for the void finish_process cases. expectedClockFault is a generic nonzero-fault expectation, including the deadline case. The newer 34-case suite supplies exact fault reason/time and recovery checks. Neither label is promoted beyond its actual assertion.

### Why passing tests do not close the initializer omission

The new harness constructs an already initialized backend and armed attempt (clock_sequence_test.c:148–172), and dispatches only snapshot, finish, private-I/O completion, retention acknowledgement and cleanup helpers (333–369). The runner expressly excludes g1_backend_init from its pure executable (test_source_host.py:37–41). The older driver harness supplies a constant clock. Thus no submitted or independently replayed clock case traverses the remaining initialization read. [clock_sequence_test.c][clock-tests]; [test_source_host.py][runner]

The tests are useful and detect the original defect. Their 1,310 checks are repeated assertions across 34 scenarios, not 1,310 independent clock scenarios. Retention acknowledgements are immediate in-memory doubles; finish cases do not perform the complete finish-to-store path; concurrent fault injection and actual store-worker scheduling are not exercised. Those are scope limits, not additional proven defects.

The Primary's retained differential evidence was checked as data: 22 commands and 44 complete embedded streams; the eight old-source negative correction expectations remain failures while the before/after reproduction expectations match. Its two-command O1 sanitizer preparation retains a symbol-gate refusal for nanosleep and no case execution from that rejected binary. The final O2 clock recipe preserves the same exclusion gate. No failure was hidden or relabelled as corrected success. [Submitted evidence][source-evidence]; [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json)

## 4. Related boundaries and N-01

The R02 changes preserve the real TLS private-I/O status/closure facts, live acknowledgement ordering, stable-scope exclusive consumption, six-file bounded storage and permanent no-retry behavior. Store, private-I/O, observer and control implementations are unchanged. The conditional receipt remains Unadjudicated/EvidenceOnly: acceptance requires timely live clean acknowledgement and that same supervisor's actual normal exit 0 under the later bootstrap binding. A persisted record, old exit status or reconstructed acknowledgement remains insufficient. No actual CQ-14 or other qualification row closes.

The selected backend, exact R05 seven-argument launch/replacement environment/cwd, input and separate capture/wait contract are preserved by exact source and state identities. The observer remains a finite comparison mechanism; it does not authenticate its own expected inventory. Independent PE-02 provenance, selection and closure remain required. The retained R01 source dispositions are useful prior analysis, not an earlier partial G1 pass or a substitute for reviewing the correction's call graph.

**N-01: Resolved_DocumentationOnly.** R02 OBSERVER.md:127–130 states checks after each complete file acquisition including its EOF probe, then after all acquisitions. This matches observer.c:493–526 and 595–610 and the unchanged seven-metadata-observation budget. The historical R01 document remains preserved. No per-read check or observer implementation change is claimed. [OBSERVER.md][observer-doc]

## 5. Preservation, publication and return

Twelve preserved state fields compare equal with the incoming R01 state, including accepted passes, binding, private historical facts, requirement dispositions, provider route and gates. Fresh H metadata matches both Local-owned record identities and byte lengths. README retains all 534,529 incoming bytes beneath a 1,929-byte prefix; WEB_TO_LOCAL retains all 671,178 incoming bytes beneath a 7,228-byte prefix. R05 source/launch metadata and decoded native literal/canonical argv pins match. Five incorporated architecture-document pins match full readback.

The accepted R05, method, runtime-plan, invocation-data and project-owned proposal design passes remain preserved. Historical private-anchor facts remain as previously reported; no private value was read. Only the separate prior-index byte length retains its nullable status. All 25 actual rows remain open: 20 Unknown and CQ-03/05/06/09/10 Unsupported for the unchanged R04 recipe only. Runtime/caller remain NotEstablished and reader decision NotReady.

No Mac access/synchronization/build/observation, actual API fixture, installed-runtime inspection, private-anchor/archive access, provider outreach, operational cleanup/reuse, Local publication or reader attempt was performed. Linux source-host synthetic effects are explicitly recorded above.

The fresh review directory was absent at H. This publication adds only independent report/findings/integrity/source-trace records and complete replay/probe evidence beneath that directory. No existing source, README, WEB_TO_LOCAL, historical evidence or Local-owned record is edited. The same-session Connector write proof was freshly reverified without a new smoke mutation or cleanup. The final external readback binds the containing review commit/tree, complete additive delta, file identities and four feature-branch heads without a self-referential commit pin.

**Return to Primary Implementation for the remaining initialization sampling correction. G1-IR-01 remains open; G2 remains blocked. Stop after this independent source verdict.**

[driver]: https://github.com/night-outlook/hybridclr_demo/blob/52e4229133b5685d3eae750990b0395087f24c7a/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c
[backend]: https://github.com/night-outlook/hybridclr_demo/blob/52e4229133b5685d3eae750990b0395087f24c7a/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c
[clock-tests]: https://github.com/night-outlook/hybridclr_demo/blob/52e4229133b5685d3eae750990b0395087f24c7a/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/clock_sequence_test.c
[runner]: https://github.com/night-outlook/hybridclr_demo/blob/52e4229133b5685d3eae750990b0395087f24c7a/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/test_source_host.py
[request]: https://github.com/night-outlook/hybridclr_demo/blob/adb6d3e274e9b12b79649598aa7c3df05d70fb76/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R02_2026-12-09/INDEPENDENT_REVIEW_REQUEST.md
[correction]: https://github.com/night-outlook/hybridclr_demo/blob/adb6d3e274e9b12b79649598aa7c3df05d70fb76/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R02_2026-12-09/CORRECTION.md
[release]: https://github.com/night-outlook/hybridclr_demo/blob/adb6d3e274e9b12b79649598aa7c3df05d70fb76/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R02_2026-12-09/SOURCE_RELEASE.md
[source-evidence]: https://github.com/night-outlook/hybridclr_demo/blob/adb6d3e274e9b12b79649598aa7c3df05d70fb76/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R02_2026-12-09/SOURCE_HOST_EVIDENCE.md
[observer-doc]: https://github.com/night-outlook/hybridclr_demo/blob/adb6d3e274e9b12b79649598aa7c3df05d70fb76/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R02_2026-12-09/OBSERVER.md
