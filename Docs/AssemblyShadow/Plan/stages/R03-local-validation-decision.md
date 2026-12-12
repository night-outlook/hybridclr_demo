# R03 local validation decision record · 2026-12-12

PI source and archive review at demo `9f07e74dfe550f46820da232c811796da2da0634`, hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de`, il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. The following plan does not authorize execution. Both High findings remain open.

## Original S · IR-R03-01

The [committed batch](../../History/M07R/R03/local-validation-20261007-batch-s-evidence-ready/batch) belongs to checkpoint tree `2acdcc0ec3c0f15dea11f99bc9c5d6d0f431de79`, unchanged from `fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b`. The nine ordered archive parts hash to the seal's `23aedcaf54e67a07a93853dcca299ddbc69cc0c1a91b7149e21fd254ea6ae9f6`. Exclude the earlier five-part family.

To reproduce, hash the concatenated part bytes in numeric order. Match the index to the seal, BATCH_EXECUTION to the index and LOCAL_BATCH_RESULT to FILE_TRANSPORT. Compare both cells arrays and every indexed cells/<id>.json by parsed content and indexed file hash. All 90 unique entries agree and record Passed. These are historical outcomes.

For 19 direct cases and four nested producer controls, match build receipt, request and raw hashes, run and case IDs, process ID, command arguments and build role. For 14 resource, ten early and twelve measurement cases, match command hash, PID and declared result path. All 59 distinct PIDs have exactly one archived command each. For every launch the output selected by that command matches the cell and indexed SHA-256. These joins establish consistency of archived records. They cannot independently attest which image ran or which object files contributed to it.

### Independent static review

IR task `63c402a5-e12e-47ef-87cb-293162870f41` narrowed the [November review gap](../../History/M07R/R03/S_Reconciliation/R03_RE_REVIEW_2026-11-04/REPORT.md). For both resource-complete NativeOn and NativeOff GameAssembly.dylib files, IR checked the [two generated sources](../../History/M07R/R03/IR_Remediation/ORIGINAL_S_CAPTURE_OMISSIONS_2026-10-08.md), registration addresses and counts, then compared every table slot to the archived image. Per image, 48,232 generic method pointers, 10,198 invokers and 48,332 four-integer generic mappings agreed. The 101 mappings to null slot zero do not establish callability or a defect.

This resolves the narrow static correspondence question for those images. The original compiler inputs, object-to-link records, capture omissions and actual loaded-image identities remain unproven.
### Owner decision · 2026-12-12

The owner approved retiring irrecoverable historical proof requirements. Stop requiring reconstruction of missing contemporaneous compilation, object/link and process-load evidence for original S as a prerequisite for moving forward. Preserve the nine-part authority, archived matches, omissions, failures and independent findings. Missing historical facts remain unproven. Revisit only if material contemporaneous evidence surfaces. This decision does not authorize deletion of unique records.

IR-R03-01 remains open for replacement evidence. For each affected new build, record source and installed input hashes, generated tables, compiler and SDK identity, compilation and link inputs, final image digest, loaded image and process identity, and the observed result. Capture this during the run, including failures, before releasing intermediates. IR must assess the replacement and its scope independently. IR-R03-02, controlled execution limits and human gates are unchanged.

## Current source · IR-R03-02 and stage coverage

| Claim | Role and observation | Reject or keep open when |
|---|---|---|
| RC1 layout | Compare candidate Release, Debug and reference on incompatible private reference and bounded primitive changes. Inspect pre-publication admission and actual layout. | Incompatible layout reaches publication, or the accepted control fails. |
| RC2 Unity ABI | Resource ON/OFF, Prefab, Scene, bundle, P04 and P05. Compare script identity, lifecycle, settings restoration and rebuilt assets. | Missing reference, stale caches, unexpected mutation or incomplete restoration. |
| RC3 terminal calls | Release and Debug baseline-owner, Release type-resolution and engine-unhandled, OFF ordinary calls. Observe healthy reflection/delegate and AOT side effects before poison. Check first error 21 or 13 as applicable, state 9, rejected calls, unchanged shadow field and canary, engine sentinel and complete diagnostics. | Missing actual attempt, changed first failure, any business side effect, or incomplete external receipt. OFF must retain ordinary call behavior. |
| RC3 variants | Separate Release fixtures for captured generic and initializer control/failure. Observe physical target, native recovery, restart disposition and interrupted writes. Keep D5 C10 ON/OFF window evidence separate. | Generic target unproven, recovery lost, torn output accepted or a probe substituted for the ordinary path. |
| RC4 graph | Reconcile P01–P05, reversed edges, real cycles and restored baseline against both safety closure and target load order. | A target cycle is admitted or baseline restoration leaves roots. |
| RC5 regression | Reuse only impact-reviewed evidence. Rerun affected roles with fresh processes and isolated outputs. Record performance as observational. | Receipt belongs to a different input or an affected path lacks coverage. |
| RC6 provenance | IR checks original S separately and independently reviews the new source → installed inputs → compilation → link → Player → process chain. | Any missing link, replay or uncertain terminal outcome. H2 remains a human decision. |

### Execution order and limits

1. Freeze a clean four-commit snapshot locally, including actual generated inputs, compiler settings and installed content hashes. Replace repeated Web transfer and remote queries only in new work. Preserve historical runners. The old terminal candidate pins hybridclr 4b2774b and il2cpp_plus 8aa8d09. Changing its branch alone is unsound.
2. Reuse the D5Probe/d5c10_link_source_pinset_v1.json inventory for its own scope. All 13 native and three overlay Git blob IDs match. The demo placeholder still requires an independently bound commit. Verify SDK and tool selection, storage peak and workspace exclusivity before a build. D5 requires an isolated project. Never install its overlay into the shared production tree.
3. Keep [P01](../../History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PARENT_DECISION_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) deferred unless the independent observer can attest launch, exact wait, continuity, durable finalization, deadlines and cleanup. F01–07 and review precede F08. F09 and execution permission are separate. Preserve partial evidence on uncertainty and forbid automatic retries. Direct local runs are not approved substitutes.
4. After explicit scope approval, group compatible roles once. Start with the three terminal build roles and five cases above. Add distinct fixtures where inputs differ. Stop dependent launches on build or identity failure. Require independent re-review before H2.

PI ran 268 synthetic/source tests with Python -B. From Tools/AssemblyShadow/R03IR use unittest modules test_terminal_contract, test_terminal_stimulus_scope, test_initializer_recovery and D5Probe.test_d5_c10_native_receipt (127). From D5Probe run test_d5_link_materials and test_d5_window_source_contract with R03_D5C10_DEMO_ROOT and R03_D5C10_NATIVE_ROOT pointing to the demo and il2cpp_plus checkouts (107). The R03IR modules test_audit_s_process_joins, test_s_binary_linkage and test_s_generated_material_audit add 34 host tests. No Unity, installation, native build or Player was run.

### Build and runtime evidence

IR review `c82d0e30-7e74-4661-8168-e722bf10192f` supported separate phases at demo `98a658ebf0cdb26379a76f78c3a984461f7975d4`. The other reviewed commits were hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de` and il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. Freeze all four again for the approved task. This review covered the approach only.

