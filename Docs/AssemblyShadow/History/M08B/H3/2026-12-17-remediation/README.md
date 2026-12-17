# H3 第一轮整改 · 2026-12-17

[第一轮裁决](../2026-12-17-round-1/H3-Decision.json)仍为 **Failed**。本记录提交限定的 macOS arm64、Unity 2022.3.62f2、未签名 Development 联合准入复验结果。由 Owner 决定是否发起同门复审。未授权交付给运行时。

## 固定输入

| 仓库 | 生成及主复验版本 |
|---|---|
| hybridclr_demo | 4c6a00cd9b0d124d7c4e49e7e0347be59c813eba |
| hybridclr_unity | 5ee5c3b6b6819c0ce41ec07080b241489340315d |
| hybridclr | 722a7736edf39094d76759aab1b0c1c6039c3870 |
| il2cpp_plus | c029e431527cc4da89c6bb373397d465f9da738b |

下列 UUID 均相对于外部 .assembly-shadow-outputs。每项原始结果与命令的摘要见相应 JSON。主作业从 Git 导出工程，加入同版 M07Admission.cs 及历史固定 M00 镜像。保留现场九项 R03IR 暂停修改，均未导入。补充作业使用主工程的隔离副本，改动详见 recipe，单独列示。

| 作业 | 索引 | 结果 |
|---|---|---|
| 07699da3-c76b-4757-a833-e7d3b2d3a40c | [主作业](controls.json) | 新建 ON 基线，P05、P04、P01、P02、P03 分别 Analyze、Prepare、独立 Reopen。24 次 Editor 调用成功，含两次负例批处理 |
| 9ff30060-c714-4f6d-af56-082c26de9de9 | [EditMode](editmode.json) | 固定包导出，784 项通过，零失败及跳过 |
| a1377d7e-48eb-439c-9237-a161bd6ae458 | [隔离正对照](relocation.json)、[泛型](generic.json) | 使用负例后复原的基线，P01 成功重开。新增泛型需求在 Prepare 被拒绝 |
| 3183e5ba-2dd9-4811-b2a2-6617567527ee | [P04 符号](symbols.json) | 启用符号，两个入口各验证缺失、等长变化、恢复后正常通过 |

## 四项处置

### H3-01 · 正式发布边界

[Prepare 十项](negative-Prepare.tsv)和[Reopen 十三项](negative-Reopen.tsv)逐行记录入口、用例、实际错误码、变异前后摘要、变异后长度、无 ready 断言与根目录。各阶段在一个 Editor 内逐例直接调用正式入口，精确捕获预期异常，恢复字节后再运行下一项。日志记录具体原因。每例均检查目标目录及 ready 文件，整批核对副本与原件。两次进程返回 0 代表断言成功。原 P05 正对照及负例的候选均来自实际成功的 Prepare。

| 回归项 | 观察及范围 |
|---|---|
| 缺包、混包、等长资源变化 | 两个入口均拒绝，DeliveryResourceBinding。候选 bundle 本身变化在 Reopen 触发 DeliveryCandidate。另有九项离线检查。旧版严格增量失败保留原版本 |
| 错误库存与原生映像 | 生成库存文件变化触发 GenerationOutputMutation，原生映像变化触发 WorkflowBridgeLink。未把损坏文件的拒绝认作可解析的新 ABI 实测 |
| 缺少泛型支持 | 移去链接的 mscorlib，触发 LinkedFileHashMismatch。删除候选元数据触发 DeliveryCandidate。另在 R00PerformanceWitness 内引入 List&lt;int&gt;，分析成功，AOT 类型集合新增一项，官方 Prepare 退出 1，DeliveryGenericDemand，无候选或 ready |
| 元数据容量 | 实际编译带 32 MiB 嵌入资源的普通 DLL，两个入口均在单文件上限 DeliveryOrdinaryCapacity 拒绝。当前最多一份普通镜像、五份闭包及三份补充元数据，逐份上限 32 MiB，合计上界 288 MiB，达不到 512 MiB。六个普通与闭包槽也达不到 8192。总量与索引边界取本轮 SupplementalEnvelopeIncludesOrdinaryAndClosure、ImageCountBoundariesAreAllOrNothingAndPreserveOrder 和 AlreadyReservedImageIdsRemainConsumedOnFailure 的直接测试，未声称实机耗尽 |
| 累积闭包与过滤 | P01–P05 加载数 1/3/5/1/1。移去候选 DLL 触发 DeliveryCandidate。P01 计划多出目录时双读取拒绝。FrozenPlayerFilterPolicySeparatesAuxiliariesAndOrdinaryHotUpdates 实测过滤规则。Harbor v1/v2 仅作背景 |
| 新签名、struct、reverse 容量与布局 | 本轮 StructuralAbiCoverageIgnoresLocalIdsButRequiresCapacityAndLayout、CoverageRequiresInstalledKeyAbiAndSlots 等直接测试，正例逐包重算布局。非空 reverse、calli 与全部布局反例未在真实 Player 上重演 |

