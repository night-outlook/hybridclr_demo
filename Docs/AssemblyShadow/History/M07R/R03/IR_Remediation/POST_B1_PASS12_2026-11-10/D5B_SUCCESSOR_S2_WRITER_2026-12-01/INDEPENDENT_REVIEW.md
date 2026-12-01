# Independent source review — D5-B successor S2

Date: 2026-12-01 (America/Los_Angeles)  
Role: Independent source-only validation  
Verdict: **ReturnRequired**  
Material finding: **S2-R01 — contradictory normal-return and no-output observations are accepted by completion projection**

## 1. Decision and scope

**Return S2 to Primary Implementation for correction.** The submitted source and evidence are identifiable, preserved and substantially verified, but the physical/command projection does not reject one materially contradictory combination of observations. A record that explicitly says this invocation created no output can be combined with a recorded normal return from the same writer invocation. The validator permits the combination when the separate `writerReturnedSuccessfully` observation is null. The projection then classifies the invocation as having no created output, reports an output count of zero and says physical reconciliation is not required. The actual writer has no normal return that creates no output. This violates the requested cross-observation consistency contract. [Request, Q8][REQUEST] · [Accepted design, section 7][ORIGINAL_DESIGN] · [Writer/projection source][WRITER]

This finding is established by inert source and AST reasoning. **The counterexample was not executed.** No submitted or predecessor module, test or fixture was imported or executed; no CI was dispatched or retried; no Local admission, preview, writer, Unity, native or Player operation was performed. Reviewer-owned utilities treated source, JSON, logs and Git metadata as data. The successful host and CI results remain factual evidence for the methods they ran; they do not cover the missing observation combination.

The defect does **not** make `completionEstablished` true, grant execution authority or open the production writer. Those boundaries remain closed. It is nevertheless material to S2 because truthful partial observations, rejection of contradictions and the reconciliation decision are explicit deliverables. Withholding a completed-command result does not make the contradictory no-output classification valid.

Questions Q1–Q7 and Q9 have no additional material finding in their bounded scopes. Q8 requires correction; Q10's source/log integrity checks pass, while behavioral adequacy for SC-07 and RA-03 is incomplete because of S2-R01. No `PassSuccessorS2WriterSourceOnly` acceptance is issued. S1's accepted source-only verdict and all retained historical decisions keep their original scope.

## 2. Exact subjects and review method

### 2.1 Source, evidence and publication identities

| Role | Exact identity |
| --- | --- |
| Repository / branch | `night-outlook/hybridclr_demo` / `codex/assembly-shadow-r01b-h1` |
| Accepted S1 review publication P | `65b71bf557158a57f61ccd527f02e509d8166831` |
| P tree | `903c3f62339981d9fe778958853ded6f11d81596` |
| Reviewed and CI-tested S2 source T | `543668f3ec97c11b29268b7d590ccc98a86abcca` |
| T tree | `2161134bc27496a1986b0e761d64c1c9b3e974c0` |
| T sole parent | P |
| Reviewed Primary evidence publication M | `8bbc8a35433447f20078fec73a472b4125a3da8d` |
| M tree | `ddd84454d038cd4de24df97ccc1893e8077a6e07` |
| M sole parent | T |
| Immutable accepted-file preservation baseline B | `2c83dc916c5ef68a9f791b1fe612330a068f400f` |

Fresh Connector commit and tree reads establish these relationships. M is a documentation-only child, not the CI-tested source. This independent report and its companion evidence are published in a further documentation-only child of M; its containing commit is resolved externally from publication and exact remote readback. No self commit SHA is invented in these files. [T][TCOMMIT] · [M][MCOMMIT] · [Independent machine evidence](INDEPENDENT_EVIDENCE.json)

All four repository identities, canonical remotes, feature refs and pull/push permissions were freshly checked. The entry tuple is:

| Repository | Recorded absolute Mac path | Verified entry HEAD |
| --- | --- | --- |
| `night-outlook/hybridclr_demo` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` | `8bbc8a35433447f20078fec73a472b4125a3da8d` |
| `night-outlook/hybridclr` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` |
| `night-outlook/hybridclr_unity` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` |
| `night-outlook/il2cpp_plus` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` |