**Prepared locally.** From the pinned demo, use the following under the workspace lock with a new task directory in the output pool. The preparer verifies the local pins twice, copies the authenticated baseline fixtures and terminal sources, and records the project inventory and configuration in prepared.json. It stops before installation. The separate side-effect target belongs to runtime preparation.

```sh
python3 -B Tools/AssemblyShadow/R03IR/prepare_build_only.py --workspace "$SNAPSHOT" --output "$POOL/$TASK" --role candidate-release
```

PI checked Release ON, Debug ON and Release OFF at demo `4f8fc3268`. Each had 15 staged project files with matching digests. Scratch was removed after each check. Host suites covered shadow_tools (25), prepare_build_only (4), build_provenance (27), native_b1_build_roster (11) and h1_compiler_actions (25). Counts are separate from the earlier 268.

**Build-only plan, first trial recorded below.** Start with one isolated Unity 2022.3.62f2 macOS arm64 candidate-release build, diagnostics 2 and the ordinary R03 test probe. Use the [storage policy](../STORAGE_POLICY.md) and an approved snapshot and budget. Exclude D5 overlays, private evidence, auto-run flags, launch callbacks, retries and follow-on scheduling. The historical terminal runner depends on build success alone for dispatch, so an observation failure can still lead to launch.

| Boundary | Required LV record | Existing limitation |
|---|---|---|
| Install | Check actual package resolution. Independently inventory before install, after install before overlay, and after build. Trace source paths to installed bytes and isolate approved probe and generated changes. | R03/build_provenance.py checks the final tree against v2. Its earlier inventory comes from the builder. |
| Compile | Preserve actual tool and SDK identities, working directory, arguments, response bytes and expansion, headers, generated tables, definitions and output object hashes per role. | Bee node summaries and a planned graph cannot prove execution. H1 flag checks require adaptation. |
| Link and sign | Trace objects and archive members into each link, then stripping and signing through final main executable and GameAssembly digests. | The native B1 symbol check alone cannot establish link inputs. Unattributed cache hits remain unproven. |

