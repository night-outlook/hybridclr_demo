# R03 evidence for H2

12 Dec 2026 · PI working record · H2 pending

[Progress](../PROGRESS.md) · [Completion criteria](R03-remaining-completion.md) · [Earlier results](R03-local-validation-decision.md)

## Scope

The owner deferred structural layout expansion to X02 and limited performance conclusions to observations. Historical results can inform the regression plan. Missing historical process evidence stays unknown. No private data, D5B/P01 adoption or H2 approval follows from ordinary local diagnostics.

| Area | Existing evidence and disposition | Remaining decision or test |
|---|---|---|
| RC1 layout | Earlier H and S checks cover conservative admission. Structural expansion is deferred. | Compare Editor and native admission before publication. Check one-time layout proof, unknowns, existing use, primitive append, incompatible fields, inheritance, interfaces, embedded values and interop. |
| RC2 Unity ABI | Historical resource pairings and script identity checks are available. H M01 has no coverage. | Check actual GUIDs and affected bundle selection, P01–P05 old and rebuilt resources, aliases, lifecycle, rejection and restored settings. |
| RC3 terminal calls | Fresh bounded results below. | Keep general diagnostics distinct from VM-wide coherence and engine owner exit distinct from complete shutdown. Verify interrupted recovery separately. |
| RC3 identity | Historical tests are inputs to review. | Check logical method signatures without token or slot dependence, constructed types, constraints, byref and modifiers, delegates, virtual and interface calls, reflection, stack traces and old handles. |
| RC4 generation | Earlier G03–G06 and S graph cases await impact review. | Reconcile real DLL references and manifests with fixed-install roots, reverse safety closure, target order, reversed edges, cycles, restored baseline and ordinary hot update consumers. |
| RC5 regression | Prior performance observations include four failed warm certificates, R02 CPU and H1 memory risks. | Map changes to M00–M07 and rerun affected startup, capacity, allocation, guards, visibility, rejection and probe-off paths. |
| RC6 review | Independent Review supplied the checklist in task `fda16a0f-0322-4bde-b004-01566944d3b1`. | Freeze sources and review scope, implementation, counterexamples, original evidence, rollback and both High findings. Human review follows only after readiness. |

## Fresh controls

The non-demo pins are hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de` and il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. Use the exact demo pin for each phase.

Unity 2022.3.62f2 generated Debug ON and Release OFF inputs at demo `be3de20fe0e7b3360f3bd4ae544aaeeb2139eef7` in LV task `9c79b11a-c768-41ff-a425-0127ab14820f`. Each Editor exited zero with one warning. Each collector captured 286 native actions. LV then used demo `524fcc8a08c0a352e72c154e135340114fd3f026` for [supervised builds](../../../../Tools/AssemblyShadow/R03IR/supervised_build.py) in `c1bf1d40-742c-4636-acf5-74a95868fc0d` and [Player runs](../../../../Tools/AssemblyShadow/R03IR/release_player.py) in `e9a15ac8-8bfe-41a4-86c9-2a02b8650cb7`.

Each new package used two fresh PCH files and 283 fresh objects. All 289 actions exited zero. Each linker trace identified 47 libraries and SDK stubs. The trace listed 288 archive members. The object table in each final map listed four. The supervisor checked the inventory and modes of all 22 packaged files and verified signatures. The generation app supplied DefaultPreferences.plist after Unity removed the staged copy. Source hashes bracket the compile batch. Dependency lists were checked per action. This cannot attest every original Unity read or continuous process identity.

| Control | Supervised receipt SHA-256 | Diagnostic SHA-256 | Outcome |
|---|---|---|---|
| Debug ON baseline-owner | `4233c4bbbb41ae28dca84ce28896af0c63f761bfe6dd0f3648d1c8adf876c789` | `e301e751cb52eb2cd0fdf496fa97490d6026eb7fafa6a7c2172a7be1b550fa39` | PID 5627, failure 21, rejected reflection, delegate and AOT attempts and unchanged counters. |
| Release OFF | `7ab00e0bc55cdd2f5197f6cb83c837dcd74d0943be9400c2162673816dcb6bf3` | `1dd885d8809a290a114273cc1db760e435c5af387c6a713614607bf4962b48ef` | PID 5752, disabled state, ordinary canary 1 to 2, no terminal attempts. |

## Release and initializer controls

LV tasks `46695a38-8c6b-4c6f-a5c6-13f099affdd9`, `25acd780-4fa9-4e1a-8166-63a1ffc67bac` and `74162f23-1381-4b3c-b24d-15611728688e` cover the following observations. IR independently reconciled six controls in `22d9547c-43a7-483c-b8b7-d3211d42f6fb` at demo `32fa8e11b`. Resolve task IDs under the sibling .assembly-shadow-coordination/RESULTS directory. Each receipt records the full analysis tuple and paths under .assembly-shadow-outputs.

| Supervised package | Build and observation pins | Result |
|---|---|---|
| Release ON `7ed6c15be4104c1869281ffd977f80e192ceb9c9b0639aae66be5e34a732e365` | Generation a618f010c, supervised 6560a4ef6, observation 1613864ef | Baseline owner and type resolution preserved failures 21 and 13. Reflection, delegate and AOT calls were denied. The engine reported 11 events in 103 ms and exited normally. Engine status remains ObservedNotAccepted. |
| Variant `1439174ba6bcd50a2f521e424b7cc16ff765b0f39e05a4c15e1ea64196f59900` | Generation 6560a4ef6, supervised and observed 1613864ef | Initializer control committed in state 6. Failure 19 left the field at 3. Physical captured generic failure 15 left its counter at 1. B1 agreed with V1 at the recorded scope. |

IR verified both 22-file bundles, 1,168 records per package, six process samples and the focused verdicts. V1 does not authenticate the producer request digest. Reflection and delegate coverage for the variants, interrupted recovery, complete execution diagnostics and whole-VM claims remain separate obligations.

## Focused regression history

C01 and O01 passed their ordinary baseline checks. C02 PID 10081 reached state 8, then repeatedly denied managed calls. At 180 seconds the supervisor killed and reaped the group. No raw observation survived. This run cannot establish rejection code 16. Later Release, Debug and producer controls stopped. Preserve this failed run even if a replacement passes.

The isolated reporter opens the result before Validate or the old-method test and records native state afterward. Diagnostic process exit gives no evidence of application shutdown, finalization, end timestamps or final memory. C06 retains normal managed handling. The first staging attempt and graph parser failed on escaped delimiters in task `6ac3bcc2-b0e3-47c1-a3c0-1533a7e5b39b`. Commit `2ed3e0416` corrected both and passed 257 tests. To roll back, stop dispatching focused profiles and retain the ordinary and failed outputs for comparison. No production guard was changed.

## Resource and graph scope

The S audit checks the 755 archived Editor results including the script GUID fixture, 14 resource records and 25 PE reference joins, settings restoration and recorded P04/P05 rejections. The restored reference snapshot is a comparison input. It cannot recover an absent original install manifest. H M01 retains NoCoverage. Recheck affected ON/OFF resource behavior against the current runtime before closure.

The storage review retired only byte-identical temporary copies from the Debug, OFF and variant generation trees. Each retirement has a retired-temp-duplicates.json inventory. Retain unique generation, signing, process and failure records. Apply the space plan before each new allocation.
