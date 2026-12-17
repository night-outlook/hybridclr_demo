# Hybrid Assembly Shadow · H2 Gate Review

2026-12-16 · GateReviewer · Owner-initiated review · Decision pending

## Review basis and procedure

I reviewed the frozen four-repository mainline under `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r`. The governing documents are `Docs/AssemblyShadow/Plan/HUMAN_REVIEW_GATES.md` §§2, 5, 11, `DESIGN.md` §§3, 5–9, 11, the R02 and R03 stage plans, `EVIDENCE_CONTRACT.md` §E5, the H1 and R02 decisions, the R03 owner disposition of 8 October and the 12 December retirement of irrecoverable original-S proof. The assessment covers conservative Replace / NativeLayoutAdmissionV1. The owner deferred structural expansion to X02 and classified development timings as observational. The other identity and safety obligations remain in force.

| Repository | Frozen HEAD |
|---|---|
| hybridclr_demo | ce406821dacbe26bc6ed48675141fd88f1fe0402 |
| hybridclr | 44dac41db5a110623f9cac7754eb2d3969628023 |
| hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| il2cpp_plus | ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe |

The demo IR input was `39b2b15259e28e51c59d9f5984d89b1659113f44`. Its successor changed three documents. I checked the four change lists in changes.json against Git and the subsequent P05 driver and documentation delta. The sibling TSVs compare H1 to this snapshot without rename detection. The demo list excludes Docs, including historical evidence. review-index.json records the endpoints, evidence locations and hashes, actual package identities, process joins and exclusions. The nine paused demo status entries are outside the snapshot. No source, historical evidence, coordination state or approval flag was edited.

**Execution boundary.** I reran offline verification and unit tests only. No new installation, Unity generation, native Player build, Player launch, controlled D5B/P01 action, cleanup or milestone transition occurred. The test suite enables host object checks. These are separate from Player execution.

### Independent checks

- Matched the controlled installation 475ea1f5 receipt to the installed copy and rehashed all 1,028 listed files against both disk and the two native repositories. The three additional files are the receipt, generated version file and diagnostic probe. The installation used demo `19c4157fe3291697f2cce35829f525ad8a59c29c`, package 8.14.1, Unity 2022.3.62f2, StandaloneOSX arm64. This is diagnostic custody. The settlement records admitted=false. Resource input demo is `8ac200632eb1eef7b9634198a8a85d084aafdeb2`. The frozen reference uses HybridCLR 1d2df7c36 and VM a6e0b39c5. Generation, derived and reference roles have separate identities.
- Reran `python3 -B -O -m Tools.AssemblyShadow.Maintenance.TerminalEvidence.verify_cohort15 INDEX_DIRECTORY` from the main demo. The index is the directory of records.zip in review-index.json. Strict codesign checks, actual input and output joins, link selections, 12 packages, 3,704 actions, 90 unique process records and 10,027 shared resource inputs passed. I also joined all 90 archived result digests to runs.json and checked 38,223 distinct ZIP names. The OFF action 424 clock reversal of 2.049999 seconds excludes wall-clock timing inference.
- Matched both final IR/LV receipts and every public hash listed by IR 2a350919. Verified 59 retained file hashes. Independently parsed the applied Editor XML from pi-59-32e3e4fe, SHA-256 `68cde9994fae23d1f8fe16f88219fbe9c97061a07092d7f31475c79662c38ecf`. All 755 case names matched and passed, including the actual script GUID resource test.
- In Tools/AssemblyShadow/R03IR, ran the 12 modules listed in tests.json using R03_HOST_OBJECTS=1 and Python unittest under -B and -B -O. Both passed 87/87. Repeated both modes resolving the modified helper imports from Git 39b2b1525 in memory. Both passed 87/87 without skips. This separates the paused local edits from the conclusions.
- Read the additional controls.zip directly. Verified its hash, CRC, four command PID/group and early receipt joins, stream/request/mapping hashes and outcomes. 14977 returned 705. 14982/14986/14990 exited 1 on length, length and missing file respectively with zero operations, snapshots or initializer events. PID 14912 belongs to the failed relocation and is excluded. The 94 admitted observations include expected refusals.

### Design to evidence crosswalk

