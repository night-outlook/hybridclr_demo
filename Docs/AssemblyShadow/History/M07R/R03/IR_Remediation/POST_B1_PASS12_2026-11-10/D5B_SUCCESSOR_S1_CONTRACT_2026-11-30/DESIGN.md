# D5-B successor S1: pure V2 semantic contract

Date: 2026-11-30 (America/Los_Angeles)  
Owner: Primary Implementation  
Scope: S1 only; independent S1 source review required

## 1. Entry, identities and stopping point

The user instructed: "review finished, continue primary implementation." The current committed entry is independent successor design publication `772ecc1a1d8be421286b4c713be37bae3638ff5e`, tree `a500fe333beaa50239ac6c5c98a38fd6c74ae94d`, with `PassSuccessorDesignOnly` and no material correction request. It is the sole child of design packet `0b4018c70f640e9143f2d93b44724a2b5167f724`. The accepted [plan](../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md) makes this continuation the entry to S1, then requires independent S1 source review before any later continuation into S2.

The immutable preservation baseline stays `2c83dc916c5ef68a9f791b1fe612330a068f400f`; AP8's accepted tested source stays `6ecef5766809a1b2aebf74314931b565919ebbcb`. Neither the design publication nor the new S1 source inherits AP8's acceptance. Its retained compiler, adapter, tests, writer, workflow, historical decisions and evidence remain unchanged.

All four repositories use `codex/assembly-shadow-r01b-h1`. The entry heads are:

| Repository | Entry head |
|---|---|
| night-outlook/hybridclr_demo | 772ecc1a1d8be421286b4c713be37bae3638ff5e |
| night-outlook/hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a |
| night-outlook/hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| night-outlook/il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 |

The historical Mac root is `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r`, with one named child per repository. These physical paths remain Unverified. Primary uses authenticated Connector-derived snapshots, not a claimed Mac checkout.

## 2. S1 change boundary

Three new files under `Tools/AssemblyShadow/R03IR/D5Local` define the new compiler, declarative proposal and focused tests:

- `d5b_plan_authority_contract_v2.py`
- `d5b_plan_authority_adapter_v2.json`
- `test_d5b_plan_authority_contract_v2.py`

The separate `.github/workflows/r03-b2-d5b-successor-source-host.yml` runs the actual V2 suite and retained V1 semantic suite at the pushed source. This design is the fifth source-commit path. The existing workflow is preserved; its push trigger may also run its retained source-host suites at the same source revision. Results are recorded separately in the subsequent evidence child.

No new writer, entry, physical inspector, publication policy, closure/import/configuration helper, identity composer, integration or approval implementation belongs to S1. Complete physical product schemas and actual projection are S2 work. Existing Local-owned records are not changed by Primary.

## 3. Original-byte APIs and version identity

The standalone module exposes three pure functions:

~~~python
compile_plan_contract(legacy_plan_raw, adapter_raw, expected_adapter_blob)
validate_operation_intent(legacy_plan_raw, adapter_raw, expected_adapter_blob,
                          intent_raw, expected_intent_blob)
validate_outcome_contract(legacy_plan_raw, adapter_raw, expected_adapter_blob,
                          outcome_raw, expected_outcome_blob)
~~~

Inputs must be immutable `bytes`; pins must be exact lowercase 40-character Git SHA-1 strings. The fixed legacy-plan pin is `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`. Adapter and optional claim pins are supplied externally. They identify original bytes, not parsed values or a semantic digest. Every supplied input pin is checked before any input is parsed. A later bad pin therefore leaves all parsing incomplete, while preserving the earlier completed pin checks.

The new schemas use integer `schemaVersion=2` and these distinct kinds:

| Surface | Kind |
|---|---|
| Adapter | R03D5BPlanAuthorityContractProposalV2 |
| Intent | R03D5BDryAdmissionIntentProposalV2 |
| Proposed outcome | R03D5BProposedDryAdmissionOutcomeV2 |
| Observation | R03D5BPlanAuthorityContractObservationV2 |

The unchanged legacy input keeps its V1 kind and schema. V2 input must satisfy the complete V2 rules; changing a V1 kind string is insufficient. V1 semantics are not silently widened. The retained V1 semantic API rejects V2 adapter/claim kinds. The reverse physical-inspector check requires actual S2 products and remains unperformed in S1.

