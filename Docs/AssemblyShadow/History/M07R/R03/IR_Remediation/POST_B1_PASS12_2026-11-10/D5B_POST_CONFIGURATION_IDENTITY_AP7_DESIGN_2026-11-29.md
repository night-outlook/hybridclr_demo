# R03 D5-B AP7 — post-configuration five-identity observation

Date: 2026-11-29 (America/Los_Angeles)  
Owner: Primary Implementation  
Status: source implementation proposal; independent AP7 review Pending

## 1. Starting point and bounded objective

Baseline is `night-outlook/hybridclr_demo`, branch `codex/assembly-shadow-r01b-h1`, commit `d0bbfcb5b8cd09fc3721e836d2b7cd423484f4e3`, tree `d6823ebe995eb04af5ff2ae673ac8a0c9a7b1fac`. This publication accepts corrected AP6 source `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3` as `PassIdentityConfigurationCompositionSourceOnly`. `D5B-AP6-IR-01` is `ClosedInCorrectedSource`; the original AP6 `ReturnRequired` finding/evidence and all earlier decisions remain intact.

AP1 leaves a runtime identity recheck requirement. AP6 compares AP5's final identity observation with AP4's AP2 snapshot made before candidate initialization. AP6 executes the two configuration consumers but does not recheck identities after they return. AP7 advances this specific requirement through fresh accepted AP6 followed by fresh accepted AP5 and complete observation comparisons. It introduces no plan/adapter authority format, admission, Q or runtime execution.

| Fixed sibling repository | Exact commit |
|---|---|
| `night-outlook/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` |
| `night-outlook/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` |
| `night-outlook/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` |

All use the feature branch above. Fresh pinned AP6 enforces the fixed-sibling policy against original proposals. AP7 binds child identities to AP6's matched projection without duplicating or relaxing that policy.

## 2. Additive source boundary

New files under `Tools/AssemblyShadow/R03IR/D5Local` are `d5b_post_configuration_identity.py`, `test_d5b_post_configuration_identity.py`, and `integration_d5b_post_configuration_identity.py`. This design and two required AP7 steps in the existing workflow complete the five-path source delta. Retained workflow steps, including required AP6 integration, remain required. All 20 accepted source/configuration/test files and both AP6 designs remain byte-identical.

| Helper role | File | Exact Git blob |
|---|---|---|
| `composition` | `d5b_identity_configuration.py` | `6965ba4a09c13a87efcaba7268e6bc636db2fca4` |
| `postIdentity` | `d5b_five_identity.py` | `ab4e9cbf796d4ab91602a14a9294d3773e75879c` |

Accepted transitive helper pins remain unchanged. Canonical documentation/evidence are a separate child after exact-source CI. Local-owned records remain unchanged.

## 3. Public contract and call order

```python
observe_post_configuration_identity(
    closure_raw, expected_closure_blob, identity_raw, expected_identity_blob
)
```

Inputs must be immutable `bytes`, each bounded by 1 MiB and matching its external Git blob pin. Both pins are checked before helper initialization. The CLI exposes the same four file/pin arguments as AP6, with no caller report, transport, context, stage selector, skip switch or execution mode.

Trusted POSIX Python `-I -S -B` is required. Helper reads require canonical parents, no-follow access, and single-link non-executable regular files. Captured bytes authenticate before private module initialization. Both direct helpers must authenticate and initialize before any observer stage. Fresh registrations are cleaned in `finally`; registry replacement rejects without deleting the foreign replacement or claiming cleanup. Real `sys.path` identity/content and three ambient candidate cache slots are checked on success and failure.

Order: verify both pins; load AP6/AP5; call AP6 once with all original inputs; validate AP6 and embedded AP5/AP4; call fresh AP5 once with original identity bytes/pin; validate it; compare all six maps; finish cleanup/process checks; return success. A copied earlier report cannot replace the fresh post-configuration call.

## 4. Six complete comparisons

The baseline for every comparison is AP6's embedded AP5 **after** map. Compare it to fresh post-AP5 **before** and **after** maps, in this exact order:

1. `checkoutObservations.before`
2. `checkoutObservations.after`
3. `locationObservations.before`
4. `locationObservations.after`
5. `remoteObservations.before`
6. `remoteObservations.after`

Scope: `AP6IdentityAfter_VersusPostConfigurationAP5BeforeAndAfter`.

Checkout/remote maps contain exactly the four source roles plus `runner`. Complete checkout records retain identity, HEAD/ref/tree/parents, origin, administration paths, `.git`/`objects`/`refs` device/inode identities, Git executable, config/index digests and worktree digest/counts. Remote records retain repository/ref/head, endpoint/transport, executable and response digest/byte count. No smaller runner projection is used.

Locations contain exactly thirteen records: `runnerRoot`, `workspace`, `evidenceParent`; six history roles (`originalS`, `b1EvidenceBase`, `b1Oneuse12`, `b1NativeHostRaw`, `b1B2HostRaw`, `b1Preflight`); four source roles. Each retains path/device/inode. Arbitrary evidence-parent children and prospective output absence are outside this observation.

Complete map/row field rosters are required. Recursive comparison checks exact types, key sets, ordered lists and scalars; Boolean/integer aliasing rejects. No normalization or ignored field hides differences.

## 5. Child validation and failure facts

AP7 owns fixed schema/kind/result/scope strings and closed-authority values. Every required field must exist, including nullable envelope identity. Successful AP6 requires original pins, finite-input/relation/stage/comparison completion, the five-field matched projection, successful embedded AP5 and AP4 with both consumers completed. Both AP5 reports bind proposal pin/sourcePins/runner to original inputs and that projection. AP5 success requires complete local/remote passes, ten attempted role records for each, exact AP2/AP1 pins, success flags and cleanup/process checks.

