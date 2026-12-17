# Hybrid Assembly Shadow · H2 round 2

GateReviewer · 2026-12-16 Pacific · Owner-initiated same-gate re-review · Owner decision pending

## Review mandate and entry check

The owner authorized a second H2 review once remediation, validation and independent review were complete. I verified these conditions before opening round 2. I applied HUMAN_REVIEW_GATES.md §§2, 5 and 11, DESIGN.md I01–I12, EVIDENCE_CONTRACT.md §E5, the R02/R03 stage plans and the four closure tests in the original report. The scope remains conservative V1 Replace on verified linked-baseline and target inputs. The owner’s first decision remains Failed until superseded. The review grants no execution or promotion.

The original H2-Decision.json and H2-GateReview.md match SHA-256 11028b6df9a92e015e963984e9c31ec0b548bb4e26193ca0f4f30242dce62681 and bea531a276e559add92a38d189ed2d663aca41390d59f3978f2f054530a0c3c7. The PI return is under Docs/AssemblyShadow/History/M07R/H2/2026-12-16-remediation. The four completed receipts matched their live copies and return.json hashes. The LV and IR session IDs match their distinct registered roles. LV 18d1fd0f identified a missing physical OFF control. LV f5ca38da and IR e8af97d4 covered that supplement after IR dce46625 reviewed all four fixes. The two published cohort indexes match the committed copies byte for byte.

## Reviewed baseline and changes

| Repository | Frozen HEAD |
|---|---|
| hybridclr_demo | 49bc07aecef3f8bcf80cbb4701150c727672be78 |
| hybridclr | 722a7736edf39094d76759aab1b0c1c6039c3870 |
| hybridclr_unity | ca86e737fa1d95b141b3e148d09bf5405c5d7308 |
| il2cpp_plus | c029e431527cc4da89c6bb373397d465f9da738b |

The demo candidate f703f269c2392ad465079b0e72105dcd0d725732 differs from the final handoff only in documentation and evidence. The main evidence and OFF supplement have separate generation records. The TSVs contain the round-1-to-round-2 Git deltas. The paused worktree edits were left untouched. See review-index.json for source and package hashes, per-run PID and evidence locators. No repository, coordination state or previous decision was changed.

## Review work and evidence

- Unity 2022.3.62f2, StandaloneOSX arm64 development. Seven main packages and a separate OFF build. Reused the file, graph, compiler, PCH, link, signing and process checks in verify_cohort15 in memory with the two new job lists and a focused-only aggregation. Rehashed the retained binaries and inputs, reran strict deep codesign verification, checked all 8 × 285 actions and 288 archive selections per package. The application and native digests match. No reversed clock entry arose in these eight packages. The earlier OFF clock exception remains historical.
- Compared all 1,028 paths from the earlier installation inventory in each effective native project to current source. 1,025 matched per project. Generated AssemblyManifest.cpp, MethodBridge.cpp and UnityVersion.h are generation-specific and recorded separately. The four changed native inputs matched current source in every build and appeared in the linked input inventories. Instrumented roles and retained Unity generation are distinct from clean production builds.
- Checked both ZIP digests, distinct entries and CRCs, 92 distinct PIDs and nonces, the launch, group exit, request, mapped image, raw and observed records, and 94 referenced DLL hashes including repeat references. Recomputed the recorded results from raw data using the case-specific validators for all 92. Release 14, Debug 3, ordinary OFF 3, probe-disabled Release 14, dispatch 6, methods 40, values 9 and dedicated OFF 3. Cases include expected rejections. No new Player or Unity Editor process was launched.
- Recompiled the host using H2Admission.cs with the AdmissionTests.csproj source list replacing Program.cs in temporary storage under Unity Mono. 35 original and eight added checks passed. Reran test_modifier_generic, test_modifier_cache, test_modifier_limits and test_dispatch_generic, delegate, stack and matrix with R03_HOST_OBJECTS=1 and Python -B with and without -O. Both runs passed 34/34.
- Additional regression check against 11 distinct historical P01–P05 linked and target pairs selected by the admission report DLL digests. Rehashed the files, ran the current RequireManagedDefault over both MethodDef sets and checked for nonzero open generic ClassSize. No new rejection arose. This tests the two changed admission conditions only. The 755 Editor passes, resource runs, earlier B04/B05 and terminal campaign retain their original versions. No claim of current full-resource or full-legacy runtime coverage.
- Excluded PID 39137 at commit checkpoint 145, PIDs 41197/41201 before boxing in prewarm setup, and initial OFF generation d3bf3011. The final warm probes prepare metadata without initializing old classes. Verified the repeated generated player source and bridge, the generated method excerpt in Assembly-CSharp.cpp and its action 313 input. There are five Box calls and four UnBox calls. Only generation 146c6172 receives OFF Player credit.

