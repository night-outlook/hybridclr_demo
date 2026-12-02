# S2-R02 · Same-command writer observations

The independent S2 rereview accepted the original S2-R01 cases and returned a separate contradiction in the public completion projection. The review subject was `03e43cd6c5f276332fa7a4208c001f8a012770ed`. The new implementation starts from the review publication `eecc7d52cf3facd6615c4a59d8fce36661c1ab4c`. [Independent finding](../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/INDEPENDENT_REVIEW.md#material-finding-s2-r02) · [Literal observations](../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/INDEPENDENT_EVIDENCE.json)

## The failing input

The writer recorded an owned output, a bound candidate path and completed cleanup. It also recorded that no final unlink had happened and the output had never been committed. For the same command, the terminal observer recorded a successful return and a flushed response. Both separate command-side observations about writer invocation and return were null. In M72 the command-side invocation flag was true. Clearing that one field exposed the defect.

Primary ran the exact literal from the independent machine record through the previous writer's `read_bound_plan` and `project_completion`, with the supplied null physical root. It returned `OwnedPartialOutputV2_RequiresReconciliation`, an output count of one, null command completion and reconciliation required. The projection kept execution authority closed. The error was admitting two incompatible accounts of the same execution. The independent reviewer derived that result from source. The Primary reproduction is recorded separately.

## Compatibility rule

The command executes the sealer before it can report successful writer completion. The sealer returns normally only after committing the owned output, checking the final path and completing cleanup. A writer fault or a subsequent reporting failure yields a nonzero command exit. Those facts constrain the admissible observations even when one observer omitted a field.

| Evidence already provided | How the validator uses it |
| --- | --- |
| Explicit writer invocation on the command | Writer participation is established. |
| A preexisting candidate checked by the writer, owned creation, a creation attempt with uncertain outcome, a reported collision, or uncertainty explicitly recorded after writer invocation | The creation outcome records an event inside the writer. |
| Commit outcome `UnknownAfterWriterInvocation` | This records writer entry even if the independent creation outcome is missing. Visible or uncertain final unlink already requires owned creation under the writer schema. |
| Writer path identity `Bound` or `Uncertain`, or cleanup `Complete` or `Failed` | These observations describe a writer path check or descriptor cleanup. A path identity fault and a cleanup failure also contradict normal return. |
| A candidate name, unknown ownership, generic precommit status, cleanup unneeded or a negative return alone | These can accompany missing observations or a denial before writer entry. They supply no independent proof of participation. |

An observed zero exit for a command whose writer participation is established must agree with a possible normal writer return. Either record's explicit failed return contradicts that exit. Established precommit, collision, path-identity fault and incompatible cleanup also contradict it. A directly observed normal writer return has the same state requirements when the terminal outcome is missing or nonzero. An explicit assertion of absent writer invocation must agree with the same writer-event evidence.

This rule only checks evidence. It never fills the original null flags or infers a successful projection. A standalone writer observation has its own meaning when no terminal command is supplied. Compatible incomplete writer observations remain incomplete, including when a physical product is available. A genuine writer success followed by command reporting failure remains admissible.

## Verification and scope

The focused cases use the public bound-plan and projection APIs. They compare the exact review literal with M72's one-field control, exercise a real after-unlink fixture failure and its observed nonzero exit, isolate a directly observed normal return from terminal success, and check positive witnesses alongside unbound and standalone controls. The retained S2 suite also covers genuine successful output, denial, partial observations and failed delivery. New methods map to the existing SC-07 and RA-03 portions of the original matrix.

This is a change to cross-observation validation. File creation, publication, cleanup, physical inspection, projection calculation and production approvals retain their previous implementations. Independent S2 source review follows the corrected implementation and its exact-source test evidence. S3 source capture and import closure, S4 composition, and physical Local qualification remain separate project stages.
