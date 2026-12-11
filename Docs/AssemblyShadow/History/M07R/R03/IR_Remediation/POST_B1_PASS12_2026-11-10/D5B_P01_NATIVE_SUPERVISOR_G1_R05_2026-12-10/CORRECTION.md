# G1 R05 timing corrections

Primary consumed the [R04 independent return](../D5B_P01_NATIVE_SUPERVISOR_G1_R04_INDEPENDENT_REVIEW_2026-12-10/INDEPENDENT_REVIEW.md) at `47dff8f73d2bea29ca4de2d4547c711f52f91aa2`. G1-IR-03 and G1-IR-04 await independent adjudication. G1-IR-01 remains Closed_SourceOnly for orchestration, G1-IR-02 remains Closed_SourceOnly for worker clock history and terminal cleanup denial, and N-01 remains resolved.

## G1-IR-03 · One timing origin for both phases

The compare/exchange on backend first_fault_ns still latches invalidity. Only its winner writes first_fault. A reader can see the timestamp before the reason and must never wait. Every proposal, after clamping to the original armed cutoff, reduces a separate atomic earliest_fault_ns **before** reducing cleanup_deadline_ns. Both reductions use strong compare/exchange. A retry requires another real, strictly earlier publication from bounded callers. The extra field is initialized even on partial setup and checked for lock-free operation. No external wire or receipt field was added.

The worker loads the supplied final limit with acquire ordering and then reads the timing origin. If it sees a fault-derived final reduction it can also see its preceding origin reduction. If it sees the origin first it can enforce both ceilings immediately. While the winner is still publishing, the latch supplies a fallback. With the minimum of the nonzero latch, origin and armed attempt cutoff denoted by tau, the latest gate computes

- TERM end at tau + 5 seconds.
- Final end at the earliest of tau + 10 seconds, a supplied nonzero final cap and first KILL start + 5 seconds.

Addition saturates. A supplied cap never invents a fault time. Equality at final denies the operation permanently. A single checked worker sample and a fresh limit check precede signal selection. Equality at TERM end selects KILL, as does an already published KILL start. Worker and controller proposals for KILL start can only reduce it. KILL still needs a fresh time gate before submission. No new allowance starts on a delayed call.

A successful poll reservation refreshes the phase and final limits together. While signal authority remains open, a pending KILL or due escalation requests a zero timeout. Before that point the duration also respects the remaining TERM interval. After signal authority closes the final cap and event slice bound draining. Polls remain charged. There is no scheduling or syscall-completion guarantee.

The reverse publication order matters too. If the worker loses with an earlier time, backend_fault_time merges that minimum into the shared clock during process monitoring, completion and controller sampling. The diagnostic winner remains intact. A missing matching reason still follows the existing fail-closed protocol classification. The timing record alone cannot establish a reason.

## G1-IR-04 · One controller watermark

Bootstrap validates the initial clock before releasing boot. A bad initial reading takes the STOP path. Every later main-owner read occurs in controller_sample. This covers loop ticks, both arms, dispatch and final live observations. Zero, UINT64_MAX and rollback return a terminal denial using the last valid attribution. Equality is legal only within budget. A valid reading advances the watermark before checking interruption, the original cutoff or a concurrent fault. Setup and attempt attribution are clamped separately. A rejected arm cannot hide a higher sample. An Observe arm uses setup bounds until observe_go publishes the separate observation budget.

The sampler imports backend timing, earlier KILL and supplied final limits in addition to shared invalidity. It rejects an observed final boundary even if the pure reducer has completed. Both arm routes recheck the shared fault before release. A valid setup timeout can spend only the remainder of its original cleanup interval. A faulty or expired observation goes directly to stop_and_exit.

TERM and KILL dispatch explicitly sample on the controller thread. The reducer incorporates a competing earlier fault and KILL time again at dispatch. A delayed TERM may require immediate KILL or STOP. The backend receives the original fault and checked phase time. The internal g1_backend_command signature now takes a fourth argument. It performs no clock read. STOP accepts zero without consulting time. On poll exhaustion the controller uses its watermark. publish_stop sets driver stop, commands STOP on an initialized backend and atomically cancels the store before failure exit 70. No join, signal, wait or I/O was introduced in the controller.

These are checks on observed publications and each owner's samples. They impose no cross-thread sample order, cannot recall submitted work and cannot promise shutdown of a blocked system call. No descriptor disposition, claim, signal target, exact-child wait, storage or receipt eligibility rule changed. Conditional authority still requires the same live supervisor's timely clean acknowledgement and actual normal exit 0.

## Regressions

The existing worker cases are retained. Eleven new traces model before/equal/after phase decisions, final refusal, attempt clamping, competing poll duration, independent caps, pending escalation, a partially published reduction and early KILL. The backend race checks both the winner and the minimum. Clock and driver test fixtures initialize the new field.

The new controller harness includes the exact current loop extracted during compilation. It caps execution at two iterations and eight clock reads per case. It exercises both arms across Observe, Qualify and Call, then TERM and KILL, invalid samples, abandoned reads, concurrent faults, reverse publication, tighter caps and final checks. The test records real driver STOP publication, backend command and store cancellation. Sleep and termination are replaced. Section collection and a complete symbol check exclude production entry points and process and file operations before the harness runs.

The independent probes remain separate. The original seven worker cases use the normal initialization symbol set. The R04 supplement uses its two extra required backend exports. Its harness bytes stay unchanged, including the historical line-number comment. Regenerate loop.inc from the corrected driver. SOURCE_HOST_EVIDENCE.md records the exact line range and digest. Only the new controller test additionally links the real atomic p01_store_cancel. No actual Darwin operations, supervisor entry or reader execution follow from this evidence.