Every branch is `codex/assembly-shadow-r01b-h1`. Canonical remotes are `https://github.com/night-outlook/<repository>.git` for these exact four names. The Mac paths, physical checkouts/worktrees, SDKs and host custody remain **Unverified**. Readable remote identities do not qualify them.

### 2.2 Independent work performed

The reviewer read the current README, handoff and status, both Local-owned records, accepted design/plan/matrix/source audit, accepted S1 review, the frozen S2 design and complete review request, Primary report/evidence/status, the relevant source/tests/workflows, and existing raw host/CI evidence. Three bounded independent review tracks covered consumption/projection, lifecycle/closure, and evidence accounting. The root reviewer separately adjudicated S2-R01 and performed complete Git delta, preservation, approval-literal and canonical-history checks.

Inert utilities parsed ASTs without importing subjects; hashed original UTF-8 bytes; compared complete Git trees and modes; reconciled source method definitions with verbose log lines and footers; and checked original JSON receipts against Primary summaries. Scratch serialization initially added a terminal newline to some captured files; this was corrected only after the exact original Git-blob identity matched the bytes with that one extra newline removed. All final reviewed snapshots used for identity checks match their remote blobs. This was a reviewer transfer correction, not a source change or a mismatch in submitted evidence.

## 3. Material finding S2-R01

### 3.1 Contract and relevant source

The accepted design requires contradictory evidence to reject. S2 DESIGN section 7.1 says null represents a missing observation and true/false represent recorded affirmative/negative facts. Request Q8 specifically asks whether known contradictory invocation/return/build-launch facts are rejected. Independent writer and command observations may be incomplete; they must still agree where the evidence logically overlaps. [Accepted design][ORIGINAL_DESIGN] · [Frozen S2 design][DESIGN] · [Request][REQUEST]

At T, `seal_oneuse_dry_admission` occupies lines 1154–1362 and has **one normal return**, at line 1362. That return follows recorded creation at line 1212, result construction at 1247–1251, final marker unlink and `committed=True` at 1294–1296, the final path check at 1297 and the error/cleanup classification at 1343–1361. Any captured problem or cleanup error raises instead. No legitimate normal return represents `outputCreated=false` / `creationOutcome=NotAttempted`.

The command code gives `writerReturnObserved` this normal-return meaning. `main` calls the sealer at line 1701 and then `_success_response` at 1702; that response records `writerReturnObserved=True` at 1635–1638. Partial-output and creation failures record false at 1732–1734 and 1754–1756. A return not recorded by the caller remains unknown at 1764–1775; M40 exercises that distinction. Therefore this finding does not equate an exception with a normal return or supply a missing return from physical files. [Writer lines 1154–1781][WRITER] · [Tests M40 and M62][TESTS]

### 3.2 Exact unexecuted counterexample data

Assume a genuine bound plan from the exact reviewed contract; pass the following original, exact-type observations to `project_completion` with no physical root. This is data for a future Primary regression, **not a test run by this review**:

```json
{
  "root": null,
  "writer_observation": {
    "schemaVersion": 2,
    "kind": "R03D5BWriterObservationV2",
    "candidate": null,
    "outputCreated": false,
    "creationOutcome": "NotAttempted",
    "candidateOwnership": "NotAcquired",
    "commitVisible": false,
    "commitOutcome": "NotCommitted",
    "finalUnlinkAttempted": false,
    "outputPathIdentity": "NotObserved",
    "cleanupOutcome": "NotNeeded",
    "cleanupErrors": [],
    "writerReturnedSuccessfully": null,
    "retryAllowed": false
  },
  "command_observation": {
    "schemaVersion": 2,
    "kind": "R03D5BCommandObservationV2",
    "invocationObserved": true,
    "writerInvocationObserved": true,
    "writerReturnObserved": true,
    "commandReturnObserved": true,
    "noBuildOrLaunchObserved": true,
    "exitCode": 0,
    "responseDelivery": "WrittenAndFlushed"
  }
}
```

