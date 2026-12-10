# G1 R03 — source-host evidence

**128/128 recorded commands matched their expected outcomes** on a new reconstruction of source **d1447bc31afde06c00a7350548b53845191be24b**, tree **9dd8826a4bb3ca61bd880efb8107b5219bb4856a**. This is Primary preparation. G1-IR-01 remains for independent decision. The R02 verdict and its four unexecuted source traces are preserved at 459e10c9ca7c3c74b323fb4442bb92198b8b4828; see CONSUMED_REVIEW_CHECKS.json for the 266-file readback, 265 artifact pins, incoming 120-command replay and seven-command unchanged harness. They are not counted in the new replay.

## Reproduction and integrity

From the GitHub Connector, retrieve the 46 files under Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/ at P into an otherwise empty Linux directory. Check file lengths, SHA-256 and framed Git blob hashes in SOURCE_CONTENT_MANIFEST.json. Also verify its six document pins and the manifest's own Git identity against SOURCE_IDENTITY.json. The primary readback matched all 53 paths (46 + 6 + manifest); P changed nine added and four modified paths. Run once in that reconstructed source directory:

```text
python3 -I -B test_source_host.py --evidence-dir /absolute/path/to/new-output --sanitizers
```

The evidence path must not exist; supply an existing parent outside the source. Exact paths, argv and source pins are in replay/COMMAND.json. Host Linux-6.18.64-x86_64-with-glibc2.41, Python 3.12.16, Debian cc 14.2.0. Full command records and SHA-256/size for each stream: source_host/SUMMARY.json and 256 separate text files (including empty streams). Each command has a 45 s timeout; captured outputs above 1 MiB per stream are refused. Outer timeout 240 s; exit 0 in 25.848 s, no timeout, 98 stdout bytes, empty stderr. Outer streams and RESULT.json are in replay/. Rechecked all 46 inputs unchanged after execution.

## Results and limits

| Check | Result |
| --- | --- |
| Initialization, each of normal and ASan/UBSan | 26 scenarios × 2 mode labels; 2,122 repeated checks per build; zero failures. Four positive rows, 48 refusals per build. |
| Completion, each of normal and ASan/UBSan | Existing 34 scripted cases, 1,310 checks per build including original four refusals. |
| Old integration and core | 12 families / 817 assertions and 12 cases / 125 assertions. |
| Observer, request, packet refusal | 30, 21, 49 checks respectively. |
| Storage, private I/O, backend helpers | 22 cases / 28 synthetic contexts, 17 cases, five helper families. |
| Short finite fixture subjects | Cases 1–8 normal exit 2; 9 terminated by SIGTERM (−15); exact separate streams. Cases 10–12 NotRun. Frozen literal inert. |
| Other sanitizers and declarations | Core, observer, store and private-I/O sanitizer suites passed. Native syntax/declaration checks use handwritten declarations, not an SDK. |

The initialization calls are in init_sequence.stdout.txt and init_sequence_sanitize.stdout.txt. Both print identical records. init_sequence_test.c includes the actual setup_backend helper, wraps and calls the real g1_backend_init, and substitutes a nonspawning create response. init_backend_test.c includes the backend with inert timebase, Mach ticks, signal query, descriptor roster, pipe, fcntl, kqueue and close doubles. The test actually executes the initializer's C control flow and abort implementation, not their native dependencies. Section GC and a full nm gate require real setup, clock and fault code and reject unintended imports/entries before either new executable runs. Read these tests as scripted inputs at the common setup boundary, not execution of process_attempt, an actual controller, worker, production exit, concurrency or platform behavior. Exit eligibility uses deliberately constructed completions. No test manufactures a pass for Darwin.

ASan/UBSan uses O2 for the initialization and completion harnesses, O1 for the original sanitizer suites; leak checking disabled (ptrace, detect_leaks=0), UBSAN_OPTIONS=halt_on_error=1. This is not a leak, race or scheduling result. Source-host checks create temporary synthetic files, run compiler/tool processes, helper tests and short native synthetic fixtures. No Darwin build, actual candidate/API operation, Mac access, private anchors, provider contact, reader attempt, Unity/Player work, actual RA/CQ closure or Local assignment.

## Isolated sensitivity control

FOCUSED_MUTATION.json records 12 preparation commands with 24 complete embedded streams. These are separate from the 128 commands. Before publication, restoring just the discarded initializer check in a temporary copy produced the expected test exit 1 (366 failed assertions across the run). Each of the four R02 trace sequences in each mode then consumed one hidden tick, exposed launch_ready and had no fault at the boundary. Corrected code consumed zero hidden ticks, refused all eight and recorded CLOCK at 190, 210, 190 or SETUP at 220 seconds respectively. The high-then-rollback case simulates a successful worker transfer, but launch remains withheld. Both corrected preparation outputs equal the corresponding published P replay outputs. This one-line perturbation does not purport to be a replay of the full R02 source.

Development note: before those final controls, the first normal and mutant link preparations both stopped at strict compilation because the create macro discarded thread and entry arguments, leaving unused declarations. Neither executable ran. The final macro type-checks the omitted arguments in unevaluated contexts. Warnings remain errors. Only the final focused records and immutable-P replay are claimed as reproducible runs; exploratory build diagnostics are not counted as P tests.

BindingBlocked / Unavailable / CLOSED_NO_LOCAL_EXECUTION. G2 blocked; PE-02 independently required. No trust root adopted; all 25 actual rows open.
