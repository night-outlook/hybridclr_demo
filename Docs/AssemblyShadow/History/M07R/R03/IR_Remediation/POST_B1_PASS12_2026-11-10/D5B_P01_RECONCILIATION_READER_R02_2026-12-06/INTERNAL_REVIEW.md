# Internal implementation review record

This records Primary's bounded source reviews and corrections before publishing source commit **6951665cde0f614f7a0dc25a5adc127340f830d7**. It is not the requested independent source verdict and supplies no Local empirical result.

## Review coverage and resolved findings

The filesystem/JSON implementer separately reviewed entry and packaging. The identity implementer separately reviewed inventory semantics against the retained capture source. Primary reviewed integration, anchor/index/stream bindings, source transport, output bounds and the assembled tests. The final two packaging findings were closed by a separate focused review with two passing regressions and no further edit. These reviews share implementation context; the next independent checkpoint remains open.

| Finding or concrete preparation failure | Implemented resolution and regression basis |
| --- | --- |
| Aggregate indexed stream capacity could exceed the source cap | Enforce the retained source's 28 MiB stream sum in addition to per-stream, command-count and complete-archive caps. |
| An anchor stdin result arriving at the deadline could be accepted | Check the shared input deadline around wait/read and after EOF; retain a bounded overflow probe. |
| A failed read lacked a useful safe location | Return fixed record/stage codes without exception text, arbitrary paths or input values. |
| Contradictory command copies, streams or Git identities could cross record boundaries | Bind typed copies, stream references/index rows/capture metadata and selected/captured Git observations to the admitted identity. |
| A blocked repository could lose values assigned before a later query, or inherit a future host stage | Enforce source assignment order and stage chronology while preserving the last-query admission/parse boundary. |
| A completed Git comparison could omit or spuriously append a mismatch finding | Require exact source-derived comparison findings in both directions. |
| Earlier location precheck findings could be confused with later sampled states | Preserve the earlier finding; require the original final location equality relationship and allow source-consistent candidate omission/free-space variation. |
| A host row could imply success past its actual archived boundary | Require earlier assignments before later attempts and distinguish the exact prelaunch executable-read refusal from missing capture or later failures. |
| Full readable source passed as one direct argument exceeded the source host's argument limit | Use a bounded generated zlib/base85 literal; check exact decoded size/SHA and complete compressed stream before compile; keep readable source authoritative. |
| The 42-command mixed synthetic projection exceeded the output cap | Encode repeated command fields losslessly as FieldTableV1; preserve missing/null/false/empty distinctions, all values, and the 32 KiB cap. |
| A bootstrap import failure escaped the fixed result handler | Move non-builtin imports inside the guarded block; prebuild the fixed failure JSON without relying on a JSON import. |
| An interrupted write/flush could lead to a second JSON record | Catch output-phase BaseException and return failure without emitting another result; require caller verification of complete output and exit. |
| The retained schema does not record the whole R04 wrapper digest | Keep wrapperSourcePin=NotRecorded and WholeR04WrapperDigestNotRecorded as an explicit historical gap. |
| The separate selfcheck report was serialized before the embedded report | Check the source-defined recorded length relationship; do not assert equality with or reread the separate report. |

The final implementation tests contain focused counterexamples for these relationships. Preliminary author-run outcomes are not promoted into exact-source evidence. After publication, all 22 remote additions and ten unchanged inputs were fetched again and their bytes/digests/blob IDs checked before and after fresh verification.

## Exact published source verification

See VERIFICATION.json and its raw streams. **165/165 tests passed**, no failures, errors or skips, on Linux CPython 3.12.16. The suite includes real synthetic filesystem operations, strict JSON failures, source-derived fixture composition, anchor/index/identity/inventory contradictions, end-to-end fixed-record reads, privacy/output bounds and launch failure handling.

The generated standalone and LAUNCH_SPEC matched exactly. Python 3.9 grammar parsing passed for 14 files, five new JSON files parsed, and all 22 source additions passed UTF-8/LF/final-newline/trailing-whitespace checks. Grammar parsing is not runtime-version coverage.

## Residual limits and checkpoint

The implementation preserves conservative refusal on changed ancestor metadata. Deadlines are checked around syscalls; they cannot preempt a blocked kernel call. Private anchor origin, installed Python/stdlib provenance and trustworthy invocation/capture remain external. The actual Mac archive has not been read by Primary, and no Local result is inferred from the synthetic fixtures.

No unresolved implementation issue was identified within these bounded internal reviews. Independent review is **Pending**. The next requested decision is PassPreservedRecordReaderSourceOnly or ReturnRequired. Any Local invocation still needs its concrete scope decision. Capture 1.0.1/R04 policy and source, Local-owned records, existing deployment/admission/approval/verification/archive objects and production closure remain unchanged.
