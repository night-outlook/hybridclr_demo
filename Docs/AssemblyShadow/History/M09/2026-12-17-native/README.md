# M09 原生启动与恢复实测

**ReadyForHumanReviewGate · 待 H4 人工审查。** [IR 最终回执](review/4a14e468-138d-490f-b638-c1ac5eaf77cc.json)与 [LV 最终回执](review/3bbd54a7-a5fe-4368-b6d1-c1cab5a20153.json)均建议按限定范围提交。H4 尚未裁决。只有负责人明确接受相应范围及剩余风险后才可考虑启动 M10。

[审查版本与变更清单](review-pins.json)以 5d10d4aa0 为 demo 复核提交，包含相对 H3 的四仓修改。四仓本地标签 `assembly-shadow-m09-bootstrap` 标记工程交接。demo 标签额外包含本轮复核回执、清单和状态文档。未推送。两套实测共 128 个进程，1,583 对快照。三份一次性私钥已删除。删除后以公钥重新生成两份证据索引，与归档逐字节相符。

## 判定范围

仅覆盖 Unity 2022.3.62f2、macOS arm64、隔离的 Development ON Player、固定普通镜像、测试密钥及下表中的输入。H3 第二轮结论不变。后续授权仅用于本轮隔离开发验证。未运行 H3 的旧应用，未发布、推送或进入 M10、X02。

[主试验索引](run/primary/index.json)列出四仓精确提交、导出差异及报告哈希。[逐进程记录](run/primary/processes.json)包括实际 PID、输入、跟踪、诊断代次、退出码、状态文件与各证据 SHA-256。[交付清单](run/primary/deliveries.json)绑定每组包、成员与应用。完整记录位于共享输出池的 `1f24c144-c161-41b3-9694-5feab9e46d9b`。各数字前缀对应同一进程的 .log、.stdio、.trace、.native、.diagnostics、.state 文件，强杀额外保存 .paused。无状态文件的早期中断按当时边界解释。

## 关键版本

主试验的 demo 导出始于 bf94f6199，随后按 [delta.json](delta.json) 替换修改的源码，执行安装器重新生成回执。实际 demo 为 9ca634ae7229a524dff13f1c1a6cdd497c267ad6，原生 HybridCLR 为 722a7736edf39094d76759aab1b0c1c6039c3870。Unity 包为 5ee5c3b6b6819c0ce41ec07080b241489340315d，il2cpp_plus 为 c029e431527cc4da89c6bb373397d465f9da738b。应用 GUID 为 2151bca4ca18418ebcee285faa2704ba。每个隔离导出另有 [overlay.json](overlay.json)，包含测试入口、移动到同一 AOT 程序集的 DemoEntry 及生成的公钥文件。实际 Player 只含公钥。初始化器单独修改导出中的两份条件编译文件，分析结束后恢复，保留原始及变更文件的哈希。

[先前失败](prior/index.json)来自另一构建 76a580e2-77ec-41d3-9233-38b030696721。先后发生基线 ID 不合法、普通加载绑定或反射入口未声明。修正后 Unity 回调中启动 P01，Validate 仍报 BaselineAlreadyUsed，状态 3、代次 0。没有 Commit 和业务入口，下一进程恢复基线。P03 Prepare 完成后停止过时的调度器。切换到原生 AfterRuntimeInit 回调后，先冻结选择与提交，再由唯一固定场景接管。原生配置、实际返回状态与严格解析的恢复及诊断信息共同约束业务进入。源码安装回执失配的首次拒绝保留在主试验 on-bound.log，重装记录见 reinstall.log。未改写拒绝条件。

## 主试验结果

113 个独立进程，1,448 对原生快照。77 次正常退出、17 次原生拒绝退出 1、9 次应用失败退出 3、10 次 SIGKILL。每条结果按预期副作用和下次启动选择判定。终止时托管快照可能提前截止。非零退出本身不能证明故障种类。