本次不将旧套件计为 E5 的 ReusedAudited。能重用的是未改变的 H2 决策边界。历史失败、不同版本的中断验证和早期 Harbor 冒烟仅供追溯。

### H3-02 · 测试源码归属

pinned_tests.py 以 git archive 导出独立包，运行前后核对全部文件、版本及工作区差异，核对 Unity 日志实际解析路径。原始 package.tar、demo.tar、source.json、project.json、inputs.json、results.json、edit.log、edit.xml 均保留。过滤器为 HybridCLR.Editor.AssemblyShadow.Tests。历史 780 项不推断版本。首次独立导出 017777de-2a7f-43a7-b2af-31f30517e4ae 对应前版 7a9aa0b，783 项通过，一项因缺少 M01 素材跳过。补齐真实场景、脚本、资源和 GUID 后，最终版覆盖历史全部 780 个名称及四个新符号用例。

### H3-03 · 固定普通镜像

仅支持已校验的固定镜像集合。旧计划保留语义相等要求，新计划固定 kind，必须同时满足物理摘要、程序集身份和已批准的编译模式语义。安装、原始分析、重新生成的需求、基线预算、清单逐项核对。实际镜像为 4608 字节，SHA-256 为 9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27。普通镜像变大一字节、等长替换、缺失及超单项上限在两个入口均被拒绝。编译副本和过滤副本可以有独立 MVID。未来消费方必须在加载之前验证即将使用的私有字节与清单吻合。

### H3-04 · 符号契约

includePdbInDevelopmentPatch 仅控制分析与旧版输出中 DLL 旁的可用 PDB。编译快照保留捕获证据，开发候选和最终内容均排除符号。两次 P04 的定义、变化根、加载顺序与语义哈希一致，重编译后 MVID 和 DLL 哈希不同。未捕获路径按可选处理，有四项直接用例。已捕获的文件缺失或改变时，两个入口分别触发 FileNotFoundException 和 SnapshotPdbMismatch，无 ready。恢复后才发布。

## 保留事项

- R1–R3 延续 H2 的 Verified Replace、保守 V1 和原始物理装箱约束。排除 raw Stage、任意保留句柄及显式非零大小配对开放泛型。保留跨平台、资源错配、终止、并发、重启和恢复复验责任。H1 RSS 增加约 18–19 MiB、R02 首次分配慢约 24%、四次 warm 认证失败、装箱检查成本未测，无生产 SLA。
- R4 原始 ON 应用在 ScriptingAssemblies.json 处仍未通过严格签名检查，退出 1，原件与 strict-signature.txt 已留存。未改签、启动或发行。依赖可运行性前需先修复签名顺序并重验原件。
- R5 未验证 Consistent 注册、实际页分配、运行时布局、事务或激活。保留空 reverse 和 calli 表、顺序误拒与跨目录限制。P01 隔离副本首次严格字节比较失败。交付文件一致，deployment.json 仅 coverage.required 不同。两边重算的生成记录排除来源路径及其派生哈希后相等，未修改原凭证。
- R6 未签名开发凭证不认证发布者。回退时停止消费新凭证，在独立工程使用旧基线和匹配工具。M09、X02、激活与发行关闭。

