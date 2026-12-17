# Hybrid Assembly Shadow · H3 round 2

GateReviewer · 2026-12-17 Pacific · Owner-directed re-review relayed by the registered PI · Pending owner decision

## Question and scope

Can the five measured unsigned Development packages serve as M09 engineering inputs under the existing H2 restrictions? I reviewed the decision, closure tests and immutable report in Docs/AssemblyShadow/History/M08B/H3/2026-12-17-round-1, HUMAN_REVIEW_GATES.md §§2, 6 and 11, DESIGN.md §§1–3 and 10–12, M08A and M08B, EVIDENCE_CONTRACT.md §E5 and the M09 consumer boundary. I applied the four original closure tests to new evidence. No historical test was credited as ReusedAudited. H3 round 1 remains Failed until the owner issues a superseding decision.

Unity 2022.3.62f2, StandaloneOSX arm64, IL2CPP Development, P01–P05, one fixed ordinary image and a single ON baseline. No source, historical receipt, coordination or gate changes. No Unity, Player, activation, signing, promotion or push. I independently ran offline readbacks, copied-input checks and read-only codesign verification.

| Repository | Review HEAD | Executable input |
|---|---|---|
| hybridclr_demo | 0839c2c2c50843a2327bad541ad0bb0cb2abc319 | 4c6a00cd9b0d124d7c4e49e7e0347be59c813eba |
| hybridclr_unity | 5ee5c3b6b6819c0ce41ec07080b241489340315d | same |
| hybridclr | 722a7736edf39094d76759aab1b0c1c6039c3870 | same |
| il2cpp_plus | c029e431527cc4da89c6bb373397d465f9da738b | same |

## Custody and independent review

The live workspaces match these heads. The demo delta after generation consists of records, scripts archived as evidence and status documents. The nine paused R03IR items were excluded. Two TSVs list changes since the first review. Neither native head changed. I verified the first decision (SHA-256 e2f10363799c3a24026b960064a83dfb553cefaca41def8610aa7e09f6b7291e), original report (ef4ab4a622ef7e732db42c17fa5fcc67e8197382b7cc105237f3ae8b9a4a698b), and the full 16-file remediation set under 2026-12-17-remediation (SHA256SUMS digest 112cf74b4bc940132f818dcb1ef566b4bc7ec70e58120ca32dcf6027b4b9f7a5). I read the recipes, TSVs and records and checked the live copies of all eight indexed receipts. The embedded final records match the registered sessions.

- IR 099a6127-20bd-4b32-a4c9-d08ed0065ba1 reconciled the bounded evidence. LV 26683403-8c8b-4552-9d81-666b58096e23 requested explicit coverage, retention of the initial comparison failure, and attribution of the numeric exit. All three caveats are addressed in the handoff and retained here. No receipt decides the gate.
- Main job 07699da3-c76b-4757-a833-e7d3b2d3a40c. All 1,324 tracked Git export files and the staged adapter match generation blobs. I joined 1,028 installation receipt entries to pinned sources. The 1,025 ordinary source entries also matched installed bytes. Three generated files in that list had changed as allowed by PinnedSourceInstaller.cs lines 471–487. I verified the linked bridge separately. Build GUID 062677bfc6f544179bfeef63542a5039. Baseline SHA-256 1970c79e8872874c6aba355c61b13a42574fee3425a7b4648bd3249ec3f368c6. GameAssembly.dylib SHA-256 d01b3de2ad91886f7b10eab7e185385e3f802b6b073f26f237f4438d3711502b. The original app and frozen native copy agree. Cache retirement and before/after hashes do not reconstruct every compiler read.
- The 24 primary Editor argument/log pairs and two pause/resume boundaries remain attributable to this job. P05 settings match the preserved original after backup restoration. The different intermediate serialization is retained. I checked the complete copied baseline, P05 analysis and pre-existing Reopen candidate against the originals after rejection. The P01 relocated success is a supplemental control. It does not stand in for an unmodified P05 publication inside the negative harness.

## Review of the publishing path

I retraced the flow through ShadowPlayerWorkflow, ShadowWorkflow, ShadowPatchManifestBuilder, ShadowGenerationPlan, ShadowDelivery, ShadowLinkedBridge and the pinned native reservation and registration boundaries. The legacy builders retain the inventoried Player exclusion. A compile or analysis result remains NotDeployable. The new fixed plan is also marked NotDeployable. Prepare and Reopen converge on one derivation path, recheck fixed files, input seals, linked inventory, target snapshot, policy, load order, layout, generic support and catalog, and write a ready receipt only after committing and rehashing content. I found no additional official writer for this profile.

