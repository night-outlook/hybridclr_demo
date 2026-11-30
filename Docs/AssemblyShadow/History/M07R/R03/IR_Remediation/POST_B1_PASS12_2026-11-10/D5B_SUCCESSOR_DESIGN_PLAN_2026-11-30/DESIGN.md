# D5-B successor: consumed plan semantics and writer lifecycle

Date: 2026-11-30 (America/Los_Angeles)  
Owner: Primary Implementation  
State: Design proposal; independent design review Pending

## 1. Objective and scope

Define a successor in which the runner obtains its operation policy from an actually invoked, pinned semantic compiler, and the policy accurately describes every writer lifecycle outcome. Semantic conformance, actual consumer calls, identity observations, physical receipt structure, command outcome and execution authority remain separate claims.

This publication contains source inspection, design and implementation planning only. It implements no successor source or tests and creates no production source freeze, runner ref, execution envelope, closure proposal, Q record or Local request. Future stages in PLAN.md require their stated review and continuation conditions. This work remains within R03 D5-B.

AP8 remains PassPlanAuthorityContractSourceOnly, with no material in-scope correction due. Its compiler and adapter qualify semantic proposals. Actual consumption, writer compatibility and successor closure are outstanding requirements identified in the [independent AP8 review](../D5B_PLAN_AUTHORITY_CONTRACT_AP8_INDEPENDENT_REVIEW_2026-11-30.md).

## 2. Exact inspected baseline

All four repositories use codex/assembly-shadow-r01b-h1.

| Repository | Inspected remote commit |
|---|---|
| night-outlook/hybridclr_demo | 2c83dc916c5ef68a9f791b1fe612330a068f400f |
| night-outlook/hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a |
| night-outlook/hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| night-outlook/il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 |

The demo baseline publishes AP8 independent acceptance. AP8's tested source remains 6ecef5766809a1b2aebf74314931b565919ebbcb, tree 40a75e3d6b10eb037b95941df50c6467a09b5ef0. Its Primary documentation child is bc012a30385dcd9e7fa9aa24a13579579af68f34. The new plan publication has no tested-source status.

Recorded Mac checkout root: /Users/ah/GitHub/hybridclr/assembly_shadow_h1r. Each child directory has its repository name. Physical checkouts, worktrees, SDKs and host condition remain Unverified.

Preserve accepted source/configuration/test files, designs and historical evidence, including original AP6 ReturnRequired and its separately accepted R2 correction. Keep the R5 writer, AP8 compiler and AP8 adapter byte-identical. Their observation or approval fields must not be rewritten to describe successor behavior.

## 3. Selected approach

| Approach | Assessment |
|---|---|
| Change only the adapter JSON | AP8 independently fixes the seven-file semantic policy; a repinned eighth filename still rejects. |
| Edit accepted R5/AP8 files | Would replace the implementation attached to their acceptance and obscure the new contract boundary. |
| Wrap the intact R5 writer | Its seal API still requires the old literal approval pin and V1 envelope; changed globals or internal flow would establish a new contract anyway. |
| Separate v2 writer, compiler/adapter and qualification policies | Selected: explicit schema and consumer path, with an exact preservation proof for accepted files. |

These are source conclusions from _expected_adapter / _run, approved_envelope / seal_oneuse_dry_admission, and the fixed AP1/AP3 writer selection. SOURCE_AUDIT.md provides immutable source links and line evidence.

The first successor retains R5's visible-publication algorithm. It requires separately qualified control of the evidence namespace before any future Local operation. It introduces no stronger power-loss durability, no-replace rename, automatic repair or post-unlink output write. A change to those guarantees requires a separate design.

## 4. Versioned semantic contract

New files: d5b_plan_authority_contract_v2.py and d5b_plan_authority_adapter_v2.json, under Tools/AssemblyShadow/R03IR/D5Local. Schema and result kinds explicitly identify V2.

The pure compiler accepts original immutable legacy-plan/adapter bytes and an exact external adapter Git-blob identity. The legacy pin stays 5c0ab7a6d788ebd5adf57f1fddc567ba700632e9. Optional intent/outcome APIs accept original claim bytes and their external pins. No caller-supplied parsed approval, successful observation, module, callback or execution mode can substitute for validation.

