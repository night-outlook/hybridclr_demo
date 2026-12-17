# Hybrid Assembly Shadow · H3 round 1

GateReviewer · 2026-12-17 Pacific · Owner-initiated full review · Pending owner decision

## Mandate and evidence boundaries

I reviewed whether a macOS arm64 Development patch may leave M08B for runtime integration. I used Docs/AssemblyShadow/Plan/HUMAN_REVIEW_GATES.md §§2, 6, 11, DESIGN.md §§1–3, 10–12 and invariants I03–I10/I12, stages/M08A-workflow-and-version-contracts.md and M08B-deployment-admission.md, EVIDENCE_CONTRACT.md §E5 for reuse, and the M09 input boundary. VALIDATION_MATRIX.md describes earlier H1 work. The current handoff and raw evidence establish H3 coverage. H2 round 2 remains PassedWithExplicitDeferredRisk with its four findings closed in their original scope.

I checked the live coordination state and WORKSPACE pins, the three handoff digests, the 28 indexed M08A/B receipts against their recorded roles, heads and SHA-256, and the final IR and LV session identifiers. IR 30b600e8 and LV b296e52b recommended human review within the measured scope. They did not issue a gate decision. The PI handoff is Docs/AssemblyShadow/History/M08B/H3.md. No source, historical evidence, gate state or assignments were changed. I did not start Unity, run a Player, sign, activate, publish or start M09. The nine existing R03IR working-tree entries were excluded.

## Versions and custody

| Repository | Reviewed HEAD | P01–P05 generation |
|---|---|---|
| hybridclr_demo | 9689c4d20bccee100a3c8e0a839724b4e1c66ed2 | 088eadd5df81a4e95d1a51a81b1ad7dc60fb72c3 |
| hybridclr_unity | 04cb75c1aafbb42990ef54e94c38177b24c5fd58 | same |
| hybridclr | 722a7736edf39094d76759aab1b0c1c6039c3870 | same |
| il2cpp_plus | c029e431527cc4da89c6bb373397d465f9da738b | same |

The review checkout is /Users/ah/GitHub/hybridclr/assembly_shadow_h1r. The adjacent TSV files list the 44 demo changes after the H2 decision commit e333b0f40 and 34 package changes after ca86e737. Both native repositories retain the H2 heads. Demo 4bc7c4f5b4653cbcb38a811be9d69393b8ea3359 added offline checks and records. Its subsequent delta is documentation and review indexing. The staged M07Admission.cs matches the generation Git blob. The retained generation pins, installer success, compiler flag HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1, linked receipt, application library and baseline copy agree. The retired installation/cache tree cannot be independently rehashed today. The evidence does not reconstruct every compiler read.

Unity 2022.3.62f2, StandaloneOSX arm64, IL2CPP Development. Job 2c13c05d-e533-4199-a28f-0fdddd0022bb under .assembly-shadow-outputs. Build GUID 2ba6182c56c549da916f66e355feb550. Baseline manifest SHA-256 00551fa94cd70e806c218a5f8e17cb229964c72ad57376b703058f1f043fd902. GameAssembly.dylib SHA-256 c2fc29346c7c5d0b897cb194021e3c3a3032a0491702218478c1ba13ce6c1bff. The separate Editor test job is 70b59722-9072-46e1-9da7-e12d73371a54. Its source attribution is evaluated separately below.

## End-to-end review