These are observations about the same recorded command and writer invocation. The writer fields make an affirmative no-creation/no-attempt claim, while the command fields affirm that the actual sealer returned normally. The separate null `writerReturnedSuccessfully` field is missing evidence; it cannot erase the contradiction between the two known claims.

### 3.3 Static control-flow trace

| Source location | Statically derived behavior for the data above |
| --- | --- |
| `_validate_writer_observation`, 1390–1445 | Exact schema and scalar types pass. The false-output branch at 1419–1424 permits `writerReturnedSuccessfully=None` because it rejects only true there. The NotCommitted branch permits false publication and false final-unlink attempt. |
| `_validate_command_observation`, 1461–1464 | A recorded normal writer return requires writer invocation true but only checks that the separate writer-success field is **not false**. Null passes; known no-output/no-attempt facts are not checked. |
| Same validator, 1471–1488 | Invocation, terminal return, exit 0 and delivery checks pass. The exit-zero branch again permits null writer success. |
| `project_completion`, 1500–1518 | Both validators complete; JSON detachment preserves these exact values. `root=None` skips physical inspection. |
| Projection, 1523–1539 | Full completion is not established. The explicit false-output branch selects `NoOutputCreatedByThisInvocationV2_NoExecutionAuthority`. |
| Projection, 1550–1575 | Output remains false, `oneUseOutputCount=0`, `commandCompleted=null`, `completionEstablished=false`, and `requiresPhysicalReconciliation=false`. Retry remains forbidden and authority remains closed. |

These are deductions from the frozen source, not observed runtime outputs. AST inspection independently confirms the sole normal sealer return. No synthetic success dictionary or modified source was executed to establish the finding.

### 3.4 Why the existing evidence misses it

M62, `test_62_projection_rejects_contradictory_creation_publication_path_and_command_observations`, at test lines 2041–2089, starts with a genuine complete-success writer/command pair and changes individual fields. Changing only `outputCreated` leaves the other positive writer facts, so the writer's internal consistency checks reject. Changing only command return facts is checked against `writerReturnedSuccessfully=True`. Neither pattern supplies an internally coherent no-output writer record whose independent success observation is null, then joins it to an affirmative normal-return command record.

The recorded M62 executions passed. That is compatible with this uncovered input combination. It limits independent acceptance of **SC-07, explicit completion projection**, and **RA-03, outcome state distinctions**; it does not recast all twenty lifecycle cases or retained source suites as failed executions. [Stage matrix](VERIFICATION_STATUS.md) · [Frozen tests][TESTS]

### 3.5 Required Primary correction and regression

Primary should enforce cross-observation compatibility when a normal writer return is affirmatively observed. At minimum, reject the exact known no-creation/no-attempt combination above even when the separate writer-success observation is missing. Review other known incompatible writer outcomes through the same rule. Preserve genuine missing observations as unknown: the correction must not simply require every writer fact to be true or infer a complete seal from command observations.

Add a focused regression through the real `project_completion` API for this exact combination, with exact original Python types. Include controls for a genuine successful writer/command pair, a genuine no-output denial with no normal writer return, and compatible partial observations that must remain unknown. Keep complete immutable product inspection and closed authority separate. The reviewer did not write or run this correction.

Publish the corrected source at a new exact source identity, rerun affected S2 host/CI checks and required retained gates under the accepted plan, publish a separate evidence child and request independent S2 rereview. Retain this ReturnRequired record and the original successful execution evidence with their original identities. Do not start S3 or use a documentation change to promote this T to accepted S2 source.

## 4. Explicit dispositions for the ten requested questions

### Q1. Exact identities and preservation — satisfied

Fresh complete tree comparisons establish exactly five P→T paths: three added Python files, added S2 DESIGN and the modified successor workflow. All modes are 100644. T→M is exactly eleven documentation paths: eight packet additions and three canonical prefixes. There is no source/test/workflow/configuration change in M. The other seven root entries are identical P→T; all nine entries outside Docs are identical T→M.

All 704 P Tools blobs/modes are preserved in T, which has 707. Of 121 P workflow blobs, only the successor workflow changes; 120 remain exact. All 701 baseline B Tools blobs and all 120 baseline workflows also remain exact. The B→M comparison contains no removal; previously existing changes are confined to canonical documents with retained history. Accepted design/S1 packet blobs and predecessor implementation remain intact.

