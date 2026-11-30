# D5-B AP8 independent source review

Date: 2026-11-30 (America/Los_Angeles)  
Role: Independent Source Review, separate from Primary Implementation and physical Local validation  
Disposition: **PassPlanAuthorityContractSourceOnly**

## 1. Decision and exact scope

**AP8 passes the plan-authority contract source review at tested source `6ecef5766809a1b2aebf74314931b565919ebbcb`. No material in-scope finding requires Primary correction.** This decision covers the fixed-byte semantic compiler, proposed adapter, intent and proposed-outcome validators, explicit input CLI, 39 new methods, retained evidence and preservation contract. The later Primary packet `bc012a30385dcd9e7fa9aa24a13579579af68f34` is a documentation/evidence-only child; it is not the CI-tested source. The review publication is the separate commit containing this report.

The compiler authenticates all supplied original bytes before interpretation, retains every legacy field without transferring authority, and checks complete adapter/claim semantics against independently coded rules. Proposed completion remains nested data. Current authority, actual activity and runtime coverage stay closed. These conclusions rest on full source and test-body inspection, inert AST/data/hash analysis, immutable GitHub content, fresh CI metadata/log readback and complete preservation checks.

Actual runner consumption of the AP8 adapter, successor executable/import/configuration closure and publication, physical/live-ref and output-custody qualification, externally pinned Q, revocation checks and explicit user Local approval remain unresolved. The proposed seven-file output list omits a retained writer failure product, FAILURE.json; this is expressly disclosed future compatibility work. The retained integrations do not consume AP8. This pass cannot serve as executable admission, a Human Review Gate, runtime acceptance or permission for a later milestone.

The companion [D5B_PLAN_AUTHORITY_CONTRACT_AP8_INDEPENDENT_EVIDENCE_2026-11-30.json](D5B_PLAN_AUTHORITY_CONTRACT_AP8_INDEPENDENT_EVIDENCE_2026-11-30.json) contains exact source identities, all 77 legacy scalar-leaf mappings, 39 complete test bodies and assessments, all 315 suite identities, raw method/footer positions, all three integration receipts, 24 additional static cases, preservation identities and publication constraints. Reviewer-authored inert checks are not additional subject tests.

## 2. Identity, ancestry and change boundaries

| Role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| Accepted AP7 baseline B | `f96282ccbcffc023b213997709ea42a7237b15c5` | `738f7c6a6d9ef6125ea4c240b98aac184ba16772` | `5f1565a4c5f63c39dd1db15ed2a7904428467d81` |
| Exact tested AP8 source T | `6ecef5766809a1b2aebf74314931b565919ebbcb` | `40a75e3d6b10eb037b95941df50c6467a09b5ef0` | B |
| Primary documentation packet M | `bc012a30385dcd9e7fa9aa24a13579579af68f34` | `68f5614cd9389c5e53ee0a4c5b4964f3f4e51cbf` | T |
| This independent publication I | Resolve from containing Git commit | Resolve from containing Git commit | M required |


Fresh Connector commit objects establish T's sole parent B and M's sole parent T. Each complete compare is one commit ahead, none behind. The source delta has exactly five paths, four additions and one modified workflow, with no deletions:

| Source path | Git blob | UTF-8 bytes | SHA-256 |
| --- | --- | --- | --- |
| [.github/workflows/r03-b2-d5b-local-admission-source-host.yml](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/.github/workflows/r03-b2-d5b-local-admission-source-host.yml) | `db525cef4208f4d4fdd89c96720ff8a9cd49d5fc` | 14776 | `b7d52fb3717b8aa2ab0dc0214efcb61392746b093153a524ed8763935f899edd` |
| [Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_DESIGN_2026-11-30.md](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_DESIGN_2026-11-30.md) | `0e1c267a4382c24c0d13d7676f4e05cfaadc4f2c` | 12916 | `9573bb5ec11ed5df6488a1695d349b131a61af59205d004a625a05e92c925c04` |
| [Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_adapter_v1.json](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_adapter_v1.json) | `82c1832dad544f33f7213ffef371e1b2999a5dcc` | 5741 | `3ffe5eb2450c0f574e09e75cc69e81bb191596c9dafef5158e198396c901fb6d` |
| [Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract.py](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract.py) | `26dc13684c3a2cb44a67f28b306ba56f9ef7361c` | 28900 | `b96066e329dcaf1914dd508e41726657909c6933abf3b83c78978202d861fc09` |
| [Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract.py](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract.py) | `1acdbac75f19969e1c112aefd5ee2d5263601d50` | 47154 | `cfd8a58f414272b18a286e94666a030637e9ce3aefbfaa7f0dbb364c23bb1282` |


The complete T-to-M delta is exactly these eight documents/evidence files. All five source identities survive into M:

