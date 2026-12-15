# R03 evidence reuse decisions · 14 Dec 2026

PI review for [H2](../HUMAN_REVIEW_GATES.md). Both High findings remain open. These decisions define what a claim can use. They grant no release, retry, scope expansion or acceptance.

## What changed

The evaluated quartet is demo `9099b8160fd710ac0972d563270aa141b5cb7377`, hybridclr `44dac41db5a110623f9cac7754eb2d3969628023`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de` and il2cpp_plus `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe`. Uncommitted files are excluded.

Git trees agree at original S demo `29bb3d4a3`, resource generation `79e006170` and the evaluated demo for Assets (`743ebd691`), Packages (`44fc563e4`) and ProjectSettings (`ec04fc470`). This supports reuse of tracked inputs. Staging, generated assemblies, settings in the staged project, toolchain, signing and runtime still require their own evidence.

From the resource campaign, six hybridclr files changed after `c3c232023` in metadata decoding, modifier pooling, image indexing and generic interning. Two VM files changed after `e8cf62aab` in logical method keys and physical interpreter resolution. Changes to common readers also affect the OFF review. A matching fixture cannot clear native consumers. The [earlier decision](R03-local-validation-decision.md) and local IR receipt `4198fee5-abc3-460b-8a95-7192bbd9b91f` retain the original role pins and omissions.

## Decisions for each launch below

| Decision | Evidence retained and remaining work |
|---|---|
| Release | Keep archived results and later tail observations separately. Verify current admission, moved slots, guards and graph results on a traceable Release package, including producer counterparts. Preserve the C02 timeout and separate replacement observation. The LV09 method probe cannot establish these results with probes off. |
| Comparison | Preserve all five comparator obligations. R01 controls the reference baseline. Compare R02 with C02 for rejection phase, R03 with C03 for slot identity, R04 with C05 for direction and R05 with C06 for cycle rejection. Require the distinct frozen hybridclr `1d2df7c36` and VM `a6e0b39c5` with the reference fixture and an independently traceable build before claiming a differential. Matching error codes alone cannot establish phase. |
| Debug | Retain prior Debug observations. Check Debug-specific generated bridges, flags and affected native paths for D01–03 and the separate terminal baseline. Release results cannot substitute. |
| LV12R | Use the [new OFF record](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/LV07-R03/RECOVERY/LV12R_RESULT.md) only for the measured baseline and two metadata lookups on the LV11 profile. Resource OFF, modifier counts and behavior without probes remain separate. |
| Resource | Keep asset and Editor facts with their input bindings. Current native behavior requires a verified resource package for each feature state, including script identity, callbacks, bundle closure, P04 value 704, P05 value 705 and OFF behavior. |
| Startup | Keep four positive controls and six expected failures. Require actual phase and error evidence for oversize 23, mismatch 24 and four validation failures 15, along with the positive controls on the same supported profile. |
| Timing | Retain the twelve observations under D2. No timing qualification or production performance claim. |

For new resource evidence, preserve ON inputs before OFF generation. Bind each profile to installed sources, compiler and SDK, effective flags, pre-action inputs, generated tables, PCH and object dependencies, link map, archive members, signing steps and final inventory. Require the launcher, UnityPlayer and GameAssembly mappings, request, PID, birth, raw output and settlement for each case. Keep the failed original signatures distinct from the later signed copies. Preserve previous results when an input is missing. No storage exception is active.

## Resource evidence by patch

LV receipt `a40c3d59-3169-4fe5-acd6-d502eeac1d1a` reviewed existing records. PI rehashed all nine cited receipts. These later observations are distinct from the S launches below. Original signatures failed after postprocessing. The 32 ON and four OFF processes used derived packages identified by SHA-256 `48fbbe4be942fb4850b6e70246ff6c5766b232429c55463fd10f72a2e514c830` and `c7c6354cff8170969e52bf6392c3283772b29bfffbcaa071d5a8c52a11f2fbab`, respectively. No complete action-time dependency record exists for either package.

| Patch | Historical fact retained | Current behavior still needed |
|---|---|---|
| P01 | CodeOnly, one requested root and one closure member | Prefab and single-scene loading, Unity API and lifecycle callbacks, script identity |
| P02 | CodeOnly, one root and three members | Nested references, alias preservation and closure |
| P03 | CodeOnly, five requested roots and five members | Full closure, ScriptableObject, additive scene, SerializeReference, cache invalidation and delayed catalog |
| P04 | CodeOnly, one root and one member, observed 704 | Nonserialized field behavior with unchanged assets |
| P05 | One root and one member, observed 705, five required bundles and seven rebuilt | Rebuilt resource compatibility and refusal of stale, missing or mixed inputs. Minimal rebuild remains unproved. |

Keep the 755-case EditMode catalog, seven script GUID checks and exact settings restoration as scoped facts. Historical H M01 remains uncovered. The tracked ProjectSettings.asset SHA-256 is `2ff53cd79e303df0aadaf95aeb436938d55281246b63ade13464775b66504c26`. The digest beginning `b64da7fc` in receipt 06b6f5b1 identifies the restoration record. Editor refusals for P05 DLL-only, P14 and P15 do not establish live refusal.

## Original Mac graph replay

PI ran the read-only `reconcile_graph.run` at the evaluated commit against the [retained graph and integration digests](R03-H2-evidence.md#second-boundary-package-and-migration-checkpoint) using Python with bytecode writes disabled. Loaded the committed versions of prepare_build_only and release_trial in memory to exclude unrelated worktree changes. No Player, Editor or graph host ran.

- Graph root `1578287d-954d-483f-accb-a68f35be4fb1`, results SHA-256 `20489a2430e127aa5139c400c40d6821cd8ab0d48c76ccc40237d1e9be329266`.
- Resource root `da2848f1-d730-46f1-83a7-ef02ad1163ad`, integration verification SHA-256 `0fde6c53188027b9ea5db7a849c67dbe5e42bdb88e2cec2f55d98e966db81ee5`.

Nine pair controls and five resource patches reconciled. P03 requests five roots. Only AssemblyA.Contracts, AssemblyA.Implementation.Internal and AssemblyShadowDemo.ExtensibilityConsumer differ semantically. The checks compare PE references with manifests, include historical edges in reverse safety closure and use target providers for order.

Four in-memory changes from IR `647bf6f6` were rejected individually. Reversing all three P03 orders and member order violated provider ordering. An extra P01 semantic change outside closure failed the baseline comparison. Resetting removed.after to install broke the removed-edge control. Empty cycle.before failed the input check. This is a verifier result. Production consumer behavior, class census completeness and stage review remain separate.

## Original S launch index

Batch tree `e3d8a304ed3eaee788bbe294651d54baa77e4af7` contains 90 passed cells. PI matched 55 individual launches and four cases inside producer-controls to 59 unique command PIDs. The command column resolves to `commands/<number>/command.json` in that tree. For each row the command-selected raw file matched the cell SHA-256. The 23 direct and producer rows also matched request, run ID and build digest. The other 36 matched command hashes and feature-specific executable paths. There were 53 zero exits and six expected exits of one. Historical consistency cannot recover missing live image or compilation evidence.

| Case | Role | PID | Command | Exit | Archived observation | Decision |
|---|---|---:|---|---:|---|---|
| C01-baseline | candidate-release | 64279 | 0089 | 0 | baseline | Release |
| C02-private-reference | candidate-release | 64288 | 0090 | 0 | admission-reject 16 | Release |
| C03-moved-slot | candidate-release | 64290 | 0091 | 0 | success | Release |
| C04-old-AOT-guard | candidate-release | 64292 | 0092 | 0 | success | Release |
| C05-direction-reversal | candidate-release | 64294 | 0093 | 0 | success | Release |
| C06-actual-target-cycle | candidate-release | 64296 | 0094 | 0 | target-cycle 13 | Release |
| C07-private-primitive-append | candidate-release | 64298 | 0095 | 0 | success | Release |
| C08-interface-change | candidate-release | 64300 | 0096 | 0 | admission-reject 16 | Release |
| C09-reference-to-value-kind | candidate-release | 64302 | 0097 | 0 | admission-reject 16 | Release |
| C10-field-removal | candidate-release | 64304 | 0098 | 0 | admission-reject 16 | Release |
| D01-private-reference | candidate-debug | 64316 | 0104 | 0 | admission-reject 16 | Debug |
| D02-moved-slot | candidate-debug | 64319 | 0105 | 0 | success | Debug |
| D03-old-AOT-guard | candidate-debug | 64321 | 0106 | 0 | success | Debug |
| O01-feature-OFF-baseline | candidate-off | 64323 | 0107 | 0 | baseline | LV12R |
| R01-baseline | reference-release | 64306 | 0099 | 0 | baseline | Comparison |
| R02-original-late-layout | reference-release | 64308 | 0100 | 0 | legacy-late-layout 16 | Comparison |
| R03-original-slot-lookup | reference-release | 64310 | 0101 | 0 | legacy-slot | Comparison |
| R04-direction-reversal | reference-release | 64312 | 0102 | 0 | success | Comparison |
| R05-actual-target-cycle | reference-release | 64314 | 0103 | 0 | target-cycle 13 | Comparison |
| early-Cctor | resource-player-on | 75584 | 0161 | 1 | expected rejection | Startup |
| early-Control-P01 | resource-player-on | 74983 | 0154 | 0 | control | Startup |
| early-Control-P03 | resource-player-on | 74885 | 0153 | 0 | control | Startup |
| early-Mismatch | resource-player-on | 75369 | 0158 | 1 | expected rejection | Startup |
| early-NativeScript | resource-player-on | 75655 | 0162 | 1 | expected rejection | Startup |
| early-Object | resource-player-on | 75507 | 0160 | 1 | expected rejection | Startup |
| early-OrdinaryAfterReserve | resource-player-on | 75194 | 0156 | 0 | control | Startup |
| early-OrdinaryFirst | resource-player-on | 75088 | 0155 | 0 | control | Startup |
| early-Oversize | resource-player-on | 75297 | 0157 | 1 | expected rejection | Startup |
| early-Type | resource-player-on | 75437 | 0159 | 1 | expected rejection | Startup |
| measure-R00-OFF-NoPatch-0 | resource-player-off | 74663 | 0150 | 0 | observation | Timing |
| measure-R00-OFF-NoPatch-1 | resource-player-off | 74736 | 0151 | 0 | observation | Timing |
| measure-R00-OFF-NoPatch-2 | resource-player-off | 74807 | 0152 | 0 | observation | Timing |
| measure-R00-ON-NoPatch-0 | resource-player-on | 74007 | 0141 | 0 | observation | Timing |
| measure-R00-ON-NoPatch-1 | resource-player-on | 74078 | 0142 | 0 | observation | Timing |
| measure-R00-ON-NoPatch-2 | resource-player-on | 74153 | 0143 | 0 | observation | Timing |
| measure-R00-ON-P01-0 | resource-player-on | 74227 | 0144 | 0 | observation | Timing |
| measure-R00-ON-P01-1 | resource-player-on | 74300 | 0145 | 0 | observation | Timing |
| measure-R00-ON-P01-2 | resource-player-on | 74372 | 0146 | 0 | observation | Timing |
| measure-R00-ON-P03-0 | resource-player-on | 74445 | 0147 | 0 | observation | Timing |
| measure-R00-ON-P03-1 | resource-player-on | 74520 | 0148 | 0 | observation | Timing |
| measure-R00-ON-P03-2 | resource-player-on | 74591 | 0149 | 0 | observation | Timing |
| PC-C03-moved-slot | candidate-release | 64325 | 0108 | 0 | success | Release |
| PC-C04-old-AOT-guard | candidate-release | 64327 | 0109 | 0 | success | Release |
| PC-C05-direction-reversal | candidate-release | 64329 | 0110 | 0 | success | Release |
| PC-C07-private-primitive-append | candidate-release | 64331 | 0111 | 0 | success | Release |
| resource-T07-01-Prefab-P01 | resource-player-on | 72043 | 0127 | 0 | contract passed | Resource |
| resource-T07-02-Nested-P02 | resource-player-on | 72172 | 0128 | 0 | contract passed | Resource |
| resource-T07-03-FullClosure-P03 | resource-player-on | 72274 | 0129 | 0 | contract passed | Resource |
| resource-T07-04-UnityApis-P01 | resource-player-on | 72375 | 0130 | 0 | contract passed | Resource |
| resource-T07-05-Scriptable-P03 | resource-player-on | 72477 | 0131 | 0 | contract passed | Resource |
| resource-T07-06-SceneSingle-P01 | resource-player-on | 72577 | 0132 | 0 | contract passed | Resource |
| resource-T07-07-SceneAdditive-P03 | resource-player-on | 72679 | 0133 | 0 | contract passed | Resource |
| resource-T07-08-SerializeReference-P03 | resource-player-on | 72779 | 0134 | 0 | contract passed | Resource |
| resource-T07-09-Messages-P01 | resource-player-on | 72879 | 0135 | 0 | contract passed | Resource |
| resource-T07-10-Cache-P03 | resource-player-on | 72981 | 0136 | 0 | contract passed | Resource |
| resource-T07-11-DelayedCatalog-P03 | resource-player-on | 73083 | 0137 | 0 | contract passed | Resource |
| resource-T07-12-P04-NonSerialized | resource-player-on | 73183 | 0138 | 0 | contract passed | Resource |
| resource-T07-13-P05-Rebuilt | resource-player-on | 73286 | 0139 | 0 | contract passed | Resource |
| resource-T07-14-FeatureOff | resource-player-off | 73388 | 0140 | 0 | contract passed | Resource |

## Remaining 34 cells without individual launch rows

- Keep role and input identities. Require action-time evidence before current build credit. `build-candidate-debug`, `build-candidate-off`, `build-candidate-release`, `build-reference-release`, `prepare-candidate-debug`, `prepare-candidate-off`, `prepare-candidate-release`, `prepare-reference-release`, `reference-sources`, `resource-compiler`, `resource-input-binding`, `resource-install`, `resource-player-off`, `resource-player-on`, `resource-prepare`.
- Historical authority only. Revalidate the active contract and prerequisites. `completion-tool-contracts`, `entry-authority`, `final-authority`, `host-admission`, `qualification`, `verifier-contracts`.
- Keep fixture and Editor records at their own pins. Compare generated bytes and transformations before reuse. `editor-tests`, `player-fixtures`, `resource-bundles`, `resource-contracts`, `resource-editor`, `resource-p05-compile`, `resource-p05-finalize`, `resource-p05-prepare`, `resource-p05-restore`.
- Use as graph inputs. Require the production entry and consumer checks separately. `host-baseline-graph`, `host-candidate-graph`, `production-entry-integration`.
- Observational only under D2. `measurement-summary`.