Retain AP8's substantive rules: authenticate all supplied bytes before parsing any input; strict finite UTF-8 JSON and duplicate-key rejection; exact types, complete keys and ordered lists; lossless partition/reconstruction of nine legacy fields and 77 scalar leaves; unresolved demo-source placeholder; separation of requirements, historical/unperformed evidence and closed authority. Equivalent formatting requires a matching original-byte identity; repinning changed semantics grants nothing.

V2 independently specifies the new contract. It must not append FAILURE.json to a successful V1 report and describe that as accepted V1 meaning. Any retained V1 observation stays unchanged, including its false consumption and authority fields.

Keep the legacy identity, dry-only one-use operation, no-retry rule, eighteen NoCoverage cells, closed authority and all AllRequired future obligations. Replace the single product list with:

| Field | Meaning |
|---|---|
| lifecycleFiles | Eight ordered filename/role records; the writer itself may create only these names |
| successfulFiles | Exactly five final filenames |
| manifestMembers | Exactly four final files other than MANIFEST.json |
| successVetoes | INCOMPLETE, FAILURE, staging, extra or malformed physical material |
| failureDiagnostic | Optional and possibly incomplete; absence never proves success |
| publicationModel | Visible completion under qualified namespace custody |
| finalUnlinkBoundary | No later receipt mutation, marker, repair or retry after an unlink attempt |
| uncertaintyRules | Independent creation, ownership, publication, path, cleanup and response observations |

Independent coded rules fix the complete expected adapter. Required fields, roles, lists and obligations cannot be widened through new hashes. Hypothetical completion validation remains separate from actual file/command projection in section 7. Semantic success never supplies actual-output, Q, Local or runtime-coverage evidence.

## 5. Product lifecycle

| Filename | Role | Successful final file? |
|---|---|---|
| INCOMPLETE.json | Initial non-acceptance marker | No |
| ADMISSION.json | Bound admission and contract provenance | Yes |
| CELLS.json | Eighteen NoCoverage / NotRun cells | Yes |
| POSTFLIGHT.json | Bound postflight observations | Yes |
| MANIFEST.json | Four-member final ledger | Yes |
| LOCAL_BATCH_STAGING.json | Staged final bytes | No |
| LOCAL_BATCH_RESULT.json | Final dry-only receipt | Yes |
| FAILURE.json | Optional partial-output diagnostic | No |

The manifest covers ADMISSION, CELLS, POSTFLIGHT and LOCAL_BATCH_RESULT. It does not cover itself, markers or staging. Its expected final-receipt entry precedes observation of that final pathname.

Successful structure requires exactly the five final files. Markers, staging, additional entries or malformed material prevent acceptance. Failure output can be empty or partial; no diagnostic marker is guaranteed. Missing diagnostics and an empty recorded inventory do not prove absent output.

The detailed future cases and stage-specific expectations are in VERIFICATION_MATRIX.md, especially WL-01 through WL-20. They are planned checks, not results of this cycle.

V2 products receive explicit successor kinds. Staging and final contain identical final-receipt bytes. S2 defines complete product fields and binds the contract/input identities in admission, ledger and final receipt. Old V1 validators must reject incompatible V2 products.

Creation, ownership, publication visibility, path identity, cleanup and response delivery remain independent observations. A preexisting candidate is not owned. An armed but unrecorded creation stays unknown. A recorded creation consumes the name even when root opening or initial diagnostics fail. After an uncertain final publication step, a later structurally valid directory cannot retrospectively prove a successful command.

Retain the R5 publication ordering and its visible-only guarantee. Its ordinary rename, separate root-open step and lack of a directory fsync after final marker removal do not establish stronger namespace or power-loss guarantees. Independent physical namespace/custody qualification remains a future prerequisite. After the final-unlink attempt, preserve all products and uncertainty without additional receipt mutations or automatic retry.

## 6. Actual consumer data flow

New files run_d5_local_v2.py and d5b_local_admission_v2.py provide a separate entry and writer. The retained R5 paths are never redirected.

Two public configuration consumers are selected: the new writer's read_bound_plan and retained preflight checked_profile. read_bound_plan invokes the real pinned V2 compiler internally. Track the public calls and nested semantic call with their distinct attempted/completed ordering. A compiler call whose result is discarded does not satisfy consumption.