| Documentation path | Change | Added lines | Deleted lines |
| --- | --- | --- | --- |
| `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` | modified | 111 | 0 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_CI_46384499070_JOB_141731312728.log` | added | 1586 | 0 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_INDEPENDENT_REVIEW_REQUEST_2026-11-30.md` | added | 72 | 0 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_PRIMARY_EVIDENCE_2026-11-30.json` | added | 4601 | 0 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_PRIMARY_HOST_2026-11-30.log` | added | 417 | 0 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_PRIMARY_REPORT_2026-11-30.md` | added | 97 | 0 |
| `Docs/AssemblyShadow/Plan/CURRENT_STATUS.md` | modified | 18 | 0 |
| `Docs/AssemblyShadow/README.md` | modified | 18 | 0 |


The four feature refs were independently read from GitHub, together with their commit objects:

| Repository / branch codex/assembly-shadow-r01b-h1 | Review-entry head |
| --- | --- |
| `night-outlook/hybridclr_demo` | `bc012a30385dcd9e7fa9aa24a13579579af68f34` |
| `night-outlook/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` |
| `night-outlook/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` |
| `night-outlook/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` |


These are remote Git observations. All supplied /Users/ah/GitHub/hybridclr/assembly_shadow_h1r paths remain historical candidates with physical state Unverified. No Mac path was accessed. The final demo ref is expected to move only from M to this independent documentation publication; sibling refs must remain unchanged.

## 3. Method and independence

The current committed README and closed WEB_TO_LOCAL were read first, then CURRENT_STATUS, the Local-owned records, AP8 design/request/Primary report/machine evidence/raw logs, exact source, complete AP8 tests, retained integration sources and accepted history. Root and three parallel review tracks independently assessed source semantics, test topology, and CI/provenance/preservation. Root adjudicated their bounded results and reconciled key commit objects, complete deltas, raw receipts and the final closed constants.

Every repository retrieval used GitHub Connector at an immutable commit or explicitly checked feature ref. Reviewer-written scratch scripts only read text, parse AST/JSON, extract literal AST values, hash bytes, compare inventories and assemble documentation. No submitted or predecessor code was imported or executed. No reviewed tests, counterexamples, reproduction, Local admission, Unity/native build, Player, Q or additional CI run was performed. Proposed execution behavior below is a source deduction; recorded host/CI behavior is attributed to its actual transcript.

The host transcript is authenticated committed Primary evidence, not an execution independently witnessed here. Fresh CI run/job/log reads independently corroborate the recorded exact-source CI result. Primary's internal peer assessment is not substituted for this decision. Complete Git comparisons and directory/file/blob identities provide the preservation proof; recursive-tree transport errors did not require a missing-state inference.

The user explicitly requested the final result in LOCAL_VALIDATION.md. This publication therefore adds a clearly marked source-only entry and retains every prior byte. It does not reclassify this review as physical Local validation. RETURN_TO_WEB.md and WEB_TO_LOCAL.md are unchanged by this independent publication.

## 4. Source-contract adjudication

Line abbreviations in this section resolve to exact T: **C** = [d5b_plan_authority_contract.py](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract.py); **A** = [adapter JSON](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_adapter_v1.json); **L** = [retained legacy plan](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_plan_v1.json); **W** = [retained writer](https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission.py); **D** = [AP8 design](https://github.com/night-outlook/hybridclr_demo/blob/bc012a30385dcd9e7fa9aa24a13579579af68f34/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_DESIGN_2026-11-30.md). AP1/AP2/AP3/AP4 abbreviations denote the corresponding preserved modules under Tools/AssemblyShadow/R03IR/D5Local.

### 1. Original bytes, pins and ordering

The three public APIs accept only raw legacy/adapter/optional claim bytes and their prescribed pins (C:434–453). There is no report, parsed object, observer result, module, callback, approval object, request path or execution-mode parameter. `LEGACY_PLAN_BLOB` is internal and fixed (C:20); external adapter and optional claim pins are exact `str`, length 40, lowercase hexadecimal (C:48–51). Each input must be exact built-in `bytes`, not a mutable buffer or subclass, with at most 1 MiB, and match the Git blob hash including its byte-length header (C:43–45, 405–410).

`_run` checks isolation first, forms its closed ordered input roster, completes the entire pin loop, then begins the parse loop (C:392–414). Therefore valid legacy and adapter pins followed by an invalid optional claim pin cannot start even legacy JSON interpretation. Verified-pin progress is appended only after that role passes its type, bound and hash checks. The adapter identity used in claim comparison is the exact expected identity already proved equal to its original bytes, not a canonicalized substitute (C:417, 422, 426).

This correctly distinguishes identity from meaning. Reformatting the adapter demands a new external pin; it may preserve semantic meaning. Reformatting the fixed legacy plan does not satisfy the internal original-byte pin. Repinning semantically changed adapter or claim bytes only reaches the later independent semantic rejection. This implements D:39 without inventing a trusted adapter from caller-provided hash assertions.

### 2. Strict JSON and complete typed comparison

`_parse` decodes strict UTF-8, uses an object-pairs hook at every object depth, rejects named non-finite constants, requires a top-level dictionary and completes `_finite` before return (C:74–108). The finite traversal checks both dictionary keys and values, every list item, finite floats, valid UTF-8-encodable strings, and the exact JSON scalar types. Exponent overflow is caught even though it can enter through ordinary floating-point parsing rather than `parse_constant`. Unpaired surrogates in either keys or values fail their strict re-encoding. A role is appended to `parsedInputs` only after all this completes (C:412–414).

`_exact` checks exact built-in type before values; dictionaries require equal complete key sets, lists require equal length and recursively compare each ordered position, and primitives require equal values (C:59–71). It neither drops unknown fields nor sorts/deduplicates lists. Consequently `true` cannot replace integer 1, integer 0 cannot replace `false`, and floating-point 1.0 cannot replace integer 1. Reordered object keys can be semantically equivalent; reordered requirement/product/cell lists are not. The Python JSON parser's string keys avoid non-string dictionary-key aliasing.

All supplied JSON finishes parsing before any legacy or adapter semantic check (C:412–417). Duplicate keys, bad UTF-8, finite-walk failure or excessive recursion in a later claim therefore cannot falsely retain completed semantic compilation. Deep or oversized input may reject more narrowly than a hypothetical unrestricted JSON language; the stated contract promises bounded original inputs and fail-closed parsing, not universal acceptance. Recursive failures are caught at `_run`'s ordinary exception boundary (C:430–431). No submitted malformed input was executed to test these deductions.

### 3. Every legacy field is retained, with its meaning separated

The fixed L blob authenticates all values before parsing; `_legacy_identity` additionally enforces the exact nine top-level fields, schema, kind, branch, complete closed authority, closed mode and `actualUnityVersionObserved=NotRun` (C:288–298). The compiler then partitions the actual parsed L value, reconstructs all nine fields and applies recursive exact comparison (C:301–327). No adapter authority or hypothetical outcome is merged into the reconstructed legacy plan.

| Legacy field | Complete retained content | Normalized destination and source lines |
|---|---|---|
| `schemaVersion` | Integer 1 | `legacyIdentity.schemaVersion`, C:304 |
| `kind` | Legacy plan kind, distinct from adapter/claim kinds | `legacyIdentity.kind`, C:304 |
| `branch` | Exact existing feature branch requirement | `legacyIdentity.branch`, C:304 |
| `sourceAuthority` | All 9 fields: preflight review label/code/profile/review/C10 pins, unresolved demo placeholder and three sibling commits | Entire `sourceConstraintTemplate`, C:305; L:5–15 |
| `target` | Platform, architecture, Unity version, backend, C++ configuration, feature-on/off controls, diagnostics, stripping, developer mode and disk requirement | Eleven fields in `targetRequirements`, C:306–307; L:16–29 |
| `target.actualUnityVersionObserved` | `NotRun`, not a discovered Unity version | `baselineEvidence.actualUnityVersionObserved`, C:309–310 |
| `custody` | All 12 keys/17 scalar leaves: layout, Original S, ordered 6 historical roles, historical comparator policy, proposed name pattern, absent-output/clean/live-ref/disjointness requirements, pre-admission output prohibition and two old B1 counts | Entire `custodyRequirements`, C:308; L:30–50 |
| `producerScope` | Candidate/not-linked C10 status, native NotRun, real Player NoCoverage, Original S comparator-only, ordered 18 cells, 0 passed and 18 NoCoverage | Entire `baselineEvidence.producerScope`, C:311; L:51–78 |
| `authorization` | All 11 closed fields, including null envelope and unauthorized Local states | `baselineAuthority.authorization`, C:313; L:79–91 |
| `mode` | `PrimarySourceOnly_ExecutableLocalAdmissionNotAuthorized` | `baselineAuthority.mode`, C:313; L:92 |

`sourceContract in the companion evidence` enumerates every one of the **77 scalar leaves**, its exact type/value and destination JSON pointer. Scalar counts are 1/1/1/9/12/17/24/11/1 for the nine top-level fields respectively. The normalized field named `legacyIdentity` includes the branch requirement without weakening it; A's complete `fieldDisposition` must equal the fixed coded disposition and is not allowed to reinterpret these values.

The source placeholder is copied literally rather than looked up (C:305; L:11). Both `legacySourceTemplateResolved` and `currentSourceIdentitiesVerified` remain false (C:348, 355). Requirement settings such as IL2CPP/Release, feature enablement, minimum free space and required remote checks remain requirements. Historical B1 counts and preflight review pins are retained data, not fresh observations or permission to run those checks.

### 4. Adapter rules are independent, exact and closed

The adapter is checked against a literal returned by `_expected_adapter`, not against an expected object loaded from the same caller file (C:121–263, 417). Inert `ast.literal_eval` extraction of that single literal and independent recursive data comparison confirms it exactly matches all of committed A, including nested types. This is AST/data inspection, not invocation of `_expected_adapter` or any submitted function.

The policy fixes kind/branch/legacy blob/use, all nine dispositions, the sole operation, integer maximum 1, read-only inspection scope, absent external canonical root, rejection/reconciliation for existing or uncertain output, one separately approved write root, seven ordered proposed filenames, seven false mutation/build/launch/promotion/retry flags, and closed current authority/mode (C:123–156, 252–263; A:2–41, 185–199).

Future authority is an exact `AllRequired` conjunction of ten obligations, ten exact required bindings and eight explicit non-substitutes (C:157–185; A:42–78). A caller cannot remove an obligation, duplicate one in place of another, relabel the conjunction, add an approval assertion or append a new executable selector after repinning: complete key/type/value/list comparison still rejects. The API does not accept evidence for satisfaction of these obligations; `futureAuthorityRequirementsSatisfied` remains false (C:350).

The proposed outcome constraint fixes one dry output, no runtime evidence, native and Unity NotRun, zero passed cells, 18 NoCoverage cells, D5 unauthorized, false R03/H2/Human Review flags and all 18 exact ordered cell IDs with `NoCoverage`/`NotRun` (C:186–251). This is policy validation only; there is no receipt path or actual product inspection.

### 5. Intent/outcome byte binding and proposed/current separation

Intent schema fixes its own distinct proposal kind, exact adapter blob, one operation/count/output policy, two requested dry effects, six forbidden effects and closed current authorization (C:266–277). Outcome schema fixes its own distinct kind, exact adapter blob, the same operation and the complete coded hypothetical completion object (C:280–285). Both claims have original-byte external pins checked before parsing; neither can bind an earlier formatting-equivalent adapter when the supplied adapter uses different original bytes (C:397–410, 422, 426).

The exact key sets contain no output path, source tuple, runner, envelope or Q. A conforming intent is thus not the retained writer's request or approval envelope. W:454–495 independently requires its own pinned approved-envelope kind, approval gates, exact source identities, physical paths/roots and Unity bytes; W:612–615 builds a different request shape from approved data. AP8 invokes neither path.

Outer current facts come only from `_closed_report` and `_closed_authority`, not from claim contents (C:111–118, 339–367). Hypothetical `WEB_TO_LOCAL=CLOSED_AFTER_SINGLE_DRY_ADMISSION` remains nested in `normalizedPolicy.proposedCompletionConstraints` and, after validation, `proposedOutcome.proposedCompletion`. Outer `WEB_TO_LOCAL` stays `CLOSED_NO_LOCAL_EXECUTION`; `outcomeActuallyObserved`, `oneUseReceiptCreated`, `outputCreated`, `QValidated`, `QExecutionAuthorized` and `executionAuthorityVerified` stay false. Native/Unity remain NotRun and the real Player totals remain 0/18. There is no flattening or authority overlay.

The source's `independentlyReviewedPlanAuthorityContract=Pending` is intentionally frozen source-era context (C:361). Independent documentation may later record its review without modifying tested source or turning the returned object into a credential. D:37 expressly describes trusted-process observations and supplies no downstream authority consumer.

### 6. Truthful partial progress and detached results

Progress consists only of local stage facts (C:330–336). It cannot override closed outer keys through public APIs because `_progress` is internally constructed and public inputs are bytes/pins. Stage append/assignment occurs after the respective check, in source order (C:405–428).

| Failure point inferred from control flow | Retained fact | Fact not claimed |
|---|---|---|
| Isolation or first pin failure | Initial closed report | No pin, parse or semantic success |
| Later adapter/claim pin failure | Only earlier verified pins and their identities | No parsing or semantic checks |
| Later JSON/finite-walk failure | All pins, only earlier fully parsed roles | No semantic check; malformed claim absent |
| Adapter semantic mismatch after all parsing | All parsed roles and legacy identity check | No adapter/partition/claim success |
| Optional claim semantic mismatch | Complete legacy/adapter/partition and normalized policy | Claim success false; proposed claim stays null |
| Successful claim validation | Complete compiler and that one claim | No actual execution, output or future authority |

`planContractSemanticsVerified` derives from completed `legacyPartition`, and the two claim flags derive from their own completed stages (C:343–346). No false rollback of completed compiler facts occurs on a later semantic rejection. Rejected reports use the same closed fact constructor and retain progress (C:379–386, 430–431).

Successful observations are frozen dataclasses holding canonical finite JSON bytes; each `report` access deserializes a new detached dictionary (C:39–40, 370–376). Rejections serialize their own closed report and likewise return detached dictionaries (C:379–386). Internal partition aliases do not escape: serialization detaches nested data before return. Rejection exceptions are not claimed to be unforgeable/frozen credentials; the design promises detached reports. Caller mutation of a previously returned nested dictionary cannot rewrite the stored serialized report. Arbitrary trusted-process monkeypatching/object fabrication is outside the stated boundary, not an alternate authority route provided here.

### 7. Pure core and CLI boundaries

The module's imports are standard library only (C:9–18). The core call inventory in `sourceContract in the companion evidence` contains hashing, JSON, finite checking, ordinary data construction/comparison and isolation inspection; it contains no filesystem reader, subprocess, Git, network, helper/candidate initialization, dynamic import/evaluation, accepted observer, configuration consumer or writer call. The core does not call `_read_absolute` or `_fingerprint`. No concrete execution tuple, evidence path or callback is accepted as an operative core argument; the retained source template remains inert data. The trusted `-I -S -B` requirement is checked in the core and CLI (C:54–56, 394, 518); this is neither a sandbox nor standard-library/interpreter attestation, as the reports and D:89 explicitly state.

Only the CLI reader performs filesystem reads. It requires POSIX, absolute file input and a canonical parent; observes the parent inode; opens the directory and leaf with no-follow flags; uses descriptor-relative leaf access and nonblocking open; requires a bounded single-link, non-executable regular file; reads in bounded chunks; checks byte count and before/after/named leaf fingerprint; rechecks parent canonical identity; closes descriptors (C:456–501). A FIFO cannot become a blocking regular-file input, a symlink leaf cannot be followed, and files that are hardlinked, executable or oversized reject at the observed check. At exactly 1 MiB, the final bounded read still allows detecting another byte rather than silently accepting overflow (C:481–488).

These are observations of input files, not continuous/exclusive custody. A change-and-restoration between observations or after return is not ruled out, and an ancestor namespace is not atomically frozen. D:89 and the report's false custody/current-Mac/source fields avoid that overclaim. Raw lexical spellings normalized by `Path` are not independently attested; the stated boundary is an absolute file with canonical parent, not byte-for-byte pathname spelling.

The parser disables option abbreviation, requires the three base options, makes intent/outcome mutually exclusive and checks each claim/pin pairing before file reads (C:504–524). No execute/approve/mode/output or stdin-discovery route exists. Standard argparse handles unknown/missing/mutually exclusive arguments with argument-error exit 2; semantic/input failures report rejection/2, and normal conformance is 0 (C:535–544). Ordinary `--help` is argparse behavior, not authority. Structured semantic/input reports are printed to stdout; argparse argument errors may print usage/errors to stderr. No artifact-writing operation is implemented. Its file-read errors cannot claim completed core pin/semantic checks because the core has not yet been called.

### 8. Original authority and consumer boundaries remain unfinished

Original AP1 design lines 27–34 separates frozen H, E(H), separate runner A and later external Q. Its §4.3 at lines 48–52 requires a separately reviewed plan/adapter and successor activation contract; an envelope literal does not change closed-plan semantics. Retained AP1 code pins the R5 writer, substitutes only the one `None` approval literal and verifies the two-path H-to-A delta (AP1:135–145, 419–440). An inert adapter inherited from H can fit that topology while remaining unconsumed, precisely as D:77 warns.

Retained AP2's closed catalog contains wrapper, writer, preflight, legacy plan, profile and proposal envelope; its fixed plan pin remains the original L identity (AP2:27–42). AP3 fixes exactly three candidate modules and six artifacts, with explicit import forms and no AP8 adapter/contract (AP3:35–60). AP4 binds only captured legacy plan/profile views and calls exactly `read_plan(verify_blob=True)` and `checked_profile(..., check_blob=True)` (AP4:163–214). The retained writer validates the original closed plan (W:120–184) and its production approval pin is still `None` (W:44–47).

Thus AP8's actual consumer integration and executable/import/configuration closure remain absent. This is not a defect relative to the requested source-only scope; it prevents treating AP6/AP7 retained integration receipts as adapter qualification. A future implementation must resolve the successor publication/closure/consumer design and frozen H-prime/E(H-prime)/A-prime/later-Q dependency order in D:73–79. Neither this source review nor AP1's structural feasibility supplies Q or explicit user approval.

#### Concrete acknowledged writer compatibility limit

The seven proposed filenames in A:25–33 / C:143–149 omit `FAILURE.json`. The retained writer can write `FAILURE.json` on a recorded-created, precommit failure (W:850–864). Its success/staging filenames otherwise correspond to W:754–840. Consequently the proposed list is not an exhaustive all-path compatibility specification for the retained writer. D:63, M Primary report line 13 and current handoff line 35 expressly disclose this limit and require future consumer resolution; there is no claim or implementation that executes that writer under AP8's adapter now. I therefore record it as an **unresolved integration requirement**, not a hidden AP8 blocker or a finding that warrants relabeling accepted R5. A later adapter-consumption change must explicitly reconcile failure evidence without weakening one-use, uncertainty or no-retry semantics.



## 5. Complete AP8 test review

All 39 method bodies and their helpers were read. Their exact AST identities, body hashes, source ranges, calls, substantive assertions and limitations are in the companion evidence under testReview. The matrix below uses recorded host/CI results and does not claim reviewer execution.

### What the suite exercises

The test module imports actual AP8 once under a private module name. `setUp` reads committed adapter and fixed legacy bytes. `_check` routes to the three real public byte APIs. `_reject_adapter` and `_reject_proposal` serialize mutations and recompute their Git blob pins before calling those APIs. There is no AP8 implementation double, mocked report or inherited predecessor test. Fixtures and expected claims partly derive from the adapter, so independent literal-rule and design review remain necessary to distinguish self-consistency from reviewed policy ([test source, lines 41–195][Tests]).

The 39 named methods comprise **30 core-focused methods and 9 real CLI methods**. The CLI helper launches `sys.executable` with the actual module path, normally `-I -S -B`, explicit temporary inputs, captured stdout/stderr and a 30-second timeout. The nine complete successful paths statically imply **54 child invocations**: 3 + 1 + 4 + 3 + 12 + 5 + 5 + 5 + 16. These are not additional unittest methods or executions performed by this reviewer. The suite creates and changes fixtures and launches children. The no-I/O claim applies to the byte core, not the entire harness ([test source, lines 633–813][Tests]).

The common `_closed` assertion checks 11 retained authority fields with exact types, 26 explicitly false capability/activity/custody/evidence fields, trusted-process-required true, native/Unity NotRun, exact integer coverage counts 0 and 18, and consistency between completed stages and semantic verification flags. Most positives and all helper-routed negatives use it. Mutation rejection alone is insufficient unless its report preserves closed current facts ([test source, lines 140–195][Tests]).

### Full 39-method matrix

This matrix is source assessment, not newly executed evidence. Case counts describe fixed fixtures and visible loops. Machine evidence retains complete bodies and hashes. Implementation locations refer to the pinned contract file.

#### Positive semantics, identity and detachment

| # / Method and source lines | Exercise and assertions | Limits | Published host / CI |
|---|---|---|---|
| 1. `test_public_apis_require_only_original_bytes_and_exact_external_pins` (197–213) | Three signature inventories and seven extra-keyword rejections (execute, authority, report, transport, q, mode, policy). Checks exact parameter names/order and no defaults for all APIs; unsupported kwargs fail at Python signature boundary. Contract: 434–453. | Signature reflection does not establish input validation; methods 22–28 supply byte/pin/parser cases. | OK line 374 / OK line 667 |
| 2. `test_committed_adapter_and_legacy_compile_with_closed_current_authority` (215–228) | Actual compile of committed legacy and adapter bytes. Checks fixed legacy identity/linkage, ordered pin/parse/semantic progress, output pins, absent claims, and all shared closed-authority assertions. Contract: 389–431. | Expected authorization derives from fixed legacy fixture; independent review must establish that fixture's meaning. | OK line 363 / OK line 656 |
| 3. `test_valid_intent_checks_semantics_without_becoming_execution_authority` (230–237) | Actual intent API with separately serialized/pinned proposal. Checks completed plan prefix plus operationIntent, exact proposedIntent and its blob, absent outcome, and closed current facts. Contract: 266–277,389–431. | Hypothetical intent is data; no accepted runner is exercised or executable request created. | OK line 395 / OK line 688 |
| 4. `test_valid_proposed_outcome_is_not_a_receipt_or_runtime_evidence` (239–249) | Actual outcome API with separately serialized/pinned proposal. Checks proposedOutcome/pin, absent intent, closed current facts, outer CLOSED_NO_LOCAL_EXECUTION versus nested CLOSED_AFTER_SINGLE_DRY_ADMISSION, 0/18 current coverage. Contract: 280–285,339–431. | No actual receipt validation or dry output. Nested completion remains hypothetical. | OK line 396 / OK line 689 |
| 5. `test_normalized_partition_reconstructs_every_legacy_field_losslessly` (251–274) | Reconstructs all nine legacy fields from nine normalized policy sections. Canonical reconstruction equals full legacy; observed Unity remains NotRun outside target requirements, demo placeholder stays unresolved, and operation/future/completion sections remain exact. Contract: 288–327. | One authenticated legacy fixture is intentional; this is not a generic mutable-plan parser. | OK line 373 / OK line 666 |
| 6. `test_success_reports_are_frozen_and_deeply_detached` (276–292) | All three API observations; mutations of returned nested data and attempted backing-field assignment. Mutates authority, evidence/cells, progress and optional claim data; fresh report unchanged. Ordinary _report_json assignment raises FrozenInstanceError. Contract: 370–376,429. | Frozen dataclass plus immutable serialized bytes is not an unforgeable credential or hostile-Python sandbox; bypass primitives are outside scope. | OK line 394 / OK line 687 |
| 7. `test_rejection_reports_are_deeply_detached_after_completed_plan_checks` (294–302) | Repinned forbidden intent after completed compilation. Mutates rejection progress and nested product roster; fresh report remains unchanged. Contract: 379–386,430–431. | One late rejection sampled. Rejected itself is not frozen; detached report access is its documented guarantee. | OK line 384 / OK line 677 |
| 8. `test_adapter_reordered_keys_and_whitespace_require_their_own_external_pin` (304–315) | Equivalent reordered/whitespace adapter accepted under its new pin; old pin rejected. New identity retains identical normalized policy; stale pin rejects before parse/semantics. Contract: 48–71,404–420. | Formatting flexibility applies to adapter proposals, never the fixed legacy bytes. | OK line 360 / OK line 653 |
| 9. `test_intent_and_outcome_bind_exact_adapter_bytes_not_only_equal_semantics` (317–331) | Both claims against whitespace-changed and repinned adapter. Old embedded adapterGitBlob rejects after compilation; updated embedded blob with a fresh claim pin succeeds. Contract: 266–285,421–428. | No external authority follows from either pin; this is exact byte binding only. | OK line 370 / OK line 663 |

#### Repinned semantic weakening and exact schemas

| # / Method and source lines | Exercise and assertions | Limits | Published host / CI |
|---|---|---|---|
| 10. `test_repinned_adapter_permission_expansion_and_retry_are_rejected` (333–347) | Fourteen repinned mutations: seven permission/retry flags and seven operation/output replacements. Rejects source/history/Unity/native/Player/evidence effects, retries, changed operation/count/scope/root/reconciliation/write area and additional filename; adapter semantics remains incomplete. Contract: 121–156,417–418. | Filename roster is a proposed constraint, not exercised or exhaustive writer compatibility. | OK line 386 / OK line 679 |
| 11. `test_repinned_adapter_cannot_transfer_or_replace_legacy_authority` (349–361) | Fourteen mutations: five adapter identity/use/mode fields and all nine fieldDisposition values. Rejects altered legacy blob/use/kind/branch/mode and any disposition promoted to executable authority. Contract: 121–136,252–263,417–418. | Legacy raw-byte change is separately rejected by fixed-pin cases. | OK line 385 / OK line 678 |
| 12. `test_each_future_requirement_binding_and_non_substitute_is_mandatory` (363–373) | Forty-one mutations: remove each of 10 requirements / 10 bindings / 8 non-substitutes; duplicate/reverse/empty/string each list; weaken conjunction. All declaration weakening rejects after parsing, preserving unresolved AllRequired scope. Contract: 157–185,417–418. | Checks declarations and ordering, not fulfillment of future obligations. | OK line 367 / OK line 660 |
| 13. `test_repinned_current_authority_promotions_and_approval_assertions_are_rejected` (375–385) | Twenty-eight cases: promote each of 11 authority fields in adapter and intent; add three authority-claim fields at each layer. Rejects approval/blob/permission/result promotion and Q/user/execution verification assertions while returned facts stay closed. Contract: 111–118,252–277,339–367. | No authority-evidence acceptance path; no Q/revocation/user-approval qualification. | OK line 387 / OK line 680 |
| 14. `test_adapter_nested_types_do_not_confuse_booleans_integers_or_floats` (387–404) | Thirteen nested repinned type substitutions. Rejects bool/int/float count/flag aliases, False for null, numeric cell ID and boolean requirement. Contract: 59–71,417. | Representative fields, not full type cross-product; recursive _exact supplies uniform checking. | OK line 359 / OK line 652 |
| 15. `test_adapter_requires_exact_fields_in_every_nested_object` (406–416) | Every one of 24 nested objects gets one extra-key and one missing-key mutation: 48 cases. Both extra unreviewedField and deletion of first key reject after pinning and parsing. Contract: 59–71,417. | Does not delete every key. Source equal-key-set recursion establishes that broader invariant. | OK line 361 / OK line 654 |
| 16. `test_repinned_intent_rejects_execution_effects_scope_counts_and_wrong_types` (418–431) | Twenty-five mutations: toggle and integer-alias eight effects, plus nine headers/count/output changes. Rejects both missing allowed effects and added forbidden effects, wrong kind/adapter/operation/output, zero/two uses and bool/float counts. Contract: 266–277,421–424. | No inspection or receipt recording actually occurs. | OK line 388 / OK line 681 |
| 17. `test_repinned_outcome_rejects_promoted_evidence_counts_and_acceptance` (433–445) | Twelve completion-field promotions at adapter and outcome layers: 24 cases. Rejects PlayerPassed, extra output, runtime/native/Unity/Player evidence, changed no-coverage count, validation/handoff promotion and acceptance flags. Contract: 186–251,280–285,417,425–428. | Production evidence and actual writer compatibility remain outside the proposal validator. | OK line 392 / OK line 685 |
| 18. `test_repinned_outcome_rejects_boolean_counts_numeric_flags_and_wrong_headers` (447–460) | Ten repinned substitutions. Rejects wrong schema/kind/adapter/operation, Boolean/float counts and numeric runtime/R03 flags. Contract: 59–71,280–285,425–428. | Other fields rely on shared recursive _exact instead of exhaustive field/type combinations. | OK line 391 / OK line 684 |
| 19. `test_each_of_eighteen_cells_preserves_identity_no_coverage_and_not_run` (462–472) | 18 cells × ID/result/evidenceClass × adapter/outcome: 108 mutations. Every changed ID, Passed result or RealPlayer evidence claim rejects at both layers. Contract: 198–251,417,425–428. | Synthetic claims only; no real Player execution or coverage is established. | OK line 368 / OK line 661 |
| 20. `test_completion_cells_cannot_be_missing_duplicated_reordered_or_extended` (474–481) | Six alternatives at each layer: 12 cases. Rejects shortened/extended roster,18 duplicate cells, reversed order, object and null. Contract: 59–71,198–251. | Not every permutation; recursive ordered-list equality supplies complete membership/order comparison. | OK line 364 / OK line 657 |
| 21. `test_intent_and_outcome_require_exact_fields_in_every_nested_object` (483–494) | All nested intent objects (3) and outcome objects (20), one extra/first-key deletion each: 46 cases. Rejects extra keys and sampled missing keys in root/effects/authority/completion/every cell. Contract: 59–71,421–428. | Not every key is deleted; source equal-key-set recursion establishes that rule. | OK line 371 / OK line 664 |

#### Pins, parser, progress and core activity

| # / Method and source lines | Exercise and assertions | Limits | Published host / CI |
|---|---|---|---|
| 22. `test_legacy_bytes_are_fixed_and_never_reinterpreted_under_a_new_adapter_pin` (496–506) | Four alternatives: whitespace, promoted authority, adapter bytes and malformed text. All reject before first pin progress, interpretation or normalized policy. Contract: 20,395–410. | Legacy cannot be repinned through the API; not a free-form legacy semantic mutation test. | OK line 372 / OK line 665 |
| 23. `test_all_supplied_pins_are_verified_before_parsing_any_input` (508–523) | Two malformed-adapter/correct-adapter-pin/wrong-claim-pin cases; wrong adapter pin for each API. Bad final pin prevents parsing earlier malformed JSON; exact earlier pin prefix retained, semantics empty. Contract: 394–415. | Progress assertions are corroborated by actual source order rather than parser replacement. | OK line 362 / OK line 655 |
| 24. `test_external_pins_are_exact_lowercase_sha1_strings_without_coercion` (525–537) | Nine malformed values across adapter's three APIs and both claim pins: 45 cases. Rejects None/bool/int/bytes, empty/short/long/uppercase/nonhex strings; no parsing or semantics. Contract: 48–51,405–408. | No str-subclass case; exact type(value) is str in source closes that case. | OK line 369 / OK line 662 |
| 25. `test_core_accepts_immutable_bytes_only_without_type_coercion` (539–550) | Five replacements for all four roles: 20 cases. None/text/dict/bytearray/memoryview reject without parsing. Contract: 43–45,405–408. | No bytes-subclass case; exact source type(raw) is bytes closes that case. Input immutability is separate from unforgeable credentials. | OK line 365 / OK line 658 |
| 26. `test_repinned_json_rejects_duplicates_nonfinite_numbers_and_invalid_unicode` (552–572) | Ten malformed forms at adapter and both claim operands: 30 cases. Top/nested duplicates, NaN,±Infinity, positive/nested-negative exponent overflow, invalid UTF-8, lone-surrogate value/key reject; offending role never parsed and semantics empty. Contract: 74–108,412–415. | No arbitrary depth, huge-integer digit-limit or resource-exhaustion tests. These establish parser-stage failures despite intentionally invalid schemas. | OK line 389 / OK line 682 |
| 27. `test_repinned_json_requires_one_object_and_no_trailing_or_bom_material` (574–586) | Eleven forms across all semantic modes: 33 cases. Rejects empty/null/bool/list/number/string roots, adjacent/trailing text, BOM, truncation and comments; invalid operand unparsed, semantics empty. Contract: 103–108,412–415. | No exhaustive JSON grammar corpus claimed. | OK line 390 / OK line 683 |
| 28. `test_core_byte_bound_applies_even_when_oversize_input_is_correctly_repinned` (588–596) | Correctly pinned 1 MiB + 1 adapter/intent/outcome inputs. All reject before parsing or semantic progress despite correct supplied hash. Contract: 21,405–408. | No exactly 1 MiB positive case or CLI oversize/growth case; source <=MAX_BYTES establishes inclusive bound. | OK line 366 / OK line 659 |
| 29. `test_semantic_rejections_preserve_exact_completed_prefix_and_no_success_proposal` (598–607) | Invalid adapter conjunction plus invalid operation in both claims. Adapter failure retains no proposal; late claim rejection retains complete plan prefix/policy and neither proposed claim. Contract: 330–431. | No report-serialization/resource-failure injection. | OK line 393 / OK line 686 |
| 30. `test_actual_core_performs_no_file_process_network_or_import_activity` (609–631) | Actual successful compile/intent/outcome calls with armed audit hook; no doubles. Requires no event from 18 forbidden names and unchanged sys.path/sys.modules; all reports remain closed. Contract: 39–108,288–453. | Hook starts after module initialization/setup, covers only happy paths and finite event list. Shallow module-map equality omits existing module attribute mutation. Static graph supports broader no-I/O conclusion. | OK line 358 / OK line 651 |

#### Real CLI subprocess boundary

| # / Method and source lines | Exercise and assertions | Limits | Published host / CI |
|---|---|---|---|
| 31. `test_real_cli_all_three_checks_match_core_and_leave_inputs_unchanged` (670–681) | Three child processes for three modes, with temporary explicit inputs. Exit0, no stderr, identical actual-core report and unchanged immediate fixture filenames/bytes. Contract: 504–544. | Fixture-directory snapshot does not monitor global side effects; source review supports no other writes/network. | OK line 375 / OK line 668 |
| 32. `test_real_cli_reads_only_explicit_inputs_and_imports_no_ambient_candidate` (683–693) | One plan CLI child; optional claims removed; three sentinel module files in cwd/PYTHONPATH. Success proves no optional claim read or ambient named candidate/admission/preflight/module execution; no root __pycache__. Contract: 10–18,504–544. | No global read audit or standard-library attestation; actual subject invoked at absolute source path. | OK line 378 / OK line 671 |
| 33. `test_real_cli_requires_every_isolation_flag_before_input_reads` (695–706) | Four children: no flags, then each omission of -I / -S / -B; input files absent. Exit2, isolation-specific reason, closed report and no pin/parse progress; code checks before reads. Contract: 54–56,517–524. | Checks interpreter flags rather than identity. Standard-library imports precede main's check under disclosed trust assumption. | OK line 383 / OK line 676 |
| 34. `test_real_cli_required_paths_and_pin_have_no_implicit_defaults` (708–715) | Three children omit one required path/pin each. Argparse exit2, empty stdout and required-argument diagnostic. Contract: 504–514. | Parser-declaration inspection complements finite misuse examples. | OK line 382 / OK line 675 |
| 35. `test_real_cli_rejects_runtime_authority_output_and_abbreviated_options` (717–731) | Twelve children add unsupported runtime/authority/output options or abbreviated pin option. Every case argparse-rejects with exit2/empty stdout/unrecognized arguments; includes execute/mode/request/envelope/Q/workspace/Unity/output/report/transport/remote. Contract: 504–514. | No runtime operation authority is inferred; ordinary --help remains available. | OK line 380 / OK line 673 |
| 36. `test_real_cli_intent_and_outcome_are_exclusive_and_each_requires_exact_pin_pair` (733–747) | Five children: both claims; missing path or pin for each type. Mutual exclusion fails; incomplete pairs produce closed report, correct checkType and empty pin/parse progress. Contract: 509–524. | No read audit installed; main visibly checks pairing before _read_absolute. | OK line 376 / OK line 669 |
| 37. `test_real_cli_rejects_wrong_pins_before_any_json_interpretation` (749–769) | Five children: bad adapter pin in three modes; malformed-but-repinned adapter with bad intent/outcome pin. Exact earlier pin prefix retained and parsedInputs empty, so later pin failure precedes earlier JSON interpretation. Contract: 523–539,404–415. | Not pin-before-I/O: CLI reads explicit files before pure-core invocation. | OK line 381 / OK line 674 |
| 38. `test_real_cli_rejects_missing_relative_directory_and_noncanonical_parent_paths` (771–786) | Five adapter replacements: absent/relative/directory/dotdot-parent/symlink-parent. Exit2, closed report, no core pin or parse progress. Contract: 461–501. | Only adapter tested for these shapes; reader shared by all roles. No concurrent replacement/permission/read-error injection. | OK line 379 / OK line 672 |
| 39. `test_real_cli_nofollow_single_link_nonexecutable_regular_inputs_for_every_role` (788–813) | Four roles × symlink/hardlink/executable/FIFO: 16 children. All reject with exit2 and no core progress; FIFO uses O_NONBLOCK and child 30-second timeout; hardlinks cleaned in finally between cases. Contract: 461–501. | No socket/device, CLI size boundary, concurrent file/parent swap, transient restoration or descriptor-close fault test; broader custody remains unestablished. | OK line 377 / OK line 670 |


### CLI boundary and static blindspots

The CLI accepts only explicit legacy/adapter paths, adapter pin, and mutually exclusive intent/outcome with matching pins. It has no execution, authority, output-file, runner, request, Q, transport or host-selection option. Pair checks and isolation precede reads. The reader requires POSIX, absolute canonical parent, no-follow directory/leaf descriptors, single-link non-executable bounded regular input, before/after descriptor identity, final named-leaf identity and parent identity. It reads at most the byte bound plus one detection byte, and closes descriptors in `finally`. These are bounded input observations, not continuous custody or a simultaneous snapshot of all inputs ([contract, lines 456–548][Contract]).

The following limits are explicit. None establishes a concrete violation of the published source-only contract:

| Blindspot or limit | What the evidence supports | What remains unestablished |
|---|---|---|
| Audit scope | Three successful byte-core calls, finite event list, unchanged path/module mapping | Initial standard-library import behavior, every rejection path under the hook, complete syscalls, mutation inside existing modules, or hostile interpreter resistance |
| Ordinary immutability | Exact byte inputs, frozen success assignment behavior, deep report detachment | Unforgeable observation objects or a hostile-process trust boundary |
| Schema mutation sampling | Every nested object gets extra-key and first-key-deletion cases; selected scalar aliases | A separate test for every field deletion/type combination; broader closure follows from reviewed `_exact` |
| Resource boundaries | Correctly pinned over-limit payload rejection in core | Exactly-at-limit positive padding, deep nesting, arbitrary large-integer parsing limits, CPU/memory exhaustion or a separate complexity budget |
| Filesystem races | Static no-follow reader and representative invalid-path/kind cases | Concurrent rename/leaf replacement, file growth/truncation, transient change/restoration, ancestor custody, or simultaneous multi-file observation |
| CLI faults | Argument and input-kind rejection, positive report parity, unchanged fixture directory | Exhaustive I/O error, descriptor-close, report-serialization, stdout-error and resource-failure injection |
| Future adapter effects | Fixed semantic declaration of one hypothetical output and forbidden effects | Actual output absence, owned output inode, one-use behavior, permission enforcement in a runner, or writer success/failure roster compatibility |
| External qualification | Pin identity and semantic conformance | Production HTTPS, real Mac paths/SDK/worktrees, source freshness, Q/custody/revocation validation, explicit approval or runtime coverage |

The proposed seven-file roster is not proof that the retained writer's entire failure lifecycle fits that roster. The published design and handoff expressly defer compatibility, successor publication, closure and actual adapter consumption. No test should be described as enforcing future filesystem effects; it rejects contrary proposed data ([design, sections 4–6][Design]).



## 6. Raw host and exact-source CI evidence

Fresh [Actions run 46384499070](https://github.com/night-outlook/hybridclr_demo/actions/runs/46384499070), attempt 1, and [job 141731312728](https://github.com/night-outlook/hybridclr_demo/actions/runs/46384499070/job/141731312728) are completed/success on T and the named feature branch. The attempt-specific jobs response contains exactly one job. There are **24 returned steps, all successful**, numbered 1–18 and 32–37. Step numbers are not used as the step count.

| Raw artifact | Bytes | Git blob | SHA-256 |
| --- | --- | --- | --- |
| Host log | 67202 | `c5bd39a33d35f3785eefd8c247d84249f818fbb5` | `add42eceb61b157ba0622228357cac688ab0e3e78bcf9132d27bdd88b459ace0` |
| Fresh decoded and committed CI log | 207851 | `8e5cef3939a5dd6add2ee92dcf3e17424b849dc3` | `fc12213ae2df0bd83b04b4a308706c63944133e554b9550adc4a101608cab023` |


The fresh decoded job log equals the committed CI text exactly after UTF-8 encoding, including its leading BOM. Hashes cover that exact text representation, not a GitHub log-archive container. Timestamp/BOM removal was confined to a separate parsing view. Host per-suite byte intervals and embedded focused AP8 stdout/stderr hashes also match their recorded identities.

All eleven source suite inventories were independently derived by AST. Every recorded method identity occurs once in the corresponding run, succeeds, and belongs before the actual matching Ran/OK footer. Echoed commands containing Ran or OK are excluded. Two R5 methods and all three integration methods emit intervening JSON before a separate success line; their real success records are included.

| Suite | AST methods | Host evidence | CI evidence |
| --- | --- | --- | --- |
| R5 | 94 | 94 successful; Ran/OK lines 109/111 | 94 successful; Ran/OK lines 244/246 |
| AP1R2 | 22 | 22 successful; Ran/OK lines 140/142 | 22 successful; Ran/OK lines 303/305 |
| AP2 | 25 | 25 successful; Ran/OK lines 174/176 | 25 successful; Ran/OK lines 353/355 |
| AP3 | 20 | 20 successful; Ran/OK lines 203/205 | 20 successful; Ran/OK lines 398/400 |
| AP4 | 18 | 18 successful; Ran/OK lines 230/232 | 18 successful; Ran/OK lines 441/443 |
| AP5 | 31 | 31 successful; Ran/OK lines 270/272 | 31 successful; Ran/OK lines 505/507 |
| AP6Unit | 23 | 23 successful; Ran/OK lines 302/304 | 23 successful; Ran/OK lines 553/555 |
| AP7Unit | 40 | 40 successful; Ran/OK lines 351/353 | 40 successful; Ran/OK lines 617/619 |
| AP8Unit | 39 | 39 successful; Ran/OK lines 399/401 | 39 successful; Ran/OK lines 692/694 |
| AP6Integration | 1 | NotRun | 1 successful; Ran/OK lines 1467/1469 |
| AP7Integration | 2 | NotRun | 2 successful; Ran/OK lines 1500/1502 |


The host total is **312 successful methods across nine actual footer pairs**. Both retained integration suites are explicitly NotRun_RequiredPinnedSiblingCheckoutsUnavailable, with empty executed-case lists. CI has **315 successful methods across eleven actual footer pairs**, adding the one AP6 and two AP7 required integration methods. AP8 contributes 39 methods to both; subtests and the 54 statically implied CLI children are not counted as extra methods.

Actual checkout log output records T at line 113, hybridclr at 839, hybridclr_unity at 1000 and il2cpp_plus at 1431. All match the four required commits. Temporary fixture demo H and runner A are separately identified in the receipts and do not replace T as the implementation source.

### Three retained integration receipts

| Complete raw JSON kind | CI line | Successful method | File-ref calls |
| --- | --- | --- | --- |
| `R03AP6PinnedSourceIntegrationReceiptV1` | 1463 | `D5BIdentityConfigurationPinnedSources.test_real_pinned_sources_and_unchanged_helpers_compose` | 10 |
| `R03AP7PersistentPlanMutationIntegrationReceiptV1` | 1493 | `D5BPostConfigurationIdentityPinnedSources.test_persistent_plan_change_after_real_consumers_rejects_post_identity` | 10 |
| `R03AP7PinnedSourcePostConfigurationIntegrationReceiptV1` | 1496 | `D5BPostConfigurationIdentityPinnedSources.test_real_pinned_sources_reobserved_after_real_configuration_consumers` | 20 |


The AP6 receipt records real accepted AP5/AP4 APIs, both real configuration consumers, exact sibling pins and ten temporary file-ref calls. The unchanged AP7 case records real AP6/AP4, two distinct fresh AP5 instances, both consumers, twenty file-ref calls and six completed comparisons. Its nested AP6 scope is unchanged.

The AP7 persistent-mutation case finishes the real consumers, appends one newline byte to the temporary runner plan, and obtains the expected post-AP5 rejection. Ten earlier composition-stage reads and completed-consumer facts remain; the post stage performs zero remote-ref reads. Composition stays completed; postIdentity is a validated child rejection; final post-comparison completion flags remain false. The exact passed source method additionally asserts child local-before progress and the exact rejection reason. The receipt does not serialize that entire child report, so those finer details are corroborated by the passed method rather than asserted as raw receipt fields.

The mutation receipt's `privateAP5FileTransportOnly=false` denotes the additional private AP4 test mutation wrapper. It does not mean HTTPS was exercised: all recorded actual transports are file, and `productionHttpsExercised=false` is explicit. Source inspection confirms the wrappers call actual helpers/consumers before mutation and preserve their public APIs. Neither integration consumes the AP8 adapter. These retained results do not qualify an AP8 consumer, production HTTPS, current Mac custody or future authority.



### Required workflow and denied-execution gate

T workflow blob is `db525cef4208f4d4fdd89c96720ff8a9cd49d5fc`. The B→T byte diff is exactly one 25-line insertion containing the AP8 step. Removing it reproduces the complete baseline workflow and blob `be92aa04685a122c1f80b11eff943d769d71c5c7`. All sixteen retained configured steps, both required integration steps and the closed gate remain intact.

There are seventeen configured steps and twelve Bash run blocks. No step has an if-condition or continue-on-error. Configured names plus action setup/cleanup and final completion derive exactly the twenty-four returned successful names. The AP8 step uses pipefail, derives expected method identities from AST, compares exact names and one matching footer count, and requires an actual OK footer. This review inspected those commands as source and did not execute them.

The final closed-gate receipt in both logs is NotAuthorized, with outputCreated=false and WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION. Host raw output records exit 2 and absence of the unapproved-envelope path. The successful CI gate checks those same conditions. This independent review produced no execution output.



The root also independently parsed the production constants as inert AST literals: d5b_local_admission.py:47 has APPROVED_EXECUTION_ENVELOPE_BLOB=None; d5b_custody_authority.py:25 has APPROVED_LOCAL_HANDOFF_BLOB=None. No constant was repinned. The wrapper delegates to the retained writer and contains no separate approval constant.

## 7. Preservation of accepted source, designs and history

The 23 accepted file identities below match B and M directory entries. Complete B-to-T and T-to-M deltas exclude each path, proving their T identity too. Source files actually fetched for semantic/inventory review were additionally byte-hashed. This distinction is recorded per file; the review does not claim to have independently reexecuted every retained method.

| Preserved accepted path | Exact Git blob at B / T / M |
| --- | --- |
| `Tools/AssemblyShadow/R03IR/D5Admission/d5b_custody_authority.py` | `185c1bd6603a8c43e4222d30ed8bb057ab94824a` |
| `Tools/AssemblyShadow/R03IR/D5Admission/d5b_rr5_source_preflight.py` | `81e7c3a2eaccb77bff2515c91b173558e4eeba2f` |
| `Tools/AssemblyShadow/R03IR/D5Admission/d5b_rr5_source_preflight_v1.json` | `9956ea49656dc8337f9ab177c40faf29ea20c397` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication.py` | `ecf36a7a51f1750c6e8425ee79e9ac8938102b54` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_five_identity.py` | `ab4e9cbf796d4ab91602a14a9294d3773e75879c` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission.py` | `99746fe64976da313cbd0e1625f0fcc5a67bca62` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_plan_v1.json` | `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_closure.py` | `2535bc14c31f1ff2d73fdb8c7be1d7dab605d990` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_configuration.py` | `5263742017950a28bd9750eeeaefe50df4f4fa49` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_imports.py` | `22ad93598131a59b2d5c46174a45187aede848a6` |
| `Tools/AssemblyShadow/R03IR/D5Local/run_d5_local.py` | `519e6a4a8a11e3c821adb02fe1bf9e9d5b685b39` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_activation_publication.py` | `ef0b562951afd5deb49528e5b8acf013a015eadb` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_five_identity.py` | `28945bc7bd29ac5404996f2c40cf81e2600917f4` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission.py` | `06aaf4f3ef4df3cc7306fe8d83d56f35ce1e0e0c` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_closure.py` | `ed503a5d5eeeeff07a2e5c11be38bf7aba6b5976` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_configuration.py` | `595ba10093825d4d1c3940587ede8aa66bc6ac83` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_imports.py` | `86840e72285b99ea885469390b66c42d1f3d681f` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py` | `6965ba4a09c13a87efcaba7268e6bc636db2fca4` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py` | `53f13c578795e1b1fd304f4a6b034848ea45f2d5` |
| `Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py` | `0119bb0bd4d471f456fd400a3f46abdf78d69810` |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_post_configuration_identity.py` | `a075b2f43b8d49ef81c168a86791c9c7043416cb` |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_post_configuration_identity.py` | `8f52060a0bbc3cbdfebe00e9fbbc8241f59c082b` |
| `Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_post_configuration_identity.py` | `228f0a1d9531ce3ca0ef6a1790937d0775ac0b75` |


| Preserved design | Exact Git blob |
| --- | --- |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_DESIGN_2026-11-27.md` | `6de97f0da257cd7433eb550221137037e1b83513` |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_R2_DESIGN_2026-11-29.md` | `feaa440e66ef1e87185a050118b703ebe1c487ed` |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_POST_CONFIGURATION_IDENTITY_AP7_DESIGN_2026-11-29.md` | `ddd5b9980eb68f96e7c75aac8542a4fae4599ebf` |


