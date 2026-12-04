# Independent review request: post-S4 I4 read-only qualification tooling

[HANDOFF: Primary Implementation -> Independently Review]

Prepared 2026-12-04 UTC for the I4 packet dated 2026-12-03. **Requested gate: source and recorded-evidence inspection only. Independent disposition is pending.** Primary's internal review and existing fixture runs do not supply independent acceptance.

## 1. Exact source and containing evidence commit

Review immutable source **T = `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56`**, tree `7a221e353fa7e5921369b1c39a517547586fff7f`, in `night-outlook/hybridclr_demo`. Its sole parent is accepted I3 independent-review commit `f62c7c467574d2fb3d6222a64f88cd98a02d0d0c`, tree `338942ec6aae86c7fcc648130a47b4f62e605366`. The source adds exactly the 12 regular `100644` files in [SOURCE_ADDITIONS.json](SOURCE_ADDITIONS.json); it changes or deletes no existing path. All 84 retained inputs in [RETAINED_INPUTS.json](RETAINED_INPUTS.json) keep their prior Git blob identities.

The containing evidence commit is a separate, sole-parent **Docs-only child of T**. Its full commit cannot be embedded in its own committed document. Resolve that commit from the exact external handoff, record its full identity, and verify its parent and complete delta. The table below identifies the tested source and fixed sibling pins; it is not a claim that T is the final feature-branch HEAD. The external four-repository handoff must identify the containing evidence child as the demo HEAD and repeat the three unchanged sibling HEADs. All four repositories use `codex/assembly-shadow-r01b-h1` and canonical `https://github.com/night-outlook/<repository>.git` origins.

| Repository | Immutable tested source or unchanged sibling pin | Recorded Mac path; physical state unverified |
|---|---|---|
| `night-outlook/hybridclr_demo` | `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` |
| `night-outlook/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` |
| `night-outlook/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` |
| `night-outlook/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` |

These four Mac paths are recorded leads only. Primary did not inspect them physically during I4. No runner, history, parent or candidate path gains physical verification from this table. The workspace parent is not a fifth source repository.

## 2. Read order and original evidence

1. Read the current headers in the canonical [README](../../../../../../README.md), [WEB_TO_LOCAL](../../../../../../Handoff/WEB_TO_LOCAL.md) and [CURRENT_STATUS](../../../../../../Plan/CURRENT_STATUS.md). Preserve their historical suffixes and the Local-owned canonical records.
2. Read [PRIMARY_REPORT.md](PRIMARY_REPORT.md), [VERIFICATION_STATUS.md](VERIFICATION_STATUS.md), [IMPLEMENTATION.md](IMPLEMENTATION.md) and [OPERATOR_PROCEDURE.md](OPERATOR_PROCEDURE.md). Follow the accepted design and verification-matrix references from the canonical handoff.
3. Independently inspect the eight new Python files and workflow at T. Use [SOURCE_ADDITIONS.json](SOURCE_ADDITIONS.json), [SOURCE_TREE_DELTA.json](SOURCE_TREE_DELTA.json) and [RETAINED_INPUTS.json](RETAINED_INPUTS.json) for exact paths, modes, bytes and object identities. Verify the evidence child's Docs-only boundary separately.
4. Inspect [HOST_METADATA.json](HOST_METADATA.json), [CI_METADATA.json](CI_METADATA.json), their exact raw logs, [METHOD_INVENTORY.json](METHOD_INVENTORY.json) and [EVIDENCE_RECONCILIATION.json](EVIDENCE_RECONCILIATION.json). Inspect [EVIDENCE_FORMAT.md](EVIDENCE_FORMAT.md) and [EVIDENCE_ARCHIVES.json](EVIDENCE_ARCHIVES.json) before decoding the lossless original fixture and receipt payloads. Metadata, indexes and summaries do not replace those originals.
5. Read [INTERNAL_REVIEW_EVIDENCE.md](INTERNAL_REVIEW_EVIDENCE.md) to identify corrected findings and declared review limits. Reassess the final source independently; this is Primary internal evidence and earns no independent-review credit.

At preparation, all five scoped CI runs completed successfully on T: I4 121 methods, I3 105, I2 86, S4 253 and retained 315. The separate source-host I4 run passed 121 methods. Confirm the exact run heads, job conclusions, raw-log identities and method reconciliation from the committed metadata; earlier runs and abbreviated status text cannot substitute. Repeated methods and subtest rows are separate quantities. If required final evidence is missing, inconsistent or inaccessible, return the gap to Primary instead of generating a new run.

## 3. Authorized inspection boundary

The reviewer may read source and evidence; parse inert JSON; decode the documented lossless archives; compute hashes and Git blob/tree arithmetic; inspect Python AST without importing or evaluating project modules; and compare exact original bytes, method identities, counts, modes and object relationships. These are evidence inspections, not semantic replay of the project implementation.

