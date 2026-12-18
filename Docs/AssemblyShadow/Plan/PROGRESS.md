# Assembly Shadow progress

**2026-12-17 · [M10 正式启动](stages/M10-platform-and-integration.md)。** PI 负责平台矩阵和集成，IR 独立审查设计、实现与证据，LV 负责环境核对及实机验证。先确认 Windows x64 执行环境和 Android ARM64 工具链、真机，保留 macOS ARM64 对照。本机固定 Unity 当前仅安装 MacStandaloneSupport。各平台 ON/OFF 验证均为 NotRun。完成跨平台回归和真实业务样本验证后提交 [H5 人工审查](HUMAN_REVIEW_GATES.md)。

**2026-12-17 · H4 第二轮 PassedWithExplicitDeferredRisk。** [负责人最终裁决](../History/M09/H4/2026-12-17-round-2/H4-Decision.json)已生效，取代[首轮 Failed](../History/M09/H4/2026-12-17-round-1/H4-Decision.json)及[完整复审报告](../History/M09/H4/2026-12-17-round-2/H4-ReReview.md)中的待裁决措辞。[四项整改](../History/M09/H4/2026-12-17-remediation/README.md)在限定范围关闭，无新增阻断项。负责人接受 R1–R6 延期并继续跟踪，包括原件严格验签失败和分配器退出警告。X02、激活、发行和推送未授权。

仅限 Unity 2022.3.62f2、macOS 26.5.2 arm64 IL2CPP 隔离 Development ON、固定 M00、实测 P01/P03/P05 和指定故障。使用固定 AOT 入口、私有单写目录、同版本同策略读取器和可信时钟。禁用指令落盘前中断时，监督方须阻止离线启动并可靠重投。旧版读取器不得共用日志。回退须隔离并匹配宿主、运行时、策略、元数据、基线和资源。保留所有失败和未测项。

### 历史进度

**2026-12-17 · 已就绪，待 H4 人工审查。** [M09 原生启动与恢复](../History/M09/2026-12-17-native/README.md)覆盖 macOS arm64 隔离 Development ON。IR 和 LV 均建议按限定范围提交。主试验 113 个进程对应 722a7736，诊断复验 15 个进程对应 8e701f6，后者两次确认原生返回 19、状态 9、代次 1，后继进程分别恢复 P01 和基线。保留 R1–R6、首次失败和 NotRun。未裁决 H4，未进入 M10、X02 或发行。下文为历史记录。

**2026-12-17 · [M09 实施与实测记录](../History/M09/2026-12-17-startup/README.md)**。H4 尚未就绪。Mono 和 macOS arm64 IL2CPP 分别完成 103 次进程启动，每组含 9 次强制终止与后继恢复。事务和业务接口由测试夹具注入。P01–P05 完成 76 个实际成员的离线核对，未激活。固定 AOT 入口仅完成编译检查。保留 [H3 第二轮裁决](../History/M08B/H3/2026-12-17-round-2/H3-Decision.json) 的 R1–R6 和原始签名失败。待隔离 ON 激活授权、真实事务、资源健康与终止恢复验证和独立复核。M10、X02、发布保持关闭。