The host source and preservation manifests match these remote identities before/after its recorded execution. The three current canonical M documents preserve the whole prior B content as exact byte suffixes:

| Canonical document | Complete B suffix bytes | Added prefix bytes | M total bytes | M Git blob |
| --- | --- | --- | --- | --- |
| `Docs/AssemblyShadow/README.md` | 389207 | 3638 | 392845 | `4934802ac68dadc2c5f0e1387134c6a40b1f922e` |
| `Docs/AssemblyShadow/Plan/CURRENT_STATUS.md` | 284744 | 3638 | 288382 | `852fd581d60f7fa6238ec4b7ca07e93c5821bd45` |
| `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` | 316582 | 16866 | 333448 | `b962c69055f8757eed4510f37daa5cdf932a1420` |


All six original AP6, corrected AP6 R2 and AP7 independent report/evidence files were fetched at their original publication and M and compared byte-for-byte. Original AP6 ReturnRequired and D5B-AP6-IR-01 remain intact; corrected R2's scoped closure applies only to its corrected source. AP7's accepted source-only scope remains intact. Earlier accepted R5/AP1/AP2/AP3/AP4/AP5 scopes are preserved through their protected source/configuration identities and complete canonical history; AP8 broadens none of those decisions.

At B, T and M, LOCAL_VALIDATION.md is exactly 1,265,383 bytes, Git blob cbc4141a1f79c16c920d1723a81c5507b87b7e5f, SHA-256 f1cf6e5b8bd939d11c3b36f1071e9599ef8c61ddfe21bf6f82e7f7af881f68b0. The complete blob was retrieved and hashed, including content beyond the contents API inline limit. RETURN_TO_WEB.md is 696,171 bytes, blob 411948c65d0ab04a36ed0f43a8944b6c8291ed30. Their historical Native B1 oneuse-12 results are not current AP8 physical qualification.