The observer authenticates original closure/identity bytes, captures the complete code/data roster once, verifies paths/modes/roles/blobs, and initializes only the reviewed private import graph. It passes captured original legacy/adapter bytes to the real compiler through read_bound_plan and validates the returned kind, progress, normalized policy and closed facts.

The operation specification and canonical digest must derive from that normalized policy. Writer name selection, final roster, manifest mapping and failure classification derive from, or exact-match, the specification. A separate literal operation assembled beside the compiler result is insufficient.

Record code blobs, original input blobs, source/runner/closure identities and the derived digest. At a future permitted write boundary, the writer revalidates original bound bytes through the same path before output preparation. Caller-supplied reports, parsed approvals or operation dictionaries never supply permission.

Retained and successor production approval constants remain null throughout S1–S4. Execute mode rejects before reading request paths or invoking admission. Private test-owned fixtures may model synthetic authority with clearly labeled boundaries; no public override, environment switch or production setter is introduced. Q validation and physical namespace qualification remain outside the implementation scope of these stages.

## 7. Completion projection

The V2 inspector validates actual bound product bytes: the exact five-file roster, four unique ledger entries, hashes/sizes, admission/postflight/contract bindings, eighteen ordered cells and final-receipt semantics. Markers, staging, extra entries and malformed material prevent structural acceptance.

Its output is a structure observation, separate from command success and authority.

| Projection fact | Evidence required |
|---|---|
| Contract and operation | Authenticated original inputs, actual compiler/consumer code and derived policy digest |
| Output created | Recorded creation joined to the one-use candidate; unknown remains unknown |
| Publication visible | Observed writer stage/outcome, beyond a success-shaped JSON value |
| Sealed structure | Fresh five-file V2 inspection and four-member hash/semantic checks |
| Eighteen NoCoverage cells | Authenticated CELLS.json with exact ordered IDs and NotRun classes |
| No native/Unity/Player invocation by this operation | Reviewed no-build/no-launch path and bounded operation evidence; no claim about unrelated processes |
| Command and response completion | Separate invocation/return/delivery observations outside the immutable product |
| Authority and project acceptance | Separate authority evidence; source/proposal reports retain closed values |

A final file cannot certify its later stdout flush. There is no additional post-unlink command-status file. A sealed structure with an indeterminate command remains indeterminate. Hypothetical completion, physical structure and actual command outcome have distinct result kinds. Missing observations cannot be supplied from policy defaults; contradictory evidence rejects.

## 8. Versioned qualification boundaries

Proposed new modules under Tools/AssemblyShadow/R03IR/D5Local:

| File or pair | Responsibility |
|---|---|
| d5b_plan_authority_contract_v2.py; d5b_plan_authority_adapter_v2.json | Pure complete semantics and lifecycle/outcome rules |
| d5b_local_admission_v2.py; run_d5_local_v2.py | Actual consumer, closed entry/writer, product inspection and reporting |
| d5b_activation_publication_v2.py | Exact successor proposal transformation and preservation |
| d5b_runner_closure_v2.py | Complete code/data roster and external verifier bindings |
| d5b_runner_imports_v2.py | Exact private import graph and provenance |
| d5b_runner_configuration_v2.py | Actual read_bound_plan/compiler and checked_profile calls |
| d5b_identity_configuration_v2.py | Fresh identity/configuration composition and complete child validation |
| d5b_post_configuration_identity_v2.py | Fresh post-consumer identity observations and complete comparisons |

The existing AP1 writer selection, AP2/AP3 six-artifact model, AP4 consumers and AP6/AP7 report schemas stay unchanged. New hashes do not extend those accepted policies.

Retain d5b_five_identity.py only for its existing identity-only public API. Verify exact compatibility of the four source roles/ref, distinct runner and sole-parent relation, location roles, proposal shape, closed authority, complete checkout/remote fields and Git administrative observations. The new outer observer must account for all new candidate module names; AP5's old module-name accounting is insufficient.

The V2 composer authenticates original C/I bytes and their external pins before initialization, exactly joins the common tuple/refs/locations, validates V2-only bindings, and calls real AP5 and real V2 configuration. Complete child validation precedes marking a stage complete. Fresh post-AP5 compares the entire accepted identity scope with exact types and list order.