Full P canonical bodies are exact suffixes in M: README 406,141 bytes plus a 4,123-byte prefix; CURRENT_STATUS 300,697 plus 3,691; WEB_TO_LOCAL 346,305 plus 10,598. LOCAL_VALIDATION and RETURN_TO_WEB are unchanged P→T→M. The Local record at M is 1,272,232 bytes, blob `64d04802edae0fadbd3d6f3936455b0b799be74a`; its complete bytes are preserved by the new source-only entry. These checks use whole contents and complete tree traversal, not a limited commit-file listing.

### Q2. Genuine pinned consumption and complete handoff — satisfied

`_initialized_compiler` at 281–310 captures regular bounded compiler bytes, verifies blob `8d19e67aaff8896cd98af4e5102fc2c265b83fd0`, initializes those same bytes privately, checks callable ownership and removes its temporary module registration. `read_bound_plan` at 366–468 calls the genuine owned compiler, requires the actual observation type, independently authenticates original inputs at the handoff, and exact-compares the complete expected successful report, including progress, types, identities, normalized policy and closed facts. Child completion is recorded only after this validation.

`_derive_operation` selects operational fields from the accepted returned normalized policy; it does not discard the genuine result beside an unrelated operation. The original legacy pin remains `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`; the shipped adapter is `109b79368e6a4924e1f2c4bd70e8e35112c0b2eb`. Tests include genuine-call-then-substitution negatives and differently represented but semantically equal original inputs. Their positive controls retain real compiler and consumer behavior. [Writer][WRITER] · [S1 compiler][COMPILER] · [Tests][TESTS]

### Q3. Revalidation and truthful provenance — satisfied

The exact `BoundPlan` retains original immutable input bytes. Detached reports, specifications and bindings do not replace them. `_revalidate_bound` at 471–476 re-enters the real consumer from those original bytes; the writer does so before output preparation at 1163–1172. Cached report substitutions cannot supply an operation or approval.

Original input and code blobs remain distinct from semantic digests. The normalized-policy digest is `333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d`; the operation digest is `af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be`. Digest canonicalization is explicitly sorted-key compact ASCII JSON without a newline. The writer source-file hash is labeled as a current-file observation, with `consumerExecutedCodeIdentityAuthenticated=false` and `completeExecutableClosureVerified=false`.

Every consumer call recaptures the physical compiler/writer files and privately initializes the compiler. S3 must account for these reads; capturing one callable does not establish a once-captured executable closure. The projection exact-compares child and outer contract bindings after recapture at 1519–1522, and M70 covers actual source-file identity drift across that join. S2 does not establish bundle-only execution independent of physical compiler files.

### Q4. Complete V2 products and genuine inspection — satisfied

The compiler-derived operation fixes eight lifecycle names, five success finals and four ordered manifest members. Actual product checks at 1049–1127 authenticate bounded file bytes, exact roster, byte counts, SHA-256 values, full exact schemas/types, admission/postflight/final contract joins and eighteen ordered NoCoverage/NotRun cells. The final ledger row retains its expected-only-until-commit annotation; subsequent inspection compares it with actual final bytes.

Marker/staging/FAILURE/extra material vetoes the exact final roster. Nonregular, symlink, hardlink, oversized, malformed, non-finite, duplicate-key or schema-conflicting products reject. A marker need not parse to veto success. The physical observation is separate from creation, writer return and command delivery; a receipt-declared path comparison does not certify independently approved custody. M08 passes actual V2 writer products to the unchanged V1 physical inspector and requires rejection; semantic version rejection alone is not substituted. [Writer][WRITER] · [Tests M07–M12, M51–M53 and M66][TESTS]

### Q5. Creation and ownership frontier — satisfied

The material R5 ordering remains explicit at 1206–1226: check a preexisting candidate, arm creation, call real mkdir, record creation, separately open the root, bind descriptor/path identity, then install and fsync the initial veto. Preexisting candidates are not adopted. Armed but unrecorded creation remains unknown; a collision or replacement does not recover ownership from a pathname. Recorded creation consumes an empty or partial root even if opening or the first marker fails.