From the recorded roots I recomputed reverse reachability over baseline and target dependencies and checked provider ordering against target edges. The 11 closure DLL occurrences matched their snapshots, analysis and capacity rows. I checked the linked layout report joins and the native revalidation flag, both staging analyses, distinct prepare/reopen process IDs, five candidate and final inventories and receipt hashes. The 33 catalogued payload file occurrences per set match. I did not recompute semantic roots from IL or execute native layout proofs.

| Patch | Roots | Closure DLLs | Required / shipped bundles | DLL budget bytes |
|---|---:|---:|---:|---:|
| P01 | 1 | 1 | 0 / 0 | 2,513,408 |
| P02 | 1 | 3 | 0 / 0 | 2,564,608 |
| P03 | 3 | 5 | 0 / 0 | 2,613,760 |
| P04 | 1 | 1 | 0 / 0 | 2,513,408 |
| P05 | 1 | 1 | 5 / 7 | 2,513,408 |

The totals include the fixed ordinary input and 2,466,304 bytes of linked Consistent metadata. They exclude resource bytes. P01–P04 keep seven baseline catalog entries. P05 explicitly replaces all seven. I rechecked bundle hashes, receipt, assets, dependency edges, exact selection and nine offline rejection cases. Runtime contract, installed inventory and toolchain identities remain common to the five main rows. Per-patch evidence and snapshots remain separate.

I compared the arm64 library marker, generated source and linked key/target pairs for 4,295 managed-to-native rows, 2,042 native-to-managed rows, 837 adjust thunks and 1,332 struct mappings. I checked terminators and per-demand key, structural ABI and capacity coverage. Reverse and calli were empty. The three linked providers match their packaged bytes. The native heads retain H2 rules. Consistent metadata registration in hybridclr/metadata/Assembly.cpp and staged reservations in il2cpp_plus/libil2cpp/vm/AssemblyShadow.cpp have no fresh runtime witness here.

## H3-01 coverage and adjudication basis

Tools/AssemblyShadow/M08/M07Admission.cs lines 50–129 calls the public methods directly with isolated copies. I reconstructed every original and changed hash, absence, length and receipt row from retained sources. The exact expected exception, directory assertions and log entry agree for every row. Prepare PID 47589 and Reopen PID 47762 each ran multiple assertions in one Editor. Successful wrapper completion means expected rejections were observed. These are 23 cases across two processes. No valid ready marker remained. Each Reopen case started with a genuine pending candidate.

| Obligation | Fresh evidence | Limit |
|---|---|---|
| Ordinary image | Growth, equal-length replacement and removal, both phases | Fixed collection only |
| Capacity | Both phases rejected a 33,557,504-byte managed DLL at DeliveryOrdinaryCapacity | Single-file guard only. The selected inputs cannot exceed 9 × 32 MiB = 288 MiB or six ordinary/closure slots. The 512 MiB and 8,192 limits have direct boundary tests only |
| Generic support | Missing linked provider in both phases, removed candidate metadata in Reopen, one new List<int> requirement rejected in Prepare | No successful generic candidate existed for Reopen |
| Inventory / native | Both phases caught a changed bridge file and altered native library | Byte mismatch proves integrity checks. A valid newly incompatible native signature, nonempty reverse slots and structural changes lack new full builds |
| Bundles | Missing, mixed and same-length replacement on both paths, plus modified candidate in Reopen | Early resource-tree or candidate checks triggered. No new strict delta replay |
| Closure / filtering | Candidate DLL removal in Reopen, five exact positive closure joins, plan directory rejection and direct role tests | No fresh Harbor v2 missing-A1 or accidental filter deletion end-to-end run |
| Layout | All five reports and linked snapshots joined | No fresh nonserialized-layout failure through the whole workflow |

The remaining M08B cases are explicit scope decisions. The changed fixed-image and symbol paths have fresh positive and rejection coverage. The unexercised broader shapes cannot be counted as covered. A general-purpose approval of M08B is unsupported.

Job a1377d7e-48eb-439c-9237-a161bd6ae458 supplied both the restored baseline control and the new generic demand. I verified the original and modified sources, analysis, exact type-only delta, DeliveryGenericDemand in the Prepare log and absence of candidate or final output. The numeric exit 1 was observed by PI. The original wrapper did not persist it independently.

The relocated P01 strict comparison failed. I reproduced the mismatch and independently rederived plan, AOT inventory, bridge and generic output hashes using their domain prefixes and original serialized bytes. Substituting the two exact source roots and resulting hash values reproduced the four records byte-for-byte for both phases. All payload bytes agree. Only coverage.required differs in deployment.json. This explains the different receipt hashes without modifying them. Never treat a normalized comparison as permission to reuse a ready receipt.

## H3-02 through H3-04 evidence