If unchanged AP5 fails that compatibility gate, stop S4 with evidence and revise this design. Do not silently broaden AP5 or rewrite its reports. Keep runtime artifacts, qualification-helper dependencies and test/workflow inventories distinct. Every runtime/helper dependency is bound by the eventual frozen source and external closure/review records; no verifier embeds its own computed blob.

## 9. Publication order without a hash cycle

These letters are design variables, not existing production identities.

~~~mermaid
flowchart TD
    H["H: reviewed source"]
    E["E: source-bound envelope"]
    A["A: distinct runner"]
    C["C: external closure"]
    I["I: identity proposal"]
    Q["Q: later review and approval"]
    H --> E
    H --> A
    E --> A
    A --> C
    A --> I
    E --> Q
    C --> Q
    I --> Q
~~~

Build leaf source/data first, then dependent verifier policies. Freeze H only after implementation, tests and independent source review. H contains no self-commit, future A, C or Q pin.

Once H exists, E binds the exact four-source tuple and already-known contract/operation policy. It contains neither A nor Q and is not edited afterward to add them.

A has H as its sole parent on a distinct runner ref. The complete modeled delta is precisely one literal substitution in the new writer plus one new regular, non-executable E file. The retained R5 writer and all other accepted artifacts remain unchanged. The new policy verifies exact writer base bytes, transformation, full tree delta and distinct refs.

For S3/S4 fixtures, the designated E path is Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication_proposal_v2.json and its kind is R03D5BActivationPublicationProposalV2. It is absent from fixture H and added only in fixture A. It is not a production envelope; the executable parser rejects it.

C follows A outside the runner. It binds source commits/refs, A/ref, E, entry, complete path/mode/blob/role roster, import graph, semantic inputs, consumers, qualification helpers, locations and closed current authority. Compiler and adapter are bound together externally. I retains AP5's compatible identity projection. C and I have external original-byte pins.

Q follows those concrete identities and the required independent executable review and exact user decision. It binds source/runner/E/C/I/contract/operation/output and approval evidence. Its own commit is communicated externally after publication. Publishing Q or handoff documentation must not advance H or A.

S3/S4 model only a distinct closed proposal kind in temporary Git fixtures. The executable parser must reject proposal E bytes even when a fixture A contains their literal hash. These stages create no production runner/approval ref and implement no executable E/Q protocol. The future production schemas, approval validity and revocation/physical checks require separate work.

S3 qualifies the existing runtime/data and helper graph for that stage. S4 builds fresh external C/I for its completed helper roster, reruns affected publication/closure/import checks, and reviews changes to new V2 policies or dependent pins. No stage embeds identities of future files. The immutable preservation baseline is 2c83dc916c5ef68a9f791b1fe612330a068f400f; new V2 passes stay attached to exact revisions and do not transfer across corrections.

Any source correction invalidates downstream proposed bindings. Rebuild in dependency order and retain older evidence with its original disposition. This follows the accepted AP1 publication design and AP8 successor requirement; it does not inherit their passes for new code.

## 10. Stages, risks and later work

PLAN.md defines S1 pure semantics, S2 closed consumer/writer, S3 publication/closure/imports, and S4 actual configuration/composition/integration. Each stage stops for independent source review and continuation. This packet itself stops for independent design review.

VERIFICATION_MATRIX.md contains planned cases, not executed coverage. Future unit fixtures must identify all doubled host/approval/fault boundaries. Required source integration uses real compiler/consumer/closure/import/composition and compatible AP5 against disposable Git/path fixtures. A successful dictionary double cannot prove actual consumption.

Versioned source can drift; address that with explicit deltas, retained scenario inventories and new lifecycle checks. Sequential identity comparisons do not establish simultaneous state, continuous custody or exclusion of transient changes. Trusted Python isolation is not a sandbox or interpreter attestation. A structural receipt does not resolve uncertain command delivery.

Production Q/approval/revocation handling, controlled output namespace, independent physical custody, current Mac/live-ref/toolchain qualification, exact frozen identities and explicit Local approval remain unfinished. Native/Unity/Player validation, eighteen real Player cells and all R03/H2/Human Review Gate acceptance states remain unchanged.
