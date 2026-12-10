# G1-IR-01 — synchronous initialization and fault-only teardown

**Primary disposition:** corrected for independent review, not independently closed. R02 independent publication `459e10c9ca7c3c74b323fb4442bb92198b8b4828` returned the same material finding. Its report, FINDINGS.json and SOURCE_TRACES.json distinguish the four **unexecuted** initializer traces from 120 successful replay outcomes and seven successful original harness commands. Its four earlier completion counterexamples stay corrected. N-01 was resolved by documentation only.

## Received-sample contract

The old initializer ran on orchestration before pthread creation. It rejected a zero tick but discarded any nonzero sample. No outer guard could compare against that lost watermark or reconstruct an expired setup. R03 deletes the redundant observation, rather than trying to validate a later value in its place.

* `driver.c:874–901`, setup_backend: guard before calling the real initializer. On refusal no setup slots are touched. Release-publish initialized atomics; guard again **even if init returned an error**. On a clean post-check and init error use that checked timestamp for SETUP. On thread-creation failure use the guarded fault helper. Only successful thread creation followed by a successful launch guard can publish launch_ready. A created worker must still be observed even if that final check fails.
* `backend_darwin.c:257–312`: lock-free, configuration and signal-state checks, two roster checks, input copy, five pipe pairs, queue and state advancement. None of the synchronous callees reads time. Timebase initialization remains a bootstrap requirement. Failure retains partially acquired slots with the caller; only the guarded abort below may release them. No unguarded internal unwind.
* `driver.c:262–293`: zero, MAX or rollback produces CLOCK at the previous valid watermark (fallback 1 ns); valid reads update it, including late ones. At or beyond the setup limit the first expiry is attributed to the **original** setup limit. No recovery can remove a latched fault. Active fault attribution retains the existing cutoff clamp. Cleanup permission is not clean eligibility.
* The controller separately checks launch_ready, its own arm sample, original cutoff and shared fault before submission. The live acceptance predicate still requires fault-free completion and retention. No faulted setup may earn clean exit from a later valid time or a persisted record.

## Ownership before a worker exists

R02 also called the worker entry synchronously on initialization, post-check or thread-creation failure. Its separate clock path could observe a cleanup limit at one descriptor, then see a lower value at the next. That is a source-level concern during an already invalid attempt, distinct from the four independent launch traces. Merely removing the initializer read would leave this second synchronous timing path.

R03 replaces both inline calls and the partial-init unwind with one close-only path. On failure before thread creation, transfer the original shared fault to the backend if not already latched. A fault published before backend_initialized must not wait for a worker that will never start. Without a fault no abort work is granted; STOP cannot release a clean result. `g1_backend_abort_setup` requires permanent fault, no submission and one successful exclusive claim. It never polls for start, creates a process or invokes the worker. A concurrent real worker is excluded by the caller's ownership rule; the CAS guards against a second claim, not arbitrary concurrent clients.

For at most 11 slots, `setup_close_time` calls worker_guard in cleanup mode before and after each attempted close. It intersects shared tau+10 s, any earlier KILL+5 s and tighter backend cutoff and refuses STOP. The first denied callback breaks the entire loop. No lower sample can reopen the next slot. An uncertain close records errno and -2 with no retry. Unattempted slots remain outstanding. Only an entirely closed, checked nonempty set earns a final timestamp from the last post-close check. An empty or incomplete abort does not manufacture a timed close fact. FINISHED/done denotes termination of the owner, not proof of closure, validity or a submitted attempt. The caller requires acquire(done) before using initialized results. A blocked operation can outlive the controller's decision; the existing no-join, no-retry and unresolved-outcome rules continue.

## Clock ownership beyond the initializer

Orchestration uses worker_guard directly and via private-I/O, observer callbacks, completion, snapshot, retention acknowledgement and setup close callbacks. Its fault publication calls g1_backend_fault with a supplied value; it does not read another clock. Store command submission, result retrieval and cutoff tightening do not transfer the storage clock to the submitter. store_clock is for the separate store worker. Only a successful creation dispatches the backend pthread entry. That worker keeps its own observations. Controller bootstrap, loop, arm, terminal and backend command observations belong to the controller. No global ordering of different threads' samples or new audit claim about all independent backend-worker timestamps is implied.

## Finite source-host model

The script supplies setup start 100 s, original end 220 s, initial watermark 180 s. Removing a read changes which guard receives the next value. The real clock conversion has a synthetic 1:1 timebase.

| R02 hidden value after 190 | R03 observed boundary | Required permanent outcome |
| --- | --- | --- |
| 185, then 200 | post-init rollback; cleanup at 200 | CLOCK 190; no launch |
| 210, then 200 | post-init saves 210; launch guard sees 200 | CLOCK 210; worker transfer simulated but launch refused |
| UINT64_MAX, then 200 | post-init invalid sentinel | CLOCK 190; no launch |
| 230, then 200 | post-init expired; cleanup rollback | SETUP 220; no restart at 230 or 200 |

The two new test translation units include the exact driver and backend. A counting wrapper forwards to the real initializer. Native setup, Mach time and pthread creation are inert doubles. The symbol check requires the real init, abort, conversion, timebase and fault exports; imports are allowlisted. Hard cap: 32 ticks per invocation of one scenario/mode, including recovery checks. The 26 cases run for both mode labels at the common boundary, not through two complete mode flows. Tests include monotone/equal controls; pre/post/launch invalidity and expiry; partial acquisition; create and close failures; an earlier shared fault; stop; a shortened KILL limit; and denial at a cleanup boundary followed by rollback. Synthetic otherwise-acceptable final facts challenge process_exit_ready after fault. This does not run a real worker, controller, reader, platform clock, signal, FD operation or production acceptance flow. Full replay details and the isolated one-line mutation control are in the evidence child.