Successful AP6's three capability facts, AP5's network possibility, and AP4's two candidate capability facts must be true. Every child keeps output creation, Unity/Player execution, candidate entry points and admission preview false; AP6/AP5 keep Q authorization false. Child fields/scopes are retained unchanged.

Accepted AP5 rejection reports lack success-only proposal/source/runner/helper metadata. A separate validator checks rejection header, closed authority and typed capability/process facts; the detached rejection and its validation progress are retained. It still rejects the outer call.

Normal return records `stageCallsReturned`; validated success alone records `stageCallsCompleted`. Comparison completion follows equality. Malformed, inaccessible or unserializable reports remain uncompleted. Only validated success/rejection capability facts are trusted; attempted stages without valid reports conservatively remain possible. Network possibility combines both stages; candidate-code possibility derives from composition. Later failures preserve earlier completed activity.

`sequentialPostConfigurationIdentityVerified` means final success. Three granular fields—`checkoutRecheckedAfterConfigurationConsumers`, `AP5AdministrativeRootsReobservedAfterConfigurationConsumers`, `postConfigurationLiveRefsObserved`—mean post AP5 validated, even when later comparison/cleanup rejects. Scope: `ValidatedPostAP5EvenIfLaterCrossComparisonRejects`. `postConfigurationObservationsMatched` requires six comparisons. Canonical finite JSON backs immutable observations/errors; each `.report` returns a detached value. Results are `PostConfigurationIdentitiesObserved_NoExecutionAuthority` and `PostConfigurationIdentitiesRejected_NoExecutionAuthority`.

## 6. Preserved limits

Repeated sequential observations do not establish an atomic snapshot, exclusive/continuous custody, frozen refs, exclusion of change-and-restoration, current identity during configuration, or identity remaining current after return. New AP7 flags do not rewrite AP6's false flags or promote AP4's pre-initialization artifact snapshot.

Three administrative directory identities per checkout are not complete Git administrative or raw index-byte custody. Declared location identity is not directory-content/output-absence verification. Private imports are not a Python sandbox or standard-library qualification. Captured configuration consumption does not bind future reads or establish admission semantics.

Historical Mac paths `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/{repository}` are physically Unverified here. No current package/native/build output is qualified. Unity/native/Player work remains NotRun; all 18 real Player cells remain NoCoverage.

There is no approved envelope; executable admission is independently Pending; explicit Local approval is NotAuthorized; WEB_TO_LOCAL remains CLOSED_NO_LOCAL_EXECUTION; D5-B/D5 Local execution remains NotAuthorized. R03/H2/Human Review Gate/native/Player authorization stays false. Q, candidate entry points and admission preview are not invoked. Production approval constants are unchanged.

## 7. Verification split

Primary performs focused AP7 units, retained source-host suites, static AST/JSON/YAML/Bash checks, preservation hashes, wrapper denial and absent-envelope checks. Method counts/identities come from source and actual verbose logs.

AP7 units explicitly double AP6's public composition result. Embedded and post AP5 observations use fresh actual AP5 modules, physical temporary checkouts and real file-backed Git ref subprocesses. This tests orchestration, report validation, comparisons and persistent interval regressions. It does not prove fixed-sibling actual AP6/AP4 composition.

Required CI separately executes exactly two AP7 integration methods using actual accepted AP6/AP4, both actual AP5 stages, and three full pinned sibling checkout inputs via mandatory AP7_PINNED_SIBLINGS. Missing inputs fail rather than skip. Retained AP6 integration stays required.

- Stable case: actual APIs and both configuration consumers complete; twenty real file-backed ref reads (ten per AP5 stage); six comparisons pass. Only private AP5 transport routes to temporary remotes.
- Mutation case: a test-only wrapper calls real AP4 consumption, confirms both consumers completed, then appends one byte to the actual runner plan. AP6 retains correct scoped success. Fresh AP5 rejects persistent tracked-byte drift during local-before, before post-stage ref reads. Receipt retains ten earlier reads, both consumers, actual call order and partial/capability facts.

No public observer/report or candidate consumer is doubled in integration. Read-only profiling records actual API/consumer order and original inputs. Distinct receipts record cases, pins, Git identity and closed authority. File transport tests orchestration/parsing; production HTTPS reachability remains unqualified. Pinned-source integrations are NotRun on this host without exact checkout inputs; their evidence comes from exact-source CI. Independent review is inert source/hash/log assessment, without execution of reviewed or predecessor code.

## 8. Publication and next owner

Publish the five source/design/workflow paths as exact source T. Required CI must name T, repository/branch/workflow, successful job/steps, exact suite identities/counts and three integration receipts (retained AP6 plus two AP7). Preserve raw logs/digests.

Publish a separate documentation/evidence-only child M: report, review request, machine evidence, raw host/CI logs, and README/CURRENT_STATUS/WEB_TO_LOCAL prefixes. Preserve complete canonical suffixes and Local-owned records. M cannot self-attest its SHA. Subsequent readback resolves M, sole parent T, exact eight-path documentation delta/blobs, protected source/design bytes, canonical suffixes and all four feature refs. M is not the CI-tested source.

Rollback uses a new scoped commit removing the three AP7 files/design, restoring baseline workflow, and explicitly updating canonical status. Never rewrite prior history or repin candidate approvals.

Next owner: independent AP7 source review. Expected disposition: PassPostConfigurationIdentityObservationSourceOnly or ReturnRequired, separately published with exact T/M identities/evidence. Primary stops there. Plan/adapter authority semantics, Q validation/custody/revocation, fresh Local qualification and explicit user Local approval remain separate later work.
