# D5-B AP6 R2: complete finite-number validation before observation

Date: 2026-11-29 America/Los_Angeles

## Governing return and bounded objective

The independent AP6 publication `bf1eb9b0384bc83f20adc31948765208fefab7b1` returned **ReturnRequired** for source `c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb` (tree `a45681435483e4561917547f18f957e557002a9c`), reviewed with Primary packet `519caa454f133f2461200d09f877c82532731c34`. Finding **D5B-AP6-IR-01** remains subject to independent adjudication. Its original report is [the independent AP6 review](D5B_IDENTITY_CONFIGURATION_AP6_INDEPENDENT_REVIEW_2026-11-29.md); that report established the defect through static analysis and did not execute a new predecessor counterexample.

The defect concerns the promised early finite-value parsing boundary. The inherited AP1 decoder rejects named non-finite constants, but ordinary real-number conversion can still produce a non-finite host float. A value confined to closure-only data was outside AP6's earlier shared-field check. AP5 observation could therefore precede the eventual AP4/AP2 rejection. The independent finding did not establish malformed successful composition, candidate initialization, configuration consumption, or execution authority.

R2 corrects that boundary entirely inside AP6. It checks the complete parsed closure proposal C and identity proposal I before either public observation stage. Full closure-specific schema, catalog, and publication validation remains with the accepted AP4/AP2 chain. This is a correction within AP6; it does not open another implementation milestone or alter earlier acceptance scopes.

## Finite-value policy

The new private `_finite_json_object` helper performs these operations:

1. Parse the original bytes with the unchanged authenticated AP1 `strict_json_object` function, retaining its UTF-8, duplicate-key, named-constant, and object-root rules.
2. Traverse the resulting object iteratively. Visit every dictionary value and every list element, at every parsed depth.
3. For each exact `float`, require `math.isfinite`. Reject immediately if the parsed value is non-finite.
4. Append the proposal role to `finiteJSONProposalsValidated` only after the entire parsed proposal passes.
5. Return the parsed object for policy comparison without replacing, normalizing, or reserializing the externally pinned raw proposal bytes.

JSON object keys are strings; numeric positions occur among the visited values and list elements. Integers are not converted to floats. Large integers that the existing parser accepts therefore cannot be rejected merely by an added float conversion. Finite underflow results also pass the finite-value check and remain subject to the existing schema rules. This traversal adds no new claim about resource bounds beyond the inherited byte/parser/environment limits.

AP6 calls the helper for C, then I, inside `_relation`. It then calls the unchanged AP5 identity proposal parser on the original I bytes. That repeated parse retains the accepted complete identity-schema behavior and helper identity. C's parsed object remains available for the existing five-field shared projection check. No external pin, public API argument, accepted helper, or proposal schema is repinned or redesigned.

## Ordering and truthful progress

The public operation keeps its existing overall order:

1. Verify both external byte pins.
2. Authenticate and initialize the installed AP5/AP4 helpers through their existing private loading contexts.
3. Parse and validate the complete C and I finite-value graphs.
4. Apply the unchanged complete I schema, shared C/I projection, and fixed AP1 sibling checks.
5. Attempt one AP5 identity observation with original I bytes and pin.
6. Attempt one AP4 configuration observation with original C bytes and pin.
7. Compare the retained observation fields through the existing composition checks.

`finiteJSONProposalsValidated` reports completed checks, not parsing attempts:

| Failure point | Recorded completed roles |
|---|---|
| C parse or finite-value failure | `[]` |
| I parse or finite-value failure after valid C | `["closure"]` |
| Later schema, relation, stage, or comparison failure after both finite checks | `["closure", "identity"]` |

For early numeric rejection, observer attempt/return/completion arrays and comparison arrays remain empty, both child observations remain absent, and observer-related network/candidate capability flags remain false. Helper registrations and import/process state are restored by the existing cleanup machinery. The early gate does not claim that no trusted helper code ran: authenticated helper initialization occurs before `_relation`.

The rejected non-finite value is not copied into a report. New finite-value failures name their proposal role; inherited parser failure reasons stay unchanged. The remaining report retains the original verified pins, completed finite roles, cleanup, and closed authority. Existing detached-report semantics remain unchanged.

## Preserve intentional deferred closure validation

Finiteness does not establish the closure schema, correct catalog pins, publication qualification, or executable closure. A finite but invalid C-only field can pass the new finite traversal and unchanged shared relation, complete the AP5 stage, and then be rejected by real AP4/AP2 before candidate initialization or configuration consumption. Such a result must retain the completed identity observation and configuration attempt, without inventing configuration completion or final comparison.