Test observation failure, missing response files, stale or cross-role objects, post-sign replacement and accidental launch. Stop dependent work on any gap and retain partial evidence. No build receipt grants runtime acceptance.

**Collector integration · 12 Dec 2026.** At demo `cd72ed34b`, PI staged Release, Debug and OFF separately, checked all 16 file digests and three barriers in each project and removed each scratch tree. Mono compiled the helper against the installed Unity 2022.3.62f2 assemblies. The synthetic suites now cover 31 collector and six checkpoint tests alongside the 92 host tests above. From Tools/AssemblyShadow/R03IR run `python3 -B -m unittest test_build_capture test_install_checkpoints`. No live Editor build, native compilation or signing has been observed.

1. [Staging](../../../../Tools/AssemblyShadow/R03IR/install_checkpoints.py) instruments only the isolated R03Build.cs copy and rehashes the source manifest and config. LV creates one [Capture](../../../../Tools/AssemblyShadow/R03IR/build_capture.py) with the retained prepared.json digest. Start `serve(capture, snapshot)` before Editor startup and wait for the fresh checkpoints directory. The [Editor helper](../../../../Tools/AssemblyShadow/R03IR/PlayerProject/R03Checkpoint.cs) reports the package resolved from the installer assembly and waits up to 120 seconds for each nonce acknowledgement. The observer checks native absence before installation, exact installed bytes before the probe and generated changes before BuildPlayer. Any failure stops progression. The package report needs independent corroboration.
2. Deliver serialized begin/end events around actual operations on the same capture. Supply tools, SDK settings, response files and headers. [Link checks](../../../../Tools/AssemblyShadow/R03IR/link_materials.py) join short and BSD extended archive members to observed objects, then require a fresh Apple arm64 link map for archive selection. Direct file lists and explicit -Wl and -Xlinker forwarding are supported. Implicit library search, thin archives, ambiguous members and unknown objects remain unsupported. Preserve raw maps alongside their recorded hashes.
3. Bind a prebuilt launcher to an independently pinned digest. Record file copies, strip, nested image signing, bundle signing and strict deep verification. The final inventory must match the builder receipt. Instrumented projects cannot close on individual image signatures alone. Unsupported mutations and symlinked trees stop collection. Retain the journal tail digest independently. Both buildAccepted and runtimeAcceptance remain false.
4. A live action provider must establish event and header completeness, actual command formats, tool provenance, observer trust and absence of launch. The file handshake coordinates the observer and Editor. It cannot prove these facts. On any observation gap call stop, preserve partial evidence and halt dependent operations without retries.

**Bee events and headers · 12 Dec 2026.** At demo `e7be98903`, the [staged observer](../../../../Tools/AssemblyShadow/R03IR/install_checkpoints.py) adds Clang -MD and preserves CmdLine and NodeIndex from the installed Bee.BinLog completion API. The historical builder stays unchanged. The [event reader](../../../../Tools/AssemblyShadow/R03IR/bee_events.py) runs after the receipt is written. It can collect partial build evidence independently of the final packaging check.

For an authorized build only, LV starts the passive listener below with the independently retained prepared.json SHA-256 before Editor startup. Use the task’s exact role. This listener creates a single-use journal, waits for the three checkpoints and build receipt, then exits. It cannot launch Unity or a Player. The same Capture instance can instead be passed to observe_build in a supervised workflow.

```sh
python3 -B Tools/AssemblyShadow/R03IR/install_checkpoints.py --workspace "$SNAPSHOT" --output "$POOL/$TASK" --role candidate-release --prepared-sha256 "$PREPARED_SHA256"
```

