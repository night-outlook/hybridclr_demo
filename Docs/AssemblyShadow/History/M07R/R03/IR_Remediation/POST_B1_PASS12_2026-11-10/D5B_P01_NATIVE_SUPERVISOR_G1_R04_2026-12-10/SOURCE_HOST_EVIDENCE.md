# G1 R04 source-host evidence

**All 134 runner commands matched their expected exits.** The unchanged independent worker probe separately passed 7/7 in each build. Primary ran both against freshly reconstructed source **4e5d17ed0f33940a6ed84bc15326a53e4e783134**, tree **2a0b18aa24172adfb84da1f6a5487f89c7cecbcd**. G1-IR-02 awaits an independent decision.

## Provenance and reproduction

The incoming R03 return d0e72b2e74a3ddee3e45743758cf436663e4b57b supplied 280 files. All 279 declared artifact pins, separate stream identities, 46 source pins and 275 packet identities matched. CONSUMED_REVIEW_CHECKS.json retains the distinction between its 128 passing replay commands and the separate two probe executions that exited 1 against expected 0. The four failing expectations in each incoming build remain recorded.

Retrieve exactly 47 source files under Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/ from P. Reconstruct the relative paths in an otherwise empty Linux directory. Verify their lengths, SHA-256 values, framed Git blob identities, six document pins and the manifest itself. Primary checked all 54 complete files and source tree membership. From the reconstructed directory run once with an absolute, previously nonexistent output directory outside the source.

```text
python3 -I -B test_source_host.py --evidence-dir /absolute/path/to/new-output --sanitizers
```

The host was Linux-6.18.64-x86_64-with-glibc2.41 with Python 3.12.16 and Debian cc 14.2.0. The outer process had a 240 s timeout and exited 0 after 26.295 s with 98 stdout bytes and empty stderr. See replay/COMMAND.json, RESULT.json and both separate streams there. source_host/SUMMARY.json contains argv, statuses, elapsed times and hashes for all commands. Each has a 45 s timeout. Captured streams over 1 MiB are rejected. All 268 separate streams were checked. The 47 source pins matched after both the runner and the probe.

## Coverage

| Suite | Recorded outcome |
| --- | --- |
| New worker helper harness | 46 cases and 2,511 checks per build. Normal and ASan/UBSan outputs identical. Hard cap 64 clock observations per case. |
| Initialization | 26 scenarios × two mode labels and 2,122 checks per build. |
| Completion | 34 scripted cases and 1,310 checks per build. |
| Driver and core | 12 families / 817 assertions and 12 cases / 125 assertions. |
| Other portable coverage | Observer 30, request 21, packet refusal 49, storage 22 cases, private I/O 17 cases, backend helpers five families. |
| Short fixture subjects | 1–8 exit 2, 9 terminates by SIGTERM (−15). Separate outputs matched. Cases 10–12 NotRun. The R05 literal stayed inert. |

The original 128 command names and expected/actual statuses agree with the R03 independent replay. Of 256 inherited streams, 253 match byte for byte. Only the backend and two initialization nm stdout streams changed. Their symbol names and kinds match after removing addresses. See WORKER_COMPARISON.json. New normal and sanitized worker builds each add compilation, a full symbol gate and a single invocation.

## Unchanged R03 reviewer probe

Use the exact probes/worker_gate.c (SHA-256 63de8c28da3c188439d462404e52c99ea5c06c25e96b267b8f54fc65f73fa66c) outside the reconstructed source. Use the same compiler argv, cwd and environment overrides recorded in probes/PROBE_RESULTS.json with fresh paths for the source and output binary. Apply the source runner's unmodified check_init_symbols function to the full decoded nm output before either execution. Retain all six commands and 12 streams separately. The 32-tick bound per case remains in force.

| Original input (seconds) | Independent R03 output | R04 replay by Primary |
| --- | --- | --- |
| 250 → 249 | Both allowed, fault absent | Second refused, CLOCK at 250 |
| 230 → 225 | 10 closes | 0 closes, one read |
| 229 → 230 → 225 | 11 closes and final time 225 | 1 close, two reads |
| KILL 221, then 226 → 224 | 10 closes | 0 closes, one read |

Both corrected builds exited 0. Every expiry example retained original fault 220 and withheld the complete closure flag and final timestamp. Controls still permit two increasing normal checks, complete 11 in-budget closes and refuse at constant expiry.

## Scope and preparation limits

An early preparation build of the new helper harness stopped at the symbol gate before execution because the compiled executable lacked a standalone g1_backend_clock_init export. The final helper recipe explicitly retains that symbol alongside abort_setup. The gate remains byte-identical to R03. The independent probe uses its original link options. Worker, initialization and completion sanitizer builds use O2. The original four sanitizer suites use O1. ASan leak detection was disabled under ptrace, and UBSan halts on error.

These are helper executions with constructed ownership, scripted time and inert native dependencies. They do not run the production worker or its parent/child process path. The source paths using these helpers still require review. No scheduling, race, real clock, SDK, native API or actual candidate qualification follows. Source-host compiler processes, temporary synthetic tests and short fixtures are recorded. No Mac access, private anchor access, R05 attempt, provider contact, Unity/Player work, Local publication or root adoption. G2 stays blocked. All 25 actual rows remain open and independent PE-02 remains required.
