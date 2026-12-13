# R03-M07-GENERIC-MODIFIER-R01 · Independent Review

**ReturnRequired.** 纯 modifier（其他 key 字段相同）的修复方向获得有限源代码确认；LV02 原有 direct M07 比较独立复核为 Reconciled / NativeMethodsOnly。不得将任一结论扩展为新 N2/V2 Player 验收。本轮发现新放行路径仍可继承泛型缓存中的不同 ranked-array shape。另有独立整套源码重跑的环境阻塞。

## 1. 固定版本与证据边界

2026-12-12 checkpoint；分支 codex/assembly-shadow-mainline。GitHub Connector 直接读取四仓库 HEAD、Git commit objects、diff、固定 blob。四个远端 HEAD 与交接一致，四仓库 pull/push permission 可见。仅 demo 的本独立审查目录允许追加；其他仓库不写。

| role | commit | tree |
|---|---|---|
| demo H | aad1752e070386808112585e4f8c403176066801 | 868e4d7cdf1328517d70a08b76ad3481eb536e47 |
| demo P | 09d9b903f665592a1c963819621f8266481aff49 | 36657c6af4b03ea3a22b98cff50ff8a7485e0e2e |
| demo LV02 | 92f661f05f8d772614908d329eceed3c75a78c57 | 99e1b9fab76933627e5731dd597fa82f393228bb |
| HybridCLR N2 | b4a01098ad8409b4a67076e97329b28f78b24253 | ae54c92431fb650a73b7f6fb48a4a8ae1f4f3f81 |
| Unity package | 948c0e3b4f8891481301770115e8ba4945eea6de | 2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa |
| IL2CPP V2 | abd8adb01a3693a3d0ba85e54324c5899afd5b31 | f9065e6ed08e0b8d0239efa49e8784f5421e6872 |

H 的唯一父提交为 P；P 唯一父提交为 LV02；N2 唯一父提交为 N 9f1ad6f1bffea17a3afe6df87ac531261b0dac08；V2 唯一父提交为 V e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44。H 仅修改 Handoff/WEB_TO_LOCAL.md、Plan/{CURRENT_STATUS.md,PROGRESS.md,stages/R03-H2-evidence.md}。README 的旧 G2 banner 不改变 WEB_TO_LOCAL 首段和当前 dashboard 的任务。已阅读当前迁移、LV02、return、前一 modifier review、storage policy 和 human gates。

当前容器中不存在交接给出的 /workspace/scratch/aa731e6a2c72 目录；git ls-remote HTTPS 返回 128（Could not resolve host: github.com）。不以别的 HEAD 或历史报告代替本轮执行。因此 P 的原始 267/267（普通及 -O）、14 sanitizer checks、完整 1,028 blob inventory、70 DLL 等 PI 报告仍是 PI 执行记录，本轮不声称独立重跑。Linux GCC 14.2.0 上独立编译了缩减语义模型和使用 V2 四段真实函数体的 kernel，二者各跑 normal 和 ASan/UBSan（detect_leaks=1），最终退出 0。真实函数体的转录通过 Connector 原文长度及 FNV-1a 对比；记录完整 SHA-256 供 Git 提取复现时校验。第一次转录的 tuple 多了 braces，checksum 检出；初始 stub Param 声明也产生编译错误；均仅在本次临时探针内修正，未修改生产或 P 测试。后续两种运行成功。详见 [EVIDENCE.json](EVIDENCE.json)、[exact_kernel.cpp](exact_kernel.cpp)、[run_kernel.py](run_kernel.py)。

## 2. 生产路径与已确认的有限结论