1. **Workflow and source inputs.** ShadowPlayerWorkflow.cs lines 25–125 checks profile, source installation and generation state, restores the compiler flag and captures filtered and linked Player inputs. PinnedSourceInstaller.cs lines 165–199 and 247–301 recheck three clean executable repositories. The demo revision is an input reference. Project bytes have a separate seal. ShadowWorkflowInputs.cs includes Assets, Packages, ProjectSettings, installation and generation state. Before/after comparison cannot prove continuous stability. The P02 pause occurred before Prepare. The recovered settings match the original backup. The intermediate reserialization mismatch remains recorded.
2. **Target and closure.** ShadowWorkflow.cs and ShadowPatchManifestBuilder.cs lines 34–191 use one target snapshot, enforce fixed Bootstrap and reflection policy, compare semantic roots, compute the reverse closure and order the target graph. I recomputed reachability from the recorded roots and baseline/target edges, checked every intra-closure target edge against the order, and rehashed all 11 delivered DLL occurrences against their compiler snapshots and budget rows. I did not regenerate semantic hashes from IL. Both staging analyses match the retained analysis trees. P03 has three roots, including Internal and ExtensibilityConsumer, and five loaded assemblies.
3. **Layout and capacity.** NativeLayoutAdmissionSnapshot.cs uses the linked Player and verifies the appropriate forwarding facade. All five layout reports bind the baseline, native hash, target and order. Editor acceptance retains nativeProofExecuted=false and runtimeMustRevalidate=true. No expansion of H2 V1 follows. The profile 2 report charges one ordinary image plus 1/3/5/1/1 closure images. Closure inputs satisfy the 32 MiB individual cap. Three Consistent providers total 2,466,304 bytes per row. The 512 MiB input envelope remains preliminary. In hybridclr, metadata/Assembly.cpp lines 241–280 registers supplemental images separately and InterpreterImage.cpp handles interpreter reservation. In il2cpp_plus, vm/AssemblyShadow.cpp lines 1147–1158 checks reserved DLL length on the staging path. No claim of registration, native page fit or activation follows.
4. **Native capabilities.** I read the retained arm64 Mach-O, checked its inventory marker including facade and generic receipt binding, and matched source keys and linked targets for 4,295 managed-to-native rows, 2,042 native-to-managed rows, 837 adjust thunks and 1,332 struct mappings. All six tables had terminators. Reverse and calli had zero entries. I compared each demand against installed keys, ABI and capacity, checked generic sets and rehashed the linked providers System.Core, UnityEngine.CoreModule and mscorlib. ShadowDelivery.cs lines 246–276 also invokes RequireCoverage and rejects native pointer demand. Generated output cannot increase the installed set. No callable behavior was tested.
5. **Identity.** ShadowWorkflowIdentity.cs separates runtime, inventory, toolchain and build evidence. The first three agree for this cohort. The five snapshots and build evidence differ. The only reviewed cross-tool transition is the directional Settings label change in ShadowWorkflowCompatibility.cs. The analysis demand and rederived coverage receipt hashes differ. Comparison of the plan and resolver rows found sourcePath changes after staging relocation. Recomputed plans agree after excluding source paths and their derived hashes, and the generated bridge bytes agree. The final manifests contain no local user paths.
6. **Resources.** ShadowResourceBaseline.cs lines 143–298 checks compiler evidence, metadata, frozen sources and rebuilt resource index. ShadowDelivery.cs lines 362–442 checks the Unity catalog, paths and direct edges. P01–P04 retain seven baseline entries without bundle payloads. P05 uses one resource compiler snapshot and explicit replacement. The required set is additive-scene, business-scene, mixed-assets, nested-prefab and versioned-prefab. It also ships scriptable-object and serialize-reference. I checked old and new bundle bytes, the selection against sealed analysis, and the nine offline rejection cases on copies. The earlier strict delta failure remains a failure of that mode.
7. **Publication.** ShadowPatchManifestBuilder.Build and BuildWithWarmup share the inventoried-Player refusal, including the embedded marker check. The analysis wrapper is NotDeployable. ShadowDelivery.cs lines 72–157 rederives content, requires distinct Editor identities, compares complete trees, moves the content before writing the final receipt and checks the committed content again. I found no second official writer of development-ready.json for this profile. A receipt in an unsigned directory cannot authenticate a publisher. Accepting arbitrary files or legacy output at runtime would violate the M09 boundary.
8. **Regression and evidence.** All 22 recorded argument/log pairs, baseline index, five candidate and five final content trees matched. The P01 extra directory rejection is in plan-mutation.log line 410. The separate filtered EditMode XML contains 780 passed cases. I checked historical Harbor and interruption records against retained hashes, including earlier table substitution and relocation records. Harbor proved a different fixture, earlier tooling and bootstrap-only ON/OFF launches. Ordinary OFF returned Harbor-ordinary-43 only on a locally re-signed copy. Historical M00 fixed-image, M01–M05 policy and resources, M06 bridge behavior and M07 cases remain distinct from current runtime acceptance. The two earlier interruption points had no ready marker. They do not establish durable crash recovery. No new performance data was collected.

