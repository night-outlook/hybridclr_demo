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

## Replacement focused controls

LV generated both profiles at 2ed3e0416 in task a248255f-89ee-4a82-9ed0-51e6368c6479. Each Editor invocation succeeded with one warning, three installation checkpoints and 286 observed actions. The independent graph command stopped at P03. R03CompletionBuild.cs requests all five candidates for P03 while only three semantic hashes changed. The host now records both comparisons. IR examined the generation and dispatch code in e10170af-814f-4ac5-ab4f-03537b7a7e07.

At 07c3a7cff LV task 686d4cf5-583b-4717-9401-43cdb8973fac produced two new supervised packages. Both had 289 successful actions, 1,168 records and 22 app files. PI rechecked both receipts, signatures and file inventories. Each link recorded 47 libraries or stubs, 288 traced members and four members in the final map. The same inherited preferences and batch observation limits apply.

| Role | supervised.json SHA-256 | matrix.json SHA-256 |
|---|---|---|
| Release | 7e3437d1287f79c78f21fdd088f0c3db04635fdd2390de0955c649725f8b62b1 | 494f0e30e7d444b64e629eb31f5bbdec97cadaa55587dbfc76c1933e2810fe90 |
| Debug | fffaf4cceb1dad477ff4c2ec98c067f2497d293a57eb917cc50791180bb3d0c7 | 08e1a324286317d63fe1105428655eeb2483f64cbff118e03fb3b0920d533177 |
| Producer controls on Release | Same Release package | 486b29aa511bf09de3a2ec842865fd5e507da48f92677504b3d1225b6d28b11b |

Player task 6c90fe05-5e82-41d6-9d08-0ce90690b984 used the original focused contracts. C02 PID 16245 emitted a complete native record. C02, C08, C09 and C10 preserved rejection 16 in state 8, including the short-buffer control and repeated full reads. C06 rejected the target cycle with 13 in state 3. C03 mapped a moved slot. C04 denied the old AOT method and retained failure 21. C05 exercised edge reversal. C07 admitted the primitive append. Debug repeated private-reference rejection, slot mapping and the old method guard. The diagnostic reporter exits directly on terminal observations. Do not infer shutdown or final memory from pre-operation fields. Four earlier contaminated performance certificates remain failed.

Recheck a completed row from Tools/AssemblyShadow/R03IR with python3 -B replay_focused.py MATRIX_ROOT MATRIX_SHA PACKAGE_ROOT PACKAGE_SHA candidate-release. Use candidate-debug for Debug and append --producer for the natural controls. Obtain roots from the named LV tasks. The checker rebinds existing files, launch arguments and live mapping samples, then replays the original raw verifier. It cannot reconstruct unsampled execution.

### Common guard review

At the pinned VM, Runtime.cpp resolves the physical method and calls RequireActiveMethod before class initialization in Runtime::Invoke. InvokeWithThrow checks again before the invoker. InterpreterModule.cpp checks interpreter entry and the delegate target. The codegen header checks virtual and interface dispatch including constructed calls. AssemblyShadow.cpp checks TerminalMethodDenied before owner lookup and again before allowing a successful result. AssemblyShadowTerminalExecution.h rejects states 8 and 9 and durable failures outside Disabled, with an exception only for the verified fixed diagnostic constructor in its construction scope.

These routes share the decision once entered. The variant witnesses do not show every caller reaching it. Runtime::Invoke also resolves a method before the first guard. Separate the live initializer and captured generic evidence from the baseline-owner and type-resolution reflection and delegate witnesses. LogicalMethodKeyV1 includes declaring type, staticness, arity, result and parameter shapes. RequireMethodCompatibility checks flags and constraints separately. The moved-slot observations do not establish constructed, interface, old-handle or stack behavior in general.

## Independent replay and host checks

At b9d55bc22 IR task 4b3e6b58-7a48-46af-ab5c-8918cc7cc38f replayed both packages and all 17 observations. C04 and D03 call the boolean AssertMethodIsActive guard. They do not execute the old body. The rejection detail names Node for C08 and C09, but the retained assembly rows contain only the module. Failure 19 includes a prewarmed reflected AOT canary with its counter unchanged at 1. The exception alone does not locate the denial.

LV 1413305c-0b72-45db-80bf-d7acfbfc9564 passed 10 of 11 host commands. The graph host reconciled 14 cases, including P03 with explicit roots. Native prerequisites passed 90 cases with no SDK translation units. R02 passed 35 tests and 70 revision tests. Transport passed 28 component tests. The observer mock failed to compile because it lacked the void type tag. No observer runtime result follows from this attempt. Interrupted diagnostic writes do not cover interrupted VM publication.

PI retired 5,030 additional byte-identical temporary files after IR replay. The pool fell from 12,056 to 11,540 MiB. Each focused generation retains its own inventory and the original copies remain available.

## Current Editor tests

LV 86b9930b-fb9c-432f-beaf-a2961f514840 used demo b469566b5 and il2cpp_plus e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44. Only the engine observer host fixture changed in il2cpp_plus. Its five sanitizer cases passed with mocked VM state and completion. Unity ran 755 of 755 EditMode cases with zero skips, including FrozenDemoResourcesUseActualScriptGuidsAndOnlyAffectedBundles. PI reran the exact catalog verifier on XML SHA-256 1e214af441cb84c33705b513225cf7ccb35564c54c7084cfd95ae80b29ae3303. Verification SHA-256 was 0fe957d0e93eacc9ab5f0cf0966affc19589c747310a54e2b83274b32f6eda37. This closes the current Editor fixture check only.

After independent package review, PI retired 28,220 files from five private Mono staging copies. Every file matched the retained Release copy by path, mode and SHA-256. Generation and supervised inventories had no references to these copies. The pool fell from 13,220 to 9,454 MiB. All five post-cleanup rechecks passed with 1,031 installed files per generation. See retired-mono-copies.json at each generation root.

## Production resource generation and replay

IR dad95cdc independently checked the 755-case Editor catalog and the host evidence. The R02 allocation failure covers a cache. It does not exercise publication rollback.

The local generation in LV bbab575a-7672-4cc1-8f88-df5f6fef507a used demo 79e00617088d44c1e715e53d3327a0cdf2afded8. Nine commands completed, including ON and OFF builds. Generation SHA-256 is 889b9de2444739e0cf9fc183cd6a35762a413af4e2caba0fe65076e416c83314. The output root is da2848f1-d730-46f1-83a7-ef02ad1163ad in the sibling .assembly-shadow-outputs pool. PI sampled each role after build, including ON before the OFF clean build replaced its Bee artifacts. Post-build sample SHA-256 is 86bb8eb395900d2f981fd55d2714e4ee67be6097fa3d9504e1fd38776d113ebb. Each sample covers 425 compiled objects, two PCH outputs and 27 package files. The samples lack action-time dependency lists. Remote authority was not checked.

Both original packages failed strict verification after the logged ScriptingAssemblies.json postprocessor update. Task b9e06c53-9489-4045-b211-6b5f60b92660 stopped before signing. Its preflight missed the resource path on stdout. Task 06b6f5b1-5f0f-4297-ae0a-2345e5b04d33 at demo 1bc79c601 checked both streams and verified the derived ad hoc signatures. Originals are retained under resource-signatures-v2 by role. Only the main executable and CodeResources may change. The derived package receipts have SHA-256 48fbbe4be942fb4850b6e70246ff6c5766b232429c55463fd10f72a2e514c830 (ON) and c7c6354cff8170969e52bf6392c3283772b29bfffbcaa071d5a8c52a11f2fbab (OFF). Keep the two package identities separate in every downstream claim.

Prepare, compile, restore and finalize completed. The P05 byte restoration receipt has SHA-256 b64da7fcad91e0be4d87324ad4acf6b397fd123d53423c1d902fe2be765fa40a. The finalization verification has SHA-256 e4404d3d100407ceef33dfedbdf2f2624996d97d42e38fbd78e7c13c4ca31c12. Private Editor cache retirement is recorded in retired-private-imports.json at the Editor test root. Each retired copy matched a retained file in the resource generation. Preserve that copy and all unique inputs.

IR aad06c54 independently reconciled through command 0013. P03 requested five roots, with three semantic changes. P05 required five bundles and rebuilt all seven. LV subsequently verified integration and recorded 36 distinct Player processes across 14 M07 cases, 12 observational R00 cases and 10 early controls. Six negative controls exited 1 as expected. All owned groups settled. Campaign SHA-256 is 27a28037929d203c2c6fb5a6c91ef0c44f393bf7a16006747d49e95efe91d92e. The generation to analysis diff spans nine tool and test files only. Independent review of commands 0014–0050 remains pending.

## Publication interruption protocol

Use a separate diagnostic package derived from the focused Release generation. The two changed translation units and their source hashes must appear in derivation.json. Require the ordinary dependency set with only those declared replacements. The positive control commits the moved-slot fixture. The two cuts throw a typed native exception after runtime group publication (P4) and after active publication before initializer execution (P5). Only a matching exception counts. A second native thread samples atomic state and active presence during the controlled pause. It does not enter managed code. P4 must freeze the failure before usage unlock. P5 must retain the active owner. Both must preserve first error 20, require restart and prevent the prewarmed AOT counter from advancing. This tests exception unwinding under controlled timing. It cannot establish crash recovery, full shutdown or every interleaving. Roll back by excluding the separate diagnostic profile. No production source changes are required.

### Independent review and first boundary run

IR b7c1e62a reconciled all 36 resource processes and the integration checks. PI also matched each PID, three live image paths, output hashes, streams and package inventory. The six expected exit-1 cases were Oversize (23), Mismatch (24), Type, Object, Cctor and NativeScript (15). Each aborted before the M07 handoff. Original P05 settings SHA-256 is 2ff53cd79e303df0aadaf95aeb436938d55281246b63ade13464775b66504c26. The b64da7fc digest above identifies the restoration receipt.

At demo 0f2336793, LV 75b62d32 rebuilt the isolated package using the retained focused generation (demo 2ed3e041, il2cpp_plus 1268dd41). All 289 actions exited zero. PI checked the derived sources, 1173 records and 22 files against supervised SHA-256 799ce8259a4b7e82e4b822e89df9e14841d4bd3640e6cda8b789db989253902b. LV 1e893090 recorded matrix SHA-256 1fe8b99d3de310b99dca04f0d9b4ac1af92477a60a77956aacca0ebb713a640c. B00, B04 and B05 exited zero with states 6, 8 and 9. B04 had staged published flags and no active pointer. B05 retained its active owner. Each cut froze code 20 and left the prewarmed counter unchanged.

IR demonstrated that contradictory diagnostics could pass the original verifier. Hold evidentiary credit pending independent replay. PI added negative tests and replayed the three originals against the stricter event, assembly, generation, recovery, prior-work and exact denial-site checks. Only the first package lacks recovery before the canary and sampled P6 before phase advance. New builds require byte-identical recovery on both sides and sample P6 after advance. The reader uses a controlled pause and does not establish competing guard behavior across unlock, registry visibility or crash recovery.

### Graph and visibility follow-up

PI cross-checked the 14 retained graph cases against the new resource baseline using [reconcile_graph.py](../../../../Tools/AssemblyShadow/R03IR/reconcile_graph.py). Use graph root 1578287d-954d-483f-accb-a68f35be4fb1 and results digest 20489a2430e127aa5139c400c40d6821cd8ab0d48c76ccc40237d1e9be329266 with resource root da2848f1-d730-46f1-83a7-ef02ad1163ad and integration verification digest 0fde6c53188027b9ea5db7a849c67dbe5e42bdb88e2cec2f55d98e966db81ee5. Version two requires A and B against the install, though only B changes relative to version one. Both load B first. Removing a reference keeps A in the safety closure. Reversal loads A first. The cycle and both ordinary consumers reject. Restoration has no delta. P01–P05 agree on installed semantics, requested roots, closure, load order and target semantic hashes. The new manifest DLL hashes were checked separately. This comparison does not rerun the synthetic graph cases in a Player.

IR 13099e3f replayed the original boundary matrix and rejected 24 earlier mutations. It found additional synthetic ABI and visibility contradictions. PI added runtime ABI 2, owner and ordinary class checks and replayed the originals without relying on a fixed class count. The second package was built at 83c2997f7 by LV 3f901024. The native changes add pre-canary recovery and move the P6 witness past successful phase advance.

### Second boundary package and migration checkpoint

LV 3f901024 generated supervised SHA-256 558934d205f272c27fb78cc0c4371b3e57cc49452fbadfaa1796139cbe590143. At demo 9759c0599, LV 8445ba6c recorded matrix SHA-256 af5ae78239e371b723a276165c27a535d57d6626a73d342f3c6d2e4100327264. B00, B04 and B05 ran in distinct processes (35758, 35842, 35855) and returned states 6, 8 and 9. Only B00 reached P6. All three had byte-identical recovery before and after the canary. Both interrupted calls showed the exact denial site. PI and IR replayed all three rows. Diagnostic exit is not normal shutdown or process-death recovery.

IR 647bf6f6 rejected 24 mutations and independently matched the nine graph controls, five resource patches and PE provider order. In synthetic copies, the comparator still allowed shared wrong order, changes outside the closure and inconsistent removed-edge and cycle inputs. Bind independent PE ordering, require containment and join inputs before treating the comparator as sufficient. A shortened ordinary class list can pass row validation. Full census claims need a separate inventory. Preserve the original observations at their bounded scope. Both High findings remain open.

### Retained method and inventory validation request

