<!-- Exact publication evidence is bound by SOURCE_IDENTITY.json and SOURCE_HOST_EVIDENCE.md; development notes below do not claim a Darwin build. -->

# G1 Darwin backend mechanism notes — source stage only

This note describes the selected implementation in `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.c`,
`Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_darwin.h`, and its integration in `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver.c` and `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/main.c`.
It supplies a concrete native mechanism and its source obligations. It is not a
Darwin build, actual-API result, current Mac observation, runtime admission, or
permission to execute R05. No Mac operation was performed.

## Selected mechanism and interface

One project-owned C supervisor remains the direct parent. One dedicated native
worker owns the only `fork`, child setup handshake, `kqueue` registration, separate
pipe I/O, TERM/KILL calls and exact-child `waitpid`. The controller communicates
through lock-free C11 atomics, records the absolute deadline, and never joins or
cancels a stalled worker. The backend has no production implementation on a
non-Darwin target. A second worker claim or start cannot create another child.

Initialization prepares five pipes and a kqueue, copies the bounded input, checks
SIGCHLD policy, and validates a bounded complete roster of the supervisor's own
file descriptors. It may run with a controller already alive if every other
descriptor/signal owner is quiescent. After successful initialization there may
be no descriptor creation, duplication or reuse. An additional own-roster check
occurs immediately before `fork`. All pointed-to argv/environment/cwd storage
must remain immutable and alive until the worker publishes `done` or the entire
supervisor process terminates, even after a controller deadline.

The public interface is `g1_backend_clock_init`, `g1_backend_clock_ns`,
`g1_backend_init`, `g1_backend_start`, `g1_backend_fault`,
`g1_backend_command`, and the pthread entry `g1_backend_worker`.
`result` and raw buffers are worker-owned until an acquire load observes `done`.
Before that point the controller may use only the published atomics. Missing
worker completion means its final counters, buffers and status are unknown,
not zero. The integration validates the relation between timed facts and their
timestamps: a true timed fact with a zero, unavailable, or out-of-interval time
is invalid. An absent optional fact may have a zero timestamp. A later valid
clock cannot repair a missing earlier timestamp or make that event complete.

## Pre-exec setup and exec observation

The fork-calling thread blocks signals before creation. The child uses only
`getpid`, `sigaction`, `setsid`, `chdir`, `dup2`, `fcntl`, `close`,
`sigprocmask`, `read`, `write`, `_exit`, and `execve` plus ordinary C arithmetic
and accesses to prepared storage. It does not allocate, format messages, open
paths other than the direct exec target, call a framework, reconstruct argv, or
return into the supervisor's parent path.

The child resets catchable signal dispositions, creates its own session/group,
sets the exact cwd, maps three prepared pipe ends to descriptors 0/1/2, clears
their close-on-exec bits, and closes every descriptor in the previously proved
finite range except the private READY and GO ends. The status writer is
close-on-exec. The GO read end is explicitly closed before `execve`. Exact
argv/envp arrays are passed through unchanged. Each report writer submits at
most 64 writes, including interrupted calls, and the GO reader submits at most
64 reads. Exhaustion exits through the finite failure path. With the numeric
descriptor ceiling 4096 and the compile-time signal-count check, the application
pre-exec path has a conservative 4500-operation ceiling. This count does not
claim to bound libSystem's own atfork internals or kernel scheduling.

The fixed 20-byte setup record reports successful completion of the reviewed
setup path. The parent checks its magic, stage, kind and direct-child PID. Only
after successful `EVFILT_PROC` registration for `NOTE_EXEC | NOTE_EXIT` and the
READY record does it send the single GO byte. Before input delivery it requires
READY, `NOTE_EXEC`, status-pipe EOF, no observed exit, no first fault, and an open
attempt budget. Status EOF alone never proves exec. The fixed control buffer
allows the READY record plus a possible exec-error record and one overflow
probe. A failed or malformed setup/exec record permanently invalidates the run.

XNU's proc filter observes only events after registration, and aggregates flags.
Consequently registration-before-GO is necessary; exec and exit may appear in the
same event. XNU can emit NOTE_EXEC after the image replacement point even when a
later activation/signature failure terminates the task. The implementation
treats NOTE_EXEC as an exec transition, not proof of Python startup, useful
execution, input consumption, or reader success. Actual wait and complete
capture remain separate requirements. [P1, P2, P3]

## Direct-child ownership and the no-reap boundary

