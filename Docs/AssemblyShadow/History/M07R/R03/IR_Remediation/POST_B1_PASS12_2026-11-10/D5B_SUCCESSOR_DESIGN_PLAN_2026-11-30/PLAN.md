# D5-B successor implementation plan

Date: 2026-11-30 (America/Los_Angeles)  
Current result: design and plan prepared; implementation and every planned test NotRun  
Scope: four proposed source-only stages inside R03 D5-B

## 1. Entry and ownership

The user's current instruction authorizes this design-and-plan publication. It does not start S1 or grant Local execution. First obtain a separately published independent review of DESIGN.md, this plan, SOURCE_AUDIT.md and VERIFICATION_MATRIX.md. Resolve material findings, then receive the user's instruction to continue Primary Implementation within the reviewed scope.

Primary owns architecture, implementation, tests, workflows and handoff preparation. Local Validation does not implement missing architecture. Internal peer analysis supports Primary and cannot substitute for independent review.

The exact inspected baseline and physical-path limits are in DESIGN.md section 2. Before each stage, refresh Connector identities, feature heads and write readiness, then read the current canonical handoff. Reconcile unexpected heads or acceptance changes before editing.

## 2. Stage map

| Stage | Deliverable | Entry | Stop |
|---|---|---|---|
| Current packet | Source-grounded design and plan | Accepted AP8 baseline | Independent design review |
| S1 | Pure V2 semantic/product contract | Design accepted; continuation | Independent S1 source review |
| S2 | Closed V2 consumer/writer/entry and projection | S1 accepted; continuation | Independent S2 source review |
| S3 | V2 proposal publication, closure and imports | S2 accepted; continuation | Independent S3 source review |
| S4 | Real consumption, identity composition and integration | S3 accepted; continuation | Independent successor source review |
| Later, outside this plan | Production Q/approval/revocation and physical qualification | Separate design and authorization | Project-defined gates |

Every source stage keeps production approval null and Local execution closed. No production runner/approval branch or live output location is selected. Modeled publication graphs and writer products stay within disposable synthetic fixtures.

## 3. S1 — pure V2 semantic/product contract

Add d5b_plan_authority_contract_v2.py, d5b_plan_authority_adapter_v2.json and test_d5b_plan_authority_contract_v2.py under Tools/AssemblyShadow/R03IR/D5Local. Add a separate .github/workflows/r03-b2-d5b-successor-source-host.yml for exact-source verification. Preserve the accepted workflow.

Specify complete V2 kinds/schemas. Retain fixed legacy identity, nine-field reconstruction, strict JSON/types, all-input-pin-before-parse ordering, eighteen-cell semantics, closed authority and AllRequired later obligations. Independently enforce eight lifecycle names, five final files, four ledger members and uncertainty rules.

Implement pure compiler, intent and proposed-outcome APIs with immutable inputs, bounded parsing, detached observations and truthful progress. The core performs no filesystem, Git, host-tool or writer operations. Any CLI is explicit-input/read-only, with no approval or write mode.

Map applicable SC/RA cases to named tests. Cover semantic changes after repinning, exact types/keys/order, lossless legacy partition, invalid JSON, detached output and closed reports. Physical projections in SC cases remain assigned to S2.

Run the real V2 APIs and retained V1 semantic suite. Record actual method identities, commands and raw logs. Do not equate matrix rows or subtests with methods.

Exit: pushed source, exact-source CI, preservation proof, separate evidence-only child and independent S1 review request. Real consumption, writer compatibility, successor closure, Q and Local work remain unqualified.

## 4. S2 — closed consumer/writer and projection

Add d5b_local_admission_v2.py, run_d5_local_v2.py and test_d5b_local_admission_v2.py. Update only the new workflow as needed. Retain the old entry, writer, plan, compiler, adapter and tests unchanged.

Implement read_bound_plan with the real pinned S1 compiler. Derive the specification from normalized output and preserve original input/code provenance. Before output preparation the writer revalidates original bound bytes, rather than accepting a successful caller report.

Define complete V2 product schemas and an explicit projection from actual product bytes plus observed writer/command state. Keep five final files and four ledger entries. Preserve R5 ordering, uncertain creation/commit/reporting classifications, optional diagnostics and no post-unlink mutation. Retain visible-only publication semantics.

The new production entry stays closed before request reads or admission. Synthetic success cases remain confined to test-owned copies and explicitly doubled host/approval facts. No public override is added.

Run real compiler/read_bound_plan/writer/inspector code in disposable fixtures. Cover all WL cases and relevant AC/SC/RA cases: empty partial roots, initial-marker faults, partial diagnostics, after-effect uncertainty and response delivery. Use retained R5 scenario definitions to audit behavioral drift; explain intentional differences and avoid unrelated refactoring.