## 独立复核和提交范围

[复核索引](reviews.json)保存 8 份协调回执的版本与 SHA-256。IR 099a6127 和 LV 26683403 已分别比对源码、四个作业的实物及草稿。IR 建议就这五个补丁的限定记录提交同门复审。LV 建议明确下列范围，保留第一次比较失败，区分控制台观察值与独立留存的退出状态。两方均未裁决 Gate。

| 项目 | Fresh 正式入口 | Fresh 直接测试或检查 | NotRun，保留范围 |
|---|---|---|---|
| H3-01 资源与闭包 | P01–05 正例，P05 缺包、混包、等长变化，候选漏 DLL、漏元数据、包被换 | 目录、哈希、图、额外计划目录、候选不完整、过滤策略 | Harbor v2 漏 A1 的独立新版全链，最终版严格增量场景重演 |
| H3-01 native、布局 | 库存文件、实际原生库不匹配，五包布局报告 | struct 映射、键与 ABI、reverse 槽容量、过滤角色 | 语义有效但新增不兼容签名的完整构建、非空 reverse 表、非序列化布局变化的整链重演 |
| H3-01 泛型及容量 | 链接提供者移除、真实新增泛型需求、普通 DLL 超限 | 索引、合计字节边界 | 超出本五包上界的 512 MiB、8192 槽整链溢出 |
| H3-02 | 独立导出固定源码的真实 EditMode | XML 名称、归档及实际加载包核对 | 历史 780 项的事后版本归属 |
| H3-03 | 固定镜像选择及三类变化拒绝 | [库存与需求身份](ordinary.json) | 可变普通集合、运行时装载 |
| H3-04 | 同一 P04 开关及声明过的符号缺失、修改、恢复 | 未声明 PDB 的开关行为 | 编译器从未生成可选 PDB 的真实整链 |

全部正式结果和直接测试取自本轮，E5 ReusedAudited 计数为零。这里请求复审的是四项整改及其适用范围。表内 NotRun 未计为通过，也不推定 Owner 已接受放宽。

## 复现和保管

在上述固定提交的四仓工作区持有 PI 锁，使用新的 V2 作业 UUID。以 Unity.app/Contents/MacOS/Unity 为第二参数。命令从 demo 根目录执行。

    python3 -B Tools/AssemblyShadow/M08/pinned_tests.py <suite-uuid> <Unity>
    python3 -B Tools/AssemblyShadow/M08/m07_admission.py <job-uuid> <Unity> setup
    python3 -B Tools/AssemblyShadow/M08/m07_admission.py <job-uuid> <Unity> P05
    python3 -B Tools/AssemblyShadow/M08/m07_admission.py <job-uuid> <Unity> P04 P01 P02 P03

审计记录中的主作业有两次 V2 阶段前暂停。P05 已完成正常重开并准备好副本，在负例与恢复调用前暂停，随后从 [resume.py](recipe/resume.py) 续跑。P03 分析完成后从 Prepare 续跑。两次均未重复已完成的 Editor 调用。日志与 .args 逐对保留。实际安装、基线、补丁、反例副本均保留，派生 Library 缓存按 V2 处理。

补充脚本取自本次记录目录，使用相同的生成提交，不要把文档提交当生成输入。环境变量 m 为 Unity.app/Contents，k 为已完成的主作业绝对路径，extra 与 more 是输出池下两个独立的新 UUID 目录路径。recipe/extra.py setup control generic 运行隔离对照与泛型反例，recipe/more.py setup symbols 运行匹配符号测试。仅这几个参数参与复验。所有脚本均需保留原始失败，避免重复使用已有作业。

[原始隔离脚本](recipe/extra-original.py)的严格相等断言发生在正常重开后，泛型用例在原作业单独执行。PI 看到泛型 Prepare 的启动器输出码 1，原始 wrapper 未单独存储该数字。留存的异常日志、分析与未发布目录是独立可核对的拒绝依据。[复现修正版](recipe/extra.py)的 compare 已在原记录上复跑，输出严格不等及有限归一化一致。补充脚本中未执行的 native 分支不构成证据。