The core imports no retained compiler, writer, candidate module or project helper. It performs no file, Git, process, network or writer operation. Trusted Python is required with `-I -S -B`; this is neither an interpreter attestation nor a sandbox.

## 4. Parsing and exact semantic validation

All bytes are bounded to 1 MiB per input before parsing. Strict UTF-8 JSON must contain exactly one object, no duplicate object keys, no NaN/Infinity or exponent overflow, and no unpaired Unicode surrogate. A lexical resource guard limits container depth to 32 (root depth one) and nodes to 4096 before `json.loads`; containers, object-key strings and scalar values each count as nodes. Delimiters inside quoted strings do not count. The JSON decoder still performs full grammar validation, and an iterative complete-value check also enforces the node/finite/Unicode boundary. Exact types distinguish booleans, integers and floats; nested key sets and ordered lists must match completely. Error reports remain finite and serializable.

The compiler contains independent expected V2 rules. It never treats the supplied adapter as its own approval. Repinning a changed permission, lifecycle role, uncertainty rule, future obligation, evidence count or current authorization value still rejects. Equivalent key ordering/whitespace can conform only under that representation's own exact original-byte identity. Intent/outcome must bind the actual adapter bytes even when two adapters normalize identically.

The nine legacy top-level fields and all 77 scalar leaves are preserved in a lossless partition. The normalized policy separates:

- legacy identity and unresolved source constraint template;
- target/custody requirements;
- historical or unperformed observations;
- closed, nontransferable legacy authority;
- conditional V2 operation, future obligations and proposed completion constraints.

Exact reconstruction checks that no legacy field is dropped, reclassified into permission or changed. The source template's `LATEST_PUSHED_HEAD_IN_SEPARATELY_APPROVED_ENVELOPE` remains unresolved. `normalizedPolicySha256` hashes UTF-8 JSON with recursively sorted object keys, compact comma/colon separators, `ensure_ascii=True`, `allow_nan=False` and no trailing newline; ordered lists and scalar types remain intact. The report identifies this convention as `JSON_SortKeys_Compact_EnsureASCII_NoNewline`. It is a local V2 convention rather than a claim to implement a separate canonical-JSON standard. The digest describes semantic content; it does not replace original adapter/claim/code identities or establish actual consumption.

## 5. Eight lifecycle names, five finals, four ledger members

The `conditionalOperation` replaces the old undifferentiated seven-name list with exact versioned policy. Ordered records bind filename, role, phase and successful-final status.

| Lifecycle name | Successful final | Manifest member |
|---|---|---|
| INCOMPLETE.json | No | No |
| ADMISSION.json | Yes | Yes |
| CELLS.json | Yes | Yes |
| POSTFLIGHT.json | Yes | Yes |
| MANIFEST.json | Yes | No |
| LOCAL_BATCH_STAGING.json | No | No |
| LOCAL_BATCH_RESULT.json | Yes | Yes |
| FAILURE.json | No | No |

`successfulFiles` contains exactly ADMISSION, CELLS, POSTFLIGHT, MANIFEST and LOCAL_BATCH_RESULT in that order. `manifestMembers` contains exactly the four non-manifest finals. Self-membership, duplicate/missing members, additional filenames or path-bearing names are not permitted. These are semantic requirements; S1 does not inspect physical files.

`successVetoes` specifies INCOMPLETE, FAILURE, staging, additional entries and malformed material. Presence of a veto filename is sufficient even if its contents cannot be parsed. `failureDiagnostic` is optional, can be incomplete and is permitted only before the final-unlink attempt. Missing diagnostics, missing inventory entries and an empty recorded inventory cannot prove successful completion or absent output.

The publication model retains visible completion under separately qualified namespace custody. Staging and final receipt bytes must be identical, and an anticipated final manifest hash does not prove that the final pathname exists. The policy grants no power-loss durability, no-replace rename, cross-process lock or final-unlink directory-fsync guarantee.

## 6. Uncertainty and hypothetical outcomes

Independent observations cover output creation, ownership, publication visibility, approved-path identity, cleanup completion, writer return and response delivery. Creation has distinct false, true and unknown/null states. Preexisting paths are not owned. Armed but unrecorded creation stays unknown; recorded creation consumes the name even if opening the root or writing initial diagnostics fails. Missing response does not prove absent output.

After the final INCOMPLETE unlink attempt there is no new receipt mutation, diagnostic, repair or automatic retry. Known visible commit and later cleanup/path/delivery uncertainty stay separate. A sealed directory cannot establish earlier writer return or successful command delivery. Missing observations stay unknown and contradictory evidence rejects. S1 encodes these requirements and rejects semantic weakening; it does not generate or resolve actual lifecycle observations.