Exit: exact source/fixture evidence and CI, preserved accepted bytes and independent S2 review. No successor executable closure or production permission is claimed.

## 5. S3 — successor publication, closure and imports

Add d5b_activation_publication_v2.py, d5b_runner_closure_v2.py and d5b_runner_imports_v2.py, plus their corresponding test_ files. Update the new workflow.

Implement the new proposal-only publication kind and exact source-writer transformation. Bind the already-reviewed S2 writer/entry/compiler/adapter bytes. A temporary runner has the source as sole parent, a distinct ref and exactly two changed paths: the new writer's single proposal pin and the new proposal E file. Verify retained R5 and all accepted source remain unchanged. The executable parser must reject proposal E.

The fixture E path is Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication_proposal_v2.json, kind R03D5BActivationPublicationProposalV2, absent from fixture H. No production envelope is published.

Specify the exact runtime/data catalog, qualification-helper dependency graph and private import forms. Include the real compiler, adapter, legacy plan, profile, preflight, writer and entry. Intent is optional for hypothetical claim APIs; any future operation that actually consumes intent bytes must add that explicit role to the reviewed catalog. No implicitly reopened configuration input is allowed.

External C records follow the fixture runner and bind its complete identities and policies. Avoid self-pins: build leaf modules before policies that pin them, and put complete verifier identities in the external descriptor after the source tree exists.

Run real Git-object, tree-delta, artifact and import validation in temporary repositories. Cover PI publication/closure/import cases, extra-path/changed-mode/changed-byte failures, incomplete dependency catalogs and incorrect callable ownership. New unselected files must not count as consumed simply because inherited from the source tree.

Exit: exact-source CI and source-host evidence, complete preservation/delta proof and independent S3 review. Configuration consumption and identity composition remain unfinished until S4.

## 6. S4 — genuine consumption and identity composition

Add d5b_runner_configuration_v2.py, d5b_identity_configuration_v2.py and d5b_post_configuration_identity_v2.py, their three test_ files, integration_d5b_identity_configuration_v2.py and integration_d5b_post_configuration_identity_v2.py. Complete the new workflow.

Select the genuine new writer read_bound_plan and its nested compiler call, plus retained checked_profile. Consume captured original bytes from the S3 bundle. Record input/code identities, attempted and completed calls, normalized-policy derivation and all closed authority facts.

Establish unchanged AP5 compatibility explicitly, including exact proposal shape, all five checkout/remote roles, locations, administrative-directory observations, sole-parent runner relation and V2 outer module accounting. Join original C/I bytes and pins, validate each complete child result, perform fresh post-consumer AP5, and compare the full accepted identity scope. If the reuse gate fails, return to design; do not silently introduce a different observer.

Build fresh external C/I for the final runtime and qualification-helper roster. S3 cannot include future S4 module hashes. Rerun affected S3 publication/closure/import checks at final source. Required changes to new V2 policies or dependent pins belong in the S4 delta and independent review. Earlier passes retain their original revisions; never change the accepted baseline to make the new graph fit.

Required source integrations use real V2 publication/closure/import/configuration/composition and real compatible AP5. Use temporary Git objects/refs and disposable paths; label private file transport separately from unqualified production HTTPS. Retain stable and persistent post-consumer-change scenarios. A late rejection preserves prior completed-consumer and earlier-identity facts.

Separate writer-product integration from non-authorizing configuration observation. A product fixture uses the same original contract bytes through the real writer's revalidation, with private synthetic host/approval boundaries. Composition success itself grants no permission to write.

Run all applicable new matrix cases and every retained source suite. Keep the three retained AP6/AP7 integration methods required with their pinned sibling sources. Enumerate actual method identities; do not report 63 matrix rows as 63 methods or reuse historical 315 as a fresh total.

Exit: exact tested source and tree, source-host and CI raw evidence, complete old/new method inventories, actual-consumption provenance, preserved source/history, separate evidence-only child, and independent successor source review. H/E/A/C/I/Q in the design remain future production identities. No production freeze or activation is performed.

## 7. Future validation commands

These commands refer to files that do not exist at this planning checkpoint. They become runnable only in the corresponding authorized implementation stage, from the repository root, with all subject and fixture pins recorded.

~~~text
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_activation_publication_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_closure_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_imports_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_configuration_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration_v2.py -v
python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_post_configuration_identity_v2.py -v
~~~

Both new integration files must provide an isolated test entry compatible with -I -S -B. Their exact sibling-source inputs and fixture setup are defined by S4's new workflow, using actual pinned checkouts. Publish the complete commands in that stage's evidence; do not invent current local checkout paths. No integration command is authorized by this plan alone.

The trusted Python/standard-library assumption remains explicit. Static syntax/import inspection and fixture tests do not provide interpreter attestation or a sandbox.
