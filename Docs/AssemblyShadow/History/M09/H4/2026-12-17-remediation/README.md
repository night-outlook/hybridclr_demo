# H4 第一轮整改与复核材料

[首轮 Failed](../2026-12-17-round-1/H4-Decision.json) 仍生效。以下为 PI 的整改证据。负责人保留 H4 最终裁决权。未进入 M10、X02 或发行。

[四仓、构建与可执行文件](pins.json) · [索引](run/index.json) · [逐进程记录](run/processes.json) · [交付](run/deliveries.json) · [PI 交叉检查](checks/checked-r2.txt) · [源码和链接核对](checks/joins-r2.txt)

原始根目录为 /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs/a1c9c840-a797-468e-8b7f-bba95e4528ec。按 processes.json 的 path 读取同名前缀的 trace、native、diagnostics、state、slots、pending、log、stdio 及父目录 runs.jsonl。私钥已删除。公钥复读三个索引文件逐字节一致。281 个独立进程、3,281 对快照。正常 194，原生拒绝 29，交接或业务停止 19，强杀 39。另有 8 项启动前拒绝。四个包 P01、P03、P05、InitFail 均由新工程分析、准备和独立进程重开。103 例 Mono 回归与真实 Player 分开计。

构建由 183b269d4 导出并完成，随后同进程导入 M08 同名 evidence 模块失败，见 checks/fresh.log。没有启动 Player。5521ff796 将矩阵改为独立解释器。本轮实测通过单独受监督的 matrix.py 对同一原始构建首次启动并完整归档，未重跑从零构建到子进程的单命令。Runner 改动均在导出项目外。原始签名失败保留，开发副本临时签名后严格验证通过。测试方法和假设见 Tools/AssemblyShadow/M09/README.md。

| 项目 | 改动与验证 | 证据位置 |
|---|---|---|
| H4-01 | 待验签禁用原文先持久化。已捕获后发生错误停止选择，重启复验，先清空双指针并同步序号再清标记。Ready 和 LKG 各 11 组，110 次启动。复制、刷新、关闭、重试、日志替换、同步、清理、强杀后离线恢复到基线，旧包仍拒绝，更高序号 P03 可安装。 | boundaries/ready-*、good-*、disable。restarts 下 capture、both、bad-signature、expired、unreadable。checks/dispose2.log 为单独的真实输入流 Dispose 抛错。 |
| H4-02 | 先保存 BusinessStarted，Healthy 替换并同步后删除备份才提交。删除前异常按中断恢复，之后日志或确认失败不逆转结果。有无 P01 各 7 组，35 次启动。提交前恢复 P01 或基线，提交后重启为 P03。 | boundaries/empty-*、prior-*，restarts 下 backup、restore、conflict、same。Mono 另测完全缺失 Healthy 行。 |
| H4-03 | 真实非空重复 Stage 在两次成功后返回 5，保留 50,688 字节。四次成功后缺员 Validate 经协调器返回 11，保留 117,248 字节。状态 2、代次 0、处置 1。注册后不 Abort、不回退、无业务，均退出 1，后继 P01 成功。 | mixed/repeat 三进程 23653、23671、23689，mixed/validate 为 23628、23646、23663。stage0 至 stage4 保留。Failed 注入仅属夹具。 |
| H4-04 | 直接导出记录归档哈希和四仓版本，换源须提供初始版本与精确差异。校验通过后整体发布目录。新任务完成最终索引，历史真实换源任务重建 113 条记录。两条路径各四项缺失或矛盾输入均被拒绝。 | checks/provenance-r2b.txt、replacement-index.json、run/index.json，历史原始根见 pins.json。 |

补充复读可从 demo 根目录执行 python3 -B 加 checks/joins-r2.py 或 checks/review-r2.py 的完整路径，再传入本轮原始根目录。Mono 证据目录为协调区 maintenance/m09/monoR2 和 close2-r2。注入点位于调用边界，Healthy 和 OK 在写行后抛错。并未制造内核 fsync 错误或断电。捕获前无法持久化时须由投递方阻止离线恢复并可靠重投，实测由监督进程执行。私有单写根、同策略同版本读取是前提。

## 未决风险

- R1 限 Verified Replace、保守 V1、原始物理装箱身份。排除 raw Stage、任意保留句柄和显式非零大小的配对开放泛型。
- R2 仅本机 macOS arm64 开发配置和固定普通镜像。真实网络、其他平台、并发、缺失回调、长期业务健康及 P05 字段 705 读回未验证。
- R3 H1 RSS 增加约 18–19 MiB，R02 首次分配慢约 24%，四次 warm 认证失败，装箱成本未量化，无生产 SLA。
- R4 首轮两份及本轮原始应用严格验签失败。临时重签只用于本地开发，仍须修正签名顺序并验证原件。
- R5 新原生版本已跑本轮矩阵，实际页耗尽、非空 reverse/calli、更多布局迁移、所有线程终止及更广运行时行为未证。正常退出 194/194 份日志在 MemoryLeaks 输出后各出现 14 条 IL2CPP Free after allocator was destroyed。首轮主矩阵为 77/77 同样现象。保留待查，未证明释放正确或已发生泄漏。
- R6 依赖测试密钥、私有目录、本地时钟、投递重试。发行信任、实际映射身份、外部防回滚序号下限、快照回退保护、断电持久性未证。

## 独立复核

[IR](review/b72f6a8c-9e30-4c9a-8d6a-47a8d6e5f133.json) 和 [LV](review/1254c89b-1565-4fc9-af72-5fb90527b1f4.json) 以 demo 205240784c8e68500b5941139b89ecf0fc84744f 及 pins.json 中另三仓为准。IR 确认 H4-01 至 H4-04 满足限定关闭条件，LV 独立核证后建议同一范围复审。两方均只读复核已有实测。合并命令修复后未整程重跑，也未强制中断归档写出。首轮失败、日志、未测项和 R1–R6 保留。仅移交原 GateReviewer 第二轮审查，等待负责人裁决。