Proposed completion remains nested under a hypothetical V2 outcome. It includes the exact final/manifest sets and explicitly requires separate fresh V2 physical inspection plus independent invocation/return/response observation. It retains one dry output, no runtime evidence, native/Unity NotRun, zero passed cells and exactly eighteen ordered `D5-C01` through `D5-C18` cells marked `NoCoverage`/`NotRun`. Local validation and all project acceptance flags remain closed/false. The nested hypothetical postcondition `CLOSED_AFTER_SINGLE_DRY_ADMISSION` never replaces current `CLOSED_NO_LOCAL_EXECUTION`.

## 7. Detached reports and truthful progress

Successful observations retain canonical immutable JSON bytes; each `.report` access yields a detached parsed copy. Rejection observations use the same closed current-state construction. Completed pin, parsing and semantic lists describe only work actually completed. A late invalid claim retains completed plan semantics and the normalized digest while its claim-success flag stays false. Rejected partial JSON values are never emitted as normalized policy.

Current facts are independent of the nested hypothetical outcome: no accepted or successor runner consumption, closure inclusion, physical product inspection, command/response observation, receipt/output creation, Q validation, execution authority, native build, Unity or Player work is established. Independent S1 review remains Pending in source observations, and reports cannot grant their own acceptance. No caller-built observation object or returned dictionary is an execution capability.

The optional CLI reads only explicitly named, absolute regular inputs. It has no implicit approval file, write destination, execution mode or configuration fallback. Its bounded no-follow reader rejects linked/executable/nonregular inputs and checks identity across the read. The CLI's success means semantic conformance only. Input reads and output delivery are distinct from the pure core; no physical custody or source-installation guarantee follows from its reader.

## 8. Required source verification and preserved work

Run from the repository root with trusted Python:

~~~text
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract.py -v
~~~

Actual public APIs must be exercised with original bytes and correctly repinned semantic mutations. Expected behavior must be independent of the subject's private expected-policy builders. Required cases include complete lifecycle/role/list/schema mutations, finite/duplicate/malformed JSON, every-pin-before-parse ordering, detached success/rejection, exact legacy reconstruction, all future requirements, no-I/O core behavior, CLI restrictions and semantic version rejection. Record each actual method, command, runtime and raw log. Matrix rows and subtests are not method counts.

S1 can establish SC-01/02/03 semantic requirements and semantic portions of SC-06/08/09 and RA-01/02/12. Physical/consumer/composition portions remain pending. Retaining AllRequired obligations supports PI-10/11/12 only as a semantic boundary; it does not implement their later validators. Preserve the original 63-row planning matrix unchanged and publish a separate stage-specific status/method mapping.

The exact-source workflow records source/tree and code/data blobs, executes both real suites, matches AST-defined methods to verbose results/counts and verifies the checkout remains clean. The accepted workflow stays unchanged. Any additional retained CI execution is reported at its actual source and is not successor consumer/writer evidence.

## 9. Later obligations and publication

S2 still owns genuine `read_bound_plan` compiler consumption, original-byte revalidation at the write boundary, closed writer/entry, physical V2 schemas/inspection and command projection. S3 owns closed proposal publication, complete stage-local closure and private imports. S4 owns real configuration/identity composition and regenerated final descriptors. Their independent review and continuation conditions remain intact.

The independent design review's **P-N01** remains an S4 obligation: complete original C/I malformed/non-finite values, including unshared closure subtrees, must reject before either observer with truthful closed reports. S1 finite parsing and retained AP6 evidence do not discharge it.

Production executable E/Q, approval/revocation, controlled namespace and independent physical custody, current Mac/live-ref/toolchain qualification and explicit Local approval remain outside S1. Both existing production approval constants remain `None`. `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; D5BLocalExecution/D5LocalValidation remain NotAuthorized; native/Unity/Player remain NotRun; all eighteen real cells remain NoCoverage; R03Accepted/H2Passed/ReadyForHumanReviewGate remain false.

Publish the source first, collect exact-source CI and preservation evidence, then publish a separate evidence/documentation-only child. Resolve each containing commit externally rather than embedding a self-referential future commit. The final handoff records all four latest remote heads and asks only for independent S1 source review. This cycle stops at that review request.