M14/M15 interrupt actual statements before mkdir and after its effect but before the recording assignment, with real mkdir unchanged. M16–M18 cover before/after-effect faults, genuine collision and unrecorded replacement. M19–M24 cover root-open, initial-marker and diagnostic boundaries. The fixture helpers forward real operations outside each precisely declared fault seam. These records demonstrate disposable source behavior, not current physical custody.

### Q6. Publication and last-mutation boundary — satisfied

The writer preserves exclusive file creation, actual readback, an anticipated final ledger identity and identical staging/final receipt bytes. It closes the parent once, performs ordinary rename, fsyncs the root while the veto remains, checks pathname identity, arms the final-unlink attempt, unlinks and performs only a read-only final path check before descriptor closure. The order is visible at 1222–1297 and agrees with retained R5 material behavior.

After an attempted final unlink, the diagnostic branch is unavailable because it requires `not final_unlink_attempted` at 1301–1302. No repair, marker, receipt rewrite, post-unlink directory fsync or automatic retry follows. An exception after a real unlink preserves unknown publication when the completed effect was not recorded. Ordinary rename supplies no no-replace primitive, namespace lock, continuous/exclusive custody or power-loss guarantee. M27–M34, M60 and M64 verify the relevant declared seams in the existing records.

### Q7. Diagnostics, cleanup and pathname facts — satisfied

FAILURE is optional, descriptor-bound and limited to pre-final-unlink failures. Availability, byte validation and point-in-time inventory are distinct fields; the inventory is explicitly nonexhaustive and may be stale. The failure-marker attempt itself can leave partial bytes. Empty or missing diagnostics do not override creation facts or establish success.

Parent/root descriptor variables are cleared before closing, so after-effect close failures are not retried as double closes. Cleanup failures preserve creation and publication observations. M31–M32 and M43 cover the close boundaries; M20/M23/M24/M29 cover missing or partial diagnostics. M33/M34/M56/M64 distinguish a moved root, replacement path, writer path uncertainty and the inspector's `declaredCandidateMatchesInspectionPath`. Structurally valid moved products do not establish completion at the declared candidate.

### Q8. Physical/command projection and response failures — ReturnRequired

Original observation types are validated before JSON detachment. Many tri-state, invocation, return, build/launch and schema contradictions reject, and genuine sealed structure cannot independently prove command completion. Fresh physical/outer binding equality, per-field evidence provenance and missing-value handling are substantive protections. Response serialization/write/flush is outside the writer classifier; one best-effort stderr attempt preserves earlier creation/publication facts, with no filesystem repair or repeated stdout attempt. Both-stream and partial/denial failures retain bounded outcomes.

However, **S2-R01 prevents a complete affirmative answer**. The missing cross-observation check admits a known no-output state with a normal return from the same writer invocation and produces an unjustified no-reconciliation classification. Authority remains closed, but the requested contradiction-rejection contract is incomplete. See section 3 for the exact unexecuted data and proof. Response-delivery regressions do not close this separate gap.

### Q9. Closed production entry and authority — satisfied

Inert AST checks confirm the new writer approval at line 65 is None, the retained writer approval at line 47 is None, and the custody-authority handoff approval at line 25 is None. Production execute denies before request/envelope reads, compiler calls, admission or mkdir. Preview also denies before protected reads or admission, even with a privately changed literal in its negative fixture. The executable-envelope parser remains unavailable; a matching proposal hash cannot supply an executable E/Q schema.

There is no public setter, environment switch, accepted caller report or proposal-kind path that authorizes production. Positive cases use private module copies with explicit synthetic approval and source/host observations, while real compiler/consumer/writer/inspector behavior remains in the fixture. The trusted Python/standard-library assumption is unchanged; these checks provide neither interpreter attestation nor a sandbox. [Entry][ENTRY] · [Writer][WRITER] · [Custody authority][CUSTODY]

### Q10. Evidence adequacy and stage limits — integrity satisfied; acceptance incomplete

