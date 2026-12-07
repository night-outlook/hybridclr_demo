# Internal review of reader R04 residual corrections

Source **00a2cb20e3f481871557309af99688fac97aaf35**, tree **82d7001d09174863d99848c614457ab4ed7186ae**, sole parent **4626cc51b5208340486f2ad06e8c60e3da09238e**. This record describes Primary's bounded implementation review. Formal independent rereview remains **Pending**.

## Archived interruption

The inventory implementer traced the retained capture process and driver before adding the archived-capture guard. A separate read-only reviewer independently confirmed that every interrupted command result is raised as CaptureInterrupted, recorded in memory and rethrown before archive construction. Both reviews distinguished archived records from terminal interruption reports and possible archive-write effects.

Primary inspected the minimal guard and the four direct regression methods, then added two generated-standalone composition regressions. Both synthetic archives are resealed after mutation, so their incoming-source failures demonstrate semantic acceptance of an unreachable state rather than stale integrity pins. The captured-prefix and complete-stream variants both failed to refuse on incoming source.

The focused inventory RED has 16 failed subtests across four added methods and no errors; the corrected focused run passes all 89 methods. The two invalid prior interruption-positive variants were corrected explicitly. Valid non-interruption failure controls remain.

## Terminal fallback and status admission

The output implementer reproduced the exact bare SystemExit rethrow after a private import failure, capturing actual subprocess stdout, stderr and return code. The predecessor wrote one public record but exposed the original synthetic private exception on stderr.

A separate source reviewer identified the adjacent normalization-handler risk: merely adding an outer except SystemExit sanitizer would leave a new vulnerable interval while the private exception chain remained active. The implemented _source_status helper is itself inside a separate terminal guard, and final numeric dispatch occurs after handlers finish. The reviewer inspected the actual implementation and all seven new test methods and found no remaining issue within that bounded scope.

The exact rethrow remains an AST-verified bare raise. Eleven corrected-source subprocess cases cover nine injected faults and two normal controls. Checkpoints establish the reached site and active context; assertions check one exact public record, controlled numeric exit, empty stderr and absence of private sentinels. The existing late-fallback method also now asserts final __context__ and __cause__ are None.

The new normalization helper has no predecessor site. Its corrected-source test is intentionally omitted from baseline RED. The eight applicable predecessor subprocess cases yield six behavioral failures and two passing controls, with no locator errors. The 750-byte baseline traceback differs in length from the review's 804 bytes because of the harness, while reproducing the same site and original-exception disclosure.

## Setup and evidence accounting

Two early isolated output-suite copies omitted retained fixture dependencies, first sibling capture-source files and then RELEASE_MANIFEST.json. Their raw error logs are preserved as setup records. After copying authenticated dependencies, all 48 entry tests passed. This focused run retains R03 version metadata and is not the authoritative final source result.

The final source verification fetched 16 changed files and 29 retained inputs from the published immutable commit. The complete suite passed **228/228**, zero failures/errors/skips, on Linux CPython 3.12.16. Fifteen Python files passed Python 3.9 grammar parsing; generated artifacts matched. All 45 file identities were unchanged after testing.

Test accounting against the incoming 215 methods is **212 unchanged ASTs, three modified existing methods, 13 additions and zero removals**. The modified methods are the two INV-05 control corrections and the stronger OUT-01 context assertion. The separate seven-method terminal subset captured 11 fresh raw subprocess outcomes and adds no distinct method count.

## Review limits and checkpoint

This evidence concerns synthetic source-host behavior. It does not establish the actual Mac archive or installed runtime, a Python runtime-version matrix, original capture selfcheck results, or Unity/native/Player behavior.

Finite Python terminal guards do not promise a controlled exit for repeated interruption inside their own final handlers, a new fault at the irreducible final dispatch, or fatal process termination. Filesystem deadline/close-outcome limits remain as documented in R03. WholeR04WrapperDigestNotRecorded and the Partial distinction remain.

Existing evidence, capture policy/source, and Local-owned records are preserved. No Local invocation or publication is assigned. The next action is independent source rereview of INV-05 and OUT-01; production remains **CLOSED_NO_LOCAL_EXECUTION**.