The ownership anchor is the conjunction of creation by the reviewed parent,
the kernel parent/child relationship, successful native session setup, the
parent's default SIGCHLD policy with no `SA_NOCLDWAIT`, sole wait ownership,
and keeping the leader unreaped. It is not a bare PID string or a later process
lookup. No process search, reattachment or target inference is performed.

Apple XNU `xnu-12377.1.9`, commit
`f6217f891ac0bb64f3d375211650a4c1ff8ca1ea`, supplies a concrete source basis:

* `kern_fork.c` PID allocation excludes identifiers present in the process,
  process-group and session tables, including zombie processes.
* `kern_exit.c` retains the ordinary direct-child zombie for its parent unless
  the special no-child-wait/dead-parent cases apply. `reap_child_locked` removes
  group membership and the PID hash entry during reap.
* `kern_proc.c` keeps process-group membership until that removal and destroys a
  process group only after its membership becomes empty.

Thus the unreaped direct child anchors both its PID and its privately established
PGID for the signal decisions covered by this source model. Before READY the
worker may signal only the direct child positively; after READY it may signal
the exact negative PGID. It never uses PID 0 or -1. Signal errors are recorded,
not translated into proof of extinction. The public kill path can return an
error for a group containing only zombies; that remains a factual result. [P4,
P5, P6, P7]

Only this worker calls `kill` and `waitpid`. It permanently sets `signals_closed`
before the first possibly reaping wait call, either after all necessary streams
have EOF and the exit event has arrived, or after its final KILL call returns.
It performs no later signal, including after a later timeout or close fault.
Every wait selects the positive direct-child PID with `WNOHANG`; a positive
terminal wait is retained once as the raw native status. `ECHILD`, unexpected
status, an unresolved wait, or missing ownership remains invalid. Exit versus
signal is preserved; a signalled child also latches a backend fault. [P5, P8]

## Threaded fork and the bounded controller

Apple's fork manual explicitly restricts post-fork library use to documented
safe operations. Its signal manual lists the operations used here as
async-signal-safe. This does not remove the runtime dependency: Apple's Libc
`fork` invokes libSystem preparation, parent and child handlers. libSystem
preparation holds locks in dyld, malloc, pthread and other components; its child
handlers also do runtime work before application code resumes. [P1, P9, P10]

Therefore placing `fork` in a worker is necessary but not sufficient for a
bounded controller. During an outstanding fork, the controller must avoid
allocation, stdio/locale formatting, dynamic loading, application locks that
intersect those handlers, and any other lock-dependent runtime path. Its clock
is initialized beforehand; its data and fixed result storage are prepared
before submission. Potentially blocking observation, storage, close and native
process operations stay outside the sole controller context. Any final process
termination must use the reviewed native shutdown path without `exit`/stdio
flush or an unbounded join. The exact dependency/build review must establish
that its chosen clock/atomics/controller calls do not need held atfork locks.

The source backend cannot guarantee cancellation of a pending kernel call or
native worker, execution scheduling, immediate signals, process extinction, or
reap. A controller may reach a bounded unresolved decision while an operation
is pending. An action checks the admitted clock and STOP before submission;
there is still an ordinary scheduling/check-to-syscall gap. No claim of a hard
real-time kernel deadline is made. Completed late observations remain late.
If the controller terminates the supervisor while a worker is pending, current
custody/cleanup remains unresolved; no future numeric-ID signal is authorized.

## Descriptor proof and its limits

`proc_pidinfo(getpid(), PROC_PIDLISTFDS, ...)` is used only on the supervisor
itself, not to identify or rediscover a child. A fixed buffer holds 129 entries;
128 is the admitted roster maximum. An exactly full or malformed returned byte
count is refused. Every observed descriptor must be below the supplied numeric
ceiling, which cannot exceed 4096. All three standard descriptors must already
exist, so every newly created pipe endpoint is above 2.

The pinned XNU `proc_pidfdlist` implementation bounds copying by the supplied
buffer and enumerates actual descriptors under the process FD lock. A result
strictly below the buffer capacity is complete at that observation. The source
must additionally preserve the frozen descriptor-creation policy from that
observation through fork; neither a resource-limit value nor an isolated FD
snapshot establishes this by itself. The policy includes any admitted runtime
and atfork behavior. Kqueues are documented not to be inherited across fork, so
an `EBADF` when closing an absent child-side slot is expected. Other child close
errors prevent exec. Parent close errors are not retried because disposition
may be uncertain. [P2, P11]

## Timing, finite I/O and late completion

