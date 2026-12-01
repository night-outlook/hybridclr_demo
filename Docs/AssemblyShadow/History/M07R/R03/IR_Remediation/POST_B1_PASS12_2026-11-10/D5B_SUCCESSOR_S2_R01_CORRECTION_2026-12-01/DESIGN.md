# S2-R01 correction — normal-return observation compatibility

Date: 2026-12-01 (America/Los_Angeles).

Owner: Primary Implementation. Scope: the returned S2 projection consistency defect and its focused regressions. Independent S2 rereview is required; S3 remains NotStarted and WEB_TO_LOCAL remains CLOSED_NO_LOCAL_EXECUTION.

## 1. Returned finding and preserved subjects

Independent publication `459dd41049ddf94f317774cf7a40b0eb6eeda965` returned **S2-R01** against tested S2 source `543668f3ec97c11b29268b7d590ccc98a86abcca` and evidence child `8bbc8a35433447f20078fec73a472b4125a3da8d`. Read the complete original finding in `../D5B_SUCCESSOR_S2_WRITER_2026-12-01/INDEPENDENT_REVIEW.md`, section 3. Its original counterexample was unexecuted source reasoning. Primary subsequently reproduced the exact pair through the original public `read_bound_plan` and `project_completion` APIs; the correction packet records that new observation separately.

The original writer blob `bac577a870b46c10ba6f2186836f14c3fc860b2f` accepts a coherent no-output writer record with `writerReturnedSuccessfully=null` together with a same-invocation command record asserting normal writer return. With no physical root it reports no output, count zero and no reconciliation required. Full completion remains false and authority remains closed; the defect concerns truthful cross-observation validation.

All original source and execution evidence keep their exact identities and scopes. The ReturnRequired publication, both Local-owned records, accepted S1 compiler/adapter, retained R5 source, previous S2 design and prior logs are preserved. The correction changes only the V2 command/writer consistency check and adds focused test methods, plus this design. It adds no production approval, E/Q schema, Local operation or later-stage behavior.

## 2. Source-derived normal-return invariant

The sealer has one normal return, after recorded owned creation, final marker unlink and visible commit, the final pathname identity check, and descriptor cleanup. A captured operation problem or cleanup error raises. A reported mkdir collision or PathIdentityMismatch cannot lead to a normal return.

Two independent command observations require compatibility with this invariant:

1. `writerReturnObserved=true`, with writer invocation observed as required by the existing command validator.
2. `writerInvocationObserved=true`, `commandReturnObserved=true`, and `exitCode=0`, even if the separate writer-return observation is missing. In this `main`, a failure from the writer or later response construction/delivery produces a nonzero command exit.

The second condition prevents the same defect from reappearing through the adjacent terminal-zero branch. Neither condition supplies missing positive writer facts or changes the recorded command dictionary.

## 3. Minimal compatibility rule

The existing exact-type and internal writer validators run first, followed by the command validator. The new guard runs at the end of that command validator, before JSON detachment and physical inspection. It rejects only the following incompatible recorded states when either normal-return condition is present:

| Recorded writer fact | Why incompatible | Guard representation |
|---|---|---|
| No created output, no creation attempt, preexisting candidate, or ownership not acquired | A normal return follows owned creation | Existing writer rules imply `commitOutcome=NotCommitted` |
| Publication false or final-unlink attempt false | A normal return follows final unlink and recorded commit | Existing writer rules imply `commitOutcome=NotCommitted` |
| `creationOutcome=CollisionReported` | A reported FileExistsError leads to CreationFailure | Explicit enum rejection |
| `outputPathIdentity=Uncertain` | In this writer observation protocol, the value records caught PathIdentityMismatch | Explicit enum rejection; absent pathname knowledge uses `NotObserved` |
| `cleanupOutcome=Failed` or nonempty cleanup errors | The sealer raises after cleanup failure | The existing writer validator requires Failed for nonempty errors |
| `cleanupOutcome=NotNeeded` | The normal path opens and closes both descriptors | Allow only `NotObserved` or `Complete` under normal-return evidence |
| `writerReturnedSuccessfully=false` | Explicit unsuccessful writer outcome conflicts | Existing checks remain intact |

