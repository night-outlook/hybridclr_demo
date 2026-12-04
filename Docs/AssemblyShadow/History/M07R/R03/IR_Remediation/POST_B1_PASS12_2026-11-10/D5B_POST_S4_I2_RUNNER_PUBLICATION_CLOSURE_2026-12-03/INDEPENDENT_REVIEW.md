# Post-S4 increment 2 independent source review

**PassPostS4RunnerPublicationAndClosureSourceOnly.** No material defect was identified in the implemented M06–M09 checkpoint on tested source `d1681ad97019848714dc0c3e2e23ec7643a63589`, tree `6c20da6db2ed320118ae264a384652f03f83bb56`. The independent review accepts increment 2 at source scope. The V3 entries remain closed: they invoke the configuration and denial path but cannot create a receipt or grant execution authority.

Reviewed December 3, 2026, America/Los_Angeles. Evidence head: `c53614899beb15f358cb3480c6f9efb3af03dafa`. This review uses committed source and existing issued evidence. Reviewer work consisted of source inspection and independent arithmetic over original JSON, Git objects and transcript bytes. Reviewer project execution, project tests, CI dispatch and Local/Unity operations were zero. Detailed pins, method inventories, map digests, source anchors and reconciliation results are in [INDEPENDENT_EVIDENCE.json](INDEPENDENT_EVIDENCE.json).

## 1. Exact reviewed state

The Connector readbacks matched all four handoff heads on `codex/assembly-shadow-r01b-h1`:

| Repository | Head at review entry | Recorded Mac checkout |
|---|---|---|
| night-outlook/hybridclr_demo | `c53614899beb15f358cb3480c6f9efb3af03dafa` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` |
| night-outlook/hybridclr | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` |
| night-outlook/hybridclr_unity | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` |
| night-outlook/il2cpp_plus | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` |

The physical paths remain unverified. The four previously published Connector smoke refs were read back at their documented commits; their identities and cleanup limit are recorded in the machine evidence. No new smoke branch was needed for this review.