The independent evidence audit reconciles the exact source identities, thirty-five host-manifest inputs, three committed logs, source AST inventories, actual verbose methods, command records, suite footers, original fixture receipts and fresh attempt-specific Actions metadata. All log/source identity checks reconcile. Existing passing executions remain valid as scoped observations.

All 63 original matrix IDs/titles and the 70-method mapping are retained. Forty-four applicable S2 portions have named methods, including every WL-01–WL-20 row. Mixed S3/S4 obligations remain unperformed. The mapping is not proof that every required input combination was checked: M62 misses S2-R01, leaving SC-07/RA-03 behavior insufficient for independent S2 acceptance. Matrix rows, aliases and fault subcases are not additional executed methods.

Intentional R5 differences are bounded: genuine V2 consumption, complete V2 products and physical/projection schemas, explicit preview closure, fuller diagnostic/cleanup observations and stricter type/binding joins. The retained writer and tests remain byte-identical. S3/S4, production permission and physical qualification are not inferred from fixtures or old-consumer integration receipts.

## 5. Verified execution evidence and practical limits

### 5.1 Host and exact-source CI accounting

| Evidence scope | Actual methods | Suites | Result / source |
| --- | ---: | ---: | --- |
| Primary final host | 254 = 70 S2 + 51 S1 V2 + 39 V1 + 94 R5 | 4 | All four recorded exits 0; source identities match T |
| Successor CI run `46623742682`, job `142559925914`, attempt 1 | 160 = 39 + 51 + 70 | 3 | T; completed/success; all 11 returned steps successful |
| Retained CI run `46623742905`, job `142559926739`, attempt 1 | 315 | 11 | T; completed/success; all 24 returned steps successful |
| Combined CI accounting | 475 executions; 436 distinct file-qualified methods | 13 distinct suites | Exactly 39 shared V1 methods |

The eleven retained suite counts are 94, 22, 25, 20, 18, 31, 23, 40, 39, 1 and 2. Host and CI totals are separate execution records and are not summed as unique coverage. Host commands use `-I -S -B` for S2/S1/V1 and the retained R5 suite's existing `-B` convention. The final host interval is 2026-12-01T10:04:25.445699+00:00 through 10:04:44.947886+00:00 on Linux/Python 3.12.14; successor CI records Python 3.11.18. The earlier retained-suite invocation error and earlier development source results are not transferred to the frozen final record. [Primary record](PRIMARY_REPORT.md) · [Successor CI][CIS] · [Retained CI][CIR]

| Committed transcript | Bytes | SHA-256 |
| --- | ---: | --- |
| `HOST_TESTS.log` | 62,798 | `ba96ac2d80892476aa9f75d938bf91ac025ed3fb1e722cf9e937e9d5aa5e4e05` |
| `CI_SUCCESSOR.log` | 87,567 | `d0f2471ed247136665bd2ca98b490cdcd0fd616eda0b67df8c731de7e6b8950c` |
| `CI_RETAINED.log` | 208,844 | `6e26d0e2eaa9b4fd91cf38f315122b12c27fdf986fc03ff6fee41c7e9837b20c` |

Fresh decoded CI logs re-encoded as UTF-8 match the committed bytes exactly, including both initial BOMs. Step counts refer to returned objects, not maximum step numbers. Host evidence is Primary's recorded execution and was not rerun by this reviewer.

### 5.2 Genuine fixtures and retained integrations

The S2 success receipt from M44 records three genuine compiler/consumer sequences, six exclusive writes, one stage-to-final rename, five actual final files, four actual ledger joins and eighteen NoCoverage/NotRun cells. The uncertainty receipt from M60 records a real unlink followed by a controlled after-effect fault: creation true, valid physical structure, publication unknown, exit 2, command completion false, reconciliation required and retry forbidden. The uncertainty receipt agrees across host/CI; success invariants agree while disposable paths and path-dependent hashes appropriately differ. Neither fixture establishes production approval or physical Mac qualification.

