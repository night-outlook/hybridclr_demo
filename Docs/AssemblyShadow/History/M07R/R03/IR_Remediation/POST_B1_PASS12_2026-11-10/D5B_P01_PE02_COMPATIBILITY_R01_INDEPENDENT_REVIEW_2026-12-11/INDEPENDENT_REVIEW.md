# PE-02 compatibility R01 independent review

**PassPE02CompatibilitySourceOnly** · D5B-P01-PE02-COMPATIBILITY-R01 · 2026-12-11 · Independent Review → Primary Implementation

The new tests and their interpretation hold. **No material findings or required corrections.** The two declaration formats can disagree in either direction on these fixtures. Their shared projection cannot establish complete representation or authenticate an installation. **Current PE-02 fit remains Unknown. Operational G2 remains blocked.**

## Reviewed identities

Repository `night-outlook/hybridclr_demo`, branch `codex/assembly-shadow-r01b-h1`.

| Object | Commit | Tree |
| --- | --- | --- |
| Accepted base B | `85d1a00896410e11f5207be04107e3da88ab8999` | `37e05ef2464723e5ff996636ca5da12f4bebc82a` |
| [Test source P](https://github.com/night-outlook/hybridclr_demo/commit/78069e0816c8cea330dde571bdbbd7308379d068) | `78069e0816c8cea330dde571bdbbd7308379d068` | `4403914feece5ab3485c457c6913e115b7702f1c` |
| [Evidence H](https://github.com/night-outlook/hybridclr_demo/commit/5022c8b3bf8e94800486d8a9343e3302cdfdb6f7) | `5022c8b3bf8e94800486d8a9343e3302cdfdb6f7` | `6e18fcdd931e272e3ed99151e5574958a4a664e5` |

I read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first, then followed the [review request](../D5B_P01_PE02_COMPATIBILITY_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md). Both parent edges are exact. P adds only the two probes. H adds ten files and prepends two handoff entries. Both original documents remain exact suffixes. The contract, all 13 other changed-file pins and the unchanged probe tree agree. I verified 21 preserved Git objects, 33 decoded fields and the separate G2 preparation acceptance.

All 48 G1 source pins and the generic validator's two source pins and design pin agree with the accepted revisions. The 13 replay inputs were extracted from P into a fresh Linux workspace. Tools, prior reviews and Local-owned records are unchanged. [Identity checks](IDENTITIES.json) give full paths, hashes and the four incoming remote heads.

## Replay and independent comparison

| Check | Independent result |
| --- | --- |
| Existing tests | 101 generic methods passed, 100 distinct normalized bodies. All 21 pure request checks passed. |
| Generic probe | 15/15 expected in each of two runs. Ten structurally consistent and five refused. |
| Native probe | 47/47 expected in each of two optimized and two ASan/UBSan runs. Per run, 12 raw OK, 10 exact round trips and 37 preparation refusals. |
| Independent reconstruction | 15 shared fingerprints, 30 generic JSON byte strings, 47 native profile and plan digest pairs and all ten pairs of wire encodings matched. |
| Additional controls | 15/15 expected in each build, including separate tests for startup identity, selection order, scope, result capacity and read budgets. |

All six submitted case streams matched H byte for byte. Of 34 command streams, 33 matched the recorded pins exactly. Replacing only the elapsed field in the independent unittest diagnostic from 0.875 to 0.820 seconds reproduced all three recorded properties of H's stderr. Both builds matched the nine project globals and the undefined symbol lists in H. The retained instrumented runs excluded leak detection. Primary's preliminary LeakSanitizer failure remains a reported failed attempt, excluded from pass counts. No leak coverage is claimed.

### Which facts survive the projection

The two projections in [generic.py](../D5B_P01_PE02_COMPATIBILITY_R01_2026-12-11/probe/generic.py) lines 10–32 and [native.c](../D5B_P01_PE02_COMPATIBILITY_R01_2026-12-11/probe/native.c) lines 13–43 agree on four reader hashes, ordered ancestry, file paths, sizes and label hashes, plus roles, names, object indices, roots and edges. These fixtures restrict forms to whole native images. Format-specific identifiers, policy, dispatch, selections, evidence, coverage details, operations and limits do not enter the common digest. A synthetic file length and label digest carry no claim about observed bytes.

| Structural outcomes | Cases |
| --- | --- |
| Both, 3 | `direct`, `startup_other`, `max_file` |
| Generic only, 7 | `links78`, `indirect`, `no_exec`, `no_pe02`, `split_equal`, `split_other`, `over_file` |
| Native only, 1 | `later_candidate` |
| Neither, 4 | `unused`, `wrong_path`, `empty`, `two_launchers` |

There are **ten distinct generic input pairs**. The direct case and its four native-only mutations have identical 3,689-byte profiles and 1,742-byte plans. Their native outcomes diverge because the policy, dispatch flag and explicit evidence reference differ. A generic result cannot recover those fields.

The second repeated pair is decisive. `later_candidate` and `unused` have identical 3,859-byte generic profiles and 1,808-byte plans. Both retain file 1 without a component edge to it. The [generic validator](https://github.com/night-outlook/hybridclr_demo/blob/78069e0816c8cea330dde571bdbbd7308379d068/Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/runtime_plan_v1.py#L365-L444) requires component references to cover every object. G1 counts a present selection candidate after the chosen file as used. Removing that candidate leaves the native file unused too. Moving it before the chosen file fails precedence. Adding a fake edge changes the graph and dropping file 1 loses a declared alternative. Neither operation supports equivalence.

The distinct interpreter index fails dispatch even at equal digest. `startup_other` selects another path and index with the same label digest. A separate control with a changed startup digest also succeeds. The same change for the interpreter fails. These results follow the launcher/interpreter rule in [observer.c](https://github.com/night-outlook/hybridclr_demo/blob/78069e0816c8cea330dde571bdbbd7308379d068/Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/observer.c#L217-L329).

## Evidence assessment

I compared [COMPATIBILITY.md](../D5B_P01_PE02_COMPATIBILITY_R01_2026-12-11/COMPATIBILITY.md) with the [runtime method](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/RUNTIME_ADMISSION_METHOD.md) sections 3–5, the [G2 preparation limits](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/PE02_FEASIBILITY.md) and the [existing intake](../D5B_P01_PROVIDER_EVIDENCE_CONTINUATION_R02_2026-12-08/PE_DEPENDENCY_STATUS.md).

- **Incomplete evidence** leaves the affected fact unknown. A missing membership witness can cause a representation refusal. A well-formed synthetic witness can pass without proving membership.
- **Conflicting evidence** requires independent resolution of issuer, scope, time and supersession. A successful declaration cannot resolve a conflict.
- **Demonstrated mismatch** can follow from one applicable, authenticated disqualifier. A first refusal may hide another defect. The combined indirect and multiply linked fixture rejects dispatch first.
- **Complete representation** requires applicable independent provenance, unchanged launch and selection, all startup, import, refusal and finalization paths, native dependencies, container membership, earlier absences, capabilities, finite limits and continuity. It can support separate planning only. No automatic translation or obligation to run both validators follows.

The [historical 78-link report](../D5B_P01_CAPTURE_C01_R01_SYSTEM_ENTRYPOINTS_2026-12-04/CORRECTION.md) concerns Capture. Its exception does not transfer. G1 rejects a declared multiply linked file with PATH. A declared count of one versus an observed 78 would give METADATA if that check were reached. The latter is a source inference. A single-link shim still fails the direct-same-image requirement at `/usr/bin/python3`. The [parent](../D5B_P01_CAPTURE_C01_R03_TOOL_ENVIRONMENT_2026-12-05/DIAGNOSIS.md) and [child](../D5B_P01_CAPTURE_C01_R04_CHILD_ENVIRONMENT_2026-12-05/DIAGNOSIS.md) environment history cannot establish a current producer or transfer an R05 exception. Git gains no role in the reader.

The existing intake remains limited to 16,384 ASCII bytes and six references total across PE-01/02/03. No supplier availability conclusion follows from the earlier PE-01/03 access statement. No actual profile was supplied. F10 and independent PE-02 remain mandatory before G3 observation.

## Return to Primary Implementation

**BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION.** No root adopted. All 25 RA/CQ rows remain open, with 20 Unknown and five Unsupported solely for the unchanged historical recipe. F01–F13 remain open. No new gate, eligibility or authority. The five earlier passes, G1 source pass and G2 preparation pass stand. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly in their accepted scopes. N-01 remains resolved for documentation. Exclusive ownership and conditional EvidenceOnly receipt rules stand.

No Local assignment, private inspection, supplier contact, Mac operation, actual observation, supervisor execution or reader invocation occurred. Returned to Primary Implementation. Review stops here.

[Findings](FINDINGS.json) · [Independent evidence](INDEPENDENT_EVIDENCE.json) · [Case results](CASE_COMPARISON.json) · [Reproduction and limitations](REPRODUCTION.md)
