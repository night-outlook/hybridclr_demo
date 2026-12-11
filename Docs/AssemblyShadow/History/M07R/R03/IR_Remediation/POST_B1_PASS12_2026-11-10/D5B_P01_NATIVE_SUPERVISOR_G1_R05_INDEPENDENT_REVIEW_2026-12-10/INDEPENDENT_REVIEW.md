# Independent review of the G1 R05 native supervisor

**PassNativeSupervisorSourceOnly** · D5B-P01-NATIVE-SUPERVISOR-G1-R05 · 2026-12-10, America/Los_Angeles

**G1-IR-03 and G1-IR-04 close at source level.** No material findings or required source corrections remain for this pair. Both builds reproduced all nine R04 failures on the old source and corrected all nine on P, with the nine other supplemental controls intact. The original seven worker cases and 16 additional independent cases passed in both builds.

**Return to Primary Implementation and stop. G2 remains blocked.** This review grants no operational authority and assigns no Local work.

## Immutable subject

Repository [night-outlook/hybridclr_demo](https://github.com/night-outlook/hybridclr_demo), branch `codex/assembly-shadow-r01b-h1`. Each row after the first has the preceding row as its only parent.

| Role | Commit | Tree |
| --- | --- | --- |
| R04 independent return | [47dff8f73d2bea29ca4de2d4547c711f52f91aa2](https://github.com/night-outlook/hybridclr_demo/commit/47dff8f73d2bea29ca4de2d4547c711f52f91aa2) | `297c523fa5f32478aa92fcc0912e150447c73ee9` |
| Tested source P | [395c90ccd2144c6c20ff5f603cdfa425458fbcb1](https://github.com/night-outlook/hybridclr_demo/commit/395c90ccd2144c6c20ff5f603cdfa425458fbcb1) | `1319dbd7b29577f12255e135a931a7f61bd15554` |
| Evidence H | [8e38bf0537325ec49157a56f8aff126fee7c3611](https://github.com/night-outlook/hybridclr_demo/commit/8e38bf0537325ec49157a56f8aff126fee7c3611) | `c723e035a9aa2e54665a1e2fc81321fbb0a0d42b` |

I read the [README][readme] and [Primary handoff][handoff] at H first. The [request][request], [original findings][findings], [correction][correction], source release, state, observer clarification and five pinned specifications define the review. [Integrity checks](INTEGRITY_CHECKS.json) and [the verifier](verify.py) bind the decision to Git objects. The four remote heads matched the incoming handoff before publication.

P changes three production files and six test or runner files, adds seven packet files and preserves 39 source files. All 54 manifest entries and the manifest itself matched. The 48-file supervisor tree at P and H is `81b902e7f0b19690be5b9bcb0369de157712286f`. H adds 354 files and prepends two entry points. All 355 contract pins, the contract's own Git object, both complete prior suffixes and both Local-owned records matched. The 411 identities at H comprise 48 sources, 361 packet files and two entry points. I also verified all 299 R04 return files, 298 independent artifact pins, its prior source and publication manifests, and the twelve preserved state fields. The raw compiler banner retains the documented terminal blank line.

## G1-IR-03 · Closed_SourceOnly

The diagnostic winner and the cleanup clock now serve separate purposes. In [backend_darwin.c lines 119–165][fault], every proposal clamps to the armed end before competing for the latch. Only the winner writes its reason. Every proposer reduces the earliest time before reducing the final deadline. Both minima use strong compare/exchange. A delayed writer cannot increase either value.

[Worker checks][limits] read the supplied final cap before the earliest time. An acquire that observes a fault-derived final reduction also observes its preceding origin reduction or a tighter value. If only the origin has arrived, the worker derives both limits from it. If the winning timestamp is visible while its reason or reductions are pending, that timestamp still limits both phases. No reason is needed to deny work. The [driver merge][merge] imports the earlier proposal during process monitoring, completion and controller sampling even when the worker lost the diagnostic race. An unmatched origin cannot establish a specific reason or make the attempt clean.

For the earliest nonzero latch, reduced origin and armed cutoff, denoted by τ, TERM ends at τ + 5 seconds. Final permission ends at the minimum of τ + 10 seconds, any supplied final cap and earliest KILL start + 5 seconds. Addition saturates. A shorter supplied cap alone does not move the fault origin. At final equality the worker denies further submissions permanently.

[Signal selection][signals] refreshes limits using the checked sample. TERM equality, a pending KILL start or a KILL command selects KILL, with a fresh gate before submission. [Polling][poll] uses the charged reservation's refreshed limits. With signal authority open, the wait is zero when escalation is due or pending. Otherwise it fits the remaining phase, final budget and 10 ms event slice. After signal closure only the final budget and event slice constrain the duration.

| Ordered observations | R04 | R05 in both builds |
| --- | --- | --- |
| Capture 225 s wins, controller supplies 220 s, sample 225 or 226 s | TERM twice across separate cases | KILL in each case, winning metadata retained |
| Winner 224 s then 220 s, poll 1 ns before 225 s | 10,000,000 ns | 1 ns |
| Same earliest fault at the final 230 s boundary | Denied | Denied |
| Controller wins at 224 s and worker proposes 220 s | Additional R05 check | 1 ns one tick before the boundary, KILL at equality |
| Winner 220 s paused before reason, losing proposal 225 s fully published | Additional R05 check | KILL at 225 s, denied at 230 s |

The [extra cases](edges/normal_run.stdout.txt) also cover the earlier origin arriving before its final reduction, a due escalation, repeated KILL proposals and independent cap equality. These are ordered states at the gate. They imply no cross-thread sample order, recall of in-flight work or real scheduling deadline.

## G1-IR-04 · Closed_SourceOnly

[Bootstrap][bootstrap] checks the initial clock before publishing boot. The [controller sampler][sampler] rejects zero, UINT64_MAX and rollback. It advances the owner's watermark on every valid reading before interruption, timeout or fault handling. Fault attribution is clamped separately. It imports backend invalidity, the earlier origin, KILL time and final cap, and checks shared expiry even when the reducer has reached COMPLETE.

The [current controller loop][loop] uses this sampler for ticks, both arms, dispatch and final live checks. Observe stays on setup bounds until observe_go. Both arm paths recheck shared invalidity before release. An abandoned arm retains its high reading. TERM and KILL take a checked dispatch sample and repeat the reduction with competing publications. A delayed TERM can become KILL or STOP. KILL keeps its original checked start. The backend command interface has no hidden clock read. Poll exhaustion uses the watermark. [STOP][stop] publishes the driver flag, commands an initialized backend to STOP without another clock read and invokes [store cancellation][cancel] before failure exit 70.

| Controller readings, in seconds | R05 terminal decision in each build |
| --- | --- |
| Tick 219, arm 230, 218 or 0 | STOP at read 2 |
| Tick 220, TERM dispatch 230 or 0 | STOP at read 2 |
| Tick 220, TERM dispatch 222, next tick 221 | STOP at read 3 |

All six formerly missed decisions had zero modeled closes. The in-budget setup timeout control still permits one. The R04 [supplement](supplement/normal_run.stdout.txt) substitutes a return at the STOP decision, so its command column can show the preceding command. The [P controller harness](source_host/controller_sequence.stdout.txt) exercises real STOP publication and atomic cancellation with substituted termination and sleep. Its 56 cases include Observe, Qualify, Call, TERM and KILL, both fault orders, tighter caps and exit rollback.

The independent [extended harness](edges/edges.c) includes P's first clock read through its exhaustion epilogue with a one-iteration cap. Three invalid initial readings left boot clear. First-tick rollback and exhaustion stopped after two reads. Separate helper checks reached final expiry after reducer completion and under Observe's own cleanup allowance. The harness models the terminal decision, without executing the actual supervisor exit.

## Preserved scope and authority

- **G1-IR-01 stays Closed_SourceOnly for orchestration.** [Setup][setup] checks the clock around synchronous initialization. Pre-worker abort needs permanent invalidity, no submission and a single claim. Successful creation of the worker transfers ownership even if launch is refused. Consumption follows acquire of done.
- **G1-IR-02 stays Closed_SourceOnly for worker history and terminal denial.** [Worker timing and disposition][slots] preserve the armed floor, checked timestamps and irreversible refusal. A refused slot is untouched. Successful close records −1 even on a denied post-check. Uncertain close records −2 and errno without retry. A missing final timestamp cannot prove complete closure. The finite call reserves and ceilings stand.
- **Exclusive ownership remains intact.** The backend worker alone creates, signals and waits. Process registration and READY precede GO. Private input also requires exec observation, control EOF and normal authority. Signal authority closes before exact-child wait. No signal follows reap. A missing reap remains unresolved.
- **N-01 stays resolved.** The observer document matches R04. [Acquisition][observer] checks held and named identity after complete acquisition including EOF, with a further final comparison after the roster. Membership authentication and PE-02 remain external.
- **Receipt authority remains conditional.** [Packet classification][packet] binds the selected Partial result to actual normal child exit 2, the mandatory wrapper gap and closed flags. Nested semantics remain with the accepted reader. The [store][receipt] preserves exclusive stable-scope consumption, six bounded files and Unadjudicated, EvidenceOnly records. A Call candidate requires [timely, clean live acknowledgement][live] and actual normal exit 0 of that same supervisor. Stored bytes cannot authorize acceptance, reuse or retry. Qualify stays synthetic. Held-parent custody and retrieval continuity remain external.
- The accepted reader, method, runtime-plan validator, invocation-data validator and project-owned proposal passes stand. The reader and launch blobs matched at the accepted source, R, P and H. The exact seven arguments, environment, cwd and 51,953-byte literal plus the C terminator matched as data.

## Evidence and boundary

[Reproduction instructions](REPRODUCE.md) · [Case comparison](CASE_COMPARISON.json) · [Findings](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json)

| Fresh Linux evidence | Result |
| --- | --- |
| [P suite](source_host/SUMMARY.json) | 140/140 expected statuses, 280/280 raw streams identical to H. All 134 earlier command inputs and expected outcomes retained, plus six controller commands. |
| Setup and completion | 26 scenarios × 2 modes, 2,122 checks per build. 34 clock cases, 1,310 checks per build. |
| Worker and controller | 57 cases and 2,716 checks, then 56 cases and 686 checks per build. |
| [Worker](probes/PROBE_RESULTS.json) and [supplement](supplement/PROBE_RESULTS.json) | 7/7 and 18/18 per build. All run streams identical to H. |
| [R04 negative control](baseline_r04/supplement/PROBE_RESULTS.json) | Same three phase and six controller failures in each build. The original worker probe stayed 7/7. |
| [New independent checks](edges/PROBE_RESULTS.json) | 16/16 per build. Normal and sanitized run streams agree. |

The first P probe replay matched 20/24 raw streams byte for byte. Four complete nm listings differed only in address columns. All gates passed before execution. A [repeat with matched output-path length](replay/matched_path.json) matched all 24 streams byte for byte. Both sets are retained. No trace was normalized.

Linux tests used GCC 14.2.0, Python 3.12.16 and the selected ASan/UBSan subsets with leak detection off. Short fixtures 1–8 returned 2 and 9 terminated by SIGTERM. Fixtures 10–12 were excluded. There was no Darwin SDK build, actual platform or API qualification, production entry, private-anchor access, Mac operation, provider contact, Unity work, Local assignment or reader attempt. No scheduler, race freedom, hard shutdown or durability guarantee follows.

**BindingBlocked · adapter Unavailable · CLOSED_NO_LOCAL_EXECUTION.** No trust root adopted. Runtime admission and caller qualification remain NotEstablished. Reader scope remains NotReady. All 25 actual RA/CQ rows stay open. Twenty are Unknown. CQ-03/05/06/09/10 are Unsupported only for the unchanged R04 recipe. PE-02 remains independently required. Primary owns the returned source verdict. This review takes no G2 action.

[readme]: https://github.com/night-outlook/hybridclr_demo/blob/8e38bf0537325ec49157a56f8aff126fee7c3611/Docs/AssemblyShadow/README.md
[handoff]: https://github.com/night-outlook/hybridclr_demo/blob/8e38bf0537325ec49157a56f8aff126fee7c3611/Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md
[request]: https://github.com/night-outlook/hybridclr_demo/blob/8e38bf0537325ec49157a56f8aff126fee7c3611/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/INDEPENDENT_REVIEW_REQUEST.md
[findings]: https://github.com/night-outlook/hybridclr_demo/blob/47dff8f73d2bea29ca4de2d4547c711f52f91aa2/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R04_INDEPENDENT_REVIEW_2026-12-10/FINDINGS.json
[correction]: https://github.com/night-outlook/hybridclr_demo/blob/8e38bf0537325ec49157a56f8aff126fee7c3611/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/CORRECTION.md
[fault]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L119-L165
[limits]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L459-L513
[signals]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L797-L854
[poll]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L891-L945
[slots]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c#L435-L626
[merge]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L209-L236
[bootstrap]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L1205-L1221
[sampler]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L1095-L1131
[loop]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L1224-L1325
[stop]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L1081-L1093
[setup]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L859-L910
[live]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c#L1153-L1182
[cancel]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store.c#L744-L746
[receipt]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store.c#L515-L548
[observer]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/observer.c#L490-L623
[packet]: https://github.com/night-outlook/hybridclr_demo/blob/395c90ccd2144c6c20ff5f603cdfa425458fbcb1/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/packet.c#L405-L445
