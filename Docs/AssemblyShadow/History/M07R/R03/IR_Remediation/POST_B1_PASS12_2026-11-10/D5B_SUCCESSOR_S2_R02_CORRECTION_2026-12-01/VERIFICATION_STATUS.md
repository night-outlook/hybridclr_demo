# S2-R02 projection verification

The independent reviewer returned S2-R02 against tested source `03e43cd6c5f276332fa7a4208c001f8a012770ed` and its evidence child `db42dacbb2c1df1809242a13b25f66a4ffad09d9`. The reviewer derived the counterexample from source. Primary reproduced it at the independent review publication `eecc7d52cf3facd6615c4a59d8fce36661c1ab4c`, using the same writer blob `23735cb001113907a79b6a04804fd2c88fad2ee1`. The old projection admitted an owned, uncommitted output alongside exit zero for the same command. It reported an output count of one, unknown command completion and required reconciliation. [Independent finding][finding] · [Original literal][literal] · [Primary reproduction and correction receipt][evidence]

## Five new methods

All five use the public completion projection. An observed negative return, a positive observation of normal writer return, and a missing observation have distinct meanings. The tests compare the accepted observation dictionaries with their inputs. [Correction design](DESIGN.md)

| Method | Input and expected control |
| --- | --- |
| M76 `test_76_s2_r02_exact_owned_precommit_and_one_field_control_reject_terminal_zero` | With `root=None`, the literal writer records `Created`, `Owned`, `NotCommitted`, no final unlink, a bound path and complete cleanup. Its return is null. The command records invocation, terminal return, integer zero and a flushed response. Its writer-invocation and writer-return flags are null. This pair and the M72 control with only the writer-invocation flag changed to true must both raise `Observed normal writer return contradicts recorded writer state`. The same writer alone or paired with exit 2 retains the owned partial output and requires reconciliation. |
| M77 `test_77_s2_r02_real_after_unlink_failure_rejects_zero_with_missing_invocation_observation` | The fixture performs the real final unlink and then raises. The actual command exits 2. The writer records an unsuccessful return and unknown publication. With the separate invocation flag null and the command-side writer-return flag false or null, fresh inspection verifies the structure and completion stays false. Changing only the exit to zero must reject before inspection. |
| M78 `test_78_s2_r02_affirmative_writer_return_rejects_precommit_without_terminal_zero` | Known precommit and observed writer invocation are compatible with a missing writer-return observation, both with terminal information absent and with exit 2. Changing only the command-side writer-return flag to true must reject in both cases. |
| M79 `test_79_s2_r02_unbound_and_standalone_observations_preserve_unknowns` | A terminal zero with both command-side writer flags null admits four records that supply no proof of writer entry. They contain wholly unknown facts, a candidate alone, an unsuccessful-return flag alone, or explicit no-attempt facts. Command completion stays null. The no-attempt record has output count zero. A genuine direct sealer return with an explicitly absent command and verified physical structure also leaves command completion null. |
| M80 `test_80_s2_r02_independent_writer_entry_witnesses_reject_incompatible_terminal_zero` | Isolates the creation outcomes `Created`, `PreexistingCandidate`, `CollisionReported`, `UnknownAfterMkdirAttempt` and `UnknownAfterWriterInvocation`, the commit outcome `UnknownAfterWriterInvocation`, the path identities `Bound` and `Uncertain`, and the cleanup outcomes `Complete` and `Failed`. Each admits a compatible exit-2 control and contradicts an explicit denial of writer entry. With entry unobserved on the command side, zero must reject when either the state precludes normal return or the command records failed writer return. Entry-only evidence paired with zero and a null writer-return observation stays incomplete. |

M76's `rootNotCreated` records the absence of the disposable test fixture root. The literal candidate `/tmp/R03-B2-D5-s2-owned-example` is an input string. The call supplies no physical root and makes no observation of that pathname.

## Coverage and evidence

The corrected S2 suite contains 80 named methods. It retains all 75 prior method bodies and adds five mappings to SC-07 (explicit completion projection) and RA-03 (preservation of outcome distinctions). The 44 mapped S2 portions cover the same subset of the historical 63-row matrix. Subcases and host/CI repetitions do not add methods or matrix rows. M61 preserves genuine writer success followed by reporting failure. M73–M75 retain the physical and return-observation combinations, production-denial control and compatible partial records. [Original matrix][matrix] · [S2 row mapping][mapping] · [Prior correction coverage][prior]

Positive writer fixtures use disposable roots and private copies of the writer with synthetic host/source and approval observations. They exercise the actual writer, product inspection and projection. M77 injects the named after-effect fault. The negative inputs exercise validator behavior. This evidence covers source and fixtures. Physical Local qualification and independent acceptance have separate project gates.

The final run identities, suite counts and outcomes belong to the Primary report, machine evidence and raw transcripts. [Primary report](PRIMARY_REPORT.md) · [Primary evidence][evidence] · [Host transcript](HOST_TESTS.log) · [Successor CI transcript](CI_SUCCESSOR.log) · [Retained CI transcript](CI_RETAINED.log)

[finding]: ../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/INDEPENDENT_REVIEW.md#material-finding-s2-r02
[literal]: ../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/INDEPENDENT_EVIDENCE.json
[matrix]: ../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md
[mapping]: ../D5B_SUCCESSOR_S2_WRITER_2026-12-01/VERIFICATION_STATUS.md
[prior]: ../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/VERIFICATION_STATUS.md
[evidence]: PRIMARY_EVIDENCE.json
