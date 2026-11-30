# Primary report — successor design and plan

Date: 2026-11-30 (America/Los_Angeles)

## Result and authorization

The user approved the bounded successor design-and-plan cycle. Primary inspected the committed implementation, prepared DESIGN.md and PLAN.md, added a 63-case future verification matrix, corrected internal peer findings, and prepared this documentation-only publication. Successor implementation and independent design acceptance remain pending.

No subject code or tests were executed or imported. No Local admission, native/Unity build, Player, production runner/Q publication or CI dispatch occurred. Ordinary documentation/hash/AST checks are recorded separately in EVIDENCE.json. Historical AP8 results remain historical.

## Connector bootstrap

All four canonical repositories and the existing codex/assembly-shadow-r01b-h1 branch were verified through the GitHub Connector. Repository metadata reported pull/push permissions. Fresh write proof used the same create-tree/create-commit/expected-head-ref-update path intended for this packet.

Disposable branch in each repository: codex/assembly-shadow-smoke-20261130-plan-mx35lfl8. Its absence was verified before creation. Each harmless marker commit was read back from the exact branch and matched its created SHA.

| Repository | Base feature head | Verified smoke commit | Result |
|---|---|---|---|
| hybridclr_demo | 2c83dc916c5ef68a9f791b1fe612330a068f400f | 77e50b0dbfd54ac8255f82c7737bfa9037e4e17f | Passed |
| hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a | dfd978948f163de11762115f0e2ae487ce494278 | Passed |
| hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de | ebdb5f663d2ae761b4197f6169e223118937decc | Passed |
| il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 | c1d4b56c97e67bfd3d93efc7f34215cbad794add | Passed |

The smoke branches remain because the exposed Connector has no branch/ref deletion capability. They are transport receipts only. No active feature source changed during smoke verification. The earlier incomplete write-readiness check is superseded by these successful current-session receipts.

## Source and design findings

The source audit confirms that FAILURE.json is a possible diagnostic product outside AP8's proposed seven-name list, while successful structure contains exactly five files and the ledger covers four. AP8's exact semantic comparison prevents a data-only extension. R5's public sealing gate and the fixed AP1–AP7 selection policies require explicitly versioned successor boundaries.

The proposal therefore uses separate V2 semantics, consumer/writer and qualification policies, while considering unchanged AP5 only through an identity compatibility gate. Actual compiler output must control the derived operation. Physical output, command outcome and authority remain separate. The selected first successor preserves the current visible-only publication guarantee.

## Internal review

Two bounded read-only source analyses covered writer lifecycle and qualification dependencies. A separate internal peer reviewed the design, plan and matrix. Four corrections were incorporated: exact proposal E path/kind; S3-to-S4 descriptor regeneration and dependent-policy rechecks; reverse V1-inspector/V2-product rejection; and explicit synthetic approval disclosure in the positive writer case. The peer's follow-up found no residual material issue in the corrected passages. This supports Primary and does not constitute independent design acceptance.

## Publication scope and preservation

Eight new packet files are added: README.md, DESIGN.md, PLAN.md, SOURCE_AUDIT.md, VERIFICATION_MATRIX.md, PRIMARY_REPORT.md, INDEPENDENT_REVIEW_REQUEST.md and EVIDENCE.json. The canonical README, Plan/CURRENT_STATUS.md and Handoff/WEB_TO_LOCAL.md receive additive prefixes. Their prior bodies are preserved exactly. No Local-owned record or earlier historical document is edited.

The packet must be a sole child of 2c83dc916c5ef68a9f791b1fe612330a068f400f, with exactly eleven changed paths. Source, tests, workflows, package/native pins and all sibling feature heads remain unchanged. The containing commit is resolved externally after publication; it is not embedded into its own content. Final readback verifies the exact tree delta, every changed blob, canonical suffixes, preserved subtrees and four remote heads.

## Current state and next owner

State: ready for independent design review after publication/readback; independent disposition Pending. S1–S4 are planned and NotRun. This is not ReadyForHumanReviewGate.

WEB_TO_LOCAL remains CLOSED_NO_LOCAL_EXECUTION. Both production approval constants remain null; D5BLocalExecution and D5LocalValidation are NotAuthorized; Q remains unvalidated. Current D5 native/Unity/Player work is NotRun and all eighteen Player cells are NoCoverage. R03Accepted/H2Passed/ReadyForHumanReviewGate remain false. Recorded Mac paths remain physically Unverified.

The next actor follows INDEPENDENT_REVIEW_REQUEST.md and publishes a source/design-only verdict. There is no physical Local validation command or permitted local source fix in this handoff. Material issues return to Primary; implementation requires the subsequent continuation instruction.
