# G1 R02 exact-source evidence

**120/120 recorded commands matched their expected outcomes.** Corrected source `52e4229133b5685d3eae750990b0395087f24c7a`, tree `45856fe83379661d379cf660a9cac4b79fc0f3c3`, was freshly read back through the GitHub Connector and reconstructed as 44 exact source files before this replay. The outer runner completed normally with exit 0, empty stderr, no timeout and unchanged source. Full command/source pins are in `replay/COMMAND.json`; the wrapper result and complete separate streams are in `replay/RESULT.json`, `runner.stdout.txt` and `runner.stderr.txt`.

These are Primary source-host S/H results. Independent G1 verdict is Pending. No production Darwin executable, actual backend/API qualification, current Mac runtime, private anchor or R05 execution was involved.

## Exact replay

The recorded host was Linux 6.18.64 x86_64, glibc 2.41, Python 3.12.16, with `/usr/bin/cc` (GCC 14.2.0). The runner's actual absolute argv and cwd are retained. Reproduction in an appropriate source host uses the pinned `test_source_host.py`, `--evidence-dir` naming a new absolute scratch directory, and `--sanitizers`. Each command is bounded by its 45-second timeout; the recorded outer timeout was 240 seconds. No command hit a timeout.

| Suite or check | Fresh exact-source result |
| --- | --- |
| Core | 12 families / 125 assertions passed |
| Original constant-clock driver helpers | 12 families / 817 assertions passed; test source unchanged |
| New scripted clock cases | 34 cases / 1,310 checks passed |
| New scripted cases under ASan/UBSan | Same 34 cases / 1,310 checks passed |
| Observer | 30 checks passed |
| Request/observation codec | 21 checks passed |
| Packet refusal | 49 checks passed |
| Private store | 22 cases passed, using 28 bounded synthetic contexts |
| Private I/O | 17 cases passed |
| Pure backend helpers | Five families passed; no actual process APIs |
| Short synthetic native subjects | Cases 1–9 matched expected streams/statuses; cases 10–12 NotRun |
| Original ASan/UBSan suites | Core, observer, store and private-I/O passed |
| Compilation/declarations/symbols | Expected statuses and production-path exclusions passed |

All 120 records in `source_host/SUMMARY.json` retain argv, cwd, expected/actual exit, elapsed time, complete separate stdout/stderr byte lengths and SHA-256 values. All 240 raw stream files were checked against those records. The source-file pins match the complete published manifest before and after execution. The command records do not claim per-command stdin hashes; fixed synthetic stdin is defined by the pinned runner. The embedded R05 literal is inert argument data only.

The 34 scripted cases record exact supplied and consumed clock values, first-fault times, clean publications and cleanup cutoff. They include all four independent counterexamples; positive snapshot/finish/private/retention controls; zero/MAX; terminal snapshot faults; active cutoff equality and lateness; recovery and synthetic late clean publications; and exact tau+10 / early-KILL+5 boundaries. The real pure classifiers are linked where relevant. Store acknowledgements are in-memory doubles. No production store implementation is linked to this harness.

## Differential proof

`FOCUSED_BEFORE_AFTER.json` retains 22 preparation commands and their 44 complete original streams in separate UTF-8 fields with byte lengths and digests. Original correction expectations stay recorded as failures where appropriate. The additional comparison expectation only identifies a reproduced old defect; it does not turn old source into passing source.

| Harness/source | Controls | Four published negative sequences |
| --- | --- | --- |
| Unchanged independent harness / R01 | 1 exit 0 | Four exit 1; defect reproduced |
| Unchanged independent harness / R02 content | 1 exit 0 | Four exit 0; refusal expectation satisfied |
| New Primary harness / R01 | 2 exits 0 | Four exit 1; regression sensitivity shown |
| New Primary harness / exact published R02 replay | Included among 34 passing cases | Four exit 0 |

The original reviewer probe and clock-call bounds are unchanged. The new test was copied outside the corrected source directory for the R01 comparison so its quoted include resolved to R01. Original and corrected source/harness digests are explicit. Preparation corrected bytes match published P; the full 120-command run was separately performed only after P was frozen and fetched.

## Sanitizer and exclusion limits

The runner checks full `nm` output before normal and sanitized clock-case execution, refusing production entry points or imported process/thread/I/O APIs. A preparatory clock ASan/UBSan build at `-O1` left `nanosleep` in an unreachable production polling branch. The symbol gate rejected that binary, and **no case was run from it**. `TEST_PREPARATION.json` retains the exact two commands, raw streams, pins and rejection. The final clock recipe uses its normal `-O2` optimization level so the immediate transport acknowledgement is folded and the unused branch removed. The symbol gate is unchanged. The four pre-existing sanitizer suites retain their original `-O1` recipe.

All five sanitized suites use AddressSanitizer and UndefinedBehaviorSanitizer. Leak detection is disabled (`detect_leaks=0`) for the ptrace source-host limitation; no LeakSanitizer pass is claimed. No race-freedom, SDK/ABI, kernel cancellation, loader/atfork, native shutdown, target applicability or actual API qualification follows. Handwritten Darwin declaration checks are not an SDK build. Synthetic subject 9 has the expected signal termination; a matching negative fixture status is not a clean caller outcome.

## Preserved authority

G1-IR-01 is corrected and resubmitted by Primary; independent closure remains Pending. N-01 is clarified only in the new observer documentation. BindingBlocked / Unavailable / CLOSED_NO_LOCAL_EXECUTION remain. All 25 actual rows stay open, PE-02 remains independently required, T-01–T-05 remain proposed, actual runtime/caller NotEstablished and reader decision NotReady. No Local assignment or G2 progression is made.