This independent publication changes LOCAL_VALIDATION.md only by prepending the expressly requested source-only result. Its prior 1,265,383 bytes remain an exact suffix. README and CURRENT_STATUS similarly retain their full M bytes after the new verdict prefix. RETURN_TO_WEB.md, WEB_TO_LOCAL.md, all source/workflow/design files, Primary evidence and previous independent history remain byte-identical to M.

## 8. Additional static reasoning and limits

These 24 cases are independent source deductions, not executed tests or additional coverage. They challenge byte identity, policy weakening, type/JSON behavior, progress and CLI observation boundaries:

| Case | Scenario | Static conclusion | Pinned source location |
| --- | --- | --- | --- |
| SC01 | Mutable buffer or bytes subclass | Only exact built-in bytes proceed to hashing; the role is not marked pinned on rejection. | C:43–45,405–410 |
| SC02 | Malformed external pin type, case, length or character | Exact str/lowercase 40-hex validation rejects before that input is interpreted. | C:48–51,405–410 |
| SC03 | Bad optional claim pin after valid legacy and adapter pins | Earlier two verified pin facts persist; no input is parsed and no semantic stage completes. | C:397–414 |
| SC04 | Input exceeding 1 MiB | Byte-bound check rejects before computing the role hash or parsing; no role pin-completion fact is appended. | C:21,405–410 |
| SC05 | Formatting-only change to retained legacy plan | Fixed internal legacy identity rejects altered original bytes even if JSON meaning is unchanged. | C:20,395–410 |
| SC06 | Formatting/key-order change to adapter with corresponding new external pin | Original-byte validation may pass and exact object semantics may conform; any optional claim must bind the new exact adapter blob. | C:59–71,405–428 |
| SC07 | Repinned otherwise-conforming claim that still names the old adapter identity | All parsing and compilation complete; claim semantic comparison rejects and does not retain proposed claim. | C:266–285,419–428 |
| SC08 | Duplicate keys including nested/escaped-equivalent names | Object-pairs hook compares decoded keys at every dictionary depth; finite/parsed completion for that role is absent. | C:74–79,103–108,412–414 |
| SC09 | Named NaN or Infinity in any JSON object/list position | parse_constant rejects during parsing, before semantic stages. | C:82–83,103–108,412–415 |
| SC10 | Exponent conversion overflow nested in an otherwise finite document | Finite walk catches the resulting non-finite float before role is marked parsed. | C:86–108,412–414 |
| SC11 | Unpaired Unicode surrogate in dictionary key or string value | Finite walk strict UTF-8 re-encoding rejects either location before role parse completion. | C:90–98,103–108 |
| SC12 | Boolean/integer/float aliases of schema counts or flags | Type equality is checked before primitive value equality; True/1, False/0 and 1.0/1 substitutions reject after repinning. | C:59–71,417–428 |
| SC13 | Non-finite value hidden in an extra field | The full finite walk rejects before field-schema semantics; no semantic work is credited merely because the extra field would later be disallowed. | C:86–108,412–417 |
| SC14 | Finite extra adapter field | All JSON may be marked parsed; legacy identity is retained, but complete adapter key-set comparison rejects before partition. | C:59–65,415–420 |
| SC15 | Removed, duplicated or reordered future authority obligations/bindings/non-substitutes | Exact list length, position and values prevent set-like acceptance or substituted conjunction policy. | C:59–71,157–185,417–418 |
| SC16 | Cell count/order/ID/status change including duplicate replacement | Exact 18-position policy rejects omission, reordering, duplicate substitution or upgraded evidence even with a new original-byte pin. | C:186–251,280–285,426–428 |
| SC17 | Extra executable selector, concrete output/source/runner/Q field, approval assertion or broadened effect | Closed key sets and fixed values reject rather than constructing an executable request or authority object. | C:121–285,417–428 |
| SC18 | Malformed optional claim after valid pinned plan/adapter | All pins and earlier full parse facts remain; parse-loop failure occurs before any semantic compilation. | C:405–417 |
| SC19 | Finite well-formed but semantically wrong optional claim | Compilation and normalized policy remain verified; claim semantics false and proposed claim remains null. | C:330–346,415–431 |
| SC20 | Caller modifies a nested dictionary from a previous report access | Stored canonical bytes are independent; later report deserialization yields a fresh tree. Successful observation is frozen; rejected report is detached. | C:39–40,370–386 |
| SC21 | Conforming hypothetical completion with nested closed-after state | Nested proposal is preserved; outer actual-output/execution/Q/authority facts remain false or unauthorized and WEB_TO_LOCAL remains closed-no-execution. | C:111–118,186–251,339–367,425–429 |
| SC22 | CLI relative path, symlink parent/leaf, FIFO, hardlink or executable input | Absolute/canonical-parent and no-follow descriptor checks, regular/single-link/non-executable conditions reject at observed boundaries; no core semantic success is claimed. | C:461–480,523–539 |
| SC23 | CLI file grows over byte bound, or observed leaf/parent changes during reading | Read-size guard and before/after/named fingerprint comparisons reject detected changes. Restored/inter-observation/later changes are outside custody guarantees. | C:456–501; D:89 |
| SC24 | CLI unmatched claim/pin, simultaneous claims, abbreviated or unknown execution/output option | Argparse mutual exclusion/no-abbreviation/closed options or explicit pair checks reject; no execution path or artifact writing exists. | C:504–544 |