| 检查 | 观察与限制 |
| --- | --- |
| T09-01 | control 与 single-proof 证明基线、P01 首发及离线重启。mixed/control 还证明从 P01 切至 P03。每进程最多一次发布。业务标记、七个 bundle、prefab、Awake、OnEnable 和文本检查通过后才写 Healthy。 |
| T09-02、03 | negative 与 recovery 记录下载缺失、签名、目标、末字节及首个 DLL 字节损坏。每次两次拒绝，未进入 Begin 或 Stage，当前进程基线成功。另有 [八项启动前拒绝](refusals.json)。最早两次离线断言误用了 Python 异常参数和签名工具输出流，修正后使用新目录重跑。 |
| T09-04、05 | P03 的五个 Stage 逐个传入空字节，实际返回 InvalidArgument。少最后一个成员调用真实 Validate 得到 ClosureMemberMissing。另有重复注册、Validate 后提交前故障及先前基线使用拒绝。实际注册了 Consistent 后不能撤销它，按修订后的保守策略终止并换进程，不在原进程混入基线。 |
| T09-06 | 首两个内部初始化器被资源兼容检查拒绝，保留 InitFail-Analyze.log 与 throw-InitFail-Analyze.log。将异常放在非资源消费者后，两成员完整交付通过。主试验 PID 91344 最后一份快照是 Validated 4、代次 0，随后 CommitStarted、原生拒绝、退出 1。PID 91374 识别中断并恢复 P01。保留 initializer/summary.json 中未取得终止态的失败。LLDB 等待 150 秒超时，未计证。 |
| T09-07 | 交接身份拒绝、预热、资源、入口、健康及健康写入故障均阻止成功标记。应用错误可在原生仍为 Committed 时退出。health-write 人工移除注入的 state.tmp 目录后重启，持久化的 BusinessStarted 被识别为中断。 |
| T09-08 | 强杀点 Verified、Complete、Ready、Starting、CommitStarted、Committed、BusinessStarted、Healthy。Ready 和 Healthy 后重启选 P03，其余恢复 P01。进程强杀不能证明掉电持久性。 |
| T09-09 | resource-proof 中 P05 替换 DLL、目录与七个 bundle，首次和离线启动通过。提交后强杀及资源阶段拒绝均恢复完整 P01。未额外读取字段 705。 |
| T09-10 | Ready 后强杀，下一进程接受更高序号的签名禁用指令。旧 P01 重新投递和离线启动均选择基线。 |

[首次运行器结果](first-runner.json)保留八项日志流断言失败。实际原生拒绝写入 Unity 日志。resume_checks.py 校验同一 PID、退出和状态后只补跑缺失的后继进程。另用新目录完整执行这八组，见[独立重跑](recheck.json)。旧断言失败仍计入历史。

## 信任边界与回滚

构建执行 ShadowAssemblyPolicyValidator，固定入口声明和字节绑定在 bind.py。原始 Unity 应用严格验签因 ScriptingAssemblies.json 被更改而失败。另存 pre-final.app 后对开发应用执行 ad hoc 签名，复核 GameAssembly 未变，严格签名及全文件清单通过后才运行。见 [普通程序集加载守卫](guard.txt)。测试运行业务仅接受本机私有路径的固定导出，签名凭证由同一个开发密钥生成。磁盘哈希不证明每一时刻的映射身份。生产环境需要独立信任根、不可变交付与外部序列下限。

继续保留 [H3 的 R1–R6](../../M08B/H3/2026-12-17-round-2/H3-Decision.json)。R1 限定 Verified Replace、保守 V1 与物理装箱身份。R2 限定当前平台、镜像和所列输入，扩展前复验兼容性、并发、终止和恢复。R3 保留 RSS、CPU、warm 认证及装箱成本风险。R4 原始签名失败未消除。R5 已实测部分事务，未覆盖所有分页与布局极限、空 reverse/calli、严格迁移或平台变体。R6 开发签名和进程恢复不等同于发行授权、设备密钥管理或磁盘快照防回滚。

回滚时停用测试入口，恢复相互匹配的固定宿主、密钥策略、基线、原生运行时、元数据和整套资源。保留失败目录供审查。详见[开发说明](../../../../../Tools/AssemblyShadow/M09/README.md)。

## 终止与容量诊断复验

[诊断索引](run/diagnostic/index.json)、[逐进程证据](run/diagnostic/processes.json)与[交付物](run/diagnostic/deliveries.json)来自同一作业的 diagnostic 子目录。原生 HybridCLR 改为 8e701f6fd4595b27950ec59426766a8706b9dfff。它在失败的 Commit 返回前记录原错误、GetState 返回码、状态和活动代次。其余三仓导出提交与主试验相同，另有 OnProbe 的预算和重复注册故障注入差异，按 overlay 核对。新应用 GUID 为 bcaecc7e180844ffa1d0531736961556。没有将旧主试验计作新二进制的全矩阵回归。