The continuous Mach clock includes sleep. Timebase initialization is separate;
the conversion uses checked integer arithmetic and fails closed on overflow.
Start refuses a budget larger than 300 seconds. Every fault writer clamps a
timestamp at or beyond the armed attempt deadline to that absolute deadline
and classifies it as timeout, before claiming the first-fault latch. Thus a late
observation cannot acquire fresh cleanup time after an already expired attempt.
The controller must separately record observation delay. [P12]

The fault timestamp is the permanent invalidity latch. The winner then publishes
the fixed reason; a reader may briefly observe the timestamp before the reason
and never waits for publication. Cleanup commands only advance RUN→TERM→KILL→STOP.
Cleanup ends by first-fault+10s, an earlier supplied final deadline, and, once
KILL begins, KILL-start+5s. Repeated commands cannot restart a timer. The worker
can escalate when TERM reaches five seconds even if the controller's command
has not advanced. STOP prevents subsequent checked submissions; late fork
completion receives no GO or input and cannot clear invalidity.

Reads and writes are binary and nonblocking on the parent's ends. Input is
1–4096 bytes, handled by short writes with one monotonically increasing offset
and one final close. Successful writes establish pipe acceptance, not reader
consumption. Captured stdout is at most 32769 bytes and stderr at most 4097.
The final capacity byte is the overflow probe. Any stderr byte invalidates.
At a ceiling the stream closes explicitly; no discarded/unaccounted drain is
performed and no EOF is invented. EOF flags arise only from a zero-byte read.

Parent-side read/write counters include control pipes; the poll counter includes
kevent registration, kevent wait and exact-child waitpid submissions. Their
ceilings are 262144, 131072 and 65536 respectively. The last 1024 submissions in
each class are reserved for invalid-attempt cleanup. Exhaustion leaves explicit
unresolved ownership/capture/closure rather than expanding a budget. Child
pre-exec I/O is a distinct reviewed path and is not mislabeled as parent API
submissions. Native timestamps record observed fork return, setup/exec, input
closure, stream EOF, TERM/KILL call/return, reap and final descriptor closure.

The idle backend start loop is capped at 1048576 one-millisecond poll submissions;
the independent controller's setup deadline normally terminates much earlier.
All backend compare/exchange loops use strong operations. A failed iteration
therefore requires a real competing publication, not a spurious weak-CAS
failure. State progresses only through the nine NEW-to-FINISHED values; commands
only through RUN, TERM, KILL and STOP. In this integration the cleanup deadline
has one winning first-fault proposal and at most the controller's three command
proposals. The driver's minimum-first-fault helper also uses strong CAS; its
only writers are the bounded controller, orchestration and store paths. A
previous backend fault is merged as an immutable timestamp. These are finite
application transition/interference arguments, not scheduling guarantees.

## Integration architecture and evidence handover

The production CLI has exactly three public forms:
`p01-supervisor observe|qualify|call <requestSha256>`. `main.c` rejects a
non-Darwin production target. The whole request is acquired once from inherited
private pipe FD 3 with a 524288-byte cap plus one probe, decoded from explicit
wire bytes, and compared with the supplied SHA-256. Call acquires its exact
approved input once from FD 4 with a 4096-byte cap plus one probe. Request mode,
non-root real/effective owner equality, required references, exact input and
invocation pins are checked before process submission. A digest comparison
binds bytes; it does not authenticate a bootstrap, installation or authority.

Clock initialization, signal-state freezing, thread creation and fixed storage
initialization are explicit bootstrap obligations before the controller's
setup clock begins. The store and orchestration workers are created before a
release/acquire boot gate, and do no requested I/O before that gate. The main
thread then runs the only timing controller. Its running path uses fixed
control arithmetic, atomics, the initialized continuous clock, one-millisecond
`nanosleep`, and `_Exit`; it performs no filesystem operation, thread join,
stdio flush, process wait or process signal. Clock failure, regression or an
expired final budget ends in `_Exit(70)` after atomic STOP/cancel publication.
The bootstrap-to-controller transition and final process shutdown still need
the exact native release's dependency and scheduling review.

Orchestration owns every store prepare/finalize/deadline-tightening submission.
The controller can only publish shared invalidity/cancellation and backend
commands. This prevents concurrent producers from racing the store handover.
The store prepares all six output files and keeps its eight descriptors held
before backend initialization. All request, private-input, runtime-observation
or self-comparison opens and closes finish before this point. The store is idle
and all other descriptor owners are quiescent while initialization and fork
use the frozen own-FD roster. The native worker is created idle inside setup;
the controller arms the process attempt timestamp/deadline and immediately
releases the one-shot backend start. Frozen data has process lifetime.

