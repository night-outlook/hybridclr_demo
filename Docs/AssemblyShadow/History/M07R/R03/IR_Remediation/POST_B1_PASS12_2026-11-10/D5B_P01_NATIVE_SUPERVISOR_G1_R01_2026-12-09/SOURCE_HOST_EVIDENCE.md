# Exact-source source-host evidence — G1 R01

**All 48 recorded commands completed with their expected status.** The source release is `8fcfa02154d0d5337345923181415c7f328a8ce2`, tree `7db4aac82353a5b2327c0f6c14043f75c758748b`, sole parent `98a239853fd32aadc8ef7eba27880bd51f817660`. Primary read back every one of its 53 new files from the immutable commit, compared complete contents, independently recomputed their Git blobs, and reconstructed a new isolated source directory for this replay. All 43 source/test/build/scaffolding file hashes in the resulting summary match the published source manifest.

The replay command was:

```text
python3 /workspace/scratch/0f0f960750fa/g1/exact_source/test_source_host.py --evidence-dir /workspace/scratch/0f0f960750fa/g1/source_host --sanitizers
```

These are source-host paths recording the observed run, not Mac instructions. The published runner can be replayed from its exact source package into a new scratch evidence directory. The complete command list, timings, raw stdout/stderr lengths/digests, actual exits and the inert literal argument identity are in `source_host/SUMMARY.json`; every separate raw log is retained in that directory. The fixed synthetic stdin is specified by the pinned runner; its length/digest is not a per-command summary field. No expected failure is disguised as success: fixture 9 terminates by SIGTERM (host subprocess status -15), and short fixtures 1–8 exit 2; their exact bytes are checked. All other recorded commands exit 0.

| Suite | Recorded scope/result |
| --- | --- |
| Core | 12 families, 125 assertions passed: SHA, exact literal/input, strict JSON, result tuple, deadlines, no retry, late faults/overflow and request/invocation pins. |
| Refusal classifier | 49 checks passed: finite public code vocabulary, source exit/context envelopes, interrupt and malformed-field refusal. |
| Observation request | 21 checks passed: exact profile/plan body hashes, outer request binding, stale pins, finite budgets and wrapper capacity preflight. |
| Observer | 30 checks passed using synthetic ordinary files and explicit before/after mutations; zero admission or Mac evidence. |
| Private store | 22 cases, 28 bounded synthetic contexts passed: exclusive scope, six-file bounds, retention/deadline/unknown-close/concurrency/restart behavior. |
| Private I/O | 17 cases passed: ancestry replacement, current named/held comparisons, failed-call guards, EOF exhaustion and three distinct close states. |
| Backend pure helpers | Five bounded families passed with fake Mach time and unreachable native API sections removed. No selected process API was executed. |
| Driver pure helpers | 12 families, 817 assertions passed against actual included driver helpers, real reducer and SHA; only clock, backend-fault transport and private-status retrieval are stubbed. |
| Short native subjects | Nine source-host subjects passed exact input/environment/cwd/literal and output/status checks. The literal remained inert data. Cases 10–12 were not run. |
| Strict/declaration checks | Portable source built with strict C11 warnings as errors. Darwin-specific syntax used explicitly handwritten declarations, not an SDK. `nm` checked absence of production process/API paths from pure test binaries. |
| ASan/UBSan | Core, observer, private store and private-I/O suites passed with no diagnostic stderr. Leak detection was disabled (`detect_leaks=0`) on this ptrace host; no LeakSanitizer pass is claimed. |

Host: Linux 6.18.64 x86_64, glibc 2.41; compiler `cc (Debian 14.2.0-19) 14.2.0`; Python 3.12.16. The summary records the precise observed platform/compiler strings and commands. No Darwin SDK, native production executable, Mac runtime profile, Unity/Player cell, R05 reader, preserved archive or private anchor was exercised. Native subjects and synthetic temporary records are source-host test effects, not operational qualification records.

This replay supersedes exploratory preparation runs for release evidence. Internal Primary review found and corrected concrete source issues before this frozen commit: absolute deadline clamping, creation-time overflow, explicit EOF, private ancestry/final identity, failed-operation post-guards and unknown close reporting, finite refusal mapping, observation/context and whole-request retention binding, completed-fact timestamp validation, publication handovers, and finite child/CAS paths. The report claims only the checks represented in the retained logs and `COVERAGE_AND_LIMITS.md`.

**Formal independent source verdict is Pending.** Source-host passes do not adopt T-01–T-05, close actual RA/CQ rows, admit a runtime/caller, supply PE-02, or authorize Local work. The current state remains BindingBlocked / Unavailable / CLOSED_NO_LOCAL_EXECUTION.