**2026-12-17 · [M09 正式启动](stages/M09-bootstrap-and-recovery.md)**。PI 先明确固定 AOT 启动流程、验签与完整版本选择，IR 独立审查信任边界和失败状态，LV 规划故障注入与跨进程恢复验证。随后实现启动事务和健康确认，汇总证据提交 [H4 人工审查](HUMAN_REVIEW_GATES.md#7-h4m09-后bootstraptransaction-与-recovery)。沿用 [H3 第二轮裁决](../History/M08B/H3/2026-12-17-round-2/H3-Decision.json)的限定范围及 R1–R6，保留原件签名和跨目录严格比较失败。未授权实际激活、X02 或发行。


**[H2 round 2 · PassedWithExplicitDeferredRisk](../History/M07R/H2/2026-12-16-round-2/README.md)** · 2026-12-16. The owner accepted bounded R03, closed H2-01–04 and accepted R1–R3. X02 remains closed.

## Prior checkpoints

**[2026-12-16 live results](stages/R03-witness.md#live-installation-and-player-observations)** · V2 active. IR-59-03 satisfied for the observed diagnostic installation. Fresh Captured 15, matched initializer 0/19 and 32 control processes observed. R03 open. H2 pending.

### Prior checkpoints (historical storage and admission limits superseded within the reviewed scope)

[Captured 15 offline admission review](stages/R03-witness.md#captured-15-offline-admission-review) · Three host objects checked. IR and LV reconciled the offline scope. [Install-only candidate](stages/R03-witness.md#install-only-candidate-and-capacity-decision) compiled offline. [Installer version correction](stages/R03-witness.md#installer-version-correction-and-historical-cross-check) compiled. [IR and LV reconciled the correction offline](stages/R03-witness.md#independent-install-disposition). [Three fresh retained LV06-B Player observations](stages/R03-witness.md#three-fresh-retained-player-observations) returned the expected 0, 19 and 15. IR and LV reconciled the records. [The 36-package reference and file budget](stages/R03-witness.md#reduced-install-package-reference) are verified offline. The host entry floor passed. [Import checkpoint and native readback](stages/R03-witness.md#offline-import-and-installation-record-checks) passed projected host tests after [two review corrections](stages/R03-witness.md#review-follow-up-on-the-projected-import). IR-59-03 still blocks installation and a new build pending writer confinement and a reviewed live controller. No current-source credit.

**[Native ON built and checked read-only](stages/R03-editor-admission.md#native-on-generation-verified)** · Strict signature verification failed on ScriptingAssemblies.json. Keep the original. [427 compiler products checked](stages/R03-editor-admission.md#compiler-evidence-and-link-map-boundary). [Measured link verified](stages/R03-editor-admission.md#measured-on-link-verified). [Derived ON copy passed strict verification](stages/R03-editor-admission.md#derived-on-package-verified). [OFF generation verified](stages/R03-editor-admission.md#off-generation-and-independent-readback). [Derived OFF copy and managed pair verified](stages/R03-editor-admission.md#derived-off-package-verified). [Structural fixtures and replay verified](stages/R03-editor-admission.md#structural-fixtures-and-replay-verified). [Production integration verified](stages/R03-editor-admission.md#production-integration-verified). Three earlier pressure stops remain failed. [17 signed cases checked before interruption](stages/R03-editor-admission.md#signed-campaign-interrupted-after-17-verified-cases). [All 28 observations checked across two runs](stages/R03-editor-admission.md#signed-runtime-observations-verified). [IR reconciled the records and PI verified both raw ledgers](stages/R03-editor-admission.md#independent-record-reconciliation-and-supplemental-readback). [Terminal variant plan](stages/R03-editor-admission.md#terminal-variant-evidence-plan).

**[LV12R · IR reconciled three OFF observations](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/LV07-R03/RECOVERY/LV12R_RESULT.md)** · The baseline and two ordinary metadata loads completed. LV12 remains a separate failed attempt. Keep all 111 roots and eleven holds, including the later prelaunch stop and completed observation. [Archive reconstruction verified](stages/R03-editor-admission.md#three-archived-streams-verified). Ordinary large writes remain blocked.

**16 Dec 2026 · M07R / R03 · Two High findings open · H2 pending**

**[Resource campaign](stages/R03-H2-evidence.md#production-resource-generation-and-replay)** · 755 Editor tests passed. LV completed integration and 36 Player runs, including six expected negative exits. R00 timing is observational. IR reconciled the derived packages, settings restoration, integration and all 36 Player receipts. IR replayed both P4/P5 packages. The second confirmed unchanged recovery across each canary call. Graph and class inventory checks have documented limits.

**[R03 review record](stages/R03-H2-evidence.md)** · Independent review reconciled six Release and variant observations. C01 and OFF passed. A fresh native reporter resolved the C02 observation gap. PI replayed 10 Release cases, three Debug cases and four producer controls. The earlier timeout remains recorded. Both High findings and H2 remain open.

**[Release replay and controlled Player results](stages/R03-local-validation-decision.md#independent-replay-and-controlled-player-observations)** · The controlled replay matched 283 objects and all 22 packaged files. It used a declared clock input, original object paths and one retained preferences file. Three fresh processes of the original macOS arm64 app passed the baseline-owner, type-resolution and engine-unhandled diagnostics. The build used C++ Release with Unity Development and the feature enabled.

**[Debug and OFF controls](stages/R03-H2-evidence.md)** · Both supervised packages passed signature checks. Debug preserved failure 21 and denied the three post-failure calls. With the feature off, ordinary AOT calls advanced the counter from one to two. Both Players exited zero.

**Next** · [IR reconciled the 59 launches and checked graph evidence](stages/R03-reuse.md). IR closed the documentation gap for 72 untimed observations. Current execution evidence is still required. Current resource builds still need compiler-to-process evidence. [PI archived the stale lock and verified the ten-file backup](stages/R03-resource-capacity.md). The successor PI archived the second stale lock and verified all 15 local files before resuming. LV13 remains paused. [Captured 15 corrections](stages/R03-editor-admission.md#captured-generic-15-offline-review-corrections) passed 24 offline tests in both Python modes and composite compiler checks. IR cleared findings 1–3 and 4A/B offline. IR f79caa96 cleared cache accounting 4C offline only. [Source capsule and derived VM input](stages/R03-witness.md) passed 35 offline tests in each Python mode. IR bb5023cd reconciled the role gaps. LV 323d6510 identified unbounded generation writes. Next: review the capsule and bound an isolated generation phase. No measured Player layout or build release.

## What blocks H2

| Finding | Evidence still needed | Owner |
|---|---|---|
| IR-R03-01 · Build identity | Bind pre-action inputs, link and signing operations and the running process to the build. Missing historical facts remain unproven. The owner retired the requirement to reconstruct them. | PI prepares the record. Independent Review (IR) assesses it. |
| IR-R03-02 · Runtime behavior | Show that reflection, delegate and AOT calls work before terminal failure and cannot enter business code afterward. Cover captured generics, initializer failure, diagnostics and recovery. | Local Validation (LV) runs approved cases. IR reviews results. |

**Execution scope.** The owner authorized necessary build and run operations. Player observations cover Release ON, Debug ON and Release OFF at the scopes recorded above. Private evidence and D5B/P01 remain outside scope. H2 remains a human decision.

## Next checkpoints

1. **PI** retains M06 statics, delegates and exceptions as separate correctness requirements across all four R00 profiles.
2. **PI and LV** need traceable resource builds and remaining runtime checks. The 16 GiB cap blocks ordinary builds. [Isolated Unity Editor compilation and invocation passed](stages/R03-resource-capacity.md#isolated-editor-compilation-and-invocation). [PI verified 20 registry archives and 40 installed builtin copies](stages/R03-editor-admission.md). IR cleared one managed import. It stopped during package resolution on inner pressure. The release is spent. IR reconciled the stop. [Dual-cache planning](stages/R03-editor-admission.md#dual-cache-decision-after-settlement) led to verified resolution of 62 packages and three managed compile chains. Shader import aborted. An isolated shader passed. [Editor exited zero](stages/R03-editor-admission.md#managed-shader-return-and-scope). The driver rejected npm identity drift. PI matched all 60 file contents offline. IR reconciled the result at record scope. [Lossless pack](stages/R03-editor-admission.md#pack-only-proposal) passed two full readbacks. [Migration completed](stages/R03-editor-admission.md#completed-representation-change). PI verified the postflight and six holds at migration. [All six phases and seven bundles verified](stages/R03-editor-admission.md#resource-baseline-verified) after GI isolation. ON stopped on overlay pressure and then a Burst cross-volume move. The baseline-only split succeeded.
3. **PI + IR** resolve failures and recheck both findings and the remaining R03 coverage. The owner conducts [H2 human review](HUMAN_REVIEW_GATES.md) before M08A.

## Evidence so far

- PI reconciled 90 archived results and 59 launch records. IR matched the generated tables in both historical resource images.
- 209 earlier host checks and 166 focused checks passed. The suites overlap. IR rehashed 302 retained files. Unity reported zero errors and one warning. The arm64 app passed strict deep signature verification. Neither High finding has closed.

[Detailed status](CURRENT_STATUS.md) · [Roadmap](ROADMAP.md) · [Architecture](DESIGN.md)

*PI updates this page in place when a handoff changes the next action, evidence, blocker or gate. Keep logs and prior checkpoints in the linked records.*