## Measured results

| Patch | Roots | DLLs | Shipped bundles | Metadata envelope bytes | Content file bytes excluding manifest |
|---|---:|---:|---:|---:|---:|
| P01 | 1 | 1 | 0 | 2,513,408 | 2,508,800 |
| P02 | 1 | 3 | 0 | 2,564,608 | 2,560,000 |
| P03 | 3 | 5 | 0 | 2,613,760 | 2,609,152 |
| P04 | 1 | 1 | 0 | 2,513,408 | 2,508,800 |
| P05 | 1 | 1 | 7 | 2,513,408 | 2,536,999 |

The handoff totals measure the DLL envelope, including the ordinary 4,608-byte reservation and excluding bundles. They are unsuitable for download sizing. The arithmetic agrees. The plan mutation, analysis and content readbacks do not replace negative tests at the publication boundary.

## Findings

### H3-01 · 高 · 关键拒绝路径缺少可归属的发布前验证，阻塞

M08B 计划第 42 行要求在发布前拒绝缺少重建资源、缺失目标泛型支持、库存错误及预算越界等输入。现有五个最终作业均走成功路径。P01 目录变异只到计划读取。P05 的九个反例调用 Tools/AssemblyShadow/M08/check_catalog.py 第 17–68 行的离线校验器。ShadowWorkflowTests.cs 第 49–95 行直接调用辅助方法。旧版严格增量拒绝发生在新增全量模式之前。它们无法证明最终版 Prepare 或 Reopen 在这些错误下确实停止发布。

**关闭条件**　逐项对照 M08B 回归清单。对受改动影响的拒绝路径，通过正式入口分别验证缺包或混包、错误 native 库存、缺失泛型提供者、容量超限等情况。保存触发原因、未产生有效 ready 的目录证据和正常对照。未改变的既有用例可按 E5 提交可复用依据。这里发现的是证据缺口，没有观察到错误包已经获准。

### H3-02 · 中 · 780 项测试缺少与最终源码的精确绑定，阻塞其作为最终版本回归证据

m07-final.json 第 1108–1128 行记录 XML、日志和时间。fullcatalog.log 第 30–43、129 行显示独立测试工程引用本地可变包目录。XML 于 06:18:57 UTC 结束，包提交 04cb75c 于 06:19:43 UTC 形成。保留的测试工程配置指向包 822792d 和 demo fe181e9，且 XML 已含 04cb75c 新增的 FullCatalogNeedsExplicitStructuralMode。时间顺序允许测试的是提交前相同内容，现有配置也不能证明运行了旧版本。缺少当时的源码树或等价输入记录，故只能确认 780 项通过。五份补丁的生成版本有独立证据，不受此归属问题影响。

**关闭条件**　补交运行时采集的输入树与最终提交对应证明，或在固定源码、测试工程和配置下重跑受影响的 EditMode 套件。保存实际加载包的版本、工作区差异、过滤器、命令、原始日志及 XML 摘要。不得以修改历史 pin 代替验证。

### H3-03 · 中 · 普通热更新的需求与预算使用不同输入，通用准入范围未封闭

ShadowWorkflowGeneration.cs 第 18–24 行和 ShadowGenerationPlan.cs 第 91–117 行从当前编译取普通 DLL。ShadowDelivery.cs 第 205–209、292–303 行按 Player 基线预留计费，交付只给出 ordinaryBytes，没有逐项列出将使用的普通镜像。AssemblyReferenceGraph.cs 第 223–240 行的变更根只处理 Runtime。角色相同和当前编译语义一致无法约束外部普通镜像大小。样本中的过滤 DLL、M00 固定镜像及目标编译 DLL 哈希不同，均为 4,608 字节，固定镜像另有反射契约。未发现这五包少计，也不能由哈希不同推断语义变化。风险出现在将本流程用于可变普通集合时。