- Correlate fresh Player DAG entries with tundra.log.json runNodeAction and noderesult pairs, then match driver index, command, annotation, output and exit. Reject incomplete native execution, ambiguous results, missing commands and cache gaps. Retain the log, response and dependency bytes by digest. Keep the original DAG and driver observation for rechecking.
- Bind each Clang dependency rule to its object or precompiled header and source. Record resolved files and hashes, declared precompiled-header edges and producer completion order. Missing, stale, redirected project or shared dependency files stop collection. These hashes describe post-build files. They cannot establish what a compiler read earlier. The independent event stream must still establish matching inputs and outputs for closure.
- A read-only compatibility check paired all 615 events in a September local cache. Of 441 planned native nodes, 301 compilations, one precompiled header and one link matched their graph entries. That cache lacks 138 execution pairs and does not qualify. The installed Clang preprocessor emitted a test dependency file with nested headers and an escaped space. Mono compiled the staged builder and helper against the local Unity and HybridCLR assemblies. No Editor or Player ran.
- All three roles staged successfully with 16 files each. The 22 test_bee_events cases bring the host suite to 151. Actual R03 command availability, header sidecar retention, cache behavior, SDK archives, framework resolution and signing coverage still require validation. A journal alone does not close either High finding.

**Runtime, separate decision.** IR must assess a concrete independent observer before launch. Bind a unique launch identity and actual loaded images to sealed build digests, command and nonce. Record the sole waiter, outcome, deadlines, cancellation, durable result closure, failure recovery and quiescence. PID snapshots, launcher reports and later log review alone cannot establish these facts. Both High findings remain open.

### Release feasibility trial

The owner authorized necessary builds and runs on 12 Dec. IR review 6fd067fc-394a-4921-af8a-9d815875a40f supports one ordinary Release ON trial to measure data availability before qualifying an independent observer. LV preflight 026946a0-c5a5-49b2-be0a-0be2b2ad0de6 verified local tools and about 93.5 GiB free. [The supervised entry point](../../../../Tools/AssemblyShadow/R03IR/release_trial.py) stages one isolated project, starts the listener first, then uses R03 unity_command with the R02 supervisor. C++ Release uses Unity Development, diagnostics 2, the ordinary probe and -MD. No automatic retry or Player dispatch.

Budget a 24 GiB peak and 14 GiB retained under the existing pool cap. The estimate allows twice the observed 5.4 GiB for the shared Library and HybridCLRData, plus room for the app, symbols, logs and temporary copies. Recheck capacity under lock. Retain task-local originals through triage. Report failures independently, including partial logs, missing events, unsupported actions and absent headers. A successful trial cannot establish pre-action identity, linked archive membership, signing, runtime behavior or either High finding.

### First Release build and offline recheck

On 12 Dec 2026, LV built the isolated macOS arm64 R03Isolated.app with Unity 2022.3.62f2 (7670c08855a9). This was a C++ Release build with Unity Development, the feature enabled, diagnostics level 2, the R03 probe and Clang -MD. No Player was launched. The build used demo `a618f010c4a6468ac3b9cac7a84800ff77b98691` with the other three commits from the review above. The post-build analysis used demo `03980c613`.

| Evidence | Result |
|---|---|
| Initial task `845b7294-cabd-478d-ac23-f2bb37749edb` | Before install, the Editor added its revision to ProjectVersion.txt. The resulting file was identical to the pinned demo. PI staged those full bytes and made the Editor stop immediately on an explicit checkpoint rejection. |
| New task `b96d1146-b719-4320-bb8b-4114b257f89d` | All three checkpoints acknowledged. Editor exit 0, BuildPipeline Succeeded, zero errors, one warning. CheckSettings logged that the isolated fixture configures no hot update modules. The original trial exited 1 when its collector rejected the dependency order. The journal and trial outcome are unchanged. |
| Recheck | All 615 Bee starts paired with results. All 286 planned native actions matched driver and graph records. These comprised 283 compilations, two precompiled headers and one link. All 283 direct object paths matched the link command. |
| Dependencies | All 285 dependency files parsed, with 2,466 distinct paths including sources. For 146 consumers Clang listed precompiled header inputs before the source. The parser now requires a declared earlier producer, a matching prefix drawn from that producer and its SDK settings, and exactly one occurrence of the translation unit. |
| Artifacts | Verified 1,031 installed files and 22 app files. Two dylib signing copy events and one bundle signing event matched their target lists. The launcher and GameAssembly are arm64. Strict deep codesign verification passed on the retained ad hoc signed app. |