15 个进程，135 对托管路径收集的原生快照。proof/6 和 proof/empty/1 在托管路径最后显示 Validated 4、代次 0 之后，原生接口均写出 `result=19 observed=0 state=9 generation=1`。随后出现终止拒绝和进程退出 1。没有进入 warmup、业务或 Healthy。新进程均发现 CommitStarted 中断，分别恢复 P01 和内置基线。这两条直接记录只证明该应用及所测初始化器，未捕获终止后的完整诊断 JSON，也未证明所有线程都已停止。

容量负例仅向原生 ReserveMetadataBudget 传入一个 9223372036854775807 字节的声明。固定配置单镜像上限 33554432 字节。实测返回 23，状态 2，代次 0，Abort 成功后状态 7，未注册、Stage 或进入业务，重启基线。另一次首次注册成功后重复注册同一提供者返回 5，未 Stage，重启基线。正常 P01 安装和离线启动成功。未分配超大字节数组，未测实际页耗尽、最后一页边界或生产容量。签名及稳定程序集检查在运行前完成。

诊断阶段最初的 x86_64 UPM 启动停在导入之前。用 Unity 随附 server/app.js、arm64 Node 26.5.0 和独立 IPC 重启导入，两个导出的 packages-lock.json 一致。没有改动系统权限。Unity 源码安装、资源构建、Player 和各 Analyze、Prepare、Reopen 参数及日志均按阶段保存。没有读取用户凭证或向外部服务交付应用。

## 复验与原始记录

在共享输出池按 job ID 和子目录定位。仓库内的 ON/build.py 与 ON/matrix.py 为整理后的新作业入口，尚未把合并入口从头重跑。主试验的实际分段命令依次为 build.py、重新安装后 on-early、P01 和 P03 的三个交付阶段、P05 stage 与 restore、consumer 初始化器交付。逐包 seal.py、preflight.py 后用 launch.py、batch.py、recovery.py、resource.py 运行，resume_checks.py 和 recheck 处理首次日志断言。诊断阶段用 diagnostic.py 和 arm_upm.py，P01 单独生成 single，随后 P01 与 InitFail 生成 terminal，执行 observe_campaign.py。完整实际运行器另存 runner-before-cleanup 和 diagnostic/runner；整理后的独立重跑入口使用统一 V2 准入。归档复核命令如下，输出目录必须未存在。

```sh
python3 -B Tools/AssemblyShadow/M09/ON/archive.py "$JOB" "$NEW_PRIMARY"
python3 -B Tools/AssemblyShadow/M09/ON/diagnostic_index.py "$JOB/diagnostic" "$NEW_DIAGNOSTIC"
```

第一份索引中的报告哈希记录生成时点，新输出允许增加报告。原始矩阵和诊断分开复核，不能从末条托管快照推断终止后的原生状态。测试密钥仅限一次构建，复验用公钥，重新生成必须重签。

## 独立复核与处置

[首次网关审查](review/dbd81834-1b9d-4900-b4a8-6993a7fc5f83.json)、[修复复核](review/f04ef8cd-1115-4463-ba3b-48f7d79fac19.json)、[主矩阵 IR](review/c44ed660-9b1c-4e99-90d5-257d30b06dbd.json)和[主矩阵 LV](review/d2095786-e4f4-4e79-8758-a17f8263120d.json)保留每次范围与未决项。最终两份回执优先用于判断是否可以提交人工审查。IR 未发现阻止该范围提交的 High 或 Medium 问题。LV 的角色是独立复算与核证，实际执行由 PI 负责。

| 问题 | 处置与对应检查 |
| --- | --- |
| IR-M09-GATEWAY-01 | 限定范围修复。强制启动前签名准入与磁盘身份核验，错配在启动前被拒。只接受本地隔离运行器的保管假设，映射证明与发行信任仍开放。 |
| IR-M09-GATEWAY-02 | 修复。交接拒绝进入失败处理，应用错误使用明确退出。mixed/handoff 保留真实拒绝和重启。缺失回调、第三方线程与所有外部副作用未穷尽。 |
| IR-M09-GATEWAY-03 | 修复。独立于 Unity 的严格解析器读取实际代次、状态、候选、稳定集、顺序。终止时以原生观察补充，保留托管记录的截止点。 |
| IR-M09-GATEWAY-04 | 修复。签名准入、进程独立的轨迹与终止点、输入哈希和 MVID 对齐。初版退出流错误保留，另有八组独立复测。 |

与 H3 相比，本次仅在新隔离导出上授权激活并观察事务。原生提交后的应用异常与原生 FailedAfterCommit 分开处置，两者都要求新进程。开发密钥、完整应用签名顺序和序列持久化仍需在目标平台及发行链重新验证。审查可据此接受限定范围、要求整改或拒绝；工程标签并非裁决。