No material finding was established. The following limits remain binding:

| Limit | Independent disposition |
| --- | --- |
| Retained writer can emit FAILURE.json outside the proposed seven-file roster | Explicitly acknowledged future consumer compatibility work; AP8 declares policy but does not integrate that writer |
| AP8 adapter and compiler are absent from accepted AP2/AP3 executable closure and AP4 consumer path | No adapter consumption or successor closure is qualified |
| AP1's retained topology allows inheritance of inert data without proving its use | Successor publication/consumer review remains required; a source pass does not authorize repinning |
| Validated intent/outcome lack executable source/runner/envelope/Q/output bindings | They remain proposals; no executable request, actual receipt or authority token is produced |
| Source-era report field independentlyReviewedPlanAuthorityContract remains Pending | Tested code remains unchanged; this document records only independent source-contract acceptance |
| Ordinary frozen/serialized observations and -I -S -B | Trusted-process behavior, not a sandbox, interpreter attestation or unforgeable credential |
| Audit and schema tests are finite samples | Complete recursive source checks support broader deductions; race/resource/fault exhaustiveness is not claimed |
| CLI before/after observations and sequential retained integrations | No atomic snapshot, continuous custody, exclusive namespace or transient-mutation proof |
| Private file transports and temporary fixtures | No production HTTPS, physical Mac, current SDK/worktree, output-namespace or runtime qualification |
| Historical B1 evidence and accepted prior source reviews | Preserved historical scope only; no promotion to real D5 Player coverage or R03/H2 acceptance |

