# G1 R03 independent source review

**ReturnRequired** · D5B-P01-NATIVE-SUPERVISOR-G1-R03 · 2026-12-10 · America/Los_Angeles

**G1-IR-01 is closed for orchestration at source level. G1-IR-02 blocks the G1 pass.** After successful worker creation, the backend can resume closing descriptors after it has already observed the cleanup limit. Its normal action checks can also accept consecutive decreasing samples without recording a fault. The worker code predates R03. The R03 pre-worker abort stops correctly.

Return to **Primary Implementation** for the worker correction. G2 remains blocked. No Local assignment.

## Exact subject

Repository [night-outlook/hybridclr_demo](https://github.com/night-outlook/hybridclr_demo) on `codex/assembly-shadow-r01b-h1`. Each row after the first has exactly the preceding row as parent.

| Publication | Commit | Tree |
| --- | --- | --- |
| Incoming R02 independent return | [`459e10c9ca7c3c74b323fb4442bb92198b8b4828`](https://github.com/night-outlook/hybridclr_demo/commit/459e10c9ca7c3c74b323fb4442bb92198b8b4828) | `6e7064e4265e9e44f85960369060ac67df835f97` |
| Corrected R03 source P | [`d1447bc31afde06c00a7350548b53845191be24b`](https://github.com/night-outlook/hybridclr_demo/commit/d1447bc31afde06c00a7350548b53845191be24b) | `9dd8826a4bb3ca61bd880efb8107b5219bb4856a` |
| Evidence and handoff H | [`8cf25133ccb7e1bbb803a2c699302a5d2742ddc6`](https://github.com/night-outlook/hybridclr_demo/commit/8cf25133ccb7e1bbb803a2c699302a5d2742ddc6) | `45ff04a5dc8a518d530ce8200804359cd153c4ea` |

I read the [README][readme] and [handoff][handoff] at H first, followed by the [request][request], [correction][correction], source identities, current evidence, [R02 return][previous] and retained specifications. All source locations below refer to `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/` at P. [Findings](FINDINGS.json) and [independent evidence](INDEPENDENT_EVIDENCE.json) give the machine-readable verdict and artifact pins.

## G1-IR-02 · P2 · New finding in the existing worker

The [review request][request] requires ownership through successful as well as failed thread creation and preservation of the earliest cleanup limit. The [current handoff][handoff] retains the spawned worker's existing obligations. The [source release][release] lines 53–57 require refusal on clock rollback and preserve first-fault and early-KILL limits across workers. The [original review criteria][r01] line 18 cover rollback across workers. The [correction][correction] confines its new sampling claim to orchestration. Both counterexamples below concern successive observations by **one backend owner**. Neither requires ordering different threads' samples.

### 1. A worker resumes cleanup after observing expiry

1. In [driver.c lines 874–901][setup], successful thread creation transfers ownership. If the launch check then hits the setup cutoff at 220 seconds, orchestration publishes the fault and withholds `launch_ready`. It leaves the worker responsible for the slots.
2. The [waiting worker][worker] can see that fault with no start and before any STOP. It goes to `finish` and calls `close_all` at lines 975–977. The first fault at 220 fixes the outer cleanup end at 230.
3. In [action_allowed][action], a sample of 230 records `cleanup_expired` and denies the action. [close_all][close] keeps iterating. The next call ignores the recorded expiry and a sample of 225 grants permission again. Ten later closes were submitted to inert doubles after the denied first slot.
4. If the first close starts at 229 and its post-check sees 230, `close_owned` discards that denial. A subsequent 225 permits all ten remaining closes. The result simultaneously reports expiry, all slots closed and a final time of 225, earlier than the first close check. The code takes that final sample directly at line 540.

This is new work after observed expiry. No cancellation of a pending syscall is assumed. In both cleanup cases the original fault stayed at 220. [backend_clean][facts] rejects that fault and the expiry flag. **The cleanup breach does not demonstrate clean acceptance.** The early-KILL helper variant also reopens at 224 after observing 226, with synthetic KILL time 221. That variant tests the shorter bound directly, without asserting an actual pre-start escalation schedule.

### 2. The same owner can miss a rollback before creation

With start published, RUN, no fault, t0 of 200 and end of 500, the [two normal gates][worker] at lines 895 and 911 both return true for 250 then 249 seconds. The first sample leaves no watermark in `worker_context`. The second check sees an in-budget value and records no fault. Assuming successful intervening signal-mask and roster checks, the source can proceed to the creation call at line 913. The [timed-fact validator][facts] checks stored milestones. It never receives those two action samples. A later valid fork-return timestamp cannot establish their order.

The helper results were executed. The subsequent production path is a source inference. No fork, real thread entry, supervisor acceptance, actual rollback on Darwin or real descriptor operation was exercised by this probe.

### Independent focused evidence

I compiled [worker_gate.c](probes/worker_gate.c) against P outside the source directory. It includes P's `init_backend_test.c` and thereby the unchanged backend definitions. It runs the real initializer, clock conversion, fault publication and static gate/close helpers. The 1:1 clock, roster, pipe, queue, descriptor and signal dependencies are inert. The probe sets the worker claim, start or fault fields explicitly. A 32-tick cap applies per case. P's full `check_init_symbols` gate passed before each run. Section collection excluded the production worker and native process operations.

| Scenario in seconds | Expected | Both normal and ASan/UBSan |
| --- | --- | --- |
| RUN 250 → 251 | Allow both | Passed |
| RUN 250 → 249 | Refuse second, latch fault | **Both allowed, fault 0** |
| Cleanup 221 → 222 → 223 | Close 11 | Passed |
| Cleanup remains at 230 | Close 0 | Passed |
| Cleanup 230 → 225 | Close 0 | **Closed 10** |
| Cleanup 229 → 230 → 225 | Close 1, stop | **Closed 11, final 225** |
| KILL at 221, cleanup 226 → 224 | Close 0 | **Closed 10** |

Both probe runs exited 1 against the contract expectation of 0. Each produced three passing controls and four failed expectations. Standard output was identical and standard error was empty. All four compile and symbol commands exited 0. These six commands are separate from the supplied 128. See [commands and hashes](probes/PROBE_RESULTS.json), [normal output](probes/normal_run.stdout.txt) and [sanitized output](probes/sanitized_run.stdout.txt). To reproduce, use the recorded build argv with the reviewed source as cwd, substitute the probe and output paths, then apply the pinned runner's symbol check to each complete `nm` output before running the corresponding binary with the recorded environment.

### Required correction

- Give the backend worker a checked time history across action gates, fault attribution and recorded timestamps. Reject unavailable, invalid and decreasing samples. Preserve the earliest applicable original cutoff, permanent fault, and any tighter supplied or KILL bound. A later good sample cannot restore normal authority.
- Make observed cleanup expiry terminal for further submissions, including after a post-close denial. Preserve unattempted and uncertain slots. Prevent a later raw sample from supplying a misleading final-close time. Retain exclusive wait and signal ownership and existing bounded operation counts.
- Add finite inert regressions for the two normal gates and both sides of a close after transfer, including a shorter limit, STOP, invalid samples and positive controls. Preserve the separate pre-worker tests. Repeat the exact-source suite and focused refusal expectations in both builds and return a new immutable source/evidence pair.

## G1-IR-01 · Closed for orchestration

**Sampling and first fault.** [worker_guard][guard] rejects zero, MAX and rollback at the previous valid watermark, with a 1 ns fallback. A valid sample updates the watermark and reaches the original active cutoff check. The fault path clamps late attribution and preserves the shared minimum. The backend fault slot uses a first-winner comparison, so competing timestamps need not be identical. The pre-worker callback intersects both limits. The [synchronous initializer][init] and its configuration, audit, pipe and state helpers have no remaining nested time read. The timebase is initialized during bootstrap. [setup_backend][setup] checks before initialization and after every return, including errors. A denied first check touches no slots. A clean post-check with an error uses that checked time. Thread-creation failure uses the checked fault helper.

**Ownership.** Partial setup stays with orchestration until successful creation. A permanent fault, no submission and one exclusive claim are required for [abort_setup][abort]. No inline worker runs. [setup_close_time][setup] checks the original shared fault plus 10 seconds, earlier KILL plus 5, tighter backend deadlines and STOP. Each of at most 11 acquired slots is checked before and after its close. Either denied check ends the loop. An uncertain close leaves −2 and receives no retry. A fully checked nonempty set alone receives a final-close timestamp. FINISHED and release of `done` indicate owner termination. The [caller][handover] requires acquire of `done` before consuming initialized results. Successful creation retains worker ownership even after launch refusal. G1-IR-02 concerns what that owner subsequently does.

**No recovery to clean launch or completion.** Only a successful post-create guard can release `launch_ready`. The [controller][controller] rechecks the original setup limit, its arm sample, the shared fault and prepared state before its single submission. Backend start checks command and fault. The [live exit check][exit] requires accepted control state, fresh in-budget time, completed owners, fault-free process, packet and retention. The synthetic test also supplies otherwise favorable final facts after a refusal.

| R02 trace after checked 190, then recovery sample 200 | R03 boundary | Both modes in both builds |
| --- | --- | --- |
| 185 | Post-init rollback | CLOCK 190, launch withheld |
| 210 | Post-init advances to 210, simulated creation succeeds, launch check sees 200 | CLOCK 210, launch withheld |
| UINT64_MAX | Invalid post-init | CLOCK 190, launch withheld |
| 230 | Original setup end 220 | SETUP 220, launch withheld |

The R02 initializer traces were static. R03 executes the actual common setup helper and initializer with doubles. There are zero hidden initializer ticks in every row. The two mode labels exercise the same helper. The cases do not drive a concurrent controller, production worker or two complete mode flows. The successful-create double explains why the supplied cases do not reach G1-IR-02.

**R02 completion safeguards remain effective.** [Private I/O][guard] consumes the thread-local status and checks time, counts and close state. [Snapshot and retention][snapshot] use checked timestamps, invalidate a changed terminal fault and clear event completeness on denial. A provisional clean value for validation precedes snapshot construction. Final clean flags are recomputed before release of `process_done`. A failed snapshot skips retention. A late or faulted acknowledgement cannot publish clean retention. Observe also requires successful checked result storage and no shared fault. The four original completion refusals and the positive controls are preserved. N-01 remains resolved. The observer document is byte-identical to R02.

## Independent replay and integrity

I reconstructed the 46 files at P in a fresh Linux source directory and checked lengths, SHA-256, framed Git blob IDs, tree membership and modes before execution. The six document pins and manifest complete the 53-file source publication check. The sole-parent B → P change adds nine paths and modifies four. Forty earlier source files are unchanged. The worker from P `backend_darwin.c` line 313 through EOF equals R02 from line 297. The source changes introduce no material regression identified in the corrected boundary.

P → H adds 268 paths and prepends two entry points. I checked the complete earlier suffixes and new prefixes, the 269 contract pins, the contract's Git identity and the unchanged Tools tree. The 323 verified identities comprise 46 sources, 275 packet files and two entry points. I compared the 265 R02 artifact pins plus its evidence record to the consumption index, reread the prior report, findings, traces, evidence, summary and probe results, and compared the prior stream metadata to those pins. The original R02 harness and the Primary mutation were assessed from records. I did not rerun those historical builds.

~~~text
python3 -I -B test_source_host.py --evidence-dir /absolute/path/to/new-output --sanitizers
~~~

[Independent invocation](replay/COMMAND.json) · [Outer result](replay/RESULT.json) · [All command records](replay/source_host/SUMMARY.json) · [Case comparison](CASE_COMPARISON.json) · [Integrity checks](INTEGRITY_CHECKS.json)

| Check | Independent result |
| --- | --- |
| P runner on Linux x86_64, Python 3.12.16, Debian cc 14.2.0 | Exit 0, 128/128 expected outcomes, outer streams retained separately |
| Inner commands | Names, argv after temporary build prefix normalization and statuses agree. All 256 streams match Primary byte for byte |
| Initialization | 26 × 2 labels per build, 2,122 checks, 4 positive rows and 48 refusals, zero failures per build |
| Completion | 34 cases, 1,310 checks per build. All 68 case outputs match the prior independent hashes |
| Preparation sensitivity control | Verified 12 commands, 24 embedded streams and reconstructed one-line mutation pin. Mutant exit 1, 366 failed assertions. Each of eight affected rows acquired one hidden tick and permitted launch with no fault |
| Input stability | All 46 pins unchanged after replay and after the probes |

The mutation is a pre-freeze sensitivity control on a modified copy. The corrected preparation outputs match the P runs. Fixture subjects 1–8 returned 2 and 9 returned −15 as expected. Subjects 10–12 stayed unrun. The R05 literal remained inert. The completion and initialization sanitizer builds use O2. The older sanitizer suites use O1. Leak detection was disabled. The runs provide no leak, race or scheduling qualification.

## Retained scope and limits

- **S · Exact source.** The direct-parent design, READY/registration/GO sequence, exclusive direct-child wait, no signalling after reap, bounded input and separate capture remain in place. The reader source, launch spec, seven-argument canonical encoding and 51,953-byte literal match the accepted pins. The C array adds only its terminating NUL. Input remains 1–4,096 approved bytes, stdout and stderr retain their respective 32,769 and 4,097 byte acquisition caps including probes. Any stderr invalidates. Finite observation still depends on independent provenance and closure. No new authority follows from an observed digest or a containing-file match.
- **S · Retention.** The exclusively consumed stable scope, six bounded files, no retry or reload and unresolved-close rules stand. A persisted ConditionalCandidate is unadjudicated evidence only. Acceptance requires timely clean acknowledgement by the live controller and actual normal exit 0 of that same supervisor. A stored record alone grants no authority. Private custody, namespace continuity and durable no-reset assumptions still need independent support.
- **H · Source host.** The evidence covers Linux tests, declaration-only compilation and the bounded scripted helpers described above. It establishes the helper outcomes and leaves production scheduling, real effects and platform behavior untested.
- **A · Actual candidate and Darwin APIs.** NotRun. No SDK build, actual API fixture, bootstrap qualification or source-to-binary trust decision.
- **M · Current Mac and applicability.** NotRun. No synchronization, installed-runtime observation, private-anchor or archive access, reader invocation, operational cleanup or reuse, provider contact, Unity/Player work or Local publication.

The accepted reader, method, runtime-plan, invocation-data and proposal passes, private-anchor facts, prior evidence and existing objects are preserved. Both Local-owned Git blobs remain unchanged. This publication adds only this independent directory. The containing commit and tree are bound by external readback to avoid a self-reference.

**BindingBlocked · provider adapter Unavailable · CLOSED_NO_LOCAL_EXECUTION.** No T-01–T-05 premise adopted. PE-02 remains independently required. All 25 actual rows stay open, with 20 Unknown and CQ-03/05/06/09/10 Unsupported only for the unchanged R04 recipe. Runtime admission and caller qualification remain NotEstablished. Reader decision remains NotReady. G2 remains blocked pending an independent G1 source pass.

**ReturnRequired. Return to Primary Implementation and stop.**

[readme]: https://github.com/night-outlook/hybridclr_demo/blob/8cf25133ccb7e1bbb803a2c699302a5d2742ddc6/Docs/AssemblyShadow/README.md
[handoff]: https://github.com/night-outlook/hybridclr_demo/blob/8cf25133ccb7e1bbb803a2c699302a5d2742ddc6/Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md#L1-L31
[request]: https://github.com/night-outlook/hybridclr_demo/blob/8cf25133ccb7e1bbb803a2c699302a5d2742ddc6/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R03_2026-12-10/INDEPENDENT_REVIEW_REQUEST.md
[correction]: https://github.com/night-outlook/hybridclr_demo/blob/8cf25133ccb7e1bbb803a2c699302a5d2742ddc6/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R03_2026-12-10/CORRECTION.md
[previous]: https://github.com/night-outlook/hybridclr_demo/blob/459e10c9ca7c3c74b323fb4442bb92198b8b4828/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R02_INDEPENDENT_REVIEW_2026-12-09/INDEPENDENT_REVIEW.md
[release]: https://github.com/night-outlook/hybridclr_demo/blob/8cf25133ccb7e1bbb803a2c699302a5d2742ddc6/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R03_2026-12-10/SOURCE_RELEASE.md#L51-L57
[r01]: https://github.com/night-outlook/hybridclr_demo/blob/8cf25133ccb7e1bbb803a2c699302a5d2742ddc6/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/INDEPENDENT_REVIEW_REQUEST.md#L18
[setup]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L851-L901
[worker]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L864-L978
[action]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L414-L466
[close]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L494-L541
[facts]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L365-L436
[guard]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L237-L293
[init]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L257-L312
[abort]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L215-L254
[handover]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L978-L997
[controller]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L1228-L1289
[exit]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L1107-L1123
[snapshot]: https://github.com/night-outlook/hybridclr_demo/blob/d1447bc31afde06c00a7350548b53845191be24b/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L561-L783