Qualify uses only the finite same-executable native fixtures. Its argv is
`{self, "--g1-fixture", case, exact_R05_literal, NULL}` with the literal treated
as inert bytes. The self path must equal the supplied invocation path and the
bounded no-follow byte/SHA comparison must match the request. This comparison
does not authenticate the running bootstrap. Call uses the separately pinned
R05 invocation and exact input. No mode success starts another mode.

The first fault is permanent, shared, and reduced to the earliest known
timestamp. Each external fault is clamped to the original setup or attempt
deadline before a late observation can acquire cleanup time. Process cleanup
ends at first-fault+10 seconds, shortened by KILL-start+5 seconds. The controller
independently enforces this even after the pure control reducer has reached
COMPLETE. Store failures use their published factual failure time, and observer
first-fault callbacks latch immediately. An unavailable reason publication is
never a reason to wait or to clear invalidity.

Backend result buffers are read only after acquire(done). Before publishing a
clean process result, and again before building the storage snapshot, the pure
timing validator checks every declared timed fact in `[t0, snapshot]`. It checks
fork/setup/exec/input-close order, stream EOF after fork (EOF may precede the
observed exec event), signal call/return order, no signal after reap, and final
close after reap. A clean result additionally requires reap after input close
and both EOF observations. Missing/out-of-range required times latch CLOCK;
contradictory facts/order latch PROTOCOL. Either condition makes
`events_complete=0`; the initial failure is retained even if a later clock is
valid. Pre-start initialization/thread failure may yield an invalid `t0=0`
snapshot, which cannot be an accepted submitted attempt.

Each private-I/O call is followed immediately, in the same worker, by its fixed
TLS status copy. Success requires a factual closed descriptor count and no
open, unknown-close or not-attempted-close state; a generic `-1` never proves
closure. Acquisition and written-byte totals, first failed operation, errno,
guards, close masks and timestamps are retained in the fixed event schema.
Missing/regressing status timestamps themselves latch CLOCK. The event stream
is a bounded coarse schema, not a claim that every syscall is individually
traced. Its request-binding event names the verified whole request.

Call's classifier checks the captured packet envelope and preserved mandatory
gates/whole-wrapper gap against the actual native wait. It does not duplicate
the reader's archive validation or prove reader success from an envelope.
Qualify compares only the selected finite fixture's exact result. A successful
store handover still is not acceptance: the main thread re-reads process and
retention publications after orchestration's release handover, and samples a
fresh clock. Live exit 0 requires that clock strictly before the original
attempt deadline, exact clean backend/capture/wait facts, expected classification,
complete durable/closed store results, orchestration completion, and no shared
or backend fault or interruption. No stdout success record is emitted. There
is no offline receipt acceptance path. If a syscall or worker remains pending
at the final deadline, the supervisor exits 70 without joining or claiming
successful cleanup.

## Observation envelope and separate finite scope

Observe validates a separate finite plan with at most 600 seconds total and
30 seconds cleanup. Its clock starts only after the controller's observation
gate; it does not borrow the process reducer's 300-second attempt or start a
Call. The worker retains one private observation result of at most the plan's
`private_result_bytes`, with an absolute ceiling of 65536. Request decoding
requires enough budget for `sizeof(struct p01_obs_result) + 1024` before any
observation effects; the 1024-byte header reservation is also applied when the
raw observer encoding is produced.

The driver wraps that raw `P01OBS1` encoding in `P01OBE1\n`. Schema 1 uses a
716-byte fixed header, explicit little-endian scalars and 64-byte lowercase
ASCII SHA-256 pins, with no serialized C padding. The header binds the whole
request, release, session, stable scope, decision, root decision, bootstrap,
profile and plan. It records observation start, evidence snapshot, original
deadline, first fault (zero only if none known), the original cleanup cutoff
(zero if no cleanup has begun), raw payload length and raw payload SHA-256.
The evidence-only marker is one and all authority flags are zero. The unused
reservation is removed by bounded in-buffer movement, so the whole output
remains below the already approved byte ceiling.

The envelope's snapshot time records completed observation/encoding; it cannot
assert a later write, flush or descriptor close. Persistence/completion remains
conditional on the same live supervisor's timely clean exit 0 after private-I/O
status and orchestration handover. A failed observation can be retained only
within its already running cleanup scope, and remains evidence-only. No field
asserts runtime admission, caller qualification, invocation authority, root
authenticity or a new permission to observe or execute.

