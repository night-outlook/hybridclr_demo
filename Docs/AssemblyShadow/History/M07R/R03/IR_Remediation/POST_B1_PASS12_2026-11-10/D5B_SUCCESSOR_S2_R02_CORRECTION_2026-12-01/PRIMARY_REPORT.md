# Primary report · S2-R02

**S2-R02 corrected by Primary. Independent S2 rereview pending. WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION.**

Primary reproduced S2-R02 on `03e43cd6c5f276332fa7a4208c001f8a012770ed` and corrected the writer/command validator. An observed successful exit must now agree with independently recorded writer activity even when the separate invocation flag is null. The exact returned pair now rejects before physical inspection. Coherent nonzero and standalone writer records remain admissible. The source-only reviewer correctly identified the inconsistency without running the counterexample. Primary subsequently ran its exact typed input against the previous public projection and observed `OwnedPartialOutputV2_RequiresReconciliation`, output count 1, null command completion and reconciliation required. The two evidence sources are separately identified in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json). [Independent return](../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/INDEPENDENT_REVIEW.md)

## Changed behavior

The writer schema already distinguishes observed events from absent information. A creation or directory attempt, an explicitly post-invocation commit observation, a writer path check, or completed/failed descriptor cleanup can establish writer participation. A candidate string, a bare failure flag and a pre-entry denial cannot establish participation on their own. The validator uses the same distinction for an explicit assertion that the writer was absent. Observation values are preserved as supplied.

When that writer participated and the same command reports zero, the writer must be compatible with its only normal return path. The validator rejects a known failed return, precommit, collision, path identity fault or incompatible cleanup. A directly observed normal writer return also requires compatible writer state when terminal evidence is missing or the command later fails. The only changed production function is `_validate_command_observation`, with 17 added lines and 10 removed. [Design and witness table](DESIGN.md)

## Regression evidence

M76 calls the public projection with the exact independent input. It observes the specific rejection with `writerInvocationObserved=null` and with M72's original `true`. The same literal writer is admissible alone and alongside an otherwise identical exit-2 command. The input is preserved exactly. The receipt's `rootNotCreated` describes the temporary test fixture. The literal candidate is a string supplied to a projection with `root=None`.

M77 uses the real writer in the existing disposable fixture. A fault immediately after final unlink yields a genuine exit 2, owned output and uncertain publication. Under either missing or negative command-side writer-return evidence, the coherent record stays incomplete. Changing only its exit code to zero produces a rejection before the physical inspector is called. M78 isolates the directly observed normal-return rule using both unknown and nonzero terminal outcomes. M79 checks missing, unbound and standalone observations, including a real direct seal. M80 isolates ten event witnesses, checks explicit absence and successful exit, and preserves compatible uncertainty. All five are mapped to SC-07 and RA-03. [Method-by-method coverage](VERIFICATION_STATUS.md)

All 75 previous S2 test bodies match the preceding version. There are now 80 named methods, 44 mapped S2 portions and 63 historical matrix rows. Genuine delivery failure after a successful writer remains covered by M61. Physical writer fixtures use private approval facts and synthetic host/source observations. They exercise actual file operations and inspection within that scope.

## Publication and verification

CI-tested source `75d19e0496fed2b29e6d320f2354f49ee2909869`, tree `3fcba1712064c532c57a214b3536986dcfdf2c9a`, is the direct child of the independent return `eecc7d52cf3facd6615c4a59d8fce36661c1ab4c`. Its three changes are the V2 writer, the V2 test module and the correction design. The commit containing the final evidence is its documentation-only child. The source publication preserved the identity and mode of the other 705 Tools blobs and all 121 workflows. All three production approval bindings are null. Full artifact identities and exact changes are in the machine record.

The final host run on Python 3.12.16 passed 264 named methods (80 S2, 51 S1 V2, 39 V1 and 94 retained admission). Source identities before and after the run matched. Successor CI [run 46795133642](https://github.com/night-outlook/hybridclr_demo/actions/runs/46795133642) passed 170 methods across three suites. Retained CI [run 46795133580](https://github.com/night-outlook/hybridclr_demo/actions/runs/46795133580) passed 315 across eleven suites. The two workflows executed 485 methods in total, including 39 shared V1 methods, for 446 distinct file-qualified methods. Both exact-source jobs passed every returned step, 11 for successor and 24 for retained. The source and test identities, verbose method names and suite footers reconciled. Host and CI M71 and M76 receipts match exactly. The M44 success and M60 uncertainty receipts retain their original fixture scopes. The three retained AP6/AP7 receipts exercise the historical consumers using private file references. The evidence includes the recorded ancillary workflow statuses individually. Only the two required CI workflows contribute to the reported method totals.

| Transcript | UTF-8 bytes | SHA-256 |
| --- | ---: | --- |
| [HOST_TESTS.log](HOST_TESTS.log) | 74,554 | `d6b71ef0f60d606d9e454c84182d1ae5896cd93731184501135ca10bc8f6f1a3` |
| [CI_SUCCESSOR.log](CI_SUCCESSOR.log) | 95,116 | `baf61fb5e536e4eef053b26806bcebad907264e797ef7ca69cc38221481184b8` |
| [CI_RETAINED.log](CI_RETAINED.log) | 208,844 | `befe2396b74b8265200d76e8f4ff362b3ecfd1c002d5fa6bbad7f73971a78eb1` |

## Next decision

The earlier independent rereview confirmed S2-R01 on its tested source and returned S2-R02. Primary corrected the new finding. A separate reviewer owns the next S2 verdict. S3 remains NotStarted. Physical Local admission, Unity, native and Player execution remain closed. All 18 real cells retain NoCoverage. R03Accepted, H2Passed and ReadyForHumanReviewGate remain false. Production E/Q, qualified custody, live Mac/toolchain observations, S3 source recapture/import closure and S4 configuration/composition including P-N01 remain open. [Independent review request](INDEPENDENT_REVIEW_REQUEST.md)