Use the exact original task root as TRIAL. This reads retained outputs and uses temporary space for content checks. It does not run Unity, launch a Player, modify the original journal or grant acceptance.

```sh
python3 -B Tools/AssemblyShadow/R03IR/release_trial.py --recheck --output "$TRIAL"
```

The original trial.json SHA-256 is `b67fdb12b043dde1386b0bfae098e07ffeaf3ddc38067c7a25197f9e8d1a5502`. The original journal tail is `31ff3471cd5e0af631be3dd193309f705c5c4348907801f557259887a9c6ad34`. The launcher SHA-256 is `5c3033a03c135abd68c1603df3b8e16c473ff43b9c00628b64afc884b31de4d1` and GameAssembly.dylib SHA-256 is `d1044543b0a079506cec958fe706809e43fb9ca7865bafdb0792dd09d5a7863e`.

The retained link command names baselib.a and Foundation, Security and CoreFoundation. These records leave pre-action bytes, actual SDK and archive selection, independent signing lineage, loaded images and runtime behavior open. Preserve the successful task tree through independent review and any approved reuse. PI removed regenerable caches from the first failed import and reverified all 26 retained hashes. Together the two tasks occupy about 1.71 GiB of the 16 GiB pool.

IR task `2ba834bd-8291-4731-99ba-072a8ca915b5` independently rehashed all 302 listed files and both command records, checked the event joins and reproduced the offline result. The verdict supports post-build feasibility only. All 209 selected host tests passed. The next step at that point was to map link node 458 to pre-action tool and input identities, actual archive member and framework resolution, and transformations through signing. Do not rebuild solely to repeat the availability check.

### Independent replay and controlled Player observations

The original build above remains unchanged. The following runs used new task directories. The task IDs identify external coordination receipts. [Native replay](../../../../Tools/AssemblyShadow/R03IR/reproduce_release.py) used the original pinned Bee graph, installed tools and retained project inputs. [Package replay](../../../../Tools/AssemblyShadow/R03IR/reproduce_package.py) used the path-preserving relink. These comparisons test reproducibility with declared inputs. They cannot recover what the original processes read at action time.

| LV task | What the comparison established |
|---|---|
| `06a01908-6263-4f78-89d7-8d3aaea6a918` | Every object named by node 458 had one successful producer. LV recorded tools, SDK stubs, archive members and image identities after the build. |
| `4d5d31a2-5408-453c-931c-b4e1ea848668` | Both PCH files and 282 of 283 objects matched. Four bytes differed in the embedded Runtime.cpp build time in node 203. The replay link map and trace recorded all three arm64 baselib object members and the Foundation, Security and CoreFoundation stubs. |
| `25e4b567-b45b-4b95-974d-36a2c33ddba9` | Supplying SOURCE_DATE_EPOCH=1797045653 only to node 203 reproduced the original macro text. All 283 objects and both PCH files matched. Linking in scratch still produced different bytes. |
| `216538d1-f43b-4bdc-8f6c-1ee47a5aa96a` | Rechecked all 283 pairs and linked from the original paths to preserve debug metadata. Linked SHA-256 matched `d492eb1982b6fbfba9ae9f0b2711fdfaba1524c7cfa04e22c029574a8f0a7ccf`. Standalone codesign with 4096-byte pages verified but differed from Unity's signed output. All three comparison failures remain recorded as exit 1. |
| `d8a0ed85-ca7d-4387-a056-53f1aa3be2d4` | Bee actions 460, 695 and 705 produced a strictly verified scratch bundle. All 22 file hashes matched. Info.plist came from the Bee payload. The staging copy of DefaultPreferences.plist was gone, so the comparison reused that file from the original app. File hashes do not cover permissions or extended attributes. |

[Player supervisor](../../../../Tools/AssemblyShadow/R03IR/release_player.py) at demo `3c4342a20` ran the original app under task `70b2bf59-2eb7-4473-a76d-9eee8b604485`. IR review `c6e5685e-5228-44c8-b594-56a615d37282` prompted deadline checks immediately before launch and around mapping samples. All 166 focused host tests passed, including expired launch, late observation and directory sync failure. The supervisor exited zero. PI independently rehashed the saved case outputs and reran both offline verifiers.