## Source-host verification performed

The file passed GCC C11 syntax checking with `-Wall -Wextra -Werror -pedantic`
against declaration-only temporary Darwin stubs in `/tmp/g1_backend_syntax`.
Those declarations are not an SDK or platform conformance result.

`Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/backend_test.c` passed five bounded pure-host families: checked clock
conversion/overflow, single-start and 300-second cap, late-timeout latching,
monotone TERM/KILL/STOP deadlines, and concurrent first-fault winner publication.
The test supplies only fake Mach time, and links unreachable native sections
out with function-section garbage collection. Its final binary has no
fork/exec/kill/waitpid/kevent/proc_pidinfo symbol. It launched no child and tested
no actual Darwin API. Test source is guarded out of production builds.

`Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver_test.c` includes the actual integration translation unit under the
explicit `P01_DRIVER_SOURCE_HOST_TEST` guard. It supplies only a clock value,
backend-fault transport recorder and private-I/O status copy, and links the real
control reducer and SHA-256 implementation. Twelve families / 817 assertions
passed: setup/attempt late-fault clamps; earliest fault and shortened cleanup;
observer callback timing; known/unknown private-I/O closure; immediate and late
completion handovers; live checks after reducer COMPLETE; observation isolation;
backend timestamp/ordering validation; incomplete timing snapshot retention;
bounded observation envelope/pins/times/digest; and clock/STOP refusal. It does
not call the driver entry, bootstrap, worker creation, process backend or
filesystem operations, and does not replace any production implementation.

The focused command, run from `g1`, is:

```sh
cc -std=c11 -Wall -Wextra -Werror -pedantic \
  -ffunction-sections -fdata-sections -DP01_DRIVER_SOURCE_HOST_TEST \
  Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/driver_test.c Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/control.c Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/hash.c \
  -Wl,--gc-sections -o /tmp/g1_driver_pure_test
/tmp/g1_driver_pure_test
nm -u /tmp/g1_driver_pure_test
```

The resulting integration test binary referenced only libc startup,
assert/memory/printing routines; it had no process, filesystem, clock-native,
thread-creation or shutdown API dependency. `driver.c` also passed standalone
strict C11 syntax checking. These checks establish the tested pure helper
behavior only. Actual concurrent scheduling, Darwin ABI/API execution,
bootstrap and installed-runtime applicability remain untested here.

## Still-open release/applicability inputs

The exact compiler, SDK, minimum macOS deployment target, libSystem/dyld/libproc
dependencies, loaded images, ABI, clock API, native shutdown and bootstrap must
be pinned and reviewed. The published XNU revision is a mechanism reference,
not authentication of a future installed kernel. Actual Darwin qualification
must test setup failure, exec failure and post-commit death, coalesced events,
private input/EOF, asymmetric capture limits, early exits, no post-reap signals,
stalled/late fork, failed signals/waits/closes, suspend/resume and operation
ceilings. Current Mac applicability remains separate and unestablished. No
source-host or declaration-only test closes those gaps.

## Primary sources retrieved read-only on 2026-12-09

* P1: Apple XNU fork manual: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/man/man2/fork.2>.
* P2: Apple kqueue manual: <https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/kqueue.2.html>.
* P3: XNU process filter/exec: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_event.c> and <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_exec.c>.
* P4: XNU PID allocation: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_fork.c>.
* P5: XNU exit/reap: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_exit.c>.
* P6: XNU groups: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_proc.c>.
* P7: XNU signal target lookup: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/kern_sig.c>; Apple setsid manual: <https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/setsid.2.html>.
* P8: Apple exact-child wait/status manual: <https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/waitpid.2.html>.
* P9: Apple async-signal-safe list: <https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/sigaction.2.html>.
* P10: Apple Libc fork wrapper: <https://github.com/apple-oss-distributions/Libc/blob/71bbe350ab79eef58113991d817ccc6165061a64/sys/fork.c>; libSystem atfork ordering: <https://github.com/apple-oss-distributions/libSystem/blob/c23b51183e46e613375dc7639fb4bf11fbf59ba8/init.c>; pthread handlers: <https://github.com/apple-oss-distributions/libpthread/blob/42d026df5b07825070f60134b980a1ec2552dfee/src/pthread_atfork.c>.
* P11: XNU bounded own-FD enumeration: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/kern/proc_info.c>; descriptor flags: <https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/fcntl.h>.
* P12: Apple continuous time documentation: <https://developer.apple.com/documentation/kernel/1646199-mach_continuous_time>.