| Gate question | Implementation traced | Evidence and scope |
|---|---|---|
| One active world and Unity identity | Assembly.cpp:53–101, AssemblyShadow.cpp:2234–2267, Image.cpp:148,248,327,437, AssemblyShadowTypeResolver.cpp:821–859 | Logical enumeration resolves and deduplicates, image aliases preserve registration, physical method guards remain separate. C01/03, D02, M07 alias and resource checks support the measured identities. |
| Staging, closure and publication | StagedAssembly.cpp:418–497, AssemblyShadow.cpp:836–888,1368–1580,2295–2338 | Private initialization, closure and use rechecks precede publication. B00/B04/B00/B05/B00 final states 6/8/6/9/6. Both cuts read state 5. readerActive is 0 then 1. Each cut has 3,367 inventory rows, code 20 and RestartRequired. These are sampled projections, not a whole-VM census. |
| Identity and execution | Runtime.cpp:651–673, Reflection.cpp:178–220,290–321, AssemblyShadow.cpp:2341–2478, AssemblyShadowTypeResolver.cpp:217–240,860–905 | C03/D02 moved slot returns 42. C04/D03 deny physical owner. LV03 covers direct and nested modifier orders. W00–09 cover coordinated caller changes. See H2-01 and H2-04. |
| Allocation and layout | AssemblyShadowAllocationProof.h:103–177, AssemblyShadowTypeResolver.cpp:460–488,527–585,616–690,908–979, Object.cpp:99–157, Array.cpp:21–176 | Generation and physical class key, cold metadata lock, immutable hit and mutable baseline checks. C02/D01, C08–10 reject 16. C07 returns 41. C03/C07 instrumented warm windows record 10,000 hits with zero proof attempts. Probe-off behavior carries no cache certificate. See H2-02 and H2-03. |
| Safety closure and target order | ShadowPatchManifestBuilder.cs:60–95, AssemblyReferenceGraph.cs:20–63,152–244, AssemblyShadow.cpp:1375–1406 | Installed baseline supplies roots, historical and declared edges feed reverse closure, target references feed order. C05 succeeds and C06 refuses 13. W08/W09 refuse 13/14. Ordinary consumers are planner refusals. Retained G covers return to baseline at its own pins. |
| Regression impact | R03-exit-matrix.md:51–97, R03-reuse.md, R01EarlyStartup.cs:84,574–600, M07EarlyStartupHandoff.cs:14–57 | M00–02 selected identity, manifest and graph checks. M03–05 publication, allocation, oversize 23, mismatch 24, four validation 15 refusals. M06 has 72 untimed checks in 12 R00 runs. M07 has 14 cases with P04/P05 704/705 and OFF. Four positive and six negative early startups complete the 36 resource launches. |
| Terminal and restart boundaries | AssemblyShadow.cpp:548–575,1510–1580,2341–2609, AssemblyShadowTerminalRejection.h | Captured 15 and initializer 19 reach state 9. Paired control 0 and failure 19 distinguish healthy execution and denied side effects. Baseline owner 21, resolution 13 and the engine callback are separate roles. B04/B05 each precede fresh positive startup. |

## 审查发现与关闭条件

以下三项为源码审查发现，第四项为证据缺口。均未在本次审查中启动新 Player 复现。反例描述的是待验证的输入和分支，不代表已经观察到错误业务执行。

### H2-01 · 高 · 未修复 · 逻辑方法键丢失调用约定

R03-evolution-semantics.md 第 33 行要求保留调用约定。Editor 的 EvolutionSignature.cs:104–108 写入 CallingConvention。HybridCLR 的 InterpreterImage.cpp:3039–3083 读取 rawSigFlags 后只用 GENERIC 位解析参数，1813–1816 保存的 SignatureKind 未区分默认调用和 VARARG。VM 的 AssemblyShadowLogicalMethod.h:141–178 固定写入 managed-default，方法属性和实现属性比较也无法恢复签名头。AssemblyShadowTypeResolver.cpp:31–49 对 AOT 侧仅使用现存描述符。ShadowWarmupValidator.cs:38 的检查只覆盖所选预热项，ShadowPatchManifestBuilder.cs 第 80 行允许无预热配置。

在声明类型、名称、固定参数、返回值和方法属性一致时，默认调用与可变参数定义可能产生相同的原生键。风险发生在旧反射描述映射到新定义时。现有移动槽位和修饰符测试未覆盖此差异。未证明发生了旧 AOT 地址执行。

**关闭条件**　在定义解码或准入阶段保留并验证调用约定，无法证明时明确拒绝。覆盖默认与 VARARG 双向变化、HasThis 与 static 不一致、无预热条目、同形普通对照及旧句柄映射。确认拒绝发生在缓存与调用前，并重跑 C03/D02、修饰符和普通 OFF 受影响路径。

### H2-02 · 高 · 未修复 · 值类型装箱缺少原始物理来源检查

R02-allocation-cache-and-guards.md:34 明确要求拒绝携带旧 baseline 值类型的装箱。il2cpp-api.cpp:1113–1115 将 klass 和 data 交给 Object::Box。Object.cpp:99–108 只在引用类型分支检查已有对象。值类型先替换 typeInfo，再由第 125–150 行按目标类型读取和复制原始 val。AssemblyShadow.cpp:2637–2645 记录的是解析结果。AssemblyShadowTypeResolver.cpp:918–935 对不同类做布局证明，但兼容布局不能说明输入字节由活动类型产生。

当旧值类型尚未触发使用记录且布局完全匹配时，此路径没有针对旧输入的独立拒绝。已有初始化或不兼容布局可能先触发其他拒绝。普通 new 的兼容重定向、活动值装箱和旧对象 clone 测试不能分别回答这个问题。