The established observation comparison scope also remains unchanged: AP5's final runner observation projected to the twelve common fields and its complete final location map are compared with the observations AP4 captured before candidate module initialization. AP4 returns those frozen observations after its consumers. This correction adds no second AP5 call, post-consumer checkout recheck, simultaneous snapshot, continuous custody, or future runtime binding.

## Regression and integration requirements

Keep the original twenty AP6 unit method bodies and fixture prefix unchanged, and append three methods:

| New method | Required evidence |
|---|---|
| 21: named non-finite constants | C and I fail before either public observer; six role/constant subcases preserve the inherited parse path. |
| 22: conversion results | Both signs and closure-only/nested dictionary/list positions fail at the new early boundary; eight subcases use public-observer fail-on-call guards. |
| 23: finite C-only defects | Five finite schema/catalog cases complete an explicit AP5 double and then fail in real AP4 before candidate initialization; original C/I bytes and pins remain exact. |

All new negative cases execute the corrected AP6 implementation only. No predecessor counterexample is executed. The finite controls cover a schema float/type mismatch, a large integer, finite underflow, an incorrect finite catalog pin, and nested finite catalog data. Numeric negatives establish zero observer-stage calls; the explicit AP5 double in finite controls establishes ordering without claiming real five-identity integration coverage.

The combined source-host gate retains 210 methods from R5/AP1 R2/AP2/AP3/AP4/AP5 and adds all 23 AP6 unit methods, for an expected 233 methods in seven suites. The required real integration remains **NotRun** on that host because the three pinned sibling checkouts are unavailable there. The exact-source CI gate must execute the same seven suites plus the unchanged one-method required integration, for an expected 234 methods in eight suites. These expected totals are not a pass claim; the separate Primary evidence packet records actual source/host/CI inventories, footer counts, logs, exit statuses, and exact commit/tree correspondence.

The retained integration uses actual fixed AP1 sibling sources, real AP5/AP4 public observers, real scans, and ten temporary bare-ref reads. Its sole behavioral adaptation is private routing of AP5 remote transport to file remotes. It does not qualify production HTTPS, current production live refs, physical Mac inputs, or Local execution. The workflow change updates only the AP6 unit footer count and unit receipt count from 20 to 23. Fixed sibling checkout pins, required integration, and other workflow steps remain unchanged.

## Source publication and preservation

The intended source delta from independent-review HEAD is exactly four paths:

- `Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py`
- `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py`
- `.github/workflows/r03-b2-d5b-local-admission-source-host.yml`
- This R2 design document.

All seventeen accepted Python/configuration files retain their previous Git blobs and embedded helper pins. Additionally preserve the original integration at blob `0119bb0bd4d471f456fd400a3f46abdf78d69810` and original AP6 design at blob `6de97f0da257cd7433eb550221137037e1b83513`. Only two changed Python files require new source-delta AST checks; the retained integration is separately inspected and executed in required CI.

Publish through the GitHub Connector with a single parent and checked expected branch HEAD. Bind actual CI to the corrected source commit and tree, then publish a separate documentation/evidence-only child. That containing documentation commit is not the CI-tested source. Preserve complete baseline canonical document contents as historical suffixes, and leave both Local-owned records unchanged. The later packet must include all four repository/branch/commit tuples and distinguish historical Mac paths from verified physical checkouts.

## Acceptance boundary and stop condition

Primary may report **ImplementedAndVerified_PendingIndependentAdjudication** only after the required source-host and exact-source CI gates pass. It may not independently close D5B-AP6-IR-01 or replace the predecessor ReturnRequired verdict. The corrected source's independent verdict remains **Pending**, awaiting **PassIdentityConfigurationCompositionSourceOnly** or **ReturnRequired** for the exact corrected source.

Preserve R5, AP1 R2, AP2, AP3, AP4, and AP5's existing accepted source-only scopes, including `D5B-AP1-IR-01=ClosedInCorrectedSource`. Production `APPROVED_EXECUTION_ENVELOPE_BLOB=None` and `APPROVED_LOCAL_HANDOFF_BLOB=None` remain unchanged. `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; Local validation/execution remain `NotAuthorized`. `R03Accepted`, `H2Passed`, and `ReadyForHumanReviewGate` remain false. Q, approval repinning, production activation, native/Unity/Player operations, evidence promotion, and later milestones remain closed. Real environment work remains `NotRun`; all eighteen real Player cells remain `NoCoverage`, with zero passed.

Stop after corrected-source verification, documentation publication, and final remote readback. The next agent performs independent AP6 source re-review; this packet opens no Local or Mac execution request.