**关闭条件**　若只支持固定普通集合，明确绑定实际装载镜像及其预算，并拒绝不受支持的变化。若支持更新，按实际目标集合统一计算需求、单项和总量，提供消费者可核对的身份。至少加入普通 DLL 增大、等长替换、固定镜像正常对照，证明选择和预算一致。不要强迫语义等价的编译副本与历史固定镜像具有相同 MVID。

### H3-04 · 低 · Development 补丁的 PDB 选项未兑现

AssemblyShadowSettingsProvider.cs 第 54 行暴露 Include PDB in development patches。当前配置开启。ShadowPatchManifestBuilder.cs 第 156–168 行写入分析用 PDB 和摘要，ShadowDelivery.cs 第 284–295 行仅复制闭包 DLL。实查 11 份闭包条目均有分析符号，候选与最终内容均无 PDB。影响调试与性能对照，未发现 DLL 因此损坏。

**关闭条件**　将启用的符号纳入清单和双进程复核，或明确将选项限于分析输出并告知使用者。验证开关两种取值及缺失符号的约定行为。

## 剩余风险

- **R1–R3 延续 H2。** 仅限 Verified Replace 与保守 NativeLayoutAdmissionV1，保留原始装箱身份，排除 raw Stage、任意保留句柄及显式非零大小配对开放泛型。交付、资源错配、终止、并发、重启及平台表现按实际用途复验。保留 H1 RSS 增量 18–19 MiB、R02 首次分配约 +24%、四次 warm 认证失败和装箱保护成本未测。没有生产 SLA。
- **R4 原始应用签名失败。** 本次只读重验 codesign --verify --deep --strict 返回 1。on.log 第 66343、66384 行显示签名后又修改 ScriptingAssemblies.json，对应 Editor/BuildProcessors/PatchScriptingAssemblyList.cs 第 63–70、119–126 行。该问题与开发补丁未签名分属两层。当前范围未要求发行签名，但原件不得作为已验证可运行或可分发的基线。进入相应验证前应修正顺序并重新验证最终原件。
- **R5 运行时仍待证明。** 三份 Consistent 元数据的真实注册、最终页分配、原生布局复核、事务与激活均未运行。reverse 和 calli 表为空，后者在本流程中拒绝。未涵盖其他架构、跨工程完整迁移、并发与断电恢复。依赖图顺序不一致仍可能误拒。
- **R6 信任与回滚。** 开发凭证无发布者认证。不得直接作为运行时信任依据。回退时停止消费新凭证，使用匹配的旧基线与旧工具独立构建，保留首次失败和本轮全部证据。

## 审查结论

**建议 Failed，等待 Owner 最终裁决。** 固定五包的联合准入正例成立，未发现这五包混装、内容损坏或官方发布入口绕行。H3-01、H3-02 使最终变更的拒绝行为和回归证明不完整。H3-03 需明确可执行的范围，H3-04 需修正选项契约。依据人工审查规则第 2 节，修复或明确处置、受影响验证及独立复核后再做同门复审。保持 H3 未通过，M09、X02 与发行关闭。此次审查不替代 Owner 裁决，也未发出 PI 执行指令。

## Reproduction and supporting files

Run python3 -B with the absolute path of readback.py, linked.py or records.py from the review checkout. The scripts use the local sibling output and coordination roots. The offline mutation checker writes only temporary copies under this review folder. The committed demo checker prints manifest IDs to stderr. review-index.json contains the per-patch joins, source revisions and receipt hashes. linked.json contains the linked tables, symbols and test project pins observed at review. records.json identifies the reviewed documents, retained files and separate test run. strict-readback.txt preserves the read-only signature diagnostic. SHA256SUMS covers this report and its supporting files.