- N2 BlobReader.h 20–32 / Image.cpp 294–440：同一 reader 贯穿 return、各参数、递归泛型参数和数组元素。Decoration 优先于 Indirect；CLASS/VALUETYPE 遇到 TypeSpec 标记 Indirect，FNPTR 归一化前标记 Indirect。直接 modreq/modopt/pinned 标记 Decorated，31-count 上限仍在 token 读取前检查。
- InterpreterImage.cpp 1704–1720、1802–1826、3039–3088：row vector 初始化 Missing，在 ReadMethodDefSig 完整消费 blob 后写入。多余字节、截断、参数数过大走原错误路径；后续 Param 元数据克隆 attrs 不改变 row 分类。普通 Assembly.cpp 147–238 在 seal/publication 和 module initializer 前完成 metadata 初始化，新增记录在 ON 普通加载同样存在。OFF preprocessor 排除新成员、捕获及 key helper；没有比较器/缓存或 dispatch 改动。这是源码检查，不是普通 ON/OFF 运行实测。
- InterpreterImage.h 335–369：校验物理 image、non-inflated class、METHOD/TYPEDEF token、rid/owner bounds、精确 method/type handle、token/count、两个 encoded index、owner row 和 class method-array 位置。MetadataModule.h 20–50 路由 image token（private/construction/published）；GlobalMetadata.cpp 1358–1394、1867–1880 将 definition/param 索引映射到实际类型；InterpreterImage.cpp 2660–2678 与 Class.cpp 1188–1260 对应同一 method-array 元素，非虚槽。复制 MethodInfo 不能仅凭相同 handle 借用证据。没有额外将此物理 token 写入 logical key。
- V2 AssemblyShadowTypeResolver.cpp 30–51：plain 才进入 PlainDefinition，Missing/Decorated/Indirect 局部 code 13。AssemblyShadowLogicalMethod.h 30–100 只在 generic subtree 进入 PlainInterned，叶节点使用局部副本清除 count；root count/pinned 保持拒绝。GenericContract 继续 Descriptor，不借用该证据。AOT 仍以 descriptor 为依据；不能恢复已丢失的 modifier、FNPTR、constraint 信息。
- MetadataCache.cpp 481–505、GenericMetadata.cpp 178–201：两个 cache 都是 first-writer。Il2CppTypeCompare.cpp 21–93 忽略 modifier count、pinned 和 ranked-array sizes/lower bounds；GenericInstCompare 和 GenericClassCompare 继承该等价关系。实际 hash source 同样不使用 count/array bounds；没有改变 VM identity 或 generic static storage。使用真实 comparer 与 MethodTypeShape 函数体的 kernel 覆盖 fresh / tuple-only / class-only / both，两个插入顺序及两个种子方向（14/14）；descriptor-only 确实呈现 first-writer，plain 投影在仅 count 不同的情况下稳定，不改变共享 descriptor。Decorated 拒绝由 provider 源码和缩减模型验证，未链接真实 reader/row provider 到本 kernel。
- AssemblyShadowTypeResolver.cpp 215–238、859–902：普通加载/调用与 retained baseline reflection remap 不等同。非 shadow baseline 或无 active generation 直接返回原 method；只有 eligible retained reference 进入 definition matching。可同时替换 DLL 和重编译 callers，无需每个定义都 old-to-new 配对。M05 的 terminal remap failure 与 M07 的局部拒绝是不同状态。
- P test_modifier_generic.py 提取实际 reader、pool、encoded index runtime、两级 lookup 和相关 comparator；但 NativeDiagnostics/ModifierGenericHost.cpp 的 row/slots 在 adapter 内构造，other._index=image._index，active router 固定，实际 TypeSpec/TypeRef resolution 和完整 VM publication 没有执行。ModifierCacheHost.cpp 的 formatter/metadata/locks 是 stand-ins，generic parameter 查找为 Unexpected，boundary 测试只检查直接 pinned、stub 间接签名和归一化函数指针。不能替代真实跨 image、非零 owner methodStart、多 TypeDef、Param/constraints、并发 publication 或 native SDK 验证。

## 3. Material finding GM-IR-01 · Newly accepted mixed-decoration array shape

Severity: High at source contract boundary; runtime reachability/impact not measured. Required correction or enforced scope exclusion before source pass.

原始签名是 plain generic argument，缓存先写入同 rank、同 element kind、但 custom modifier 和 array size 不同的 descriptor。举例：同一泛型基类的参数分别是 rank=1 / size=5 / plain Int32 与 rank=1 / size=6 / decorated Int32。N2 Image.cpp 191–222 读取 sizes 和 lower bounds；generic argument 在 225–242 进入两个 global interners。VM comparer 只比较 rank 与 element type，不比较这些 size/bounds，也不比较 modifier count；两个 lookup 可保留 size=6 的描述符。V2 只知道原 row 是 Plain，不能证明 interner 的其他 key 字段来自该 row。

实际 V2 MethodTypeShape 58–100：PlainInterned 跳过 borrowed modifier count，但仍输出缓存中的 rank/sizes/lobounds。真实 comparer 和该函数体的独立 kernel 结果：

- Descriptor（V2 的旧行为等价分支）：code 13 / CustomModifierOrPinned。
- PlainDefinition + decorated size=6 first writer：产生成功 shape，sizes=1:6。
- 同一 plain size=5 定义在干净 cache：产生不同 shape，sizes=1:5。
- 被污染的成功 shape 又等于独立 plain size=6 的 shape。

这不是声称已经执行真实反射错配，而是逻辑 key 构造的可重复源级 false-positive/false-negative 条件。已知的历史 array equivalence 限制不能自动免责：V2 将过去此特定含 modifier descriptor 的 refusal 变成成功 key，但未证明/拒绝其余被丢弃的字段。Editor EvolutionSignature.cs 64–76 明确保留 rank、sizes、lower bounds；LogicalMethodIdentity.cs 17–37 比较完整签名。即使该形状位于文档的未覆盖范围，仍需证明生产准入确实不可能到达此路径，或在 production key 层明确拒绝，而不能将“未覆盖”视为已强制的 exclusion。PureInterpreterEligibility.cs 263–273 将泛型等归为需证明风险，不构成这里所有可达 method-key 调用的直接拒绝。