The published single-parent chain is accepted I1 review `b87e9d60286bcd851cdf3924800faa4677d2b277` → initial I2 implementation `08a57e2ee62a32c849c36352b40b6333ed206416` → tested source `d1681ad97019848714dc0c3e2e23ec7643a63589` → evidence child `c53614899beb15f358cb3480c6f9efb3af03dafa`. The [I1-to-tested-source comparison](https://github.com/night-outlook/hybridclr_demo/compare/b87e9d60286bcd851cdf3924800faa4677d2b277...d1681ad97019848714dc0c3e2e23ec7643a63589) contains ten additions: nine Python files and the source-host workflow. The follow-up from the initial implementation changes the workflow, composition and integration suite to validate the complete returned runner trace. The [tested-source-to-evidence comparison](https://github.com/night-outlook/hybridclr_demo/compare/d1681ad97019848714dc0c3e2e23ec7643a63589...c53614899beb15f358cb3480c6f9efb3af03dafa) contains fourteen documentation paths only.

All 68 source-host inputs match independently calculated byte lengths, Git blobs and SHA-256 values. Retained V1/V2 writers, custody helper, semantic plan/adapter/compiler/profile inputs, the accepted I1 contract, its tests and golden fixture retain their recorded identities. The three retained approval literals and the V3 source approval literal remain `None`. `LOCAL_VALIDATION.md` and `RETURN_TO_WEB.md` were unchanged across the accepted I1 review, tested source and evidence child before this independent disposition.

## 2. M06 — publication and original records

The [publication verifier](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_publication_v3.py) authenticates original E against both external pins, checks the fixed source roster and exact semantic envelope, and binds attached source and runner refs to their supplied commits. H must have the declared tree. A must have H as its sole parent. E must be absent from H. The A envelope and writer must be ordinary `100644` blobs with exact expected bytes.

The writer transformation replaces one complete `APPROVED_EXECUTABLE_ENVELOPE_BLOB = None` line with E's Git blob identity. The source writer must first match the reviewed original blob. The recursive tree comparison checks every ancestor of the two permitted leaves, preserving all other entries and modes, including empty trees. A third path, mode-only third change, second parent, second writer edit or preexisting E therefore fails the publication contract before candidate import. The [eight publication methods](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_executable_publication_v3.py) cover these cases and the pinned-original, location and ref contradictions.

Independent Git-format arithmetic rebuilt all seven H trees from twenty committed source blobs plus the explicit sentinel containing `unselected` followed by one newline, then rebuilt all three A trees and raw commits. Every derived change matches [GIT_REPLAY.json](GIT_REPLAY.json):

| Fixture object | Reconstructed commit | Reconstructed root tree |
|---|---|---|
| H | `22f134c2605b76f0cba244f48d6559b23b48fab6` | `a4c2dcc294a51bb0d473fb4b44cd76b803a4b236` |
| Stable A | `1c9a13d21a9da62e5386df16557f687d1f5afe2d` | `df2101b88300b92645aa1803e09a099cb5cac497` |
| Changed A | `8c4afe4da6691861462934d2b6999ccbecdb98a3` | `dcabeee5a1e1dfbfa4d32452030ce5e08ac65df0` |
| Truncated A | `d10c2f247865f821dd6dd7d055b88196d7968064` | `76889dcb5bbe6ada1e4d0ba16a980295a61dc94a` |

These are disposable fixture identities. Each A differs from H in exactly E and the transformed writer. The branch's tested source and evidence identities are recorded separately above.

All nine E/C/I originals were rehashed directly from their archived UTF-8 strings, including the final newline. Each case contains E of 3,907 bytes, C of 9,495 bytes and I of 2,254 bytes. Their Git/SHA-256 pairs agree with the supplied external pins, composition's recorded pins and the Git replay. The joins between original sources, H, A, writer, semantics, locations, E and both descriptors all agree. E has no forward dependency on A. C and I bind the completed A.

C is explicitly `R03D5BClosedRunnerClosureV3`, with `controller: null` and the trusted bootstrap as its sole authority-callable role. It accurately describes this closed checkpoint. A later controller/client requires a complete executable-authority descriptor, rebuilt identity descriptor and fresh evidence.

## 3. M07 — actual entry, import and configuration checks

The [closure observer](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_closure_v3.py) captures and verifies every code and data original before initialization. Its independently invocable worker protocol repeats byte validation. The A writer is checked by reversing the unique permitted literal change and matching both H writer hashes. Each entry runs in a fresh isolated interpreter with private module names; captured source bytes select the code. The trace verifies function namespace, actual code object and source filename, and requires the compiler and profile consumer to receive the original byte objects.

The CLI's recorded call sequence is `entry.main`, `writer.seal`, `writer.read_bound_plan`, `compiler.compile_plan_contract`, `preflight.checked_profile`, `boundary.deny_admission`. Direct sealing has the same sequence after omitting `entry.main`. Both expected import sets include the late denial boundary. The original plan and adapter independently reconcile with the returned compiler report; the profile equals its original JSON. Complete returned objects produce these canonical SHA-256 values:

| Object | Independently matched SHA-256 |
|---|---|
| Compiler report | `03e47a8b09a182a0165953646d381f99328dad08bdafddb25c31b1df7121c2a3` |
| Profile value | `f994531abad662bd701aa4077b48955ec4d16a04e460f1cf9bdef17bb0930ffa` |
| Operation | `af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be` |

The normalized policy and operation also match original E. Both stable and changed receipts retain identical complete configuration from each actual entry, bound to their own E.

All nine qualification-helper rows and all nine runtime rows in each C match actual committed bytes or the single derived A writer. The executed repository-module graph accounts for nine unique trusted host modules and five additional runner modules. AP5 loads AP2, which loads AP1; publication loads AP1 and the accepted immutable contract. The broader retained S3/S4 configuration loaders are not called by this path. Python, its standard library and system Git remain trusted prerequisites, explicitly bounded by `trustedProcessRequired=true` and `standardLibraryIdentityVerified=false`.

The [runner regression source](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_closure_v3.py) covers alternate ambient imports, all eight altered runtime inputs, source-writer substitution, omitted lazy dependencies, changed bootstrap identity, wrong callable origin, independently invoked worker protocol and unbound public entries. The caller-side [composition validation](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_identity_configuration_v3.py) checks complete typed keys, exact calls/imports, entry status, supplied substitutes, E binding, full configuration digests and every denial field before it records runner completion. The [integration suite](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_executable_identity_configuration_v3.py) also covers fifteen changed returned-report forms.

## 4. M08 — five identities and accurate completion stages

For every case, the independently reconstructed AP5 proposal matches I's five checkouts and locations, E/C locations, the fixed source ref and closed authorization. Git API commit/tree readbacks independently confirm the three sibling trees and parents. Rebuilding every listed sibling tree, file/entry/byte totals and stage-zero index projections gives the exact values in the retained validator and recorded observations. H/A totals and index projections independently reconstruct from their original bytes; selected runner originals total 76,926 bytes.

The stable receipt has four complete matching passes: initial-before, initial-after, post-before and post-after. All three maps—checkout, location and remote—match completely across the four passes. Each pass contains five checkout/remote roles, thirteen distinct recorded location identities and fifteen distinct administrative-directory identities. Every reported ref response digest and byte length reconstructs from its exact commit/ref row, and all twenty private-file query records match in order. These repeated sequential observations retain their recorded physical-custody limits.

| Published case | Stages attempted | Stages completed | Disposition | Private ref responses |
|---|---|---|---|---:|
| [STABLE](STABLE.json) | originals → publication → descriptors → initialIdentity → runner → postIdentity → compare | All seven | `ClosedRunnerObservedAcrossFiveIdentities_NoExecutionAuthority` | 20 |
| [CHANGED](CHANGED.json) | Through postIdentity | Through runner; five completed | Reject at postIdentity | 10 |
| [TRUNCATED](TRUNCATED.json) | Through runner | Through initialIdentity; four completed | Reject at runner | 10 |

CHANGED appends one newline to the plan after the genuine observer returns. The independent before/after hashes match the committed plan and that exact change. The first post-identity local pass observes the four source checkouts, then rejects the runner with `Tracked working bytes differ from A: Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_plan_v1.json`. No post local pass completes, no post remote query is attempted, and compare is unattempted. Completed runner/configuration evidence is retained.

TRUNCATED also records that the genuine observer entered and returned. The fixture preserves the inventory and removes only the returned direct call `boundary.deny_admission`. The caller rejects with `Unexpected list length` before recording runner completion. Only publication and initial identity observations remain; post-identity is unattempted. The complete return validation added in T therefore has both typed-report regression coverage and a genuine five-checkout integration control.

The transport labels are accurate: AP5 requested HTTPS, while the committed integration routing uses real system Git against private file remotes. Production HTTPS was not exercised. The inert Unity fixture was not executed. Fixture assertions require the candidate evidence namespace to remain empty.

## 5. M09 — refusal remains closed

Both entry traces terminate with `DryAdmissionDenied`, CLI exit 1 and direct-call status null. All `canDispatch`, `canWrite` and `outputCreated` values are false. The complete missing-obligation list is `ExternallyPinnedQ`, `AuthenticatedUserDecision`, `IndependentExecutableReview`, `PhysicalCustody` and `LiveControllerSession`.

The matching E literal, the genuine AP5 success report, a real retained V2 receipt directory and a prebuilt V2 configuration report are exercised as insufficient substitutes. Both V3 entries still deny. The retained V2 receipt bytes remain unchanged. Unbound CLI and direct sealer return `TrustedBootstrapRequired` before configuration; the public worker refuses altered boundary bytes before initializing that module. The V3 writer and boundary contain no production receipt-creation or authorized-dispatch path. [Writer](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v3.py) · [Entry](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/run_d5_local_v3.py) · [Denial boundary](https://github.com/night-outlook/hybridclr_demo/blob/d1681ad97019848714dc0c3e2e23ec7643a63589/Tools/AssemblyShadow/R03IR/D5Local/d5b_closed_authority_v3.py)

## 6. Existing host and CI evidence

All eight archive-file byte lengths and Git/SHA-256 pairs independently match the published files. The three CI archives match independently fetched issued job logs byte for byte, including the UTF-8 BOM. The final workflow/run/job heads are T, with successful relevant steps and no skipped methods. Method names and suite counts reconcile against committed source and the published method inventory.

| Evidence | Successful methods | Suite counts |
|---|---:|---|
| [Primary host](HOST_TESTS.log) | 83 | 65, 8, 7, 3 |
| [I2 CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485518/job/144222206015) | 86 | 65, 8, 7, 6 |
| [S4 CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485686/job/144222207656) | 253 | 39, 51, 80, 11, 13, 13, 18, 14, 10, 2, 2 |
| [Retained CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485399/job/144222206378) | 315 | 94, 22, 25, 20, 18, 31, 23, 40, 39, 1, 2 |

The three final scoped jobs record **654 successful method executions across 615 distinct class/method pairs**. The exact overlap is the 39-method S4/retained contract suite. The 83-method host subset selects the three `DescriptorInputs` methods; CI adds the three sibling-backed `FiveCheckoutIntegration` methods. CI's 86 includes the 65 retained I1 methods and 21 increment-2 methods. The 1,145 I1 null-substitution paths are subtests within one method and are not added to these method totals.

The earlier [84-method I2 run](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097027331/job/144220606938) belongs to U. T adds the typed returned-report method and the truncated-return integration method. Final acceptance uses T's 86-method record.

Ancillary CI remains separately qualified. The Primary snapshot at 2026-12-03 11:38:18 UTC recorded [B1](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485333) as queued. Current API readback records workflow `failure`, Ubuntu job `success`, and macOS job `cancelled` at 11:51:02 UTC with no runner name or steps. The cancellation cause is unverified. The four other ancillary workflows remain cancelled with failed Ubuntu and cancelled macOS jobs. Their visible error headings, 463-tests/25-errors summaries and missing-input/import diagnostics match the accepted-I1 baseline; K-sourcecheck and L expose only partial error-heading lists. This source verdict does not label all CI green or promote cancelled work to execution coverage.

## 7. Recorded disposition and continuation

The implemented M06–M09 portions satisfy the increment-2 source exit. No material return is required; `RETURN_TO_WEB.md` retains its original blob. The final disposition is appended in [LOCAL_VALIDATION.md](../../../../../../Handoff/LOCAL_VALIDATION.md#post-s4-increment-2-independent-source-verdict), with current pointers in README and CURRENT_STATUS. Primary-owned WEB_TO_LOCAL remains preserved.

`WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; `D5BLocalExecution` and `D5LocalValidation` remain `NotAuthorized`. Physical Mac paths, physical custody, production HTTPS, standard-library identity and approval-ref governance remain unqualified. Native, Unity and Player validation remain `NotRun`; all 18 real Player cells retain `NoCoverage`. Production publication, grant, claim, writer dispatch and product-output counts are zero. `R03Accepted`, `H2Passed` and `ReadyForHumanReviewGate` remain false.

Increment 2 is accepted at source scope. Increment 3 can begin after a separate user instruction to Primary Implementation. That continuation advances implementation while Local execution stays closed.