## Core invariants and regression scope

The changes are confined to two runtime loader files, two VM files, two Editor admission files and demo review tooling. Logical assembly resolution, startup image aliases, closure/load graph construction, publication and recovery state machines retain the round-1 implementation. The modified reader classifies the definition before key construction. The original value guard runs before allocation lookup. Generic layout rejection occurs in private validation. C03/D02, C04/D03, C05/C06 and the layout controls continue to support slot-independent identity, old-owner denial, reversal versus a true cycle and pre-publication rejection. The method, value and J cases cover the changed paths through reflection, generics, allocation, delegates and stack frames.

M00–02 retain selected identity and graph checks. M03–05 have current rejection, publication-state and cache controls. M06 has current targeted dispatch evidence. M07 has the admission delta above, with historical runtime observations only. Changes to executable inputs require fresh runs for current-source claims under E5. The H2 decision is limited to the reviewed core paths. Withhold any mismatched package. After terminal failure use a fresh process with a verified baseline and matching resource receipts. Keep the original failures, tooling and pins for comparison.

## 四项 findings 的复审结果

| 编号 | 结论 | 直接依据 |
|---|---|---|
| H2-01 高 | 建议在已验证的 Replace 入口关闭 | LogicalMethodIdentity.cs:11–19 与 NativeLayoutAdmissionValidator.cs:96–107 逐个验证两侧方法。BlobReader.h:26、InterpreterImage.cpp:1818 与 AssemblyShadowTypeResolver.cpp:44 在返回映射前拒绝不支持的签名。双向 VARARG 和 static/HasThis 冲突在准入阶段拒绝。PID 44592 旧句柄查找冻结错误 13，未返回映射。40 个方法对照复算一致。 |
| H2-02 高 | 建议在保留原始物理类型的装箱入口关闭 | Object.cpp:110 在重映射、读取 Nullable 和复制前检查原始类。PID 44575、44576、44578、44579、44580、44591 冷暖六例均在 Object::Box.value 拒绝，首错 15，状态 9，未产生对象。暖态命中分别为 0/2/2、0/3/3、0/3/3。44574 活动值及普通值通过。51785、51789、51815 的 OFF 日志均确认 41、42、null、43、44。 |
| H2-03 高 | 建议按保守 V1 关闭 | NativeLayoutAdmissionValidator.cs:126–130 和 AssemblyShadowTypeResolver.cpp:631–644 在泛型提前返回前拒绝无法证明的布局。PID 44593 在 Validate 返回 16，状态 8，generation 0，未发布。44574 默认布局的两种 Cell 构造共分配六次。非零显式大小在两侧相同也拒绝。 |
| H2-04 中 | 建议关闭六项指定证据缺口 | 34c9c851 包、1679385e 运行组、PID 30300、30302–30306。J00/01 证明同一接收者、槽位 11/4、结果 42 和空数组身份。J02 旧绑定拒绝后计数仍为 1。J03/04 两条异常路径均解析到活动帧 0/2。J05 返回 15、状态 4、未发布且要求 Abort。 |

## 剩余风险及建议裁决

本轮未发现新的范围内阻塞项。建议裁决 **PassedWithExplicitDeferredRisk**。请负责人明确接受以下研发阶段风险及限制后再关闭 H2。

1. **适用范围**　只允许经过核验的 Replace 输入。裸 Stage 缺少 AOT 原始签名保证。调用者若已替换原始类型，装箱入口无法还原无类型字节的归属。成对开放泛型的显式非零大小不受支持。不得据此扩大到任意旧句柄、X01 或 X02。
2. **回归与恢复**　当前补丁的实测范围限于上述配置。旧版 P05 等长错内容、完整资源与终止流程、任意并发交错、直接 AOT 拦截、完整关停及崩溃恢复均无本轮全面证明。后续对实际交付版本作对应声明前须补齐受影响验证。保留原始签名失败、搬迁失败和历史不可恢复的来源缺口。
3. **性能与内存**　保留 R02 首次分配约慢 24%、无补丁重复分配慢 15.85%、反射与闭合泛型开销，以及 H1 相对 R01 的约 18–19 MiB RSS 增量。四份历史暖态失败记录不变。新增装箱检查的生产开销未定量。须在目标设备另行验证。

负责人裁决前，首轮 Failed 仍有效，R03 未正式验收，M08A 和 X02 保持关闭。本报告不构成发布批准。