PI 应保持全局 VM equality 不变，补足原始定义与所有 key-relevant fields 的一致性证明，或对不能证明的 generic-array 形状保守拒绝（不能仅以缓存 descriptor 的 bounds 为准，因为相反 seed 可能已抹去原始非空 bounds）。添加 mixed modreq/modopt + array size/lower-bound differential，两个方向，fresh/preseed tuple/class/both，clean baseline、错误 key equality 与实际 remap denial；保留合法的纯 modifier plain-key 稳定性。明确支持子集，不扩大到 AOT/TypeSpec/FNPTR/constraint 全 CLI identity。

补充限制：nested pinned seed 也被 VM comparer 忽略；本 kernel 中 plain row 继承 pinned 后保守拒绝。CLI 中这种 nested pin 不是正常 MethodDef 参数，故不认定为正常签名的独立功能缺陷；需在 malformed/other-reader negative controls 中保持拒绝，不以此扩大支持范围。Function pointer/TypeSpec row 分类和 AOT descriptor-only 的保守边界应分开测。Physical MethodInfo 对象本身被原地改写并非支持的 production path；getter 证明对象身份而不证明任意内存修改，不能把 adapter 的人工 tamper 当作真实运行证据。

## 4. LV02 历史证据 · Reconciled / NativeMethodsOnly

独立 Connector 读取 LV02 固定提交下 RESULT + 八个 records + B methods，共十份文本，自己实现 SHA-256（空串及 abc selftest），所有字节摘要匹配。逐行独立 normalize 仅去掉 old/active.ptr 和 owner，并将 mapped 规范化为是否存在；同进程另验 mapped 与 active.ptr。20 个 case 与 matrix 对应 pid/runId/semantic/raw/exit/receipt；两组分别检查 20 个 unique pid/birth/runId/raw/exit，40 个不同 runId。除 M07-target 外所有 stable fields 一致。M07-baseline 保持原 key；B target mods=0，N target mods=1、code13、empty key、准确 reason，两次 state6，未调用、未 remap、未 terminal failure。M01/02/15 两次 41；M05 active static/old instance、state9/RestartRequired/ShadowMethodNotFound，无不兼容调用。原 B ReturnRequired 和 G 记录保持原范围。

原始 managed generation trial ed30ac5a-6da5-499e-85e6-33fa514735d2（B）保留，LV02 candidate N/V（不是 N2/V2）；283 compile、2 PCH、1 link、3 sign；signed images digest 和每个 observation fingerprint 对应。第一份 replay 实际 SHA-256 为 ecdae00236b597b5fa5c7a1ab9d93bc5f894f151c1d42c9c653e084cd1439c62；second digest 与 first 一致，settled digest 与 verified 一致，但 second 原文和现场 audit 不在 Git，不能视为独立读取。60 mapping samples 不证明 continuous mapping；historicalCompilerReadsProven=false。没有新 Mac 工作。

P modifier_native_return.py 的强点为固定 RESULT/old digests、eight-record roster、phase/binding/package checks、stable semantic comparison、capacity arithmetic；其 compare 使用 methods.definition/compare oracle，M07 预期仅一次差异。不能用压缩归档证明缺失的 compiler streams/second replay。P 历史测试使用固定旧 header、固定 native revision git archive 和 verify_blob；改动是让历史测试不错误使用当前 HEAD。旧 method_contracts.HEADER 仍 pin V 的 c1681487...；不能直接选 V2。未独立重跑其 1,028 blob inventory 或所有 mutations。附 [reconcile_lv02.py](reconcile_lv02.py) 为等价独立连接器检查的可复现 Python 包装，未在当前缺少 checkout 的环境实际运行。

## 5. Required next evidence and gates

GM-IR-01 未关闭；完整 P/N2/V2 独立源码 host 重跑也尚未完成。修复或提供有约束力的不可达证明后，PI 需独立审查新的精确 source/evidence pair。随后另行计划 Mac：fresh installation；新原生及 managed 产物；20-case M、nested cache orders、不同物理 image/owner、真实 TypeSpec/Param/overflow 以及普通 Assembly.Load ON 和 separate OFF；M14、constraints、AOT 与不可表示形状的边界需明确。不要使用旧 signed reproducer 证明 N2/V2。

当前 storage：16 GiB cap 下剩余 783,036,416 bytes。Full methods / ON / OFF 的 pool deficits 分别 7,270,027,264 / 7,806,898,176 / 8,343,769,088 bytes；每项额外 free-volume deficit 2,480,988,160 bytes，约束重叠。保留旧 signed reproducer 与保护证据，不得计入未来清理，按 storage policy 在共享 lock 下重新规划。无 Mac execution、Local assignment、Unity、历史移除或 build/runtime acceptance。

IR-R03-01、IR-R03-02 仍 High/open；R03Accepted=false，H2Passed=false，ReadyForHumanReviewGate=false；M08A closed，X02 deferred。5+1 human review gates 不变；D5B/P01 BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION。只追加本目录，不修改任何实现或 canonical handoff、Local-owned record。Independent Review stops here.