| Stimulus | PID | Observations |
|---|---|---|
| baseline-owner | 99197 | Healthy reflection and delegate calls returned 42. After failure 21, reflection, delegate and AOT reflection were rejected. Canary and shadow counters stayed at 1 and 2. |
| type-resolution | 99285 | The same controls and denials passed with first failure 13. Both cases retained their first recovery and complete general diagnostic data. |
| engine-unhandled | 99303 | Native reporting observed the unique sentinel and 11 reports in 107 ms. The managed logger count stayed at one. Native owner quit and normal exit were recorded. The raw classification remains ObservedNotAccepted. |

Each fresh process had a live sample of the launcher, UnityPlayer and GameAssembly by path, device and inode between matching Darwin process identities. All exited zero within budget with no remaining owned group. Each request had a fresh nonce. This establishes point-in-time mappings and bounded diagnostics. It leaves continuous identity, global VM epoch, full shutdown, captured generics, initializer failure, Debug and OFF coverage open. Both High findings and H2 remain open.

Independent Review task `5197e85c-ae58-48d3-8ad0-c5e17c6b840c` confirmed these bounded results, including both strict signatures and the corrected deadline handling. The parent recorded wait and sync outcomes without a second independent witness. For the next Debug and feature-off builds, capture pre-action inputs, tool selection, archive resolution and signing transitions before running fresh controls. Keep generic and initializer fixtures separate.

The [SHA-256 index](R03-release-replay.sha256) uses the local coordination directory as its base. Check it there with `shasum -a 256 -c "$INDEX"` using the absolute index path. After review PI rehashed and checked open handles before retiring 282 identical objects, two identical PCH files from the first replay and the 22-file scratch app. This removed 272 MiB of duplicate allocations. Free space went from 96,606,296 to 96,884,584 KiB. The pool retained 2,084,920 KiB. Exact peak was not measured. Keep the original, mismatches, clock-controlled object set and relink through the next build comparison. Retire the latter two after a verified successor replaces them.

## Per-cell review index

Every row includes the cell checks above. The last column is the remaining independent review scope.