Do not rerun any project test, integration script, collector, assessor, reconciler, controller, bootstrap, client or writer. Do not dispatch new CI, probe a physical Mac or live production ref for qualification, acquire custody, create a candidate, modify an implementation or approval literal, publish H/E/A/Q, launch Unity, perform a native build or launch a Player. Missing execution evidence is a Primary-owned return item. Only the independent review outputs and their authorized Local-owned record updates below belong to this task.

## 4. Required source and evidence checks

### A. Acyclic originals and declared-binding scope

Verify the exact seven-field collection request: `schemaVersion`, `kind`, `scope`, `identities`, `locations`, `candidateBasename`, `target`. It must not require a future final review, decision or subject reference. The observation binds that request. Later, after downstream originals exist, `R03D5BQualificationAssessmentBasisV1` binds the request and observation pins plus qualification expectations, obligation inputs and binding inputs. Claims bind that basis. The four assess inputs and four expected Git blob pins must all authenticate byte equality before any JSON is parsed. Inspect strict UTF-8, exact keys/types, duplicate/nonfinite rejection and original/depth/node bounds.

Inspect the archived acyclic fixture's six actual originals in construction order: request, observation, fixture review, fixture subject, assessment basis, claims. A later consistency assessment cannot be an upstream original already covered by the earlier review. The fixture's review and subject are synthetic and confer no authenticated human decision or independent acceptance.

The strongest pure result is `ConsistentDeclaredBindings_Unqualified`, scoped to `DeclaredBindingsOnly_CollectorStagePayloadsOpaque`. It must retain `suppliedStagePayloadsValidated=false`, `suppliedObservationStageStatus=ClaimsOnly`, `originAuthenticated=false` and `productionQualification=false`. The pure API does not consume or semantically revalidate referenced review, subject, operation, E/C/I/Q or control-record contents. Even a coherently repinned four-original packet cannot prove an old review covers a changed tuple. Raw host/AP5/helper stage payloads remain opaque to this pure assessor. A supplied `Collected` or `Observed` label must not gain physical-success or authority credit.

### B. M05 and M15 claims, time and retained requirements

Inspect decision subject, review, operation, actor, channel and stable record bindings; reviewer/decision/custodian/controller independence; machine/boot/time origins; start-inclusive and end-exclusive `[start,end)` comparisons; unknown, future, regressing and mismatched clock claims. Caller strings and valid byte pins cannot authenticate origin, establish trusted current time or nominate a provider/key. Confirm all ten retained obligations, ten bindings and eight non-substitutes remain exact and all-required production satisfaction remains false, including the all-positive fixture.

### C. Actual collector joins and bounded host reads

Inspect the fixed private captured-leaf catalog, all-before-execution pin checks, same-byte execution, nine retained helper/configuration captures and transitive literal pins. Verify the fixed `locationsBefore → host → identities → locationsAfter` order, early schema rejection, stop-on-failure behavior, retained prior/failed reports, exact five-row and physical namespace joins, and the successful report's 4 MiB assessor-input bound. Reject false semantic credit from malformed or merely positive report labels.

Inspect fixed absolute metadata commands, bounded streaming stdout/stderr, finite deadlines, process cleanup, fixed environment/closed stdin, executable/path identity checks and complete-versus-prefix digest labels. The host reader observes Unity bytes and Apple tool metadata; it does not execute Unity or compile with clang. The interpreter, standard library, OS and installed-tool trust remain assumptions; this code is not a sandbox. Ordinary filesystem calls can block despite cooperative read deadlines. Source review must preserve these limits.

### D. M16, M17 and M20 locations, custody and five refs

Inspect all five ordered roles, full source/runner refs, distinct approval history, exact commit/tree/repository/root joins, six history roles and strict original-S comparator. Verify absence cannot be inferred from lookup failure, every existing candidate object is a collision, and no adoption or repair path exists. Inspect actual disposable collisions, aliases, changed parent identity, original-S drift, file-Git A→B→A and namespace replacement evidence with the fixture substitutions named.

For every five-ref control row, require the declared ordinary, privileged-administration and recovery/restoration routes, publisher, record references and complete interval. Inspect Held/Lost/Unknown state, observed loss, coverage gaps, machine/boot/subject/operation binding and controller restoration/permanent destination policy. For namespace custody, cover parent, candidate and relevant ancestors through teardown/outcome capture and both replacement windows: mkdir-to-open and relocation after the final sample. Matching endpoint observations and after-the-fact detection provide **no M17 exclusion qualification**. Production HTTPS, all administrative routes, actual Mac volume equivalence, independent mechanism provenance and continuous custody remain unqualified.

### E. M18 receipt structure and unknown outcomes