- Job 9ff30060-c714-4f6d-af56-082c26de9de9. Tools/AssemblyShadow/M08/pinned_tests.py captured source status, Git trees, archives, file inventories, command, resolved package path, XML and log. All 590 package and 118 demo archive files matched Git blobs, and 11 additional fixture files matched the pinned demo. The retained package tree and initially captured asset hashes agree. The filtered EditMode run exited 0 with 784 unique passes and no skips. XML full names include all historical 780 plus four symbol cases. The earlier 017777de-2a7f-43a7-b2af-31f30517e4ae run retains 783 passes and one skip. Neither earlier execution is relabelled.
- ShadowWorkflowGeneration.cs lines 18–52 selects guarded physical inputs. ShadowGenerationPlan.cs lines 135–215 enforces exact provider identity and approved compiler semantics on reopen. Legacy generation retains semantic equality. ShadowBaselineManifestBuilder.cs lines 12–30 and ShadowDelivery.cs lines 195–218, 257–273 and 335–355 join reservation, original and rebuilt demand. The fixed M00 image is 4,608 bytes, SHA-256 9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27. The app, binding copy, installed plan, 15 target plans, provider catalogs and five deployment selections agree. The distinct compiler and filtered copies were not substituted for the physical image.
- ShadowPatchManifestBuilder.cs lines 33–36 and 165–170, AssemblyShadowSettingsProvider.cs lines 54–55 and ShadowDelivery.cs lines 38–40, 197 and 328 agree on optional symbol copying. Job 3183e5ba-2dd9-4811-b2a2-6617567527ee used the exact recorded adapter change. P04 off/on semantic hashes match. Independent compiles produced different DLL hashes, MVIDs and PDB hashes. Both kept compiler evidence, only the enabled analysis copied the PDB, and neither delivered symbols. Both public calls rejected missing and altered declared PDBs before successful restoration controls. The never-captured case has direct tests only.

## Findings 与处置建议

| 编号 | 建议 | 依据及边界 |
|---|---|---|
| H3-01 高 | 限定范围关闭，需 Owner 明确接受未覆盖项 | 两个正式入口共 23 项拒绝，另有新增泛型需求在 Prepare 被拒。原先缺少的发布前证据已补齐。其余未跑的完整场景保留为 R2、R5，不计通过 |
| H3-02 中 | 关闭 | 新的 784 项测试已绑定固定源码、实际加载路径和原始结果。历史 780 项仍保留原归属限制 |
| H3-03 中 | 限固定集合关闭 | 普通镜像选择、需求、预算、清单使用同一份物理字节。未开放可变集合或证明运行时实际装载 |
| H3-04 低 | 关闭 | 设置和清单明确区分分析符号与交付内容。开关、已声明符号丢失及变化均有对照 |

**新增问题**　本轮未发现限定范围内新的阻塞项。跨目录严格比较失败及原件签名失败继续保留，不计为通过。若要求通用 M08B 验收，则 H3-01 仍需补齐上表的全链路负例。

## 剩余风险

- **R1**　延续 H2 的 Verified Replace、保守 V1 和原始物理装箱身份限制。排除 raw Stage、任意保留句柄、显式非零大小的配对开放泛型。
- **R2**　仅覆盖本次平台、固定普通镜像和五份补丁。扩展前须补验对应的新签名、布局、过滤、累计闭包、严格增量、资源错配、终止、并发、重启和恢复场景。
- **R3**　H1 RSS 增加约 18–19 MiB，R02 首次分配慢约 24%，四次 warm 认证失败。装箱保护成本未定量，无生产 SLA。
- **R4**　本轮对新 ON 原件独立执行只读严格签名校验，退出 1。on.log 第 66352、66395 行显示签名后修改 ScriptingAssemblies.json。修正顺序并重新验证最终原件后才能依赖其可运行或发行状态。
- **R5**　Consistent 注册、页分配、原生布局复核、事务和激活未验证。保留空 reverse/calli、顺序误拒、跨目录凭证不等及真实容量边界未整链触发的限制。
- **R6**　未签名 ready 凭证无法认证发布者。M09 必须独立验证来源、实际装载字节、完整版本及恢复行为。回滚使用相匹配的旧工具和旧基线，保留全部失败原件。

## 审查结论

**建议 PassedWithExplicitDeferredRisk，仅限上述五包的未签名 Development 联合准入，等待 Owner 最终裁决。** 该建议要求 Owner 明确接受 H3-01 的限定范围及 R1–R6 的延期边界。R1–R3 延续 H2，R4–R6 尚未获新增接受。若不接受该范围，保留首轮 Failed，补证后再审。当前未变更 Gate，M09、X02、激活及发行仍关闭。即使 Owner 接受本建议，H3 也只允许进入 M09 工程阶段。

## Evidence locator

The adjacent readback.json, linked.json, paired.json and strict.txt preserve the independent results. The local scripts run with python3 -B from /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo using retained inputs and the review-time coordination state. SHA256SUMS covers this report, scripts, outputs and change lists. Review outputs are separate from the first decision and all PI originals.