The compact predicate rejects `NotCommitted`, `CollisionReported`, and path `Uncertain`, and permits cleanup only as `NotObserved` or `Complete`. It relies on the already-validated writer's internal implications for the redundant scalar facts. No writer filesystem operation, product schema, response constructor or projection output calculation changes.

## 4. Missing observations remain missing

`writerReturnedSuccessfully=null`, missing candidate, null creation/publication/unlink facts, and `NotObserved` enum values remain admissible when the record is internally valid and contains no incompatible fact. Compatible `UnknownAfterMkdirAttempt`, `UnknownAfterWriterInvocation`, `UnknownAfterFinalUnlink` and `Unproven` ownership remain admissible as uncertainty; they are not converted to positive effects. Complete emitted failure records may still reject because they also contain known failed-return or precommit facts.

An observed normal writer return may coexist with a later nonzero command exit or failed response delivery. A successful writer can finish before terminal reporting fails; the new rule does not require zero exit or successful delivery for every normal return.

Physical structure, writer facts and command facts remain separate. Even a real sealed product plus a normal-return command observation does not promote missing writer-success evidence, missing publication facts or absent physical inspection to complete command success. The exact original dictionaries remain unchanged in the accepted projection; unknown output count remains null and unresolved output still requires physical reconciliation.

## 5. Focused regression requirements

Preserve the original 70 named methods, their source bodies and existing matrix/scenario mapping entries. Add five named methods mapped to SC-07 and RA-03:

| Method | Required evidence |
|---|---|
| M71 | Exact review dictionaries through real `project_completion(None, ...)` reject; original Python types and original input data retained. Include the adjacent terminal-zero case with missing writer-return flag. |
| M72 | Internally admissible adjacent no-effect/error records reject only when joined to the incompatible normal-return or terminal-zero observations. |
| M73 | A genuine writer/command/physical success remains complete; removing physical inspection or writer-return evidence preserves uncertainty. |
| M74 | The actual closed production denial remains a valid no-output result when no normal writer return is asserted. |
| M75 | Compatible partial/unknown writer observations remain unchanged and incomplete with and without genuine physical inspection, including normal-return and terminal-zero observation variants. |

Positive cases retain the real pinned compiler, consumer, writer, inspector and projection, with the existing explicit private-copy approval and synthetic host/source boundaries. Negative observation dictionaries are data to the real projection, not successful-result doubles. No test count is inferred from subcases. Required verification is the affected full S2 suite, retained S1/V1 semantic suites and R5 writer host suite, plus both unchanged exact-source CI workflows. Record actual final counts and results in the evidence child, not as prospective passes here.

## 6. Publication and rereview

Publish corrected source with exactly the two Python modifications and this design addition. Publish a separate documentation-only child containing the baseline reproduction receipt, final host/CI evidence, correction mapping and independent rereview request. Canonical README/CURRENT_STATUS/WEB_TO_LOCAL receive additive prefixes; preserve their complete prior bytes. Primary does not edit LOCAL_VALIDATION or RETURN_TO_WEB.

Independent rereview must inspect actual source, the narrow delta, original counterexample, genuine controls, exact-source logs and preservation. It may assign `PassSuccessorS2WriterSourceOnly` or `ReturnRequired`; Primary's correction and internal checks do not confer acceptance. No reviewer repository execution or CI dispatch is requested.

S3 closure/imports must still account for dynamic source recapture and private compiler initialization. S4 composition/AP5 compatibility/final descriptors and P-N01 remain later work. Production E/Q, revocation, qualified namespace/custody, current Mac/toolchain/live-ref qualification and explicit Local approval remain unestablished. Current D5 native/Unity/Player remain NotRun, all 18 real cells remain NoCoverage, and R03Accepted/H2Passed/ReadyForHumanReviewGate remain false. Stop for independent S2 rereview after publication and exact remote readback.
