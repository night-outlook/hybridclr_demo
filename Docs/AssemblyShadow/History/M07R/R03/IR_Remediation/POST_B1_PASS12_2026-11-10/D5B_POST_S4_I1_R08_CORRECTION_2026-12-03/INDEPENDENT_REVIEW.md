# Independent rereview of I1-R08 and increment 1 source verdict

**PassPostS4ImmutableAdmissionRecordsSourceOnly.** I1-R08 is resolved on `a4a689b8841e54df9abbe15a45eae8a76a385339`. The three reserved writer names reject before basis completion, the genuine `match` writer passes, and the 22 earlier packets retain their outcomes and failure messages. M04 closes at the immutable-record source boundary. Increment 1 has independent source acceptance. Increment 2 requires separate user continuation. [Increment exit criteria](../D5B_POST_S4_EXECUTABLE_ADMISSION_DESIGN_2026-12-02/PLAN.md) · [Machine evidence](INDEPENDENT_EVIDENCE.json)

## Assignment-target correction

The tested source has tree `8fd47c6f472af38ed4ca8a23e58972a387fe49cd` and sole parent `657049d99bab15c0d5897fb25e84910b823e8407`. The complete delta covers two files. The verifier adds the standard-library keyword check to the assignment target. The suite adds four test methods and parameterizes the fixture writer name. The prior 61 test methods retain their bodies. The documentation-only child `12173d306eff7b037fcd2d2309cae529cdb252ad` supplies the execution evidence. [Source diff](https://github.com/night-outlook/hybridclr_demo/compare/657049d99bab15c0d5897fb25e84910b823e8407...a4a689b8841e54df9abbe15a45eae8a76a385339) · [Primary evidence](PRIMARY_EVIDENCE.json)

For `closure.transformation.literal`, the verifier first requires a string of 1–96 ASCII identifier characters with a letter or underscore at the start. It then rejects a hard Python keyword or the exact name `__debug__`. This covers the assignment prohibition that the earlier verifier missed. The check is specific to the assignment target. An inventory-only data label named `if` still passes. The tests exercise non-ASCII, dotted and digit-leading names, lengths 0, 96 and 97, and admissible contextual names. Primary’s separate Python 3.12.16 syntax audit records two assignment forms for each of 41 names. Both forms failed for the 35 hard keywords and `__debug__`, and both compiled for the five legal names. [Predicate](https://github.com/night-outlook/hybridclr_demo/blob/a4a689b8841e54df9abbe15a45eae8a76a385339/Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_admission_contract.py#L468-L478) · [Regression source](https://github.com/night-outlook/hybridclr_demo/blob/a4a689b8841e54df9abbe15a45eae8a76a385339/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_executable_admission_contract.py#L940-L998)

| R08 packet | Rebuilt basis Git blob | Before correction | After correction |
|---|---|---|---|
| `None` | `9f6e6d4902c48f8e5ec470ae45b9e3e03fb07719` | Structural success | Independent basis rejection |
| `if` | `c9f1302a48950c820141898a47ae0e4d046c271c` | Structural success | Independent basis rejection |
| `__debug__` | `b7fb38ddd37f9dad91642f534872d90bdb32599b` | Structural success | Independent basis rejection |
| Genuine `match` writer | `3913003135a16c6e7cc4ab7c94f9bff363deab39` | Structural success | Structural success, authority closed |

Each negative changes only the literal name in the golden basis and rebinds the dependent originals. The original envelope and identity retain their bytes. On the corrected source each reports `independent basis: writer literal must be an assignable Python name`, after all eight pins and parses, with both completion lists empty. The stage follows from the call to inventory validation before the first upstream completion. [Progress ordering](https://github.com/night-outlook/hybridclr_demo/blob/a4a689b8841e54df9abbe15a45eae8a76a385339/Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_admission_contract.py#L1001-L1035) · [Archived observations](PACKET_REPLAY.json)

For the positive control, the independently rebuilt closed writer is `match = None` followed by LF. One replacement binds the envelope Git blob `93a7013e9944ac8e471bc7fda30805b6f315dcdd` and yields writer blob `bdde7adc1ba72a87f256302e4f658c90c4dad66a`. Hashing the source and runner trees gives source H `fda9c0b026521cbdccbb6a68ba00906ac2c13211` and its sole-parent child A `c94e50f6965d0381b3eb406bf1a990454d8a2abc`. All eight rebuilt records agree with the incoming independent pins. [Publication and record identities](INDEPENDENT_EVIDENCE.json)

## All 26 packets

Independent reconstruction matched all **208 original Git blob/SHA-256 pairs**, **26 canonical review digests** and **26 destination keys**. The source-host receipts supply the observed before/after outcomes. Independent source tracing confirms the completion boundaries. Every packet checks all eight original byte pins and parses all eight roles. [Per-packet pins, exact messages and progress](INDEPENDENT_EVIDENCE.json)

| Completion stage | Incoming source | Tested source | Structures and records completed |
|---|---:|---:|---|
| Independent basis rejection | 15 | 18 | Neither list has an entry |
| Git object consistency rejection | 3 | 3 | Basis, closure and identity, plus the envelope |
| Structural success | 8 | 5 | All three upstream structures and all five records, authority closed |

The five successful controls are a fresh approval publication, a disjoint controller in a checkout sharing the source tree, a private checkout-administration file, the genuine golden writer and the genuine `match` writer. The complete authority map keeps live approval, custody, dispatch and write permissions closed. The retained cases cover M01 original bytes, M02 parsing and progress, M03 publication order and object kinds, and M04 cross-record identity joins. Only the structural portions of M05 and M15 are accepted here. [Verification matrix](../D5B_POST_S4_EXECUTABLE_ADMISSION_DESIGN_2026-12-02/VERIFICATION_MATRIX.md) · [Authority fields](https://github.com/night-outlook/hybridclr_demo/blob/a4a689b8841e54df9abbe15a45eae8a76a385339/Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_admission_contract.py#L1040-L1055)

## Published host and CI results

| Evidence | Passed methods | Source binding |
|---|---:|---|
| [Primary host](HOST_TESTS.log) | 65 | Tested commit and tree, same focused methods as I1 |
| [I1 CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072981069/job/144136860011) | 65 | Tested commit and tree |
| [S4 CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072980847/job/144136859725) | 253 | Tested commit and tree |
| [Retained CI](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072980947/job/144136860275) | 315 | Printed commit binds the tested tree through Git |

All four archived transcripts match their byte lengths, Git blob IDs and SHA-256 digests. Each issued CI job log matches its archive byte for byte. The three CI jobs recorded **633 successful executions across 594 distinct class/method pairs**, with 39 methods shared by S4 and retained CI. The host repeats the focused 65. The 1,145 null substitutions are subtests. The golden fixture, pinned semantic inputs, three retained approval literals and incoming Local handoff records preserve their original identities. [Transcript and input audit](INDEPENDENT_EVIDENCE.json)

The ancillary B1 Ubuntu job passed. The macOS job was queued when Primary recorded its snapshot at 09:19:28 UTC. GitHub subsequently marked the job cancelled at 09:22:55 UTC with no runner name or steps recorded and concluded the workflow as a failure at 09:22:56 UTC on December 3, 2026. The cancellation cause is unverified. The other four ancillary workflows were cancelled. Each Ubuntu job reported 25 errors in 463 tests with exit code 1, and the corresponding macOS job was cancelled. The failed steps, visible error headings and missing-input signatures on those Ubuntu jobs matched the preceding tested source. These five workflows are outside the three scoped suites. [B1 final workflow](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072980916) · [B1 macOS job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47072980916/job/144136859892) · [Ancillary comparison](INDEPENDENT_EVIDENCE.json)

The independent review used the published source, fixture bytes and existing execution evidence. Reviewer project executions, CI dispatches and physical operations were zero. Physical Mac paths are unverified. Local execution stays closed, native/Unity/Player validation is `NotRun`, and all 18 real Player cells retain `NoCoverage`. R03, H2 and the Human Review Gate retain their prior closed state.