Verify the exact eight lifecycle names are a policy roster; successful structure contains exactly five physical files (`ADMISSION.json`, `CELLS.json`, `POSTFLIGHT.json`, `MANIFEST.json`, `LOCAL_BATCH_RESULT.json`), and the manifest has exactly four ordered unique members, excluding itself. Cells are exactly D5-C01–D5-C18, all `NoCoverage`/`NotRun`, with zero passed Player cells.

Inspect genuine retained V2 projection, original-byte capture and directory identity bracketing. Do not infer creation, output count, ownership, visibility, cleanup, writer return, command exit or response delivery from structure alone. `inspectionPathDiffersFromDeclaredCandidate` reports a current path mismatch; `relocationHistory=Unknown` preserves the absence of observed history. Even a valid receipt at the declared path cannot establish prior custody. Preserve the final incomplete-marker-unlink boundary, no repair/adoption/retry behavior and the distinction between visible files and power-loss durability.

### F. Preservation and retained M06–M14 integration

Verify exactly 12 source additions, no existing source/test/workflow changes, all 84 retained inputs, and the unchanged V4 graph of 18 runtime entries, 19 import edges and 11 declared dependency edges. I4 must remain outside that accepted execution graph. The fresh I2/S4/I3/retained CI on T supplies recorded closure, configuration, publication, claim/withdrawal/dispatch/restart and actual dry writer/inspector integration evidence. Inspect the regenerated fixture H/E/A/C/I and their original links, with fixture labels intact; do not grant production authority to them or rerun them.

The evidence child may update Primary-owned documentation headers and add packet evidence. It must preserve historical suffixes and leave canonical `Handoff/LOCAL_VALIDATION.md` and `Handoff/RETURN_TO_WEB.md` unchanged before this independent review. Check complete Git-tree/mode deltas, not only a truncated compare summary.

### G. Honest provenance and independent conclusions

The four earlier contract findings have a captured RED log but no archived complete original source bytes; do not claim exact-source RED replay. The fifth, acyclic-order finding has an archived exact RED source/test pair with pins. Final-source regressions and exact-source GREEN evidence are the authoritative final behavior record. The internal note describes other corrected receipt/collector issues. Confirm the archives and claims agree, including the observation fixture's synthetic historical-S/private file transport and receipt tuple that is not the disposable AP5 tuple. The whole-collector fixture separately joins genuine readers under explicitly named host/tool/transport doubles.

## 5. Required independent outputs and disposition

Write the independent report at [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md) and machine-readable evidence at [INDEPENDENT_EVIDENCE.json](INDEPENDENT_EVIDENCE.json) in this packet. These are requested output paths, not existing acceptance evidence. Record the containing evidence commit, T/tree/parent, four repository/ref pins, reviewed source blob identities, exact logs/archive/index identities, count reconciliation, retained preservation and source-delta checks, and the permitted inert operations actually performed. Distinguish checks directly performed from Primary assertions inspected.

The report and JSON must include the reviewer/scope, findings with exact paths/symbols or lines and materiality, artifact/claim mismatches, remaining assumptions, host-versus-physical matrix, evidence gaps, closed authority values and one of these exact dispositions:

- `PassPostS4ReadOnlyQualificationToolingSourceOnly`: the source tooling and recorded evidence are internally consistent within this bounded source-only gate, with no unresolved material finding. Physical/authentication/custody/publication/admission requirements remain open.
- `ReturnRequired`: a material source, evidence, preservation, scope or handoff defect prevents this source-only pass. Identify the concrete issue, evidence, required correction and Primary owner. Do not implement the correction or run missing tests.

Append the factual review result and links to canonical [LOCAL_VALIDATION.md](../../../../../../Handoff/LOCAL_VALIDATION.md), preserving its existing content. Record material return items in canonical [RETURN_TO_WEB.md](../../../../../../Handoff/RETURN_TO_WEB.md). Primary owns implementation fixes, dependency/pin updates, renewed execution evidence and republishing. A source-only pass must not be called executable admission, Local execution acceptance or physical qualification.

## 6. Closed exit state

Keep `approvedEnvelopeGitBlob=null`, `independentlyReviewedExecutableAdmission=Pending`, `explicitUserLocalApproval=NotAuthorized`, `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`, `D5BLocalExecution=NotAuthorized`, `D5LocalValidation=NotAuthorized`, and `R03Accepted=false`, `H2Passed=false`, `ReadyForHumanReviewGate=false`. No `canClaim`, `canDispatch`, `canWrite`, `allowNativeBuild`, `allowPlayerLaunch`, `productionQualification` or `originAuthenticated` field becomes true. All eighteen real Player cells remain `NoCoverage`/`NotRun`.

Stop after publishing the independent source-review records. A later physical-qualification proposal, publication decision or one-use operation requires its own concrete scope and authorization.