**关闭条件**　在重映射前检查装箱输入的原始 owner 和嵌套成分。用兼容布局的旧 struct、Nullable、闭合泛型、冷路径和缓存命中验证拒绝并确认无目标对象产生。活动值、普通 AOT 值、合法新分配和 OFF 应保持原行为。若上层已有不可绕过的拒绝，须给出入口覆盖和实测证据。

### H2-03 · 高 · 未修复 · 开放泛型的 ClassSize 变化可能跳过发布前证明

NativeLayoutAdmissionValidator.cs:122–123,150–154 将 ClassSize 差异标为 NativeInstanceSizeRequired 且要求发布前原生证明。InterpreterImage.cpp:2146–2158 读取该元数据。AssemblyShadowTypeResolver.cpp:591–605,616–633 在声明、接口、packing 和字段形状一致的泛型分支直接返回 false。这里 false 表示没有计入 changed，调用方第 808–810 行继续验证。后面的物理大小比较未执行。第 744–766 行对活动泛型递归检查定义和参数，第 561–575 行的 structural 分支不比较实例大小。完整构造类作为缓存键无法补齐这项证明。

待验证的组合是已有泛型定义仅改变 ClassSize，字段、约束、布局种类与 packing 均不变。L15 的常规类和泛型增字段拒绝分别覆盖了其中一部分。当前证据不足以证明该组合在发布前被拒绝，也没有证据表明实际发生了布局损坏。

**关闭条件**　在 V1 先拒绝无法证明的泛型大小变化，或提供与实际变化绑定的发布前证明。增加该组合和未变化对照，核查 Editor、Validate、generation、发布状态和不同构造类型的首次及重复分配。无需启动 X02。

### H2-04 · 中 · 证据未闭合 · 旧 J 组不能独立证明当前分派路径

EVIDENCE_CONTRACT.md:42–46 要求 InterpreterImage.cpp 变更后重新执行依赖真实加载器的相关用例。提交 64dcc503c 的 Handoff/LOCAL_VALIDATION.md:5–25 将 J00–05 绑定到 HybridCLR c3c232023、VM e8cf62aab。后者与 1268dd417 的 libil2cpp 树相同。当前版本变更了定义解码、泛型驻留及原生逻辑键。R03-exit-matrix.md:49,69–71 保留了旧版本结果。当前 C03/D02、LV03、W 和 M06 分别证明若干相邻行为，仍缺少旧指针调用后栈帧精确归属、保存的闭合接口接收者、旧委托绑定和失败后再次调用的同等断言映射。

**关闭条件**　先将已具备的当前记录逐项映射至 J00–05 的断言，补跑剩余受影响分支。重点核对 J00/01 构造和接收者身份、J02 旧绑定及拒绝后计数、J03/04 直接与旧指针异常帧、J05 发布前使用。每项关联实际包、PID、原始记录及恢复状态。旧记录保留原结论，无需重建原 S。

## 历史问题与剩余风险

- **IR-R03-01 / IR-R03-02**　认可已测替代包及指定终止入口的限定关闭。保留原 S 不可恢复的编译与映射缺口、两份原始资源包签名失败、原 ON 图缺失和非连续驻留观察。不得部署原始失败包。B1 首错样本不能证明 V2 认证、全局一致快照、直接 AOT 拦截、完整关停或崩溃恢复。
- **资源交付**　首次搬迁失败发生在早期成功后的路径匹配。须在交付前绑定 capsule、fixture、DLL 和 bundle 的路径与哈希。现有三个拒绝只走长度和文件缺失分支，等长错内容只有源码检查。最小资源重建集未证明。
- **性能和内存**　H1 对 R01 的 P01/P03 基准前 RSS 分别增加 18.2109/19.1563 MiB。R02 批次 I 的 34/34 通过，暖分配改善约 91%，但首次分配慢 24.70%/23.90%，ON 无补丁重复分配慢 15.85%，反射慢 4.57%/7.31%，闭合泛型慢 6.76%/6.71%。R02 相对 H1 最大正向 RSS 中位差约 0.430 MiB，不能抵消前项。四份既往暖态证书仍失败。来源为 H1 HUMAN_REVIEW_DECISION.md 和 R02 I_R02_ACCEPTANCE_DECISION.md。上述数据仅供研发阶段判断。
- **范围**　仅 macOS arm64 开发配置和选定回归。完整旧套件、多平台、生产预算、任意并发交错、断电恢复、未证明的持久句柄与互操作均无全面结论。X01、X02、D5B/P01 与后续人工 Gate 维持原边界。

## 审查结论

**建议裁决 Failed，保留在 H2。** 此建议不改变人工状态。前三项涉及身份、旧值使用与 V1 准入，第四项关系到现版本支持声明。现有延期决定没有覆盖这些问题。建议先修复或以等价证据排除，按变更影响重测，再由独立审查复核同一 Gate。最终裁决由负责人记录。本次未批准 R03，也未启动 M08A。

回退时扣留不匹配的包和清单。终止失败后停止业务启动，以新进程使用最后验证的 baseline 与配套资源、回执及设置。保留原始失败和本次证据，禁止在已失败进程内恢复业务。