All three retained AP6/AP7 receipts match their raw records. They retain old consumers `d5b_local_admission.read_plan` and `d5b_rr5_source_preflight.checked_profile`, actual pinned sibling source and private file-ref transport. AP6 records ten ref calls; stable AP7 twenty calls and six comparisons; persistent-mutation AP7 retains ten earlier calls, completed consumers, zero post comparisons and its rejection. The persistent-mutation receipt retains `privateAP5FileTransportOnly=false` because this negative fixture also performs the private AP4 post-consumption mutation. Its ten earlier ref calls still record `actualTransport=file`; no postIdentity ref call completes. Production HTTPS is false throughout. These three integrations were NotRun on the host and passed in retained CI; they do not qualify successor consumption, configuration/composition or Local execution.

Fresh source-run metadata preserves seven automatic runs: the two required passes, the separate Native B1 source-host pass and four ancillary cancellations. Cancellations are not passes, and no cause is inferred. No reviewer dispatch or retry occurred.

## 6. Publication, return and stopping point

The independent publication adds this report and `INDEPENDENT_EVIDENCE.json`, prepends the current ReturnRequired result to README/CURRENT_STATUS, and records the explicitly requested source-only validation in LOCAL_VALIDATION. Because the finding requires a Primary source correction, RETURN_TO_WEB receives a corresponding additive return entry. Every previous byte of each modified canonical document is preserved. WEB_TO_LOCAL, source, tests, workflows, accepted evidence and the three sibling feature refs remain unchanged.

The prior Connector transport proof recorded in M was refreshed through eight exact smoke-ref/commit reads on `codex/assembly-shadow-smoke-20261130-plan-mx35lfl8`. All expected smoke commit identities and parent/tree metadata match. No new smoke mutation is claimed. Those branches remain because the exposed Connector has no delete-ref capability; they establish transport only. Publication uses the documented tree/commit/ref path with an expected-M non-force lease, followed by complete changed-file and four-repository remote readback. Its final containing commit is reported externally.

**Next Primary work is the S2-R01 correction and S2 rereview, not S3.** Dynamic compiler/writer recapture and private initialization remain future S3 closure obligations. S4 still owns actual configuration/identity composition, unchanged-AP5 compatibility and final descriptors. **P-N01 remains S4:** malformed or non-finite values anywhere in complete original C/I, including unshared closure subtrees, must reject before either observer with closed serializable output and truthful progress. S1 parsing, S2 product checks and retained AP6/AP7 tests do not discharge it.

| Current boundary | State after this review |
| --- | --- |
| Independent S2 review | **ReturnRequired — S2-R01** |
| Source correction / new regression by reviewer | Not performed; Primary-owned |
| Accepted S1 / retained historical verdicts | Preserved at their original identities and scopes |
| S3 / S4 implementation | Not started by this review; no continuation authorized |
| WEB_TO_LOCAL | CLOSED_NO_LOCAL_EXECUTION |
| D5BLocalExecution / D5LocalValidation | NotAuthorized / NotAuthorized |
| Three production approval literals | None / None / None |
| Production E/Q, revocation, physical namespace/custody and Mac qualification | Unestablished |
| Current D5 native / Unity / Player | NotRun |
| Real D5 Player cells | 0 passed; all 18 NoCoverage |
| R03Accepted / H2Passed / ReadyForHumanReviewGate | false / false / false |

Stop after this bounded documentation publication and exact remote readback. A passing future S2 rereview and the accepted plan's subsequent continuation are required before S3. No Local execution or Human Review Gate readiness follows from this review.

[REQUEST]: https://github.com/night-outlook/hybridclr_demo/blob/8bbc8a35433447f20078fec73a472b4125a3da8d/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/INDEPENDENT_REVIEW_REQUEST.md
[DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_S2_WRITER_2026-12-01/DESIGN.md
[ORIGINAL_DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/65b71bf557158a57f61ccd527f02e509d8166831/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/DESIGN.md
[WRITER]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py
[TESTS]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py
[COMPILER]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract_v2.py
[ENTRY]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Local/run_d5_local_v2.py
[CUSTODY]: https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Admission/d5b_custody_authority.py
[TCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/543668f3ec97c11b29268b7d590ccc98a86abcca
[MCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/8bbc8a35433447f20078fec73a472b4125a3da8d
[CIS]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742682/job/142559925914
[CIR]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742905/job/142559926739
