# Primary report — D5-B successor S1 semantic contract

Date: 2026-11-30 (America/Los_Angeles)  
Disposition: **ImplementedAndVerified_PendingIndependentS1Review**  
Independent S1 verdict: **Pending**  
WEB_TO_LOCAL: **CLOSED_NO_LOCAL_EXECUTION**

## Outcome and exact source

S1 is implemented and source-verified. The separate V2 compiler and adapter define the complete pure semantic contract, including eight lifecycle filenames, five successful final files, four manifest members, optional failure diagnostics and independent uncertainty rules. The actual public APIs reject repinned changes to those rules and keep hypothetical completion separate from current facts. S1 grants no writer, Q or Local execution authority.

Tested source **`95bfc35af48637d305fe891824efcc2b23b201dd`**, tree **`52a13ec63b5268d292c36bce8bd875d0de151645`**, is the sole child of independent design publication **`772ecc1a1d8be421286b4c713be37bae3638ff5e`**. Its exact delta is five added paths. The [source comparison](https://github.com/night-outlook/hybridclr_demo/compare/772ecc1a1d8be421286b4c713be37bae3638ff5e...95bfc35af48637d305fe891824efcc2b23b201dd) contains no modification or deletion of an existing path.

The documentation/evidence publication containing this report is a separate sole child of that source. Its expected delta is the eleven documentation paths in PRIMARY_EVIDENCE.json. Resolve its own commit externally after publication; it is the latest demo handoff HEAD, while the source above remains the CI-tested identity. No self-commit or future hash is embedded here.

All branches remain `codex/assembly-shadow-r01b-h1`:

| Repository | Tested/source pin | Recorded Mac path |
|---|---|---|
| night-outlook/hybridclr_demo | 95bfc35af48637d305fe891824efcc2b23b201dd | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo |
| night-outlook/hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr |
| night-outlook/hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity |
| night-outlook/il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus |

These Mac paths remain physically Unverified. Host tests used exact Connector-derived source snapshots on Linux; CI used the exact pushed source checkout. The three sibling feature branches were not advanced.

## Entry and implementation

The current independent design review is `PassSuccessorDesignOnly` for packet `0b4018c70f640e9143f2d93b44724a2b5167f724`, published in `772ecc1a1d8be421286b4c713be37bae3638ff5e`. It established no material correction request. The user's subsequent instruction to continue Primary Implementation authorized the plan's S1 stage. The independent review's P-N01 obligation remains assigned to S4.

The new module exposes `compile_plan_contract`, `validate_operation_intent` and `validate_outcome_contract`. Every supplied original byte sequence is authenticated before any parsing. The legacy plan stays fixed at blob `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`. Strict UTF-8 JSON rejects duplicate keys, non-finite values, unpaired surrogates, incorrect types, missing/extra keys and altered ordered lists. Resource limits are 1 MiB per input, depth 32 and 4096 nodes, with the shape guard preceding `json.loads`.

The normalized policy losslessly retains all nine legacy top-level fields and 77 scalar leaves. It preserves the unresolved source template, historical/unperformed evidence, closed authority and exact AllRequired future requirements. A canonical semantic SHA-256 supplements the original-byte provenance and does not replace it.

Lifecycle, successful-final and manifest sets are separate. FAILURE is optional, may be incomplete and cannot establish either success or no output by its absence. Marker/staging/extra/malformed material vetoes successful structure. The contract retains visible-only publication and no receipt mutation/repair/retry after the final-unlink attempt. Creation, ownership, publication, path, cleanup, writer-return and response remain independent. Unknown values cannot be filled from a later sealed structure.

Current report fields remain closed after both successful semantics and rejection. Proposed outcomes stay nested and make no actual-product or command observation. Reports are detached from immutable serialized bytes. The core performs no I/O or helper/candidate import. The optional CLI reads explicit bounded regular inputs and has no write, approval or execution mode. [Complete S1 design](DESIGN.md).

| Added source path | Git blob |
|---|---|
| Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract_v2.py | 8d19e67aaff8896cd98af4e5102fc2c265b83fd0 |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_adapter_v2.json | 109b79368e6a4924e1f2c4bd70e8e35112c0b2eb |
| Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract_v2.py | add5793ff9dff95a0a7525425e0097ccea2f910e |
| .github/workflows/r03-b2-d5b-successor-source-host.yml | 2233498dde0ecdd12db7f8b0601f430855fb66a7 |
| This packet's DESIGN.md | c745b6210c129ff374002fb78a477edce44a1041 |

## Verification performed

| Environment / workflow | Executed methods | Evidence |
|---|---:|---|
| Linux source host, Python 3.12.14 | 51 V2 + 39 retained V1 = **90** | [HOST_TESTS.log](HOST_TESTS.log) |
| New successor CI, Python 3.11.18 | 39 retained V1 + 51 V2 = **90** | [CI_SUCCESSOR.log](CI_SUCCESSOR.log); [run 46569934289 / job 142378269713](https://github.com/night-outlook/hybridclr_demo/actions/runs/46569934289/job/142378269713) |
| Unchanged retained D5-B CI | **315**, eleven suites | [CI_RETAINED.log](CI_RETAINED.log); [run 46569934051 / job 142378269306](https://github.com/night-outlook/hybridclr_demo/actions/runs/46569934051/job/142378269306) |

Both CI runs are attempt 1 at exact source `95bfc35af48637d305fe891824efcc2b23b201dd`. The new job has one successful job and ten successful returned steps. The retained job has one successful job and 24 successful returned steps. Complete raw logs, source/blob identities and actual method inventories are in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json). AST-defined method identities match execution lines and all Ran/OK footer pairs. The new workflow's printed code/data hashes match the host snapshots. Source bytes were unchanged after host tests.

The 39 retained V1 methods occur in both CI workflows. Do not add workflow totals and call them distinct methods: there are 405 CI method executions across these two workflows and 366 distinct source methods. Matrix rows and subtests are not methods. This cycle's actual CI results are fresh; historical AP8's 312 host/315 CI record remains attached to its own earlier source.

The new tests exercise genuine APIs with independently calculated pins and correctly repinned negative semantics. Expected policies are independent literals, not calls to subject expected-policy helpers. Two forwarding instrumentation methods observe real parser/decoder entry: bad input pins cause zero parser calls, and excessive depth/node input never reaches `json.loads`. Inclusive-limit controls prove the instrumentation is active. The original functions are restored before report decoding. A narrow stream double checks only the read-only semantic CLI; it does not claim writer-response coverage.

Internal Primary source/design/workflow review found no material implementation issue. Internal test review identified the parser-observation gap above; the two added tests close that gap. This internal analysis is not independent S1 acceptance. The final host evidence follows the completed correction and is bound to the exact committed blobs.

The retained CI executes its unchanged AP6 integration and both AP7 integration methods with the exact sibling pins. All three raw receipts were read and checked. Their actual consumers remain old `d5b_local_admission.read_plan` and `d5b_rr5_source_preflight.checked_profile`; they establish no V2 consumption. The stable post case records twenty temporary file-ref calls and six full comparisons. The persistent mutation case retains ten earlier calls and completed old consumers, then rejects without post comparison; its false post-transport flag is preserved. Production HTTPS remains unqualified. Retained source-host writer fixtures do not create a current Local or V2 writer pass.

Seven workflows were automatically triggered by the push. In addition to the two audited D5-B workflows, the existing Native B1 source/host workflow reports success, and four existing K/L/terminal workflows report cancelled. Their exact IDs/statuses are retained as ancillary metadata. No cause or pass is inferred for cancelled runs, and no rerun or extra dispatch was requested. They are not the S1 semantic verification gate and do not change current D5 runtime coverage.

## Preservation and transport

Fresh Connector repository metadata and feature refs matched all four canonical identities and pull/push permissions. The already completed same-conversation smoke path was reused with eight fresh ref/commit readbacks. Each exact smoke commit still matches its unique branch `codex/assembly-shadow-smoke-20261130-plan-mx35lfl8`. No new smoke write is claimed; all four branches remain because no deletion capability is exposed. Smoke evidence establishes transport only.

Source readback verified every added file's complete bytes, blob, tree/sole-parent relation and the exact five-addition comparison. All **701 existing Tools blobs** and **120 existing workflow blobs** retain their identities and modes. The seven root entries outside Docs/Tools/.github are unchanged. The 23 existing D5Local files, accepted designs/reviews/history, package/native/build pins and all earlier decisions remain intact. AP8 acceptance retains its original scope; original AP6 ReturnRequired and its accepted R2 correction remain separate.

Inert AST inspection of exact existing blobs verifies `APPROVED_EXECUTION_ENVELOPE_BLOB=None` and `APPROVED_LOCAL_HANDOFF_BLOB=None`. The documentation child adds only the eight packet evidence/index/report files plus three canonical prefixes. Complete preexisting README/CURRENT_STATUS/WEB_TO_LOCAL bodies are retained as byte-identical suffixes. Primary does not edit LOCAL_VALIDATION (`64d04802edae0fadbd3d6f3936455b0b799be74a`) or RETURN_TO_WEB (`411948c65d0ab04a36ed0f43a8944b6c8291ed30`). Exact final-child readback is required after publication; the machine evidence records prepared identities rather than self-attesting a future containing commit.

## Remaining work and next owner

The [stage-specific verification status](VERIFICATION_STATUS.md) maps executed semantics to the original 63-case plan without rewriting that historical matrix. Physical roster/hash/cell inspection, reverse V1 physical-inspector rejection, actual normalized-policy consumption, writer effects and command projection remain NotRun. S3 publication/closure/imports and S4 composition/AP5 compatibility remain unimplemented. P-N01 complete original C/I finite validation before either observer remains an S4 requirement.

Both production approval constants remain None; WEB_TO_LOCAL stays CLOSED_NO_LOCAL_EXECUTION; D5BLocalExecution and D5LocalValidation remain NotAuthorized. Production E/Q, revocation, physical namespace/custody and current Mac qualification remain unestablished. Current D5 native/Unity/Player work is NotRun; zero real cells passed and all eighteen remain NoCoverage. R03Accepted, H2Passed and ReadyForHumanReviewGate remain false.

Next owner: independent inert S1 source/AST/JSON/hash/log review under [INDEPENDENT_REVIEW_REQUEST.md](INDEPENDENT_REVIEW_REQUEST.md). Requested source-only label: `PassSuccessorS1ContractSourceOnly` or `ReturnRequired`. These labels do not grant execution or open the Human Review Gate. The accepted plan stops this cycle for independent S1 review; S2 additionally requires the user's continuation after that review.
