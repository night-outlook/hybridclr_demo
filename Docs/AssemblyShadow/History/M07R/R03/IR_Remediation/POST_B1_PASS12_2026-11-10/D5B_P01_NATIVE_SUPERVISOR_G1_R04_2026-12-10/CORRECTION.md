# G1-IR-02 backend worker timing correction

Primary requests independent adjudication. The R03 independent return at `d0e72b2e74a3ddee3e45743758cf436663e4b57b` closed G1-IR-01 for orchestration at source level and preserved N-01. All 128 prior replay commands matched their expected outcomes. The separate worker probe failed four of seven expectations in each build. R03 source `d1447bc31afde06c00a7350548b53845191be24b` had no elapsed-time history in worker_context and treated observed cleanup expiry as a reportable flag without enforcing it at the next slot.

## One worker history after transfer

The R03 driver, setup abort, clock conversion, production build list and public interface are preserved. The only production file changed is backend_darwin.c. Its worker_context is private to one worker.

| Code | Rule |
| --- | --- |
| worker_read_time | The sole elapsed read in the worker call graph. First post-start sample must reach the release-published t0. Equal samples are allowed. All valid samples advance the watermark, including observations made for fault publication or timing facts. Zero, MAX and rollback permanently deny this worker further operations. |
| worker_limits and action_allowed | Every granted gate has a valid sample. Evaluate STOP, operation exhaustion, attempt timeout and cleanup limits. At or beyond the attempt end, latch TIMEOUT at the original end. Normal work stays denied. The generic gate can grant bounded cleanup. Reaching the cleanup limit sets cleanup_expired and permanently stops work. |
| worker_timestamp and worker_fault_now | The same history covers fork return, READY, EXEC, EOF, signal return, reap and final closure, as well as fault-only paths. A denied fact receives zero. Input closure uses the already checked post-close timestamp. The KILL call uses the refreshed gate time. No later good sample can fill in an earlier missing timestamp. |
| reserve_call and poll_events | Recheck limits before charging a submission. Crossing the reserved threshold with no prior fault takes a checked fault sample and refuses that submission. A subsequent cleanup operation needs a fresh gate and remaining allowance. A successful reservation publishes its effective limit to the worker's poll calculation. No increase to any call cap. |

A bad first tick after start attributes CLOCK to t0. Later invalid ticks use the previous valid watermark. Without a prior valid time or armed start the first clock fault falls back to 1 ns. A previously latched fault keeps its metadata when a later tick is unusable. The worker stops even then. The conditional fault path at a rejected worker claim accesses only private and atomic state. No slot or result belongs to the losing claimant. The controller's command-time read belongs to the controller. This change imposes no global total order on samples from different owners.

## Cleanup limits and descriptor facts

The worker intersects the original fault plus ten seconds, any earlier armed attempt bound plus ten, an earlier supplied cleanup deadline and KILL-start plus five. Addition saturates. The zero pre-start attempt deadline is not an expired attempt. An already faulted owner can therefore close slots after a refused launch within the original budget. Fault time and reason retain the existing first-winner publication. A subsequent claimant carrying an earlier original time now proposes its shorter absolute cleanup deadline even when it loses the fault CAS. This supersedes the older statement that only the winner and controller commands propose limits. Strong CAS retries still require strictly earlier real publications from bounded callers.

close_owned checks both sides of the syscall. A successful close leaves −1 even if the post-check denies further work. A failed close records errno and −2, with a checked fault observation and no retry. A refused pre-check leaves that and later slots untouched. close_all stops on terminal denial, including on the last slot. Only an entirely closed set without uncertainty and with a checked completion earns all_parent_pipes_closed and final_close_ns. It reuses the last successful post-check or checks a fresh sample if all slots were already closed.

After a terminal denial, a later helper call cannot resume sampling or submit more work. This also covers the final close loop reached after a denied earlier action. Local bookkeeping still preserves known creation, wait and descriptor dispositions. A created child without a confirmed reap remains ownership_unresolved. The same worker exclusively signals and waits and the child path is unchanged. A pending syscall can outlive the decision. No cancellation, guaranteed reap or real-time scheduling claim follows.

## Review counterexamples and coverage

| Modeled input in seconds | R03 observed in each build | R04 requirement |
| --- | --- | --- |
| RUN 250 then 249 after t0 200 | Both checks allowed | Second gate denied, CLOCK at 250 |
| Fault 220, then 230 and 225 | 10 closes | No closes |
| Fault 220, then 229, 230 and 225 | 11 closes, final time 225 | Only the first close, no complete-set claim or final time |
| Fault 220, KILL 221, then 226 and 224 | 10 closes | No closes |

All cleanup examples retain fault 220. The independent helper evidence demonstrated additional operations on an already invalid attempt. It did not demonstrate clean acceptance. Reaching an actual creation call after the two gates was a source inference.

The unchanged seven-case reviewer probe and new 46-case harness include real C helpers with inert dependencies. The new suite covers mixed action, fault and timestamp sequences, equality, first-sample floor, invalid values, both close boundaries, terminal recovery attempts, earlier competing fault, changed reservation limit, STOP, shorter deadlines, operation limits, uncertainty and final-timestamp integrity. It uses at most 64 ticks per case. The earlier reviewer probe uses 32. Neither test invokes a production worker, real child, platform time, actual file descriptors or native process APIs. The source review must also inspect the unexecuted routing to the helpers.