| Cell | Archived match | Independent review |
|---|---|---|
| entry-authority | cell | Inputs and outcome |
| completion-tool-contracts | cell | Inputs and outcome |
| qualification | cell | Inputs and outcome |
| verifier-contracts | cell | Inputs and outcome |
| reference-sources | cell | Inputs and outcome |
| host-baseline-graph | cell | Inputs and outcome |
| host-candidate-graph | cell | Inputs and outcome |
| host-admission | cell | Inputs and outcome |
| player-fixtures | cell | Inputs and outcome |
| prepare-candidate-release | cell | Inputs and outcome |
| build-candidate-release | cell | Generated code, install and link |
| prepare-reference-release | cell | Inputs and outcome |
| build-reference-release | cell | Generated code, install and link |
| prepare-candidate-debug | cell | Inputs and outcome |
| build-candidate-debug | cell | Generated code, install and link |
| prepare-candidate-off | cell | Inputs and outcome |
| build-candidate-off | cell | Generated code, install and link |
| editor-tests | cell | Inputs and outcome |
| C01-baseline | build + request + raw + PID | Loaded image and behavior |
| C02-private-reference | build + request + raw + PID | Loaded image and behavior |
| C03-moved-slot | build + request + raw + PID | Loaded image and behavior |
| C04-old-AOT-guard | build + request + raw + PID | Loaded image and behavior |
| C05-direction-reversal | build + request + raw + PID | Loaded image and behavior |
| C06-actual-target-cycle | build + request + raw + PID | Loaded image and behavior |
| C07-private-primitive-append | build + request + raw + PID | Loaded image and behavior |
| C08-interface-change | build + request + raw + PID | Loaded image and behavior |
| C09-reference-to-value-kind | build + request + raw + PID | Loaded image and behavior |
| C10-field-removal | build + request + raw + PID | Loaded image and behavior |
| R01-baseline | build + request + raw + PID | Loaded image and behavior |
| R02-original-late-layout | build + request + raw + PID | Loaded image and behavior |
| R03-original-slot-lookup | build + request + raw + PID | Loaded image and behavior |
| R04-direction-reversal | build + request + raw + PID | Loaded image and behavior |
| R05-actual-target-cycle | build + request + raw + PID | Loaded image and behavior |
| D01-private-reference | build + request + raw + PID | Loaded image and behavior |
| D02-moved-slot | build + request + raw + PID | Loaded image and behavior |
| D03-old-AOT-guard | build + request + raw + PID | Loaded image and behavior |
| O01-feature-OFF-baseline | build + request + raw + PID | Loaded image and behavior |
| producer-controls | 4 nested build + request + raw + PID | Producer vs loop behavior |
| resource-prepare | cell | Inputs and outcome |
| resource-install | cell | Inputs and outcome |
| resource-compiler | cell | Inputs and outcome |
| resource-bundles | cell | Inputs and outcome |
| resource-player-on | cell | Generated code, install and link |
| resource-player-off | cell | Generated code, install and link |
| resource-p05-prepare | cell | Inputs and outcome |
| resource-p05-compile | cell | Inputs and outcome |
| resource-p05-restore | cell | Inputs and outcome |
| resource-p05-finalize | cell | Inputs and outcome |
| resource-editor | cell | Inputs and outcome |
| resource-input-binding | cell | Inputs and outcome |
| production-entry-integration | cell | Inputs and outcome |
| resource-T07-01-Prefab-P01 | command + PID + raw | Player, raw output and behavior |
| resource-T07-02-Nested-P02 | command + PID + raw | Player, raw output and behavior |
| resource-T07-03-FullClosure-P03 | command + PID + raw | Player, raw output and behavior |
| resource-T07-04-UnityApis-P01 | command + PID + raw | Player, raw output and behavior |
| resource-T07-05-Scriptable-P03 | command + PID + raw | Player, raw output and behavior |
| resource-T07-06-SceneSingle-P01 | command + PID + raw | Player, raw output and behavior |
| resource-T07-07-SceneAdditive-P03 | command + PID + raw | Player, raw output and behavior |
| resource-T07-08-SerializeReference-P03 | command + PID + raw | Player, raw output and behavior |
| resource-T07-09-Messages-P01 | command + PID + raw | Player, raw output and behavior |
| resource-T07-10-Cache-P03 | command + PID + raw | Player, raw output and behavior |
| resource-T07-11-DelayedCatalog-P03 | command + PID + raw | Player, raw output and behavior |
| resource-T07-12-P04-NonSerialized | command + PID + raw | Player, raw output and behavior |
| resource-T07-13-P05-Rebuilt | command + PID + raw | Player, raw output and behavior |
| resource-T07-14-FeatureOff | command + PID + raw | Player, raw output and behavior |
| resource-contracts | cell | Inputs and outcome |
| measure-R00-ON-NoPatch-0 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-NoPatch-1 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-NoPatch-2 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-P01-0 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-P01-1 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-P01-2 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-P03-0 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-P03-1 | command + PID + raw | Player, raw output and behavior |
| measure-R00-ON-P03-2 | command + PID + raw | Player, raw output and behavior |
| measure-R00-OFF-NoPatch-0 | command + PID + raw | Player, raw output and behavior |
| measure-R00-OFF-NoPatch-1 | command + PID + raw | Player, raw output and behavior |
| measure-R00-OFF-NoPatch-2 | command + PID + raw | Player, raw output and behavior |
| measurement-summary | cell | Inputs and outcome |
| early-Control-P03 | command + PID + raw | Player, raw output and behavior |
| early-Control-P01 | command + PID + raw | Player, raw output and behavior |
| early-OrdinaryFirst | command + PID + raw | Player, raw output and behavior |
| early-OrdinaryAfterReserve | command + PID + raw | Player, raw output and behavior |
| early-Oversize | command + PID + raw | Player, raw output and behavior |
| early-Mismatch | command + PID + raw | Player, raw output and behavior |
| early-Type | command + PID + raw | Player, raw output and behavior |
| early-Object | command + PID + raw | Player, raw output and behavior |
| early-Cctor | command + PID + raw | Player, raw output and behavior |
| early-NativeScript | command + PID + raw | Player, raw output and behavior |
| final-authority | cell | Inputs and outcome |