Web PI resumed from the migration checkpoint `9cae6e9fffe2a649c38bd27e0bfd7d3b32758bfe`. [Source P](https://github.com/night-outlook/hybridclr_demo/commit/a7adda91973c13b2e0de20cca7acfee74d313fdd) has tree `44397124b4440ed223d6e40562142b324b535794`. The [previous Mac request](https://github.com/night-outlook/hybridclr_demo/blob/38a9cb16b904070730caf56e889f627df9bcb825/Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md) covers the 14 retained graph observations and two fresh, separately instrumented Release diagnostic packages.

- **RC4** — reconcile_graph.py reads PE references independently, recomputes safety closure using both generations, requires target provider order, checks semantic changes against requested roots and joins ordinary, cycle and removed-edge input pairs. Web regressions used S DLLs and patch manifests with a substitute installation and synthetic host labels. [Original Mac replay](R03-reuse.md#original-mac-graph-replay) reconciled all 14 cases on 14 Dec and rejected four contradictory inputs.
- **RC3 publication** — publication_boundary.py and R03BoundaryInventory.inc add a separate public class traversal and exact comparison of sorted projections including duplicates. The two historical package digests retain only their original row checks. Both traversals share visibility filtering. Common omissions, projected type collisions and atomic visibility across writers remain outside this observation.
- **RC3 identity** — retained_handles.py and R03RetainedHandles.inc capture the physical Node.Keep before commit, release the metadata scope, then use a pinned active instance and the supplementary side-effect DLL. The test distinguishes a repeated reflection invoke, remapped virtual dispatch, raw virtual owner rejection and direct guard rejection. The verifier correlates body effects, addresses, first failure, baseline use and recovery. This covers native MethodInfo routes only if observed. Constructed generic and interface calls, stale delegates, stack identity and other remaining controls stay open.
- **IR-R03-01** — supervised_build.py and release_player.py bind the observed action inputs and outputs to signed package identities. focused_player.py and replay_focused.py join live mappings and process records to the held inputs. The supervised index can be replayed after retiring intermediate compiler products. Retained Unity generation, preferences fallback and sampled live mappings limit the claim. Other build roles and independent reconciliation are still needed.

At P the nine focused modules passed all 121 tests in normal and optimized Python. Twelve more observer checks passed. Two test_release_player checks require the retained ordinary Release fixture and /usr/sbin/lsof on the Mac. Web syntax checks covered the new C++ fragments with available VM headers, extracted declarations and a lock stand-in. Full translation units need Unity Baselib and sparsehash. The process fixtures simulate execution. No Mac build or new Player observation has been credited.

**Disposition at handoff** — Local Validation was pending. The review below records the return. Both High findings, required independent re-review and H2 remain open. No change to X02 deferral, observational timing, failed warm certificates or the original evidence retirement decision.

### Graph, handles and publication return

PI checked [the Mac report](https://github.com/night-outlook/hybridclr_demo/blob/0f2369c398bcb6b5ecb2ae6bf296c69ebb9fd4b6/Docs/AssemblyShadow/Handoff/LOCAL_VALIDATION.md) at `0f2369c398bcb6b5ecb2ae6bf296c69ebb9fd4b6`, a documentation-only child of handoff `38a9cb16b904070730caf56e889f627df9bcb825`. The tested parent, tree, four checkout identities, original Release ON generation, seven input hashes as reported, diagnostic profiles and expected outcomes agree with the request. LV reported 121 focused and 14 observer tests passed, nine graph controls and five resource patches matched, and no implementation issue to return. PI reviewed the published record. The original action, process and replay data are on the Mac.

| Role | Supervised SHA-256 | Matrix SHA-256 | Replay before / after retiring scratch |
|---|---|---|---|
| H | `ebdfee8d1215c59c1f8b4e9a013436a18af9cf22d22a5221b59911ed5b10671b` | `7d5760e65499dc661e09bd462df343fb447d33586c2ab0b36ac4dceb616c7a8c` | 5 / 5 |
| B | `28e267988f0d7053f8570fbc90d375dc708647e05d9946fae6b8929b2a555e1b` | `792487897f434d39938d3ac0150684b78eff5d537e40e1c782ac83089c99a1e0` | 3 / 3 |

Each fresh package had 289 supervised actions and 22 signed app files. LV checked process birth and three live mappings per process. H00–H02 returned 42 and changed the active receiver as expected, including two increments through the retained reflection pointer and virtual slot 4 → 5. H03 and H04 rejected the raw virtual owner and raw direct method respectively with first code/origin 15/3 and 21/1. The active canary stayed at 1. B00 reached P6. B04 and B05 froze 20/5 in states 8 and 9, with no canary increment and stable recovery. Both public class traversals agreed on 3,367 rows and 1,029 distinct projections in each B process. Shared filtering, name collisions and sampling limit these results. Historical compiler reads, continuous mapping identity and VM-wide atomic visibility remain unproven.

### Dispatch and exception validation

[Source P](https://github.com/night-outlook/hybridclr_demo/commit/f5dbec97a65a6009c24a408442f052183749e114) · tree `f80975c780e900a7801a3cfbdc1c3ae822359b5b` · [dispatch request](https://github.com/night-outlook/hybridclr_demo/blob/1cb338ea476baf3547a3260a3dcfbe7e4924ae81/Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md).

PI selected a single diagnostic package to reuse the verified Release ON inputs within the storage budget. Only node 279 receives a derived translation unit. The builder seals the original and derived lump and probe. Replay reconstructs their expected bytes and checks the test-only exception fixture before reading the process evidence. Existing H probe output remains byte-identical. The production runtime, historical fixtures and Unity project are unchanged.

- **J00 and J01** check a saved constructed List class, its remap, interface declaration and implementation pairs, the retrieved receiver, and a separately inflated generic method on active Node. Calling a generic method with a physical baseline argument remains a distinct earlier variant.
- **J02 and J05** separate stale binding after publication from binding an existing baseline receiver before publication. For J02 the new binding must fail, then the previously working active delegate must be denied with no new side effect. For J05 allocation itself records use. The test never calls the baseline body. An unchanged field alone could not prove this because baseline Keep only returns 41. J05 cannot isolate binding as the cause or show survival across successful publication.
- **J03 and J04** compare a direct call and a saved reflection pointer using an isolated 2,048-byte fixture. It increments stable then divides by zero. Read the exception's own captured frames after unwind. IntPtr entries expose method pointers. Symbolized StackFrame entries reflect resolved method identities, which can mask an earlier physical identity. Report any unsupported format or missing evidence.

At P, 138 tests passed in both normal and optimized Python, including synthetic fresh-process replay, impossible identity combinations, rebound source and fixture digests and replay after object retirement. Twelve more observer tests passed. Two other observer tests need the retained Mac fixture and lsof. The composed C++ probe namespace passed a C++11 syntax check with repository metadata and Assembly Shadow headers, extracted VM declarations and a lock stand-in. At that handoff, compilation, stripping availability, stack configuration, signatures, live mappings and all six Player outcomes awaited LV. See the return below.

**Disposition** — Both High findings remain open. The next review is routine PI reconciliation unless a critical change or decision arises. Preserve independent stage review before human H2, M08A closure, X02 deferral, observational timing, the prior failed warm certificates and the historical proof decision. No D5B/P01 authority follows from these diagnostics.

### Dispatch return and layout follow-up

PI checked the [Mac report](https://github.com/night-outlook/hybridclr_demo/blob/64dcc503c74a2a452982d31533aaaf1bcad8d188/Docs/AssemblyShadow/Handoff/LOCAL_VALIDATION.md) and the [original compact matrix](https://github.com/night-outlook/hybridclr_demo/blob/64dcc503c74a2a452982d31533aaaf1bcad8d188/Docs/AssemblyShadow/History/M07R/R03/dispatch-f5dbec97a65a/matrix.json) from `64dcc503c74a2a452982d31533aaaf1bcad8d188`. The documentation-only return follows handoff `1cb338ea476baf3547a3260a3dcfbe7e4924ae81`. Its source tuple, profile, case order, six PIDs, six distinct run IDs, per-case supervised receipts, 48 digest fields and six semantic summaries agree with the dispatch request. The matrix SHA-256 is `0739db0fd7952ce23fdb5c75ad646967fd145116a4e5111b8175dbb86e3d5b59`. The supervised SHA-256 is `03f1257808e00b17e0ff729162226237e98d8f4ce0ebef47320a67be36b93028`. LV reported 138 focused and 14 observer tests, 289 successful actions, 22 app files, six fresh processes, and replay counts 6 before and 6 after scratch retirement. An earlier CLI argument failure preceded any build action. LV reported no material implementation issue. PI reviewed the committed summaries. The Mac retains the underlying files.

| Scope | Result and limit |
|---|---|
| J00 / J01 | Saved List remapped. Add used slot 11 and get_Item used 4. The same receiver returned 42 through Keep. Two active Array.Empty calls returned the identical empty array. |
| J02 | Active closed Func returned 42. Binding with old Keep failed at the virtual owner, code 15 origin 3. State 9 and RestartRequired persisted through denial of the formerly working delegate. Stable remained 1. |
| J03 / J04 | The direct and saved-pointer paths each incremented once and threw DivideByZeroException. Both symbolized StackFrame traces resolved active Keep at index 0 of 2. Physical method identity before resolution remains unobserved. |
| J05 | Baseline allocation preceded binding. Commit failed with 15 in state 4, generation 0, AbortRequired. This does not isolate the effect of binding or establish survival across a successful commit. |

#### Build and process evidence

[Source P](https://github.com/night-outlook/hybridclr_demo/commit/c44f1415b368f1de749c6ed405f32651b0a48b6e) · tree `f1793330f80b192eee04a71d25ac85384bf79d37` · [Mac request](../../Handoff/WEB_TO_LOCAL.md).

The new [role replay](../../../../Tools/AssemblyShadow/R03IR/role_replay.py) checks H, B and J against their published UUIDs and digests. It rechecks the 286 original Bee actions and post-build dependencies, compares the original graph to the derived compiler recipes, reconstructs each allowed source and lump replacement in memory, then verifies the link, map, trace, resources, parameter payloads and signed outputs. Each package has 285 compiler actions, one link and three signing actions. For each process the replay checks the original matrix, held files, live mapping sample and signed image identities, then compares the three profiles. Expected coverage is 867 supervised actions, 14 processes and 42 sampled mappings. No Player or compiler is rerun by this check. Codesign verification and temporary collector comparisons still require the original Mac.

The index retains snapshots for retired objects. Its original producer and consumer records cannot recover continuous file identity, every historical compiler read or events between mapping samples. The earlier focused Release package predates this index. Keep its K runtime evidence separate from H/B/J build provenance. Do not generalize to other roles.

#### RC1 and RC3 coverage

[Admission inventory](../../../../Tools/AssemblyShadow/R03IR/admission_inventory.py) verifies all 35 archived S host verdicts and 70 exact PE identities in tree `2acdcc0ec3c0f15dea11f99bc9c5d6d0f431de79`. All selected host sources and five of six selected VM files match HEAD by Git blob. AssemblyShadow.cpp differs. The S snapshot lacks the dnlib binary. The comparison is limited to these 17 files. No new host compilation, Unity test or native signature verdict follows.

| Host scope | Archived cases | Use |
|---|---|---|
| Rejected layouts | L01, L02, L04–L09, L12, L13, L16, L17 | K uses L01, L02, L04, L08 and L16 on arm64. Other host rows retain their existing scope. |
| Layout proof and other cases | L03, L14, L15 require prepublication proof. L10, L11, L18 need allocation proof. L19 adds a type. L20 is analysis only. | Separate native readiness, use and ABI checks remain. |
| Logical methods | M01, M02, M09, M11, M15 compatible. M03, M04, M08, M10, M14 same key but incompatible. M05, M06, M07, M12 different key. M13 missing. | Host classification only. Native MethodInfo mapping, modifier and constraint coverage require separate assessment. |

[Layout controls](../../../../Tools/AssemblyShadow/R03IR/layout_controls.py) use the archived targets without regeneration. For each selected pair the 2,048-byte host baseline and Player baseline differ only in the COFF timestamp and module GUID. Each actual input retains its own hash. The existing Release reporter must capture a Validate rejection before publication, native state 8, code 16, stable recovery and exact layout data. K02 cannot attribute rejection solely to field visibility. K04 expects a declaration rejection before the Node row is captured. The module row alone cannot identify the failing type.

At P, 172 focused tests passed in normal and optimized Python plus 12 portable process observer checks and four storage tests. File-backed fixtures exercised retired objects, changed recipes, signed image replacement, duplicate process observations, package selection, synthetic rejection and replay. Mac fixture and lsof tests, original profile reconciliation and five new Player observations remain pending. To roll back, stop dispatching the new commands and retain the prior records and any failed evidence.

**Disposition** — PI will reconcile the Mac return, then assess remaining role coverage and RC1–RC5 gaps. Neither High is closed. Preserve independent re-review before human H2, the earlier failed warm certificates, observational timing, X02 deferral, D5B/P01 restrictions and the M08A hold.

### Indexed return and method contracts

The [Mac return](https://github.com/night-outlook/hybridclr_demo/blob/df94d2dd4ba53058932fdc68aed03dfcd1e08782/Docs/AssemblyShadow/Handoff/LOCAL_VALIDATION.md) tested handoff `aa6d7c33d9cbb3b9f719a497909b9c18312a3597` over `c44f1415b368f1de749c6ed405f32651b0a48b6e`. PI checked the two committed files, the prior role commitments and the archived S inputs. Only the Mac replay had the original pool and live K observations.

| Return | PI checks on the committed evidence | Limit |
|---|---|---|
| [roles.json](../../History/M07R/R03/layout-c44f1415b368/roles.json) · 18,677 bytes · `5c173282f65b6f3cd770424a5dd01104e600db45a711f256f574940a256af077` | H/B/J share 2,464 original inputs per role. Each has 285 compiler actions, one link, three signing actions, 22 files and the same original preferences fallback. Pins, case order and 5/3/6 process summaries match. J raw and exit hashes also match its published matrix. Three distinct signed GameAssembly images and package fingerprints. | 867 recorded actions and 42 sampled image mappings across 14 processes. Historical compiler reads and continuous identity remain unknown. |
| [matrix.json](../../History/M07R/R03/layout-c44f1415b368/matrix.json) · 12,499 bytes · `3ab9e9c7daeeb1f273ee88783b449762a35f43d271a3d575996a5c2f9cfc9736` | K00–K04 match the five S PE hashes and MVIDs. PI checked run identities, recorded hashes, paired full-read digests and Validate 16 with state 8, generation 0, RestartRequired, no publication. All 19 H/B/J/K process IDs and run IDs are distinct in these reports. | K uses a signed package predating the action index. The original stdout has five space-plan lines before the JSON. The index matches the Mac receipt. Future plans go to stderr. |

K00 object and K01 string both show reference storage at offsets 16 and 24 with target size 32. K02 shows public Int32 at 20 beside the field at 16 in size 24. Visibility and padding cannot be isolated here. K03 shows width 8 at 16 in size 24. K04 rejects the explicit declaration before the Node observation and retains only the module row. Diagnostic attribution alone does not identify the failing row. Direct diagnostic exit leaves shutdown and final memory unmeasured.

#### RC3 native methods

At [tested source P](https://github.com/night-outlook/hybridclr_demo/commit/17ae69d6c4507184448bb7a33dcbf04b23576474), tree `017c968a7c9f4f761f29c7b2bd5e03654dbb566b`, [method_contracts.py](../../../../Tools/AssemblyShadow/R03IR/method_contracts.py) compares archived baselines to the installed R03Contract fixture. The [native overlay](../../../../Tools/AssemblyShadow/R03IR/PlayerProject/R03MethodContracts.inc) reads physical definitions and production keys. [method_replay.py](../../../../Tools/AssemblyShadow/R03IR/method_replay.py) reuses the indexed compiler, link, signing and sampled image checks. The installed logical method header is pinned in the changed unit. All other units use the original inputs.

- **Physical mapping** — M01/M02/M15 and M03/M04/M05/M12/M13 have matching baseline images after exclusion of COFF stamp and MVID only. Three compatible cases require repeated saved-pointer invocation and exact active mapping. Both bodies return 41. Prior H supplies the separate side-effect witness. The other five require one terminal resolution failure through the public wrapper without calling the incompatible body.
- **Active definitions only** — M06/M08/M09/M10/M11/M07 have different installation baselines. Publish each side in its own process. Compare byref value semantics, generic constraints, parameter naming and attributes, nested generic shape, relocation and modifiers. This cannot establish old-pointer mapping for those signatures. M14 changes declaring arity and stays host-only.
- **Possible lost modifier** — At [the interpreter revision](https://github.com/night-outlook/hybridclr/blob/c3c232023724cbad565b85e9b2c3beea8ce2789a/hybridclr/metadata/InterpreterImage.cpp#L3050-L3066) the return enters the type cache before the parameters. The [shallow hash and equality](https://github.com/night-outlook/hybridclr/blob/c3c232023724cbad565b85e9b2c3beea8ce2789a/hybridclr/metadata/MetadataUtil.h#L425-L455) omit num_mods. In a Linux C++11 model, insert plain Int32 and then the same descriptor with one modifier using InterpreterTypeCacheInsertion and those comparers. Both received index 0. The original logical key failed with CustomModifierOrPinned, but the reused descriptor yielded the ordinary key. Byref and In controls had distinct indices. This model uses synthetic metadata and a standard unordered map. The live test checks the resulting shape without assuming which cache produced it. The exact lost-modifier shape is a failing return even on a full replay. A real finding requires PI triage and critical review of a change to production identity or compatibility rules.

#### RC4 cumulative versions

[Cumulative controls](../../../../Tools/AssemblyShadow/R03IR/cumulative_player.py) join the four archived S graph versions to the fixed Player installation. The baseline A provider must match PlayerFixtures/Program.cs static storage. The harness verifies the entire image and applies that one flag byte at offset 816 to the target A, 01 to 11 hex, retaining its MVID. SHA-256 distinguishes the derived A from the archived original. B is the archived v2 image. G00 invokes A over unchanged B. G01/G02 supply B and A and invoke one owner each. G03/G04 invoke the restored AOT installation without a patch. No in-process rollback, graph regeneration or performance conclusion follows.

**Source checks at P** — 190 focused tests passed in each of normal and optimized Python, plus 12 portable observer and four storage checks. Simulated capture exercises both complete M07 outcomes, drift rejection and G replay. A C++11 syntax check with extracted declarations and a synthetic descriptor exercise agreed with the 20 expected shapes before the cache experiment. These checks exclude Apple compilation, signing, real metadata and Player execution.

**Disposition** — Await [Mac validation](../../Handoff/WEB_TO_LOCAL.md). PI will compare the records, address any modifier finding, and assess remaining variant reflection and delegate paths after initializer 19 and captured-generic 15, role coverage and RC5 impact checks. IR-R03-01 and IR-R03-02 remain open. Independent re-review precedes human H2. Preserve the 5+1 gates, earlier failed warm certificates, observational timing, X02 deferral, M08A hold and D5B/P01 CLOSED_NO_LOCAL_EXECUTION.

## M07 modifier preservation

12 Dec 2026 · **R03-M07-MODIFIER-R01** · Critical Independent Review requested. [Current request and exact pins](../../Handoff/WEB_TO_LOCAL.md). Mac validation of the change has not run.

### Mac result and PI reconciliation

Local Validation returned [M07RequiredModifierLost](../../Handoff/RETURN_TO_WEB.md) at [demo b86fba6ed648](https://github.com/night-outlook/hybridclr_demo/commit/b86fba6ed648d439562c86253cd8a8e3a1b91a35). The failing Player used HybridCLR `c3c232023724cbad565b85e9b2c3beea8ce2789a`. Keep the [Local report](../../Handoff/LOCAL_VALIDATION.md) and its original run unchanged. All 20 Player processes reportedly exited zero. Capture and both indexed replays exited 2.

| Committed evidence | SHA-256 | PI check |
|---|---|---|
| [Method matrix](../../History/M07R/R03/contracts-17ae69d6c450/method-matrix.json) | `9b75c3a0fe3fb1be7dd6e62852e36953b057432ec8e0497be165a4d87e3a99c8` | 20 ordered cases matched the archived S DLL digests and MVIDs. Three remaps returned 41 twice. Five mismatches froze code 13 with state 9. The remaining six pairs observed separate definitions. |
| [Indexed report](../../History/M07R/R03/contracts-17ae69d6c450/methods.json) | `ce0a3574987f45c365ae3bdcf7a6ad1acaf81a2855ae919aad966d5bec2ae1a5` | All 20 cases matched by ID, PID, run ID, semantic record, raw and exit hashes. Distinct births. The report records 285 compiler actions, one link, three signing actions, 22 files and 60 sampled mappings. Reapplying method_contracts.compare returns ReturnRequired for M07-target alone. |
| [Cumulative matrix](../../History/M07R/R03/contracts-17ae69d6c450/cumulative-matrix.json) | `9d979307d4ced124b85f35a6f51a02abe11fa33d289fc9bbd0d6d769d891628c` | G00–02 returned 42 by reflection and delegate at generation 1. G03–04 returned 41 at generation 0. Order, invoked owners, target hashes and the earlier K receipt agree. All 25 M/G PIDs and run IDs are distinct. |

The compact files do not contain the Mac source snapshots, original action streams, live samples, exit files or second replay. Only the first three G summaries contain warm-window counters. Keep G as bounded evidence on its earlier package. No continuous mapping, historical compiler read, timing, build acceptance or runtime acceptance claim follows.

### Why the target reused the return

The archived MethodDef row 2 in R03Contract has signature bytes `20 01 08 08` for the baseline and `20 01 08 1f 09 08` for the target. The coded TypeRef resolves to System.Runtime.CompilerServices.IsVolatile. Both Keep definitions return Int32. Only the target parameter carries modreq. Neither Mac observation invoked Keep or attempted remapping on this pair.

1. [ReadType](https://github.com/night-outlook/hybridclr/blob/c3c232023724cbad565b85e9b2c3beea8ce2789a/hybridclr/metadata/Image.cpp#L245-L437) counts the required modifier. IsVolatile adds no parameter attribute. The primitive pool returns its singleton for the plain Int32. The modified descriptor takes the general pool path.
2. [ReadMethodDefSig](https://github.com/night-outlook/hybridclr/blob/c3c232023724cbad565b85e9b2c3beea8ce2789a/hybridclr/metadata/InterpreterImage.cpp#L3050-L3066) indexes the return first. Both the original shallow hash and equality ignore num_mods. The insertion helper returns the first index on a hit. The stored parameter therefore points to the plain descriptor. This mechanism reproduces the observation on the source host. The original Mac capture did not instrument the individual cache hit.
3. [LogicalMethodKey](https://github.com/night-outlook/il2cpp_plus/blob/e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44/libil2cpp/vm/AssemblyShadowLogicalMethod.h#L24-L33) already rejects any nonzero modifier count. Losing the count made both signatures look ordinary. The native descriptor cannot distinguish required from optional modifiers or identify modifier types.

### Correction and scope

[HybridCLR 9f1ad6f1bffe](https://github.com/night-outlook/hybridclr/commit/9f1ad6f1bffea17a3afe6df87ac531261b0dac08) changes three files. In Shadow-enabled builds MetadataUtil.h includes the count in image hashing and equality. MetadataPool.cpp does the same for pooled descriptors, including pointer and array elements. The full pool is a separate issue for two nonzero counts or attributed types. It does not cause this plain versus modified singleton pair. Image.cpp handles required and optional prefixes together and raises a bad-image error before a 32nd prefix can wrap Unity 2022's five-bit field. Optional tokens are consumed without resolution. Required tokens still use the existing attribute processing.

The compile-time flag covers every image in an enabled build, including non-Shadow loads. The pool is shared, so a per-staging comparison rule would make stored keys depend on current execution state. Disabled builds retain the prior cache comparisons and count behavior. No change to MethodInfo, managed signatures, ABI, key format, compatibility policy, installer, original fixtures or the Mac observation oracle.

**Residual risks for review.** More descriptor entries can increase metadata use and shift subsequent indices. Assess enabled ordinary loads and the capacity boundary before acceptance. The host tests cover direct parameters and selected recursive element shapes. They do not prove preservation through generic interning. In particular, [ReadGenericClass](https://github.com/night-outlook/hybridclr/blob/9f1ad6f1bffea17a3afe6df87ac531261b0dac08/hybridclr/metadata/Image.cpp#L228-L243) delegates to GetGenericInst. [Generic argument comparison](https://github.com/night-outlook/il2cpp_plus/blob/e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44/libil2cpp/metadata/Il2CppGenericInstCompare.cpp) uses [VM type equality](https://github.com/night-outlook/il2cpp_plus/blob/e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44/libil2cpp/metadata/Il2CppTypeCompare.cpp), which omits the modifier count. Review that boundary separately before extending any claim to constructed signatures. This correction does not change global VM equality.

### Reproducible source checks

Tested [demo 7d81f7f8aca3](https://github.com/night-outlook/hybridclr_demo/commit/7d81f7f8aca328f342a472a8447298e820529e01) tree `4d7a2f42fa8233f87fe8359667984fa894e3bbfc` with HybridCLR tree `f8e8b4d49e18e67766b583bee6339e2c157d13eb` and the two unchanged pins in the handoff. Linux, Python 3.12.16, GCC 14.2.0, C++11. [Python driver](../../../../Tools/AssemblyShadow/R03IR/test_modifier_cache.py) reads the actual S signature blobs using the indexed archive and independently checks the CLI shapes. [C++ fixture](../../../../Tools/AssemblyShadow/R03IR/NativeDiagnostics/ModifierCacheHost.cpp) compiles the original BlobReader, ReadType, ReadMethodDefSig, pool and shallow comparer bodies, real insertion helper and enabled logical method header with the IL2CPP types. Standard containers, a host allocator, raw indices, the TypeRef resolver, class identity and type text stand in for Unity services. The fixture excludes locking, the installed sparsehash containers, publication and Player execution.

From Tools/AssemblyShadow/R03IR in the four sibling checkouts, keep S objects available including the physical evidence index and referenced files. No implicit Git downloads occur in the inventory.

```bash
set -eu
python3 -B admission_inventory.py
python3 -B -m unittest -v test_modifier_cache
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
```

- The inventory verified 35 cases and 70 DLLs. Its stdout SHA-256 was `031c0777d62258e88c5cfae7e5ec340fa8cf14dfbaf9100e8429d222d9a76bf3`. Its 17 source pairs exclude HybridCLR. Use the native commit and tree above for this change.
- **192/192 in each Python mode**, including both new host profiles. OFF checks ordinary reuse, byref and required/optional decoding. ON gives one baseline entry, two target entries, count one, no target key and error 13 with `ShadowMethodSignatureUnsupported CustomModifierOrPinned`. Cases include reverse order, equal copies, attributes, pinned, modified return, pointer and array elements, counts 0–31 and overflow for both prefixes. ASan and UBSan passed both profiles. LeakSanitizer could not run under host tracing and was disabled for the repeat.
- **Negative controls.** With the same driver and old source bodies from `c3c232023724cbad565b85e9b2c3beea8ce2789a` in temporary input directories, restoring all three files yielded `M07 count lost` with one entry. Restoring only MetadataPool.cpp and Image.cpp yielded `pool key`. Restoring Image.cpp alone yielded `modifier counter wrapped`. Each executable failed as expected.
- **Additional checks.** 12 portable ObserverTests passed, excluding test_fixture and test_open_handle_blocks_settlement. Four space-policy tests passed. From the HybridCLR root, `g++ -std=c++11 -O2 -Wall -Wextra -Werror -I. tests/metadata/BlobReaderBoundsTests.cpp -o ../blob_test && ../blob_test` passed. Source trees matched their published commits. Git whitespace checks passed.

### Remaining work

The independent source review requested here has returned. See [corrected M07 validation](#corrected-m07-validation) for the current assignment. The old generation embeds HybridCLR c3c232023724. It cannot verify this repair. Bind a new installation and compilation to the changed native files, record role-specific inputs and update replay expectations separately. Preserve the failing package and the G controls. Last pool headroom was 956,020 KiB, **92,556 KiB short** of the earlier 1,024 MiB growth estimate even before budgeting a generation. Recheck under lock, apply the [storage policy](../STORAGE_POLICY.md) and account for all simultaneous outputs. Do not assume future retirement credit.

IR-R03-01 and IR-R03-02 remain open. Variant reflection and delegate coverage after initializer 19 and captured-generic 15, build-role reconciliation, RC5 and independent stage review still precede human H2. Retain the earlier failed warm certificates, X02 deferral, observational timing, M08A hold and controlled D5B/P01 restrictions.

## Corrected M07 validation

**12 December 2026 · Source reviewed, Mac results pending.** PI consumed [independent review](../../History/M07R/R03/M07_MODIFIER_R01_INDEPENDENT_REVIEW/INDEPENDENT_REVIEW.md) at [e283f168354a](https://github.com/night-outlook/hybridclr_demo/commit/e283f168354ad92ae4ffed651f02df3ec7a22fbb). PassModifierPreservationSourceOnly covers the two direct signatures, their pool and image keys and enabled overflow. The review reconciled all 20 previous observations and challenged 1,024 ordered count pairs. The target still failed on the original Mac package. Retain that result, the passing G controls and their original provenance.

**Separate RC3 gap.** The reviewer reproduced nested modifier loss in IL2CPP generic interning. `MetadataCache::GetGenericInst` can reuse a tuple containing an unmodified array element for a modified one, or retain the modified element for the reverse order. Keep this open. Before extending the supported signature scope, check both orders with fresh and preseeded tuples, actual installed comparers and their consumers. No change here to IL2CPP, metadata ABI, the direct-key contract or the archived oracle.

### Source and role binding

[PI commit P](https://github.com/night-outlook/hybridclr_demo/commit/3c2889b62a909a515ecdda8042d9dd4a8d4e8d6b) tree `f00cc5633df72157153b56f682d07a1dcdd6b3c9` has only tooling, tests and diagnostic changes in [R03IR](../../../../Tools/AssemblyShadow/R03IR/). It uses [HybridCLR N](https://github.com/night-outlook/hybridclr/commit/9f1ad6f1bffea17a3afe6df87ac531261b0dac08), hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de` and il2cpp_plus `e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44`. [Local instructions](../../Handoff/WEB_TO_LOCAL.md) specify how to use H, the documentation-only child, and record its precise identity in each trial. Full Mac workspace and fixture ancestry checks require the source siblings, the original S files and the physical toolchain.

| N input below libil2cpp | SHA-256 |
|---|---|
| hybridclr/metadata/Image.cpp | `42d30b1f55ce5f23dd7c889f3c6c0fff7a1de3d6b1814055f367b83384f0f0ef` |
| hybridclr/metadata/MetadataPool.cpp | `4bf23ffe40eeb9fe32ac9b39518935ca7baabeb73152a9f1d9e05b81ef8625a7` |
| hybridclr/metadata/MetadataUtil.h | `3394ec13f2dd8fcab7438461bff04da6b18102a30d55e515f74a6cc5245a662f` |

- `modifier_binding.py` and `modifier_sources.py` join the original source inventory, beforeInstall, installed and generated checkpoints, recorded Bee graph, authenticated dependency files, PCH relationships, feature switches and each supervised compiler input. Each profile takes an externally recorded trial digest and a new binding digest over its prepared inputs, overlay, graph, payload, journal, shared files, libraries and N action IDs. The retained trace defines the prelink library list only. New compile, link and signing actions produce their own evidence.
- `modifier_validation.py` separates preflight, generation, inspection, building, capture and replay. `prepare_build_only.py` and `release_trial.py` opt into isolated ordinary controls. `supervised_build.py`, `release_player.py`, `focused_player.py`, `replay_focused.py`, `role_sources.py`, `role_package.py` and `role_replay.py` propagate and compare the selected generation. The legacy path keeps its original trial, DAG, packages, journal and shared-input hashes. The M probe still derives only node 279 and requires the installed logical-method header. The original method contract, native M probe, historical replay entry point, Local records and S fixtures remain unchanged.
- `modifier_ordinary.py` stages a branch in the isolated R03Player.cs copy. The controls substitute equal-length assembly and module names in verified S copies, leaving the input GUIDs and signatures intact. The resulting baseline and target SHA-256 values are `924c11b47f9f8449b60e62e56121f3b93147b4b8b111293cfc25fab4f20b6a84` and `dfd6790ff4f2895938de1fa920ee0a94ab7c648c8de7d9e030db977440a8723e`. The observation distinguishes the input GUID from the reflected assembly and MethodDef. No call to that Keep or Shadow transaction occurs. The original Layout baseline remains the invocation control.
- `modifier_space.py` measures whole-pool allocation and per-root usage. The last Mac sample had 76,593,240 KiB free and 15,821,196 KiB allocated. Before any new allocation a fresh generation alone was short 1,001,384 KiB free and 5,335,436 KiB in pool headroom. The methods-only, complete ON and separate OFF pool shortfalls were 6,908,300, 7,432,588 and 7,956,876 KiB respectively. This is historical arithmetic. A new locked inventory and explicit reporting of protected roots are required. Combined worst-case retention exceeds the cap by 512 MiB even with zero initial usage. Never assume a cleanup or increase the cap.

### PI checks at P

Linux, Python 3.12.16, GCC 14.2.0, C++11. Ran the [handoff suite](../../Handoff/WEB_TO_LOCAL.md#preflight-and-source-checks) from the verified P checkout. The 235 checks passed in both normal and optimized Python. The 43 added checks cover modifier limits, measured-space decisions, role-specific compiler inputs, ordinary loads, new generation staging, capture and replay. Separately, 12 portable ObserverTests passed with test_fixture and test_open_handle_blocks_settlement excluded, and all four Maintenance space-policy checks passed. The S inventory still yielded `031c0777d62258e88c5cfae7e5ec340fa8cf14dfbaf9100e8429d222d9a76bf3` for 35 cases and 70 DLLs. These counts overlap older reports.

~~~bash
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits
~~~

All eight sanitizer tests passed. `NativeDiagnostics/ModifierLimitsHost.cpp` uses the real RaiseBadImageException body and index runtime with stand-ins at the VM and staging boundaries. The enabled paths kept 31 prefixes and rejected required and optional prefix 32 before its token. OFF preserved the historical wrap and cache reuse. Synthetic extents at 4,095, 4,096 and 4,097 entries demanded one, one and two pages. A larger floor and sparse mapping retained their charges. Two denied insertions preserved the map and vector. Finalization failed and abort did not refund credits.

Routine PI review caught a file-binding name collision on the older profiles and an incomplete derived-only header inventory in the small compiler fixture. Both were corrected before P. Tests reject stale pins, cross-role packages, changed inputs, altered observations, duplicate PIDs and repeated output paths. Synthetic 20/2/3-process campaigns covered the success and explicit M07 return routes. The 20-process oracle still reports ReturnRequired for the exact old loss even when raw process exits are zero.

**Limits.** No Unity generation, Apple build, installed-container measurement, Mac runtime, current capacity or production acceptance is claimed by PI. Actual TypeRef resolution, Param handling, installed locking, staging error translation and memory stress need their own applicable evidence. Sampling demonstrates image identity at observation time. Missing historical compiler reads and continuous mapping remain unproven. Both High findings are open. Build-role reconciliation, post-failure variant calls, RC5, independent stage review and human H2 remain ahead. Keep M08A closed, X02 deferred, timing observational and D5B/P01 BindingBlocked, adapter Unavailable and CLOSED_NO_LOCAL_EXECUTION.

## Native methods comparison

**12 Dec 2026 · R03-M07-MODIFIER-LV02** · [PI source](https://github.com/night-outlook/hybridclr_demo/commit/4bdfa804a5ca9cdc5197c2ebac741a240262c303) tree `cefc6e779ee64cd1a1d91b843f9b5271ddfe5963` follows [LV01](https://github.com/night-outlook/hybridclr_demo/commit/e1abd560a4d3ecc7c46f2e6dce8d4c1291740d79), tree `a2fec5e46653460a90d54f4646ab41a5d3e25b86`. See [active Mac assignment](../../Handoff/WEB_TO_LOCAL.md). Only the demo validation tools, tests and documentation changed.

### Capacity return

[LV01](../../History/M07R/R03/modifier-3c2889b62a90/RESULT.json) recorded two passed preflights, 235 checks in both modes, four policy checks and 14 Mac observer tests. S covered 35 cases and 70 DLLs. Keep M07 signatures `20010808` and `2001081f0908`, IsVolatile TypeRef 2 and zero Param rows. The auxiliary row read failed on the end sentinel. Table counts established the empty table. Both Editor generations were blocked. All 25 processes and dependent replays were NotRun. The M07 failure on B and independent G pass stand.

`modifier_capacity_return.py` authenticates six published files including the result, reconciles 58 initial and 59 final pool roots and recomputes all eight plans in both samples. The sole change was the 237,568-byte LV01 audit. Closeout measured 16,201,142,272 allocated pool bytes, 978,726,912 bytes of headroom and 78,039,003,136 bytes free on a 494,384,795,648-byte volume. Generation through M needed 7,074,336,768 additional pool bytes and 1,417,891,840 additional volume bytes. Full ON and OFF separately needed 7,611,207,680 and 8,148,078,592 additional pool bytes. The tests overlap. Never add the two deficits.

**Disposition of [retained roots](../../History/M07R/R03/modifier-3c2889b62a90/ROOTS.md)** · zero verified eligible bytes. PI assigns no historical deletion.

| Holding | Disposition and responsible party |
|---|---|
| `775fdf14` and `7c4a1829` | Preserve the clock-controlled replay and the earlier unclocked mismatch. The former rehashes all 283 objects with `b96d1146`. The latter preserves the node 203 discrepancy after prior duplicate retirement. Keep the link material and images at `033e0c9f`. |
| `2953990d`, `c5ddcd6d`, `3b0fbf9c`, `4980d331`, `d5065aba`, `85b34d9a`, `794f1eea`, `c0c5a198` | Hold all eight. Their independently measured Libraries total 1,643,016,192 bytes. Only original LV owners could establish private duplicates by matching external task records, hashes, mode and path, replaying all original consumers and preserving unmatched outputs, signatures, boundary variants and incomplete failure evidence. No such release is established. |
| `da2848f1` | Preserve all 6,526,038,016 bytes. Resource LV owns the graph, original package and restore dependencies, including P05. Any future retirement must establish reverse consumers, complete copies and successful graph and restore rechecks. |
| Other roots | Preserve the old signed M reproducer, controlled generation, S, G, baselines, shared caches, rollback and unclassified material. LV01 retains its compact audit. LV02 owns only its new private scratch after verification. |

All ten older Library readings plus the resource Library and _temp amount to 5,181,882,368 bytes before considering overlap or protection. Even treating that whole sum as disposable leaves generation alone short by 281,841,664 bytes and generation through M short by 1,892,454,400. This rules out solving LV01 by deleting those directories. The [storage policy](../STORAGE_POLICY.md), original campaign plans and R03Storage checks stay in force.

### What the new build can establish

Rebuild M on the retained Release ON managed generation `ed30ac5a-6da5-499e-85e6-33fa514735d2`. The generation remains demo `2ed3e0416eed384ce9d3776fdf2f3bba6f6871be`, HybridCLR B `c3c232023724cbad565b85e9b2c3beea8ce2789a`, package `948c0e3b4f8891481301770115e8ba4945eea6de`, il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. Verify trial, journal, signed original, DAG, payload, stripped DLLs, 286 original actions, original dependency hashes and shared inputs. Reuse the managed and generated inputs as explicitly audited historical evidence.

The separate candidate tuple uses the current demo handoff, HybridCLR N `9f1ad6f1bffea17a3afe6df87ac531261b0dac08`, unchanged package and il2cpp_plus `e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44`. The latter changed a test only. Compare all native source entries to the original source manifest, including the unchanged files. Require exactly Image.cpp, MetadataPool.cpp and MetadataUtil.h to change from pinned B hashes to the [three N hashes](#corrected-m07-validation). Preserve the generated quartet and diagnostic probe. Reconstruct private SDK inputs, including recorded external dependencies and Bee lumps. Only redirect SDK and lump paths. Keep the original working directory and graph, derive the M instrumentation at 279, and rebuild every PCH and object.

The new record seals the distinct tuples and staged file inventory. Enforce actual dependency sets, action-to-source mapping, link and signature checks, and external digests at every replay. A stale SDK dependency fails even if byte-identical. Keep the same 20-case oracle including the M07 negative result. No M07 success is inferred from compilation. A successful comparison would isolate the direct native correction with the old managed template. It cannot show an N installation, fresh generation, ordinary ON loads, OFF control, continuous mappings or historical compiler reads. The separate nested-generic interning counterexample remains open. Keep both High findings, independent stage review, H2 and 5+1 gates open, M08A closed and X02 deferred. D5B/P01 remains BindingBlocked, adapter Unavailable, CLOSED_NO_LOCAL_EXECUTION.

### Cost basis and dispatch

The [prior M build](../../Handoff/LOCAL_VALIDATION.md) retained 143,540 KiB and retired 225,152 KiB. Their sum is 360.05 MiB before retirement. The whole prior M and G campaign's sampled pool increase peaked at 381,168 KiB (372.23 MiB). Round up to 384 MiB. Allow a further 48 MiB for the new private source stage, checked both by rounded file lengths and actual allocation. Double the sum for an 864 MiB growth plan. Keep the 6,144 MiB peak allowance. This is a conservative planning estimate for the standalone M build with additional controls, never a guarantee. At the old closeout sample it would leave 72,757,248 pool bytes beyond that budget. A fresh locked measurement is mandatory.

Limit monitored batches to 16 with at most four workers. Check free space and control size before each batch and link with 256 MiB reserved, and before package creation with 192 MiB reserved. Recheck whole-pool growth after the independent package audit. Do not launch a Player from that decision. The new standalone 1,024/512 MiB Player check applies after the actual build settles and again before every case. The previous snapshot could not accommodate the sum of both plans. Give no credit for future retirement. If the full plan becomes affordable later, schedule a separate fresh generation under its original limits. Neither ordinary-load matrix nor OFF can consume this focused package.

### Exact-source checks

PI verified P after publication on Linux with Python 3.12.16 and GCC 14.2.0. The [handoff](../../Handoff/WEB_TO_LOCAL.md) contains the exact test list. Normal and optimized suites each passed 254/254, including 19 new tests. In addition, policy passed 4/4, the 12 portable observer checks passed, and `ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits` passed 8/8. Mac writer-settlement and retained fixture checks remain Local. Staged size checks and whitespace checks passed.

Both modes of `python3 -B modifier_capacity_return.py` produced SHA-256 `8b2964c793738807d35327fd717815003fded07bdfe1888ec16673e89ced0019`. Admission stdout remained `031c0777d62258e88c5cfae7e5ec340fa8cf14dfbaf9100e8429d222d9a76bf3`. Tests used the actual 1,028 native source entries with a synthetic journal, generated files and Bee lump. A real host compiler checked a small staged unit. The larger action and Player tests use simulated processes. Routine PI review found quoted includes crossing into il2cpp/external and added the authenticated dependency closure plus regression coverage. No real Mac trial, app, launch or retirement ran in PI. Build and runtime acceptance remain false.

## Generic modifier identity

12 December 2026 · R03-M07-GENERIC-MODIFIER-R01 · [Critical source review requested](../../Handoff/WEB_TO_LOCAL.md)

### Disposition of the direct Mac comparison

[LV02](../../Handoff/LOCAL_VALIDATION.md) returned demo `92f661f05f8d772614908d329eceed3c75a78c57` with tree `99e1b9fab76933627e5731dd597fa82f393228bb`. Its [published directory](../../History/M07R/R03/native-m-4bdfa804a5ca/) has tree `10e6c98b5ee464bed2333dfedebf0a002745fe4c`. The retained managed generation `ed30ac5a-6da5-499e-85e6-33fa514735d2` belongs to B. For this comparison LV rebuilt the native stage on N and V, including two PCHs, 283 compiles, link and three signing operations. The [phase record](../../History/M07R/R03/native-m-4bdfa804a5ca/RESULT.json) identifies the exact inputs and exclusions.

PI checked the nine published files, the original B methods record, their hashes, action and binding data, the M oracle, all 20 fresh observations and the storage arithmetic using `modifier_native_return.py`. The two LV replay hashes agree with SHA-256 `ecdae00236b597b5fa5c7a1ab9d93bc5f894f151c1d42c9c653e084cd1439c62`. Only the first replay is in Git. The second replay and post-retirement audit are represented by recorded digests. The 60 mappings are samples. PI did no new Mac work.

| Observation | Result |
|---|---|
| M07-baseline, mode 107 | Unchanged plain parameter, zero modifiers, original key and code 0. |
| M07-target, mode 207 | B reported the plain shape. N preserved one modifier and refused the local key with code 13, empty key and `ShadowMethodSignatureUnsupported CustomModifierOrPinned`. Both M07 processes remained ActiveShadow at generation 1 without invocation. |
| Other 18 cases | All stable semantic fields match B after accounting for process-local addresses. M01/M02/M15 returned 41 twice. M05 selected the new static definition, then an old instance lookup failed with `ShadowMethodNotFound`, state 9 and RestartRequired. No incompatible call occurred. |

An updated DLL and its recompiled callers may change a method together. Ordinary replacement does not require an old-to-new method pair for every definition. A retained method reference still describes the old call. FindMethodDefinition filters name, argument count, generic shape and static flag before comparing method keys, then checks compatibility. This correction changes only what evidence a key can use. The local M07 diagnostic and M05's terminal failed remap are distinct outcomes. The original B failure and prior G result remain on record.

### Why the nested case needs separate handling

The [previous independent review](../../History/M07R/R03/M07_MODIFIER_R01_INDEPENDENT_REVIEW/INDEPENDENT_REVIEW.md#generic-argument-limitation-confirmed) found a collision below the direct M07 repair. For a generic argument, the vector encodings `1d 08` and `1d 1f 09 08` differ by a required modifier on the element. VM tuple equality ignores the count. Generic class equality also compares the tuple by value. Either lookup can return the first descriptor. A plain first writer can hide a modifier and a decorated first writer can make a plain signature appear unsupported. Changing global equality could split generic classes and their static storage.

| Source | Change |
|---|---|
| HybridCLR N2 `b4a01098ad8409b4a67076e97329b28f78b24253` | BlobReader.h and Image.cpp record decorations on the reader that consumes the original signature, across the return and all recursive parameter reads. InterpreterImage.cpp initializes rows to Missing and stores a classification after successful MethodDef parsing. InterpreterImage.h checks the physical image, type and method handles, tokens, both decoded image indices, table bounds, parameter count and exact method pointer at the declaring type's method index. |
| il2cpp_plus V2 `abd8adb01a3693a3d0ba85e54324c5899afd5b31` | AssemblyShadowTypeResolver.cpp supplies interpreter evidence. AssemblyShadowLogicalMethod.h uses it when constructing a logical method key. Decorated signatures refuse the key. Unproven rows refuse the key. TypeSpec through a separate reader and function pointers normalized to a native integer also refuse the key. |
| Demo P `09d9b903f665592a1c963819621f8266481aff49` | Adds the LV02 comparison, generic fixture and regressions. Updates the shared direct host and four historical test modules to use pinned inputs. Historical native inventory checks verify the 1,028 original blob identities in a temporary directory. Production build recipes and old result pins remain intact. |
| hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de` | Unchanged. |

Only a proven plain interpreter definition can ignore a borrowed modifier count below a generic class. Leaf formatting clears it on a stack copy. Direct counts and pinned descriptors still reject. AOT and standalone shapes, including generic constraints, retain their descriptor checks. The runtime type comparers, caches, method key format, dispatch rules and failure transition are unchanged. The extra vector stores one byte per interpreter method plus container and allocation overhead when enabled. Reader layout also changes in enabled builds. A consistent native rebuild is required.

### Reproducible source checks at P, N2 and V2

Use the four sibling checkouts in [the request](../../Handoff/WEB_TO_LOCAL.md) and run from `hybridclr_demo/Tools/AssemblyShadow/R03IR`. Use full history including S and the earlier native pins. PI reran the following after publishing P on Linux, Python 3.12.16 and GCC 14.2.0.

```sh
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits test_modifier_generic
python3 -B modifier_native_return.py
python3 -B -O modifier_native_return.py
python3 -B admission_inventory.py
python3 -B -O admission_inventory.py
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
python3 -B - <<'PY'
import unittest, test_release_player as obs
suite = unittest.defaultTestLoader.loadTestsFromTestCase(obs.ObserverTests)
tests = [t for t in suite if t.id().split('.')[-1] not in {'test_open_handle_blocks_settlement', 'test_fixture'}]
if len(tests) != 12 or not unittest.TextTestRunner().run(unittest.TestSuite(tests)).wasSuccessful():
    raise SystemExit(1)
PY
```

Both focused suites passed 267/267. The 14 overlapping C++ checks passed under ASan and UBSan with leak detection disabled. All four policy tests and 12 portable observer checks passed. The live Mac settlement and fixture cases remain separate. The LV02 comparator produced identical stdout SHA-256 `b120d8871404f45086dde1d6e7aaedb7c711ac84dc91868bb605bfdfbd5b5d4e` in both modes. Admission stdout changed to `822a38bfcfaf008383c7db42305e5a9e00779cc8179c6ef824d4a9c3b91ac903` in both modes. All 70 DLLs and 35 archived results verified. Of the 17 compared paths, AssemblyShadow.cpp and the two V2 files differ from S. This comparison does not cover the full native source set.

`test_modifier_generic.py` and `NativeDiagnostics/ModifierGenericHost.cpp` use the real type and signature readers, pool, image cache insertion, tuple and class lookup bodies, VM hashes and comparers, encoded index runtime, row getter, resolver helper and key builder. The adapter supplies a physical definition table under construction, matching method slots, token resolution, image routing, formatter, memory, counters, single-thread lock stand-ins and standard containers. It extracts the two row writes into the test adapter. It does not exercise full image setup, registration, actual VM publication, native SDK linking, the Player or call execution.

The enabled matrix covers plain and decorated insertion in both orders, with no seed and with either kind of seed in the tuple set, class set or both. It covers required and optional modifiers, a generic argument, vector, ranked array and nested generic, and the return and both parameter positions. It requires one shared runtime identity per shape, demonstrates the first-writer effect with descriptor-only lookup, then checks a stable plain key and a rejected decorated key without shared mutation. OFF runs each order with a fresh pool. Negative controls include copies, wrong owners and handles, missing rows, count and token mismatches, direct and pinned modifiers, indirect TypeSpec and a normalized function pointer. Full AOT modifier recovery, arbitrary CLI shapes, bounds equivalence, generic constraints and field signatures remain outside this result.

### Remaining work and storage

After independent review PI must bind a new candidate and design the corresponding Mac controls. The existing recipe deliberately pins V's `AssemblyShadowLogicalMethod.h` SHA-256 `c1681487f51db527ecb82fb3179de82df5f7558400fb059fcb63b338348ba3c1`. V2 is `4c72e696f3b5b1894abfcdf8dc3388177cc414272388ce67c4687deefdbdbf36`. Keep the old validator and the signed reproducer. A separate package must cover the nested order cases, actual VM setup and direct M regressions. Ordinary Assembly.Load needs a fresh managed generation with that branch. Fresh installation, ordinary ON and separate OFF remain outstanding.

The [last closeout](../../Handoff/RETURN_TO_WEB.md) leaves 783,036,416 bytes under the 16 GiB pool cap. Even the earlier 864 MiB standalone estimate would exceed this by 122,933,248 bytes. Full generation through M, full ON and separate OFF have pool deficits of 7,270,027,264, 7,806,898,176 and 8,343,769,088 bytes respectively. Each has a further free-volume deficit of 2,480,988,160 bytes. These constraints overlap. Recompute peaks under the shared lock before a new proposal. No credit for future deletion, no historical removal and no live reservation.

Build identity IR-R03-01 and runtime behavior IR-R03-02 remain High and open. H2 remains pending. M08A stays closed and X02 deferred. Private D5B/P01 stays BindingBlocked, adapter Unavailable, CLOSED_NO_LOCAL_EXECUTION. No build or runtime acceptance follows from this source review request.

## Generic array shape correction

12 December 2026 · [R03-M07-GENERIC-MODIFIER-R02](../../Handoff/WEB_TO_LOCAL.md) · GM-IR-01 awaiting independent re-review

### Finding and decision

[Independent Review R01](../../History/M07R/R03/M07_GENERIC_MODIFIER_R01_INDEPENDENT_REVIEW/INDEPENDENT_REVIEW.md) returned **ReturnRequired** in demo `236bf78a9c8a323ebb7acfc1046fb91824a0db4b`. PI consumed the corrected script and kernel at `8122408734205877e970d452d63c3dd0c3f774e4`, tree `64ed9724c2cca0fa2576e1ebcc85ed838cdcc13d`. The direct LV02 result remains Reconciled / NativeMethodsOnly. No new Player observations were requested or obtained.

A method declaring a generic argument containing an array of size 5 can share a runtime type with one containing an array of size 6. The two VM lookups ignore array sizes, lower bounds and modifier counts. In N2/V2 the original row could establish that the signature was plain, yet the cached size 6 could still flow into the plain key. The test now reproduces both an incorrect match to an old size-6 description and a missed match to the original size-5 description through the actual definition search on a C++ host.

PI chose conservative refusal when interning loses any other relevant shape information. The existing proof that a method is plain remains necessary. A plain flag by itself cannot establish agreement. The update may still load and execute ordinary new callers. The new refusal occurs when a logical key is requested. An old reference can consequently fail to remap even to a correct definition if that definition's runtime type has already lost information. Recovering every such match would require a more complete original signature representation. No change to shared VM identities, static storage, method-key serialization or the established terminal policy is needed.

### Production changes

| File | Change |
|---|---|
| HybridCLR N3, hybridclr/metadata/BlobReader.h and InterpreterImage.cpp | Start classification only for the MethodDef reader. Other readers start Missing. A shape mismatch disqualifies the whole row. Subsequent successful reads cannot clear it. A later modifier still causes the existing decorated refusal. The one-byte record and physical row checks remain in place. |
| HybridCLR N3, hybridclr/metadata/Image.cpp | At every recursive generic read compare the original base and arguments against the final class returned after both lookups. Check type kind, byref, value-type flag, handles, nested base and arguments, pointer/vector elements, array rank, size and bound counts and every value. Reject pinned substitutions. Identical type pointers take a fast path. The comparison is depth-limited and allocates no additional shape records. |
| IL2CPP V3, libil2cpp/vm/AssemblyShadowTypeResolver.cpp | Refuse ShapeMismatch before using the logical formatter. Return local code 13 with `ShadowMethodSignatureUnsupported UnprovenTypeShape` and no key. Decorated, indirect and missing rows retain their own errors. |

A retained modifier count alone can still be ignored below an interned generic when all other fields agree and the physical definition proves it is plain. The nested comparison runs before the outer class can reuse the nested descriptor. The returned class can differ even after a fresh tuple insertion. Attribute handling follows the previous logical-key and parameter compatibility checks. AOT and standalone generic constraints continue to use descriptors. The correction does not reconstruct erased AOT signatures or make TypeSpec, FNPTR or general CLI identity representable.

The array decoder also detects rank or count narrowing, impossible count-to-rank relationships and a legacy signed lower-bound conversion that can collapse wide negatives onto narrower ones. For example, a two-byte encoding of −8192 can otherwise appear as −64. These losses also prevent keys for direct MethodDef arrays. Loading retains the legacy conversions. The comparison and classification are excluded in OFF. This work supplies no performance or installed runtime measurement.

### Evidence from the definition search

Demo P `fe15369b1f6769d33c34b73c0fa0505a463f0f30` adds NativeDiagnostics/ModifierBounds.inc and ModifierRemap.inc and updates ModifierGenericHost.cpp, ModifierCacheHost.cpp and test_modifier_generic.py under Tools/AssemblyShadow/R03IR. The historical control extracts the original HybridCLR reader sources and V2 resolver from Git into a temporary directory. It shares the unchanged method-key header, VM caches, comparers and the new host adapter with the corrected run.

| Cache before the two definitions | Combinations | Plain row refused for inherited shape | Plain row preserved |
|---|---:|---:|---:|
| Empty | 864 | 432 | 432 |
| Tuple only | 1,728 | 864 | 864 |
| Class only | 1,728 | 864 | 864 |
| Both | 1,728 | 864 | 864 |
| Total | 6,048 | 3,024 | 3,024 |

Each group covers both insertion orders, both size/bound directions, six shape pairs, four nesting forms, the return and two parameter positions, and required, optional or absent modifiers. Preseeded groups cover both seed values. Each case checks shared identity and retained modifier count. A conflicting plain row refuses both lookups. A preserved plain row maps only to the matching description. Another plain row with the retained shape still maps, including when its cached type carries a modifier. Decorated rows still refuse the key.

Additional cases exercise a collision across return and parameters of one definition, malformed dimensions, signed-width loss, a decorated function-pointer seed whose normalized native integer has the wrong value-type flag, and a nested pin. Two real metadata index reservations with separate owners publish through the index runtime. Their simulated classes use TypeDef row 2 and a nonzero method start. A substituted encoded method start from the other image is rejected.

The host extracts the real reader, two cache lookup bodies, comparers, logical-key provider, MethodSignature, FindMethodDefinition, Fail and compatibility check. It supplies synthetic MethodInfo and class slots, a single live target surrounded by unrelated families, stand-ins for image routing and type formatting, standard containers and single-threaded locks. Index publication does not exercise a Unity class installation or full Shadow transaction. No reflection invocation, Player execution, concurrent publication or restart was observed.

### Replay of GM-IR-01

Use the sibling repositories and immutable commits in the [R02 request](../../Handoff/WEB_TO_LOCAL.md). Run from the demo checkout's `Tools/AssemblyShadow/R03IR` directory in Bash on Linux with Python 3.10+ and a C++11 compiler. Keep S and the historical native Git objects available. The commands below work from P or the documentation-only H. Reviewers with sparse checkouts can read the R01 scripts from Git directly.

```bash
set -eo pipefail
root=$(git rev-parse --show-toplevel)
prior=8122408734205877e970d452d63c3dd0c3f774e4
folder=Docs/AssemblyShadow/History/M07R/R03/M07_GENERIC_MODIFIER_R01_INDEPENDENT_REVIEW
tmp=$(mktemp -d)
trap 'rm -f "$tmp/run_kernel.py" "$tmp/exact_kernel.cpp" "$tmp/reconcile_lv02.py" "$tmp/EVIDENCE.json"; rmdir "$tmp"' EXIT
for f in run_kernel.py exact_kernel.cpp reconcile_lv02.py EVIDENCE.json; do
  git -C "$root" show "$prior:$folder/$f" > "$tmp/$f"
done
LSAN_OPTIONS=detect_leaks=0 python3 -B "$tmp/run_kernel.py" "$root/../il2cpp_plus" | sha256sum
python3 -B "$tmp/reconcile_lv02.py" "$root" | sha256sum
```

PI reproduced both historical digests. The two kernel outputs together have SHA-256 `48056ff2d241874384a688f4c0d203244b41910efec0f36a2bd88d8ca0c7da08`. The independent LV02 comparator produced `660d2ad8374251e165014522f9692d2f98b95ae8d36bfaa6823ab9f09756d2a5`. The first replay attempt reproduced the kernel in normal mode, then LeakSanitizer failed during shutdown under ptrace. Disabling leak detection allowed the ASan/UBSan replay to finish. No leak-check claim follows.

```bash
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits test_modifier_generic
python3 -B modifier_native_return.py
python3 -B -O modifier_native_return.py
python3 -B admission_inventory.py
python3 -B -O admission_inventory.py
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
python3 -B - <<'PY'
import unittest, test_release_player as obs
suite = unittest.defaultTestLoader.loadTestsFromTestCase(obs.ObserverTests)
tests = [t for t in suite if t.id().split('.')[-1] not in {'test_open_handle_blocks_settlement', 'test_fixture'}]
if len(tests) != 12 or not unittest.TextTestRunner().run(unittest.TestSuite(tests)).wasSuccessful():
    raise SystemExit(1)
PY
```

Before editing, PI ran the previous 267 cases under both Python modes and 14 ASan/UBSan checks on the R01 return with N2/V2. After publishing P, PI reran the new version with N3 `44dac41db5a110623f9cac7754eb2d3969628023` and V3 `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe`. Python 3.12.16 and GCC 14.2.0 passed 271/271 in each mode, 18 overlapping ASan/UBSan checks, four policy checks and 12 portable observer checks. R01's independent full-suite execution remains unavailable. These are PI results. The Mac-specific live writer and fixture tests were excluded.

The LV02 comparator's stdout SHA-256 remains `b120d8871404f45086dde1d6e7aaedb7c711ac84dc91868bb605bfdfbd5b5d4e`. The admission report now has SHA-256 `e21d950443f4c34a8ffc888f051c4cd8ac6e5ff539e95fd30fc6ec24e3354dd6` because the selected resolver changed. Each digest matched in both modes. The old recipe remains pinned to its original header. The V3 header matches V2 at `4c72e696f3b5b1894abfcdf8dc3388177cc414272388ce67c4687deefdbdbf36`, but the new resolver SHA-256 is `c5a0454045324d478565019b8c13e3b90a78dff9935a4d4d25fffee3d63ebe02`. Do not infer matching builds from header identity.

### Remaining decision

GM-IR-01 remains open pending an independent verdict. After source review, PI must address any material return and prepare a distinct candidate for a fresh installation, direct M controls, nested cache orders, real image/owner and parameter handling, ordinary Assembly.Load ON and separate OFF. Preserve the original failure, LV02, G and all prior protected records. No data was retired. The last Mac sample left 783,036,416 pool bytes. Apply the [previous deficits](#remaining-work-and-storage) and [replan](../STORAGE_POLICY.md) under the workspace lock before any new build. This handoff grants no Local execution.

IR-R03-01 and IR-R03-02 remain open. Build and runtime acceptance remain false. H2 is pending, M08A closed and X02 deferred. The 5+1 gates and D5B/P01 BindingBlocked, adapter Unavailable and CLOSED_NO_LOCAL_EXECUTION remain unchanged.

## LV03 generic method cache order

**13 December 2026 · PI disposition.** Accepted the [R02 independent verdict](../../History/M07R/R03/M07_GENERIC_MODIFIER_R02_INDEPENDENT_REVIEW/INDEPENDENT_REVIEW.md) `PassGenericModifierIdentitySourceOnly`. GM-IR-01 is `ClosedAtSourceContract`. The review publication `4c41c29515cfd1ea08e768365fd27de93fd489c9` has tree `a8ffb0409c1d424761a9e17732df4eb4ef2f02d9`. PI reran its wrapper with the actual historical and current sibling Git objects. Output matched `wrapper.stdout` byte for byte, SHA-256 `80836ccf68d92585046c25d9a5920448ed5a45c367b8d4e77a27ad4bba18c7d5`. The independent reduced host saw 3,024 refusals and 3,024 preserved cases. Its signed-width sweep had no accepted numerical mismatch in 16,581 inputs. Four-byte inputs were sampled. No further production change was required by this review.

### Candidate and scope

P `cff60f7962a96d8561b3bf11a8e778619e67c769`, tree `c88e17a2d64274c7b9353589120e023486f27d40`, is the direct child of R02. Only demo tooling, diagnostics and tests changed. The [LV03 instructions](../../Handoff/WEB_TO_LOCAL.md) identify H as the documentation-only child of P. HybridCLR N3 `44dac41db5a110623f9cac7754eb2d3969628023`, Unity U `948c0e3b4f8891481301770115e8ba4945eea6de` and IL2CPP V3 `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe` retain their reviewed trees. Compare the exact eight native deltas from B. B retains the original managed payload and Bee plan. The staged source, binding, actual dependency sets, signed bundle and process observations are distinct evidence. Original compiler reads, fresh installation and continuous lifetime mapping remain unproven.

Each new R03Contract DLL supplies a virtual Keep and a private static Seed. Reversing MethodDef order changes the first input for the shared generic class and argument tuple. The five shape pairs vary array size, signed lower bound, absence of a size in both directions and exact equality. Both modifier kinds are exercised. The probe records the interning result and production logical keys for each real definition. A refusal is local to key construction. These cases do not attempt to adapt or call a changed signature. Eight plain Keep definitions should refuse unproven shapes, twelve should retain their exact keys. All twenty decorated Seed definitions should refuse. Any earlier cache entry that changes this observation must be reported. The original twenty controls and previous receipts retain their own interpretation.

### Capacity and selection

[LV02 closeout](../../History/M07R/R03/native-m-4bdfa804a5ca/close.json) left 783,036,416 bytes in the 16 GiB pool. Fresh generation through methods still lacked 7,270,027,264 pool bytes and 2,480,988,160 free-volume bytes. The standalone build measured 396,771,328 bytes of growth at LV02, including the private SDK and unretired outputs. Round to 384 MiB plus 256 MiB margin for one comparable build. The separate 6 GiB free-volume peak remains. Measure before each compiler batch and link with 256 MiB reserve and before packaging with 192 MiB. Require 64 GiB initial free and at least 50 GiB remaining at peak. No removal credit.

A 1,024/512 MiB Player plan may still fail immediately after build. Retire only verified new task intermediates after the full build audit and writer settlement, never protected evidence. Recheck the same signed control, all 285 retained depfiles and actual capacity before scheduling the Player batch. Recheck before every case. Record actual growth, failures and residual deficits. A partial or blocked result stays separate. The scope excludes the ordinary ON and OFF matrices and a new Editor generation.

### Checks at P

From `Tools/AssemblyShadow/R03IR` with the four pinned sibling repositories and original fixture objects available, PI ran the following.

~~~bash
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic test_generic_methods test_generic_native test_generic_fixtures test_generic_sources test_generic_space test_generic_probe"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits test_modifier_generic test_generic_probe
set -euo pipefail
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
python3 -B - <<'PY'
import unittest, test_release_player as obs
suite = unittest.defaultTestLoader.loadTestsFromTestCase(obs.ObserverTests)
tests = [t for t in suite if t.id().split('.')[-1] not in {'test_open_handle_blocks_settlement', 'test_fixture'}]
if len(tests) != 12 or not unittest.TextTestRunner().run(unittest.TestSuite(tests)).wasSuccessful():
    raise SystemExit(1)
PY
for script in modifier_native_return admission_inventory; do for opt in '' '-O'; do python3 -B $opt "$script.py" | sha256sum; done; done
~~~

Both Python modes passed 302/302. ASan and UBSan passed 20/20 with leak checks disabled. The storage policy passed 4/4 and portable observer subset 12/12. The two live observer tests remain Mac work. The historical LV02 comparator and admission stdout hashes matched under both Python modes (`b120d8871404f45086dde1d6e7aaedb7c711ac84dc91868bb605bfdfbd5b5d4e` and `e21d950443f4c34a8ffc888f051c4cd8ac6e5ff539e95fd30fc6ec24e3354dd6`). The new probe compiled against real IL2CPP type definitions with reduced VM providers. The DLL, synthetic build and 40-process simulations exercise observations and replay logic only. The tests reject old headers, changed depfiles, incorrect owners, aliased method identities, altered bounds, false acceptance and cross-profile use. A completed direct M07 counterexample remains ReturnRequired and still closes the storage observation.

To reproduce the independent run from the demo root with a full or sparse checkout, use a new temporary directory.

~~~bash
set -euo pipefail
review=$(mktemp -d)
git archive 4c41c29515cfd1ea08e768365fd27de93fd489c9:Docs/AssemblyShadow/History/M07R/R03/M07_GENERIC_MODIFIER_R02_INDEPENDENT_REVIEW | tar x -C "$review"
python3 -B "$review/reproduce.py" "$PWD/../hybridclr" "$PWD/../il2cpp_plus" > "$review/actual"
cmp "$review/actual" "$review/wrapper.stdout"
~~~

No Mac build or Player execution by PI. IR-R03-01 and IR-R03-02 remain open. Build and runtime acceptance remain false. H2 pending, M08A closed, X02 deferred. Preserve the 5+1 human gates and D5B/P01 BindingBlocked, adapter Unavailable and CLOSED_NO_LOCAL_EXECUTION.

## LV04 caller and provider switching

### LV03 result consumed on 13 December 2026

PI compared the [Mac return](../../Handoff/LOCAL_VALIDATION.md) at `31936a465e0070bda2f740d196d9b656c07c24a0` with the [13 LV03 records](../../History/M07R/R03/generic-m-cff60f7962a9/) and LV02 replay. The original M07 counterexample remains in the history. On N3/V3 all 20 direct controls matched their expected outcomes, including one retained modifier and refusal of the unsupported key. The 20 nested cases preserved the shared cache behavior across both insertion orders. All 20 Seed definitions rejected the decorated signature, eight Keep definitions rejected an unproven shape and 12 produced the exact plain key. The nested cases stayed committed. M05 still denies an incompatible retained method after publication. These are different refusal paths.

LV reported 40 distinct processes exiting zero, 120 sampled image mappings and two matching replays (`2a09bb6aa519638bbdf2f0c354ec593ff68493517c9c78fe8570901483dc81a0`). PI checked the committed first replay against the external digest for the second, the physical evidence, comparison to LV02, build records and capacity. The supplemental script syntax error and the corrected check remain recorded. PI did not rerun the Mac jobs. The focused result is Reconciled. No new discrepancy requires independent review at this point.

### Why the caller matters

Suppose that A uses B. Changing B from `new Node().Keep()` to `Node.Keep()` also changes the call instruction and member signature in a correctly rebuilt A. Switching both DLLs gives the interpreter that new call site. M05 covers a different entry into the same feature, where a previously retained instance method must never be redirected to the static definition. A successful updated call and refusal of the old identity can both be correct.

This increment covers the new call through RC3 and the installed graph through RC4. Seven 2,048-byte fixtures derive from the S Player A and B. Field shapes and A's public instance entry stay stable. A's new bodies select either newobj plus callvirt or a direct static call. The two static versions deliberately reuse identical A bytes and return 53 then 59 from B. This makes stale code observable. For the B-only change, original A references B in a field and returns 41 on its own. Its execution mode and the separate B result establish two independent facts. The [LV04 instructions](../../Handoff/WEB_TO_LOCAL.md) specify W00–W09 and the exact two expected failures.

The runner checks the installed physical A to B reference, applies the production semantic hasher and reverse closure to complete targets relative to the installed pair, and records the delta between successive static versions separately. It uses the verified semantic roots and load order for the Player, deliberately changing only the delivery in W08 and W09. Replay joins the resulting request bytes and semantic identities to the observed publication, invocation and recovery. Static source analysis supports refusal in Validate with code 13 for order and code 14 for omission. The Player and production C# graph results remain unmeasured.

### Exact source and reproducibility

Demo P4 `373ebf540c682f402bcf1d63192449d85499de7f`, tree `d3463e8631c789c0a11dc215077161b52d3758d6`, directly follows the LV03 return. HybridCLR `44dac41db5a110623f9cac7754eb2d3969628023`, Unity package `948c0e3b4f8891481301770115e8ba4945eea6de` and IL2CPP `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe` remain fixed. The next documentation commit is the runner publication. The retained signed package still belongs to H3/N3/U/V3 with B managed input. No runtime, Editor package or native production source changed in this increment.

Run in `Tools/AssemblyShadow/R03IR`. The suites read sibling Git objects and the immutable S tree. The Web graph and process tests use simulated tool and Player results with real DLL bytes. The physical reference test reads the archived S Release metadata. The Mac run must independently inspect the actual signed metadata.

~~~bash
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic test_generic_methods test_generic_native test_generic_fixtures test_generic_sources test_generic_space test_generic_probe test_generic_native_return test_caller_fixtures test_caller_graph test_caller_player test_caller_validation"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits test_modifier_generic test_generic_probe
set -euo pipefail
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
python3 -B - <<'PY'
import unittest, test_release_player as obs
suite=unittest.defaultTestLoader.loadTestsFromTestCase(obs.ObserverTests)
tests=[t for t in suite if t.id().split('.')[-1] not in {'test_open_handle_blocks_settlement','test_fixture'}]
if len(tests)!=12 or not unittest.TextTestRunner().run(unittest.TestSuite(tests)).wasSuccessful(): raise SystemExit(1)
PY
for script in generic_native_return modifier_native_return admission_inventory; do for opt in '' '-O'; do python3 -B $opt "$script.py" | sha256sum; done; done
~~~

On P4, 333 tests passed in each mode, 20 with ASan/UBSan, four storage policy tests and 12 portable observer tests. The two live Mac observer checks are excluded on the Web host. The regenerated stdout SHA-256 values in script order matched in both modes.

| Input | SHA-256 |
|---|---|
| LV03 reconciliation | `4ca98d8e891e5326115ceec5f8902a3b99d135a9deb8d7ca78295bda3f6188ef` |
| LV02 reconciliation | `b120d8871404f45086dde1d6e7aaedb7c711ac84dc91868bb605bfdfbd5b5d4e` |
| S admission inventory | `e21d950443f4c34a8ffc888f051c4cd8ac6e5ff539e95fd30fc6ec24e3354dd6` |
| Seven DLLs in test_caller_fixtures order | `b084f226a4036cd243ab8830d541b1fefc5c4630d9063839384d331b03bc99e6` |

### Decision and limits

The settled LV03 inventory had 574,271,488 pool bytes free, leaving 37,400,576 bytes above one Player allowance before graph and audit growth. The graph needs separate admission. Reuse is conditional on the exact LV03 audit and fresh storage checks. Full generation through M still lacked 7,478,792,192 pool bytes, ordinary ON 8,015,663,104 and separate OFF 8,552,534,016. Each also lacked 4,103,335,936 free volume bytes. These deficits overlap. Changing the cap or deleting a prior root is outside LV04.

Fresh installation and ordinary ON/OFF need a managed host that can load the requested assembly. The retained no-patch path only invokes the baseline. Further failure-path coverage, including captured generics and initializer failure, variant roles and RC5 remains outstanding. Reassess after the actual W observations. Neither historical compiler reads nor continuous image mapping is established. IR-R03-01 and IR-R03-02 remain open. Require final independent review before human H2. Preserve 5+1, M08A closed, X02 deferred, D5B/P01 BindingBlocked, adapter Unavailable and CLOSED_NO_LOCAL_EXECUTION.

## LV05 terminal entry and recovery

### What LV04 established on 13 December 2026

PI reconciled the [Mac return](../../History/M07R/R03/caller-switch-373ebf540c68/RESULT.json) at `682caa838bf1f2d3c7bc2a9e4102a68b42afe27d`, including the original production graph streams, signed LV03 package identity, matrix, distinct process identities, sampled image hashes and both reported replay digests. `caller_return.py` reads the pinned Git objects. Local retains the full process originals. The comparisons cover seven graph computations and ten Release ON process exits, including 30 image mapping samples.

| Observation | Scope |
|---|---|
| W00 and W01 returned 41. W02 called installed B from interpreter A and returned 41. | Positive AOT controls and a mixed call. Only W02 recorded baseline use of B. |
| W03 returned 47 through an instance call. W04 and W05 returned 53 and 59 through a static call with identical A bytes across those two deliveries. | The instance-to-static transition used an updated caller. The second static update reused its caller. Neither result depends on adapting old instance IL to a static target. |
| W06 returned 41 from original A in the interpreter. W07 returned 47 from updated B. | A still references B through a field. The closure includes A even when the entry returns its own constant. W06 makes no cross-assembly call. |
| W08 reversed the providers and W09 omitted A. Validate rejected them with 13 and 14. | Both stayed in state 3, generation 0 with CorrectInputOrAbort. No post-commit failure or recovery is established by these rejections. |

Reflection and delegate observations agreed in the eight positives. The separate M05 rejection still describes incompatible inputs. These results support switching the dependent closure with a mutually consistent set of DLLs.

### Source and decision

P5 `650ba2c9e6469ab1b385e184e5b65249683c494b`, tree `ede71d41b3e50207ddd1d4c20f0ac80456397ac8`, follows LV04 directly. Sibling revisions remain HybridCLR `44dac41db5a110623f9cac7754eb2d3969628023`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de` and il2cpp_plus `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe`. The [LV05 assignment](../../Handoff/WEB_TO_LOCAL.md) identifies H5, its four documentation changes and the Mac prerequisites.

The LV03 Release ON package retains the original R03 managed entry and frame dispatcher. `terminal_validation.py` rechecks both managed sources, the LV04 return and actual signed package before use. `terminal_replay.py` drives three separate processes and reconstructs each launch, raw, logs and mapping sample from disk. `release_player.py` separates the supervised package binding from the managed request. `replay_focused.py` shares the existing launch checks. The same package keeps its historical identities throughout. No production behavior changed.

The first two stimuli exercise a real captured baseline failure (21) and a synthetic stimulus at the production type-resolution failure boundary (13). `terminal_checks.py` checks the healthy and failed counters, phase, native denial and physical pointer within each process. It distinguishes denial at the shared reflection wrapper from the delegate reaching the entry guard of Keep. A caught exception alone cannot locate the rejection. Full general and execution records must agree with the transaction and recovery. They do not establish a coherent VM epoch. The third case raises the frame sentinel after 13 and observes the native report, quit request, lifecycle decisions and normal exit hook. Full shutdown remains unproven.

Historical K object tree `6f8095586c4e96517174b61ad5f43467b5e06a93` supplies all three archived input formats. Test cases reject misplaced or missing denials, mismatched records, altered identities and replay drift. Historical logs and simulated launches exercise the verifier only. Current Mac observations are pending.

### Reproduction at P5

Run from `Tools/AssemblyShadow/R03IR` with the four revisions above. Both Python runs passed 442 tests each. The ASan/UBSan selection passed 20, storage policy passed four and the portable observer selection passed 12. Two Darwin-specific observer checks remain assigned to Local. Staging checks and `git diff --check` passed for P5.

~~~bash
set -euo pipefail
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic test_generic_methods test_generic_native test_generic_fixtures test_generic_sources test_generic_space test_generic_probe test_generic_native_return test_caller_fixtures test_caller_graph test_caller_player test_caller_validation test_caller_return test_terminal_contract test_terminal_stimulus_scope test_terminal_checks test_terminal_replay test_terminal_validation test_variant_inventory"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits test_modifier_generic test_generic_probe
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
python3 -B - <<'PY'
import unittest, test_release_player as obs
suite=unittest.defaultTestLoader.loadTestsFromTestCase(obs.ObserverTests)
tests=[t for t in suite if t.id().split('.')[-1] not in {'test_open_handle_blocks_settlement','test_fixture'}]
if len(tests)!=12 or not unittest.TextTestRunner().run(unittest.TestSuite(tests)).wasSuccessful(): raise SystemExit(1)
PY
for script in caller_return generic_native_return admission_inventory; do for opt in '' '-O'; do python3 -B $opt "$script.py" | sha256sum; done; done
~~~

| Report | SHA-256 in both Python modes |
|---|---|
| LV04 caller_return | `55e4c864fe8470a1dc49f3d4078729daa90c08ed45d720a5f709d3e18e55e8d5` |
| LV03 generic_native_return | `4ca98d8e891e5326115ceec5f8902a3b99d135a9deb8d7ca78295bda3f6188ef` |
| admission_inventory | `e21d950443f4c34a8ffc888f051c4cd8ac6e5ff539e95fd30fc6ec24e3354dd6` |

### Remaining scope

The [settled LV04 pool](../../History/M07R/R03/caller-switch-373ebf540c68/final-space.json) contained 68 roots and had 567,304,192 bytes available. This leaves 30,433,280 bytes above the 512 MiB Player allowance. Recheck capacity before allocation and before each process. The full generation pool deficits through M, ordinary ON and separate OFF are 7,485,759,488, 8,022,630,400 and 8,559,501,312 bytes respectively. Each also lacked 4,105,990,144 free volume bytes. These deficits overlap.

The retained app lacks the initializer and captured generic variant entries. Their earlier probes do not supply the entire post-failure reflection and delegate sequence. `variant_inventory.py` independently examines the actual retained variants generation, initializer Bi4 bridge, generated sources, compiler consumers and output sizes. It grants no rebuild or launch. Use the returned measurements to decide how to add coverage for 19 and 15 within the budget. Fresh installation and ordinary ON/OFF still require a suitable managed host and separate capacity.

Keep IR-R03-01 and IR-R03-02 open. Historical compiler reads, continuous mapping, full role coverage and remaining RC5 correctness work remain outstanding within their agreed scope. Require final independent review before the human H2 gate. Preserve 5+1, M08A closed, X02 deferred and D5B/P01 BindingBlocked, adapter Unavailable and CLOSED_NO_LOCAL_EXECUTION. No build or runtime acceptance.

## LV06 initializer and captured generic variants

### LV05 reconciliation · 13 December 2026

PI checked the [24 records and manifest](../../History/M07R/R03/terminal-entry-650ba2c9e646/RESULT.json) at `d3c4e9c0797276ff4c6247b0c29c7f1baf04e5b6`. The three [matrix](../../History/M07R/R03/terminal-entry-650ba2c9e646/matrix.json) entries and [replay](../../History/M07R/R03/terminal-entry-650ba2c9e646/first.json) agree with fresh semantic checks over the requests, raw results, two general sidecars and diagnostic excerpts. The reported second replay hash equals the first. Full logs, wrappers, launch records, held input records and exit originals remain on the Mac. PI checked their reported identities where available. PI did not repeat the Mac process replay.

| Case | Evidence | Limit |
|---|---|---|
| Baseline owner, PID 76905 | Original Keep at token/slot 06000002/4 differed from active 06000003/5. Phase 170 caught the old owner and froze 21. | Only this case exercised the old guard. |
| Type resolution, PID 76937 | The production failure boundary preserved 13. No old guard or baseline use. | The stimulus is synthetic. |
| Frame, PID 76957 | The first report carried the run sentinel. Eleven reports completed in 133 ms. One native quit request returned, both lifecycle decisions stayed native and the exit hook flushed. | One recovery report agrees with the first-failure log. Keep ObservedNotAccepted. Full shutdown remains unproven. |

All three reached generation 1, published state 9 and RestartRequired with GC mask 31. In the synchronous cases, healthy reflection and delegate calls returned 42. After failure, logging stopped at Debug.IsLoggingEnabled. Both reflected attempts stopped at the same physical RuntimeMethodInfo.Invoke within each process. Only the delegate reached the generated entry guard at Node.Keep. The shadow counter remained 2 and the AOT counter remained 1. First and final recovery bytes matched. Each general sidecar covered 46 assemblies and 3,352 classes. Neither this agreement nor the nine reported mapping samples proves continuous mapping or a coherent VM epoch.

### LV06 decision

The [separate inventory](../../History/M07R/R03/terminal-entry-650ba2c9e646/variant-inventory.json) covers the variant generation, 44 linked DLLs, the Bi4 bridge, 2,466 dependencies and 22 historical app files. That generation contains the managed entries for initializer and captured generic tests. The signed LV03 methods app lacks those entries. The old variants app lacks eight current native changes. Replaying its saved observations is useful for checking the verifier and preserving an explicit historical comparator.

For the current candidate, use the historical managed generation and regenerate every native output under supervision, with a private copy of the current native files. Require the same bridge at action 193 and the original variant probe at 279. The logical method header and resolver belong at 276. The methods test adds a header at 279 and is incompatible with this probe. Compare actual compiler inputs against all ten file mappings. Retain every dependency file after linking. An input change, unexplained dependency or different signing route stops the comparison. Roll back by leaving the separate profile unused. No production runtime or installed SDK change is part of this task.

| Case | Expected observation with diagnostics enabled | Coverage |
|---|---|---|
| Initializer control | Successful commit, state 6 ActiveShadow, code/origin 0/0. Healthy canary 1, field 3 and 29 trace events. | Working bridge and initializer. No failed-entry claim. |
| Initializer failure | Commit 19, state 9, origin 2. Field remains 3, canary stays 1, 31 trace events. Post-failure reflection stops at RuntimeMethodInfo.Invoke. | Prewarmed AOT reflection. No delegate attempt in this entry. |
| Captured generic | Commit succeeds first. The physical Methods argument triggers 15, origin 1, state 9. Runtime::Invoke denies Touch on the Assembly-CSharp owner and the counter stays 1. | Physical generic guard and runtime invocation. No managed reflection or delegate attempt in this entry. |

Both failures require published RestartRequired with the originating B1 code and reason matching V1. The variant producer lacks a request digest. The driver checks the exact held request, DLL, launch arguments, nonce, PID, output identities and sidecars. B1 and V1 agreement cannot establish independent V2 authentication. Treat every current result as a diagnostic observation. Additional managed call coverage needs a new generation.

### Storage decision

The [LV05 settlement](../../History/M07R/R03/terminal-entry-650ba2c9e646/final-space.json) preserved 68 prior roots and added 1,617,920 bytes across two new roots. The 16 GiB pool has 565,686,272 bytes available. The native build needs 640 MiB, leaving a deficit of **105,402,368 bytes** before audit output. The 512 MiB Player plan fits the old sample by 28,815,360 bytes, but only a new package could supply current results. Each phase requires its own fresh measurement. Earlier LV03 observed a comparable build. The LV05 sizes for 283 objects, two PCHs, link output, 285 dependencies and app sum to 321,806,336 bytes before staging and other records. Retain the 6 GiB peak and 640 MiB growth checks, per-batch checks and 48 MiB private stage limit.

Use the [LV01 roster](../../History/M07R/R03/modifier-3c2889b62a90/ROOTS.md) to examine eight older supervised builds. Their historical Library subtrees total 1,643,016,192 bytes. Exclude generation inputs, indexed profiles and two other link experiments. Compare completed command records with linker inputs, signing outputs and the retained signed packages. Keep per-root errors. A group of matching paths, modes, lengths and hashes on distinct single-link files contributes logical bytes beyond one copy. Files can share physical blocks and multiple matches can overlap. No byte is credited. No historical retirement is authorized. PI must evaluate ownership, replay dependencies and preservation with the returned evidence before deciding whether any change is justified.

### Source and checks

P6 `d6b08b39b811e4b3ce43e231575940cc09907345` has tree `217fab2e5d28d1f5cdc542951674e6b5998c5640` and sole parent LV05. H6 adds only the four handoff and plan edits named in [WEB_TO_LOCAL](../../Handoff/WEB_TO_LOCAL.md). Source changes are under `Tools/AssemblyShadow/R03IR`.

- `terminal_return.py` verifies the LV05 record. `variant_space.py` checks the eight historical holdings without modifying them.
- `variant_native.py` and `variant_validation.py` keep the historical and current paths separate. `variant_replay.py` checks the three closed case directories. The ordered receipt fingerprint covers the three diagnostic hashes and their package binding.
- `modifier_binding.py`, `generic_sources.py`, `role_sources.py`, `supervised_build.py` and `release_player.py` share the existing native staging, compiler, signature and process checks with the variants profile.
- Four new test modules cover the published LV05 evidence, the variants recipe and simulated native chain, historical V1 records with synthetic B1 and process data, and inventory calculations. Existing Mac observations are not rerun by these host tests.

On Linux, both Python modes passed 490 tests each, including 48 new tests. The overlapping ASan/UBSan group passed 20 tests with leak detection disabled. Four policy checks and 12 portable observer checks passed. The retained Mac fixture and live lsof checks require Local Validation. The initial sparse checkout lacked historical test inputs. The complete runs used the corresponding pinned files and Git objects. Both staged content and whitespace checks passed for P6.

~~~bash
set -eo pipefail
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic test_generic_methods test_generic_native test_generic_fixtures test_generic_sources test_generic_space test_generic_probe test_generic_native_return test_caller_fixtures test_caller_graph test_caller_player test_caller_validation test_caller_return test_terminal_contract test_terminal_stimulus_scope test_terminal_checks test_terminal_replay test_terminal_validation test_variant_inventory test_terminal_return test_variant_native test_variant_replay test_variant_space"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache test_modifier_limits test_modifier_generic test_generic_probe
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
python3 -B - <<'PY'
import unittest, test_release_player as obs
suite=unittest.defaultTestLoader.loadTestsFromTestCase(obs.ObserverTests)
tests=[t for t in suite if t.id().split('.')[-1] not in {'test_open_handle_blocks_settlement','test_fixture'}]
if len(tests)!=12 or not unittest.TextTestRunner().run(unittest.TestSuite(tests)).wasSuccessful(): raise SystemExit(1)
PY
for script in terminal_return caller_return generic_native_return admission_inventory; do for opt in '' '-O'; do python3 -B $opt "$script.py" | sha256sum; done; done
~~~

| Report | SHA-256 in both modes |
|---|---|
| LV05 terminal_return | `357a5c9668f32994fd219997bb0573bb453467a1af8492ab4d11cc4d709e0e01` |
| LV04 caller_return | `55e4c864fe8470a1dc49f3d4078729daa90c08ed45d720a5f709d3e18e55e8d5` |
| LV03 generic_native_return | `4ca98d8e891e5326115ceec5f8902a3b99d135a9deb8d7ca78295bda3f6188ef` |
| S admission_inventory | `e21d950443f4c34a8ffc888f051c4cd8ac6e5ff539e95fd30fc6ec24e3354dd6` |

### Publication checks

GitHub read and write permission and the unchanged-tree commit and readback test passed on each night-outlook repository. Base branch `codex/assembly-shadow-mainline`. Disposable branch `codex/smoke-pi-r03-20261213-e3165439e1` remains in each repository. The connector has no branch deletion operation and the separate Git transport could not authenticate deletion. These checks confer no product acceptance.

| Repository | Initial SHA | Disposable readback SHA |
|---|---|---|
| hybridclr_demo | `d3c4e9c0797276ff4c6247b0c29c7f1baf04e5b6` | `bb576281589dea7ad6a1c921d9b15d010b9fc126` |
| hybridclr | `44dac41db5a110623f9cac7754eb2d3969628023` | `a6a0af00ac31d5c1e6c0015ac69595efdb40a797` |
| hybridclr_unity | `948c0e3b4f8891481301770115e8ba4945eea6de` | `7dac62eb9b0134cc39ede6aec51e8655f6272c89` |
| il2cpp_plus | `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe` | `d89d4aeb0315434fea7bdfc68b81e4b2c3c53d27` |

Both High findings remain open. Fresh installation, ordinary ON/OFF, missing call paths, RC5 and the independent integrated review remain outstanding. Preserve 5+1, H2 pending, M08A closed, X02 deferred and D5B/P01 BindingBlocked, adapter Unavailable and CLOSED_NO_LOCAL_EXECUTION.

## LV06 return and capacity disposition · 13 December 2026

The Mac [return](../../Handoff/LOCAL_VALIDATION.md) at `40d8707e283351bc87368ec6a14101a7ea7c0157` reconciled both historical replays, all eight protected holdings and current preparation. Normal and optimized suites each passed 490 tests; four policy and 14 Mac observer checks passed, no skips. PI verified eight published record digests, report-level case identities and arithmetic, including 70 unchanged prior allocation rows. See [PI reconciliation](../../History/M07R/R03/variants-d6b08b39b811/PI_RECONCILIATION.json) and [capacity decision](R03-capacity-decision-LV06.md). No current compiler or Player ran. Historical observations stay historical. The settled focused-build pool deficit is 105,717,760 bytes. The 282 matched intermediate groups carry no cleanup credit. Await explicit capacity disposition; no executable Local assignment. Both High findings and all gates remain unchanged.

## Option B · scoped capacity source review

Owner approved a phased R03 ceiling of 26 GiB, first phase 17 GiB only. P7 `8acfeab4332a636cf909c20054209ea6fa48ac7c` (tree `b905773fbc3dffd84dfd44b799080e74d9d6e5dd`) implements the scoped policy and exact reviewed-release requirement; [review request](../../History/M07R/R03/capacity-lv06-b/INDEPENDENT_REVIEW_REQUEST.md) and [evidence](../../History/M07R/R03/capacity-lv06-b/PRIMARY_EVIDENCE.json). 16 new tests and four existing storage tests each passed in both Python modes in an isolated synthetic environment. No full repository or Mac rerun. No release marker, current compiler, Player or acceptance. Default cap remains 16 GiB. No historical retirement. Both High findings and H2 remain open; preserve 5+1 and D5B/P01 execution closed.

## VC-IR-01 · Option B R02 correction

Independent R01 returned two synthetic settlement inconsistencies. P8 `50a8b889f6892fcb680bf9e3cde610ecc59f50f5` uses the existing phase growth limits for every present named root, verifies the phase roster and requires the preceding successful scoped report before further work. Both original probe discrepancies are reproduced on R01 and refused on P8; 10 new tests passed in each Python mode with mocked dependencies. [R02 packet](../../History/M07R/R03/capacity-lv06-b/R02/INDEPENDENT_REVIEW_REQUEST.md). No fresh full suite, Mac build or Player evidence. No release marker or capacity activation; both High findings and human gates remain open.

## VC-IR-01 independent closure and scoped LV06-B release

R02 independent publication `3afe78a74d530aa0fab93d85e6752072e0152d8f` accepted exact P8 at source scope only. 26 tests per Python mode, nine boundary comparisons, 18 planner comparisons and 11 synthetic driver checks passed; no additional material source findings. PI verified the nine source blobs, accepted the exact marker and published the [scoped release](../../History/M07R/R03/capacity-lv06-b/RELEASE.json) and [Local plan](../../History/M07R/R03/capacity-lv06-b/LOCAL_VALIDATION_PLAN.md). Historical projection leaves 414,375,936 bytes under 17 GiB; no live capacity measurement. One current variant build and three cases with two read-only replays are assigned conditionally on locked admission. No retirement, credit, general cap increase, product acceptance or gate advancement. Both High findings, H2 and 5+1 remain open.

## LV06-B reconciliation and LV07 generation-only proposal · 14 Dec 2026

PI reconciled [LV06-B return](../../History/M07R/R03/fresh-on-lv07/LV06_B_RECONCILIATION.json): 19 report digests, release identity, 26 monitored checkpoints, three distinct Player runs (0, 19, 15), equal read-only replay semantics, 71 prior roots unchanged and 74 total roots. Current scoped native observations accepted as reconciled evidence, not product acceptance. Historical compiler-read proof and coherent VM epoch remain unproven. The supplementary standalone import-path failure and user-authorized adjustment remain recorded. No further operation or retirement authorized by the return.

P9 `c5a5986d874ac7bc587d7bcf5b309414d3a6f6ec` (tree `6757e8a19c7440e7cac1a9cd5ba9cb4212463477`) prepares fresh ON generation on current N3/U/V3, distinct from historical variant reuse: [IR request](../../History/M07R/R03/fresh-on-lv07/INDEPENDENT_REVIEW_REQUEST.md). Fixed 23 GiB scope pending IR; 25 GiB full ON planning-only; 26 GiB ceiling. All 74 roots preserved. Actual fresh compiler graph needed before supervised ordinary ON binding. 15 synthetic tests passed per mode; no actual installation or Editor execution. Both High findings, H2 and 5+1 remain open. No Local assignment or release.

## LV07 independent source acceptance and released generation-only continuation · 14 Dec 2026

Independent publication `450f0db2c92961fc00380e1b27512abe4391ce1a` returned PassFreshOnGenerationSourceOnly for P9 `c5a5986d874ac7bc587d7bcf5b309414d3a6f6ec`, no material findings. PI verified the source roster, five Python blobs, six review-artifact digests, eight native source blob identities and archived allocation projection. The independent 15/15 focused and 13/13 synthetic lifecycle results in each mode retain their source-only scope. See [review](../../History/M07R/R03/fresh-on-lv07/INDEPENDENT_REVIEW.md), [release](../../History/M07R/R03/fresh-on-lv07/RELEASE.json) and [Local plan](../../History/M07R/R03/fresh-on-lv07/LOCAL_VALIDATION_PLAN.md). Scope: 23 GiB generation-only after locked admission, 74 prior roots unchanged, 531 expected regression methods in each mode, one real current ON installation/Editor generation and read-only actual compiler-consumer inspection. Preserve actual graph and failed artifacts; no retry, Player, supervised rebuild, ordinary loads, OFF or retirement. Full ON 25 GiB planning-only, 26 GiB future ceiling, ordinary 16 GiB. No current generation evidence yet; both High findings and human gates remain open.

## LV07 blocked before admission · 14 Dec 2026

LV07 return `9b66227009c06ccb23421a7bd36dbb1b65bd29a6`: all 74 prior roots present, 73 allocation rows equal, one control down 897,024 bytes. No preflight, regression, fresh installation, compiler, signature or Player ran. PI verified five published records, exact release/workspace and changed row, and prepared [read-only custody audit](../../History/M07R/R03/fresh-on-lv07/CUSTODY/LOCAL_VALIDATION_PLAN.md) at `4a9c9d84bfedd798f77fc4f87e7771c2cc504838`. New standalone synthetic tests 12/12 in each mode. The two nonempty embedded error excerpts do not reproduce their original sealed stream hashes; verify actual archived originals if available. No cap activation or rebaseline, no cleanup credit, no retirement. Prior evidence retains its scope; both High findings and H2 remain open.

## LV07 custody reconciled and exact accounting proposed · 14 Dec 2026

LV custody return `d616ee407361c847ab9326ed74cbc8a02f66fcd1` matched 3,017 sealed files and no unbound files; retained signature and S fixture/trace passed, 74 rows stable during audit. PI checked 11 published digests, 12 command records and original stderr commitments reported matched by Mac. Sole allocation difference 897,024 bytes remains; historical unsealed contents and cause unknown. See [reconciliation](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/CUSTODY_RECONCILIATION.json). P10 `2ff700831ea18aa460b18d77eb6a058fcf407982` tree `78043cf219499612457da96a25ddca7585c4a8f0` proposes one exact reviewed allocation disposition with no capacity credit and fresh matching custody on each sample; original strict route retained. 15 synthetic tests per mode passed with stand-ins. [Review request](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/INDEPENDENT_REVIEW_REQUEST.md). No installation, generation, cap activation, acceptance or Local assignment. Both High findings and H2 remain open.

## LV07-R02 accounting independent acceptance and released generation-only continuation · 14 Dec 2026

Independent publication `0fd411078b5ff9ae2c4ce29c06e045e77be49c74` returned PassLV07AllocationAccountingSourceOnly for exact P10 `2ff700831ea18aa460b18d77eb6a058fcf407982`, tree `78043cf219499612457da96a25ddca7585c4a8f0`. PI verified seven source blobs, six independent artifact digests, six archived basis digests and exact composition roster. IR reports 15 accounting and 12 custody tests plus eight composition cases per mode; no fresh Mac run. [Review](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/INDEPENDENT_REVIEW.md) · [Release](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/RELEASE.json) · [Local plan](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/LOCAL_VALIDATION_PLAN.md). Preserve blocked original LV07 and all 74 roots, exact matching live custody and 897,024-byte conservative charge at every scoped sample; no credit. One fresh Release ON generation after locked 23 GiB admission, 558 expected regressions each mode plus policy and observer. No new current generation result, Player, supervised build, OFF or acceptance. H2 and both High findings remain open.