## 9. Current authority and publication contract

The accepted independent AP8 source verdict is **PassPlanAuthorityContractSourceOnly**. Executable admission review remains Pending; explicit user Local approval remains NotAuthorized. Both production approval constants and the approved-envelope identity remain None/null. WEB_TO_LOCAL stays CLOSED_NO_LOCAL_EXECUTION. Q is unvalidated and unauthorized. Native, Unity and Player work remain NotRun; the 18 ordered D5 cells remain NoCoverage, with zero real Player passes. R03Accepted, H2Passed, ReadyForHumanReviewGate, allowNativeBuild and allowPlayerLaunch remain false. No evidence promotion or later milestone is authorized.

The authorized publication consists of exactly five paths: this report, its companion evidence, README.md, Plan/CURRENT_STATUS.md and Handoff/LOCAL_VALIDATION.md. The first two are new; the other three add prefixes without deleting old bytes. Publication must have sole parent M, use the expected-head lease on the named branch and leave sibling refs fixed. Its commit message requests CI skipping; no CI dispatch or rerun is performed.

This file cannot contain its own eventual Git commit identity. The companion records source T and packet M explicitly and treats the containing independent commit as externally resolved. It does not assert completion of a future readback. After publication, the reviewer must read back the exact five blobs, commit/tree/sole-parent/delta and all four refs; verify complete canonical suffixes and protected identities; and report that externally observed commit to the user. A self-referential receipt or a second source-changing commit is unnecessary. The task stops after this documentation publication and remote readback.

[Tests]: https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract.py
[Contract]: https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract.py
[Legacy]: https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_plan_v1.json
[Workflow]: https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/.github/workflows/r03-b2-d5b-local-admission-source-host.yml
[AP6Integration]: https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py
[AP7Integration]: https://github.com/night-outlook/hybridclr_demo/blob/6ecef5766809a1b2aebf74314931b565919ebbcb/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_post_configuration_identity.py
[Design]: https://github.com/night-outlook/hybridclr_demo/blob/bc012a30385dcd9e7fa9aa24a13579579af68f34/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_DESIGN_2026-11-30.md
[HostLog]: https://github.com/night-outlook/hybridclr_demo/blob/bc012a30385dcd9e7fa9aa24a13579579af68f34/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_PRIMARY_HOST_2026-11-30.log
[CILog]: https://github.com/night-outlook/hybridclr_demo/blob/bc012a30385dcd9e7fa9aa24a13579579af68f34/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_CI_46384499070_JOB_141731312728.log


