# PI recovery and resource capacity · 15 Dec 2026

The owner authorized administrative recovery of the old lock. The prior PI session was inactive and PID 35906 was absent. No assignment was active. Process and writable-handle samples showed no project writer. Those samples are point-in-time checks.

PI archived the original lock directory, took a new exclusive lock, copied the ten uncommitted files outside the repositories, checked SHA-256 before and after, and released the recovery lock. The files remain in place and LV13 stays paused. No tests or builds used those files. Preserve the local recovery folder `maintenance/pi-recovery-a0710929-5eb3-42c8-b99b-cdf5aab79333` under coordination until the owner resolves the paused work. It contains the prior registration, both lock records, backup, file manifest, inventories, policy checks and report. No output root was created, moved or retired.

## Capacity before cleanup

At demo `2ff0040a6`, two locked scans matched all 86 LV12R rows and independent whole-pool totals. Both showed 21,307,920,384 bytes. Keep holds of 897,024, 14,667,776, 30,896,128 and 12,619,776 bytes. The charge is 21,367,001,088 bytes, 4,187,131,904 above the ordinary 16 GiB limit. No cleanup credit. Free bytes before and after recovery were 81,378,758,656 and 81,378,189,312. The audit directory including later policy checks used 136 KiB. Exact peak was not sampled.

Under a separate lock, PI ran `Maintenance/space_policy.py plan` against the canonical pool for each budget below. All four checks returned blocked. The policy reports raw allocation. The figures below add all holds. The [26 GiB ceiling](R03-capacity-decision-LV06.md) is a planning limit for reviewed phases only.

| Boundary | Additional volume peak | Pool reserve | Pool margin for growth before the check under 26 GiB |
|---|---:|---:|---:|
| Generation entry | 24 GiB | 6 GiB | 107,835,392 bytes of headroom at entry |
| Install | 24 GiB | 4 GiB | 2,255,319,040 bytes |
| Compiler, resources, ON and OFF, each | 24 GiB | 2 GiB | 4,402,802,688 bytes |
| Separate campaign | 8 GiB | 1.5 GiB | 4,939,673,600 bytes |

The phase checks are repeated against actual allocation. Do not add all the reservations together. The initial projection is 27,809,452,032 bytes. The prior generation retained 5,161,640 KiB. The separate campaign would already exceed 26 GiB at that historical size. Budgeting both worst cases requires 29,420,064,768 bytes before any additional capture overhead. The larger ceiling alone cannot make disk space available.

The generation runner requires 74 GiB free at each planning check. With an external 8 MiB log reserve, preserving that margin after 4 GiB of growth requires 83,760,250,880 bytes initially. This is a planning scenario, not an observed per-phase growth bound. Recheck actual free space and pool allocations under lock. Stop on any drift or failed admission. No authority to spend the ceiling follows.

## Evidence retained for the next build decision

PI verified the retained `06b6f5b1` campaign digest, package records and both 27-file original and 27-file derived inventories for each feature state. Both derived apps passed strict deep signature verification. The executable and resource seal differed from each original. The original signature failures remain recorded.

All 36 unique PIDs matched the recorded commands, role executables, raw hashes and expected exits. The twelve R00 supplements matched the request and result digests, PID and six ordered observations per run. These are historical joins. Both post-build samples list 425 compiler actions and two PCH actions but no dependency lists. Repeating unchanged generation would leave IR-R03-01 open.

Before any separate release, bind a clean, independent source set and the actual resource action roster to the capture plan. Account for additional capture bytes, preserve ON before OFF, verify action inputs and outputs through signing and process identity, and obtain independent review. Preserve all original packages and failure records. The existing resource entry point imports modules with paused local edits. Do not run it in this checkout. No change to ordinary limits, runtime acceptance, H2 or the LV13 pause. LV receipt `f3f9779c-18a2-4579-ae72-b87c2406f457` independently matched the recovery inventories and found no proven disposable allocation.

## Proposed single-use generation limits

IR receipt `70e3f629-1017-42a6-93df-1083b675aa7c` passed the design at `d85295ffd` for planning only. Implementation must bound outstanding writes together with failure and settlement data between samples. It does not activate a phase. Independent assessment of the earlier arithmetic is in IR receipt `f55cd248-6f6c-4315-87dd-82c5e6deb832`.

1. Bind one new task UUID and absent output root to a future reviewed source quartet, immutable release digest and named operator. Require the canonical pool on the measured volume, an exclusive workspace lock, exact previous inventory, unchanged holds and a separate external log directory. Reject stale or reused assignments. No global cap switch.
2. Charge all prior allocations and holds with zero retirement credit. Restrict generation to 6 GiB cumulative growth, including capture and retained failure data. The 107,835,392 spare bytes under the planning ceiling cannot be spent. Limit coordination logs to 8 MiB separately. Recheck both per-root and whole-pool growth, roster, free space, volume identity and logs before and after each command and while it runs. Require exact agreement at quiet boundaries. Any excess or unknown growth stops admission.
3. Require growth already present plus the next reserve to fit 6 GiB. That leaves at most 2 GiB before install and 4 GiB before compiler, resources or either package build. Require 74 GiB free plus outstanding log reserve before every phase and retain the 50 GiB runtime barrier. With 4 GiB of prior growth the recovery sample falls short by 2,382,061,568 bytes. Seek at least 3 GiB additional free space as a planning margin, then remeasure. This does not resolve the separate pool cap.
4. Before activation, demonstrate bounded in-flight writes and preserve failure evidence within budget. Test phase boundaries, contradictory accounting, changed paths and inputs, capture failures, low free space, interrupted settlement, replayed assignments and return to the ordinary cap. Verify the independent source path excludes paused inputs. Require a source review and a separate release with a specific provenance plan. If the checks cannot fit, leave generation blocked.
5. On failure, stop new actions, preserve partials and record process settlement, actual charge and device samples. End the scope on every return. Keep ordinary limits and all holds. Do not use this scope for a campaign, additional signing or replay work, Editor tests, cleanup, retry or promotion. Reassess any follow-on phase from its own measurements.

## 15 Dec · Recovered volume space and checked offline budgets

After explicit approval, PI removed 486 inactive versions from the public NuGet cache and two Homebrew download archives. Future restores can require downloads. Free space rose from 81,376,538,624 to 84,605,661,184 bytes, a measured increase of 3,229,122,560 bytes. The cache inventory remains local under coordination maintenance. The SHA-256 of the cleanup record is `1dd5ac8762996e00e042ca28bc44b271c477634a0a22766142c6647d4999cc07`. No project output was removed and pool cleanup credit remains zero.

PI measured all 86 prior allocations and the whole pool under lock after cleanup. They matched the recovery roster and 21,307,920,384 bytes. The later 84,608,380,928-byte free sample exceeded the 78 GiB plus 8 MiB planning scenario by 848,130,048 bytes. The check reserves no space. The ordinary 24 GiB peak and 6 GiB growth command still returned blocked.

[Offline calculations](../../../../Tools/AssemblyShadow/Maintenance/resource_capacity.py) pin the roster digest and holds, check the phase sequence, separate command and settlement allowances, cumulative growth and free-space barriers. The real inventory passed a simulated entry with a hypothetical output identifier and limits. PI aborted that projection without creating a root. The [tests](../../../../Tools/AssemblyShadow/Maintenance/test_resource_capacity.py) use synthetic samples. Run from `Tools/AssemblyShadow/Maintenance` with `python3 -B -m unittest test_resource_capacity test_space_policy` and repeat with `-O`.

The projection consumes an in-memory trace only. It cannot authenticate a release, prevent reuse across processes, verify filesystem identity or constrain Unity writes. No cap switch or live runner is connected. Before execution, independently bind the actual inputs and authority, enforce worst-case outstanding writes and settlement under a hard bound, isolate paused inputs and obtain a separate reviewed release. Neither the 16 GiB limit nor the four holds changed.

IR receipt `52b7a263-dae5-4bda-b7c9-66c32eb4026c` passed the offline calculations at `e70cce8c8`. LV receipt `7da17294-712a-46c9-b224-69b336a8f0cf` confirmed the roster digest, holds and ten tests in each mode. PI added two tests covering nonzero log consumption at the exact free-space boundary and one byte below it, same-phase commands and log overrun. PI passed twelve tests in each mode. The implementation was unchanged after review.

## 15 Dec · Bounded capture supervisor

[Supervisor source](../../../../Tools/AssemblyShadow/Maintenance/resource_supervisor.py) and [isolated filesystem tests](../../../../Tools/AssemblyShadow/Maintenance/test_resource_supervisor.py) at `ab15a1afa` cover one writer transferring six ordered streams whose lengths and SHA-256 digests are known in advance. There is no installed release. The supervisor has no command launcher and cannot activate a storage exception.

The supervisor checks the binding, operator, workspace owner PID, repository branches and revisions. It rejects a reused output root or spent log directory. It records an incomplete attempt in a two-slot, 64 KiB journal before taking payloads. The sole writer checks each block against the remaining declared bytes and a 1 MiB block limit. It resamples the pool and volume at write barriers and reads back each completed file for identity, length and digest. The checks use a conservative 256 KiB allowance for rounding and metadata. The implementation makes no general filesystem quota claim.

The original review `10d51ff8` identified missing failure accounting and incomplete synchronization. The correction attempts file and directory sync before recording a caught failure. It retains the original error and flags sync failures. It independently compares the observed device and 86 protected rows and reports raw allocation, holds, charge and remaining free space when measurable. A missing or torn terminal entry cannot establish completion. Preserve the spent directory and any partials for review. Never infer a successful operation from a file alone.

PI read the actual pool under lock without creating an output. The independent totals matched 86 rows and 21,307,920,384 bytes with 84,589,854,720 free at the sample. The write tests used disposable directories, synthetic pins and free-space inputs. A separate abrupt-exit check stopped a fixture process with exit 73 after seven bytes. The incomplete marker and seven bytes remained readable. This checks process interruption only. Durable recovery after a device or power failure remains unproved.

Run from `Tools/AssemblyShadow/Maintenance` with `python3 -B -m unittest test_resource_supervisor test_resource_capacity test_space_policy` and the same command with `-O`. PI passed 28 tests per mode on the corrected source. IR receipt `c732ce5a` closed both findings at that source revision. LV receipt `1165d060` independently confirmed 28 tests per mode. PI then preserved simultaneous payload-close errors separately and added tests for that case and a torn terminal slot. The expanded 30-test suite passed in both modes under PI. The original 23-test results precede the correction.

### Execution boundary

A direct Unity or Bee writer can allocate data independently of this supervisor. Its generated bytes also cannot generally be declared by digest in advance. Do not route that workload through this interface. Before any live resource generation, establish an independently enforced allocation bound for all writers including temporary files, reserve failure data, and verify clean inputs separate from paused edits. Bind actual action-time dependency capture and output identities to a separately reviewed one-use release. The ordinary pool limit, four holds, LV13 pause, High findings and human gate remain unchanged.

## 15 Dec · Direct writer experiments

At demo `258390847`, PI ran 35 tests in each Python mode, adding `test_resource_writer_probe` to the three suites above. LV receipt `7e856827` confirmed the five new tests in each mode without skips and verified cleanup. IR receipt `52c373d9` passed the narrow source review. The [host fixture](../../../../Tools/AssemblyShadow/Maintenance/resource_writer_probe.py) gave a Python descendant two precreated outputs. Both accepted 65,536 bytes and returned EFBIG on the next byte. Three writes outside that roster failed. In a separate invocation Clang wrote a 368-byte object and 29-byte dependency file. The experiment measures logical lengths. It does not bound arbitrary file counts, metadata or physical allocation.

### One owner-approved image experiment

PI used a 48 MiB fixed HFS+ image under the coordination maintenance directory. The backing file occupied 50,331,648 bytes. The mounted filesystem reported 50,290,688 total and 49,115,136 free. Clang created a 368-byte object in the permitted directory. A separate Python process wrote 49,086,464 bytes across 47 files before ENOSPC, with 16,384 bytes still free. The attempted sentinel write outside the volume returned EPERM. The external record survived a flush, fsync and reread. Both processes exited zero because the writer caught and reported the expected error. PI verified the image identity, detached it, confirmed its absence from the attached list and removed only that image. No mount authority remains.

Local records under coordination, retained for review (12 KiB measured together with the sentinel and empty mount directory):

- `maintenance/quota-79553306.py` SHA-256 `346e675236f9a3c5bb1d022cc0595f2188a3568bed4994a84c0b2b7c50dc1526`
- `maintenance/quota-20486efc-56e4-40db-9f50-f7ba56494a2d/record.jsonl` SHA-256 `e50dbd0826e685d4e97144835b529bc836fab4fd049d120083e623a3c45df884`

Host free space changed from 84,019,187,712 to 84,012,662,784 bytes. The change is volume-wide. Total peak was not sampled. After cleanup, the locked pool matched all 86 rows and 21,307,920,384 bytes. Free space then measured 83,996,188,672 bytes. No pool credit or release follows.

### Storage and capture decision

Reject a fully allocated 6 GiB backing file at entry. It leaves no reserve for install (4 GiB) or later actions (2 GiB). At the locked sample, 78 GiB plus 8 MiB had 235,937,792 bytes of headroom. A 6 GiB allocation followed by the 74 GiB check and full log reserve would fall short by 1,911,545,856 bytes. More free space alone cannot restore the pool reserves. The current supervisor also rejects foreign root devices. Never substitute a mount at a pinned output path.

Any alternative needs an independently reviewed accounting method for host allocation, volume metadata, scratch, retained outputs and failure data at every phase. A sparse file's apparent capacity alone does not prove its physical bound. Identify all writer processes and writable paths, check how to preserve logs when writes fail, and verify process settlement. The small experiment exercised neither Unity nor Bee, delegated services, signing, recovery from a crash nor the project runner.

PI checked the archived campaign digest against receipt `06b6f5b1`, then verified post-build sample SHA-256 `86bb8eb395900d2f981fd55d2714e4ee67be6097fa3d9504e1fd38776d113ebb`. Of 427 entries per package, 425 paths overlap. Comparing the hashes at these paths gives 239 equal and 186 different. Both dependency maps are empty. Key future captures by package, action and path, preserve each digest before the other package runs, and capture resolved inputs at execution. Neither historical path equality nor the host probes close either High finding.

### Command boundaries and rejection of staged preallocation

IR receipt `7154bbb1` verified the host experiment records and rejected separate 2, 4 and 6 GiB preallocation steps. PI traced receipt `06b6f5b1` through campaign-v2, generation and storage telemetry. The SHA-256 of `storage/capacity.jsonl` was `63c61750a636903332d92de77d8c916e8e3f8cee3933d21c719e429c6c5c235a`. All 98 sequence numbers were contiguous on one device. Each window starts with a before event and ends immediately before the next one or at finish. The byte columns subtract the minimum available bytes across paths at each sample from the initial 92,555,882,496 bytes. They describe the entire host volume. They cannot establish project allocation or true peak usage.

| Historical window | Samples | Start delta, bytes | Largest observed delta, bytes | Proposed maximum prior pool growth |
|---|---:|---:|---:|---:|
| Admission | 0 | 0 | 0 | 0 |
| Provision | 1–4 | 4,096 | 5,517,312 | 0 |
| Install 1 | 5–10 | 5,853,184 | 1,741,938,688 | 2 GiB |
| Install 2 | 11–15 | 1,743,728,640 | 1,746,513,920 | 2 GiB |
| Compiler 1 | 16–18 | 1,747,009,536 | 1,747,009,536 | 4 GiB |
| Compiler 2 | 19–21 | 1,749,639,168 | 1,749,757,952 | 4 GiB |
| Compiler 3 | 22–32 | 1,750,126,592 | 1,797,087,232 | 4 GiB |
| Resources | 33–39 | 1,796,726,784 | 1,891,471,360 | 4 GiB |
| Player ON build | 40–75 | 1,888,731,136 | 3,270,627,328 | 4 GiB |
| Player OFF build | 76–97 | 3,270,934,528 | 3,814,686,720 | 4 GiB |

The final free-space delta was 3,785,658,368 bytes. Retained generation allocation was 5,285,519,360 bytes, a difference of 1,499,860,992 bytes. The historical run lacks the per-command allocation samples needed to place its 990,552,064 bytes over 4 GiB entirely within the last action.

| Additional operation | Decision under the proposed limits |
|---|---|
| Create storage | No allocation before provision. A separate creation that leaves bytes before another provision command fails. |
| Grow or reattach | Require all writers settled, flush, verified detach, bounded host growth including transient copies and metadata, and identity and content verification on reattach. No measured bound is available. Apply the next command limit even on repeated phases. |
| Preserve ON and start OFF | Charge the preserved ON records before OFF. A separate resize past 4 GiB leaves no admissible OFF start. |
| Finalize or fail | Only the final admitted command can cross 4 GiB. Keep settlement and partial outputs within 6 GiB and external diagnostics within 8 MiB. No further writer can start above 4 GiB. Stop on unknown demand. |

**Decision.** No executable layout under the existing evidence. A revised proposal needs measured per-command pool allocations, a complete writer roster, independent bounds and separate review. Do not count sampled volume deltas as available pool credit or rerun the old generation to fill this gap.

## Demand allocation and capture limits

**Decision on 15 December.** Keep a fixed logical capacity with on-demand 1 MiB bands as a candidate. Reject resizing between actions and charging only the logical length. The host owns the backing directory and capture records. The proposed inner volume is separate from the canonical pool path. No replacement mount at a pinned path. The live runner, canonical volume rules and writer coverage have not been qualified for this design.

The [offline ledger](../../../../Tools/AssemblyShadow/Maintenance/resource_ledger.py) checks nine command starts. PI matched the nine historical command start times to the nine before events after admission to within one millisecond. All nine receipts report exit zero and no remaining process group. The generation digest chain binds the five phase verification records and their final outer receipts (3, 6, 7, 8 and 9). The other four time matches are observational. No command supplied a matching quiet pool allocation.

| Proposed account | Hard limit required before activation |
|---|---:|
| All backing blocks, band overhead, metadata and host allocation margin | 5,632 MiB |
| Cumulative capture including ON records, digests and overhead | 448 MiB |
| Separate failure settlement in the pool | 64 MiB |
| Total new pool allocation | 6,144 MiB |
| External logs including 1 MiB failure tail | 8 MiB |

At each start the model reserves all unused backing and capture capacity plus settlement, even if the planned payload is small. It independently checks the phase reserve, log reserve, temporary peak and free-space barrier. Only charged blocks already present count toward the next start. The synthetic ON endpoint of 3,900 MiB allows 196 MiB of cumulative capture before OFF. One more byte blocks OFF. At failure, keep that capture and all partials unchanged, verify the protected roster and charge both tails. The calculator consumes hypothetical quiet boundaries. It cannot establish real identity, writer isolation, transient maxima or fresh admission.

IR `f79fb47a` and LV `e3190113` reviewed and tested the initial model. IR `faf431e8` passed the expanded offline checks and reviewed both image records. LV `f88af38c` passed 19 tests per mode on `a0caac315`. PI added a combined failed OFF return at full capture and both exact tails, one-byte overruns and capture drift. PI passed 20 tests per mode with `python3 -B -m unittest test_resource_ledger test_resource_capacity test_space_policy` and the same command with `-O` in Maintenance.

### Host observations

The owner approved two small isolated images. PI tested them sequentially with 96 MiB nominal capacity, HFS+, a host Clang fixture, nine synthetic payloads of 1, 18, 1, 1, 1, 1, 2, 24 and 18 MiB and a final fill until ENOSPC. Both denied the attempted external write, preserved the sentinel and external record, detached and were removed. No further image operation is authorized by that approval.

| Sample in bytes | Single sparse image | Bundle with 1 MiB bands |
|---|---:|---:|
| Initial | 10,489,856 | 8,118,272 |
| After step 8 | 68,161,536 | 56,918,016 |
| After step 9 | 79,695,872 | 75,792,384 |
| Full | 102,764,544 | 100,671,488 |
| Detached | 100,667,392 | 100,671,488 |

The bundle reached 96 bands and exceeded nominal size by 8,192 bytes. The single image decreased by 2 MiB on detach. Do not credit the decrease. Samples do not bound transients or larger filesystems. The host free samples before and after each run were 81,302,024,192 to 82,611,343,360 and 82,609,213,440 to 82,609,340,416 bytes. Total peak was not measured. Retain the 36 KiB of local scripts, records and sentinels for review under coordination maintenance.

| Local file | SHA-256 |
|---|---|
| demand-93FAC556-1E08-48ED-870E-6362EEDD7DA4.py | 9002c76672f8bedb81c5bda60edd69d7d27fd51f850b59bd712b03c48473a1d3 |
| demand-b258bcc5-e114-4b86-a395-36f57c7ecd8e/record.jsonl | 5ed485268e4c03a08367b993308febf89f36f3ef3439e286734f537272a6328e |
| bands-9456C357-EC33-49B2-BE90-258BE726ACEB.py | 514900ee4e62b3e94306f29aa22285f5f160b3651dcc8346e8c19ae1460f68a3 |
| bands-d5f877c1-62ad-460c-8ea1-24994d991666/record.jsonl | e624eee5a4aee89e75212134cdb2021ef3987fe7e6ebe81d76c380b37675ee14 |

### Capture sizing and remaining admission

PI read the archived post-build object map pinned above. OFF had 412 unique SHA-256 values for 427 paths. All 412 were available and verified. Independent in-memory zlib 1.2.12 level 1 streams reduced 324,052,868 bytes to 104,599,104 bytes. Every decompressed digest matched. Rounding each stream up to 4 KiB gives 105,443,328 bytes before indices and other overhead. Only the 224 shared digests were available for ON at those paths. Its 188 unique digests were unavailable there. Record package, action and path separately even for duplicate bytes. Capture ON before OFF, enforce limits on actual compressed blocks and reject missing inputs. The OFF result cannot size ON or establish action-time provenance.

After both tests the locked 86-row inventory and whole pool matched 21,307,920,384 bytes. Free space of 82,629,730,304 bytes was 1,130,520,576 short of the 78 GiB plus 8 MiB scenario. The 74 GiB barrier with full outstanding log reserve would allow at most 3,164,446,720 bytes of prior growth at that starting free space, assuming no other change. Remeasure at each command. The remaining Homebrew downloads (224,708 KiB) and empty public NuGet cache cannot close the gap. No further cleanup or credit.

Before live use, establish a clean source path independent of paused edits, prove all direct and delegated writers are constrained, bound host metadata and transient allocation, verify band identities and action capture, and obtain separate review and a named release. Keep the ordinary cap, protected evidence, both High findings and H2 unchanged.

## December 15 update on headroom and object capture

The owner approved removing verified inactive Rider plugin archives, the Toolbox download and public npm package cache entries in addition to the existing Homebrew download scope. PI checked regular files, single links, open handles and public availability. The six downloads were the Copilot plugin ZIP, Toolbox DMG, two public Codex npm tarballs and the MongoDB server and tools Homebrew archives. PI removed the matching two Homebrew cache aliases and used targeted npm cache removal. No installed software, active environment, settings, local history or project evidence was removed. Restores may download these files again.

The six files accounted for 1,188,360,192 allocated bytes. Host free space went from 82,607,808,512 to 83,795,107,840 bytes, a 1,187,299,328-byte increase. Preserve the 4 KiB local audit record under coordination at `maintenance/downloads-8cdefb75-cbf2-4c03-a7aa-29c6ec9b8e76.jsonl`, SHA-256 `05752d0a748fcaebe14851a1f535b6986a030263105436a792f9a3985c41d777`. Total host peak was not measured. Two subsequent locked checks matched all 86 protected rows and the whole pool at 21,307,920,384 bytes. The free samples of 83,795,996,672 and 83,790,200,832 bytes exceeded the 78 GiB plus 8 MiB scenario by 35,745,792 and 29,949,952 bytes. No pool credit. Recheck before every command. This small margin is unreserved.

### Fixed compiler experiment

At `ffbc842d5`, the [action probe](../../../../Tools/AssemblyShadow/Maintenance/resource_action_probe.py) scanned and compiled a small C fixture with two different symbol definitions. In each case it compared the two dependency outputs and input snapshots, recorded arguments, process and file identities and compressed the object before path reuse. It restored both distinct objects from memory after OFF replaced ON at the same path. The ON and OFF compressed payloads measured 163 and 164 bytes in the PI sample. Tests rejected swapped modes, modified records, truncation, extra data, incorrect object bytes and oversized decompression.

IR `26ddee9b` passed the narrow source review. LV `14a79d22` and PI each passed 29 tests per mode without skips. Run from Maintenance with `python3 -B -m unittest test_resource_action_probe test_resource_writer_probe test_resource_ledger test_resource_capacity test_space_policy` and repeat with `-O`. The same process retains the pins. This test has no durable independent receipt, real compiler binary identity, PCH, link, signing or Player evidence. Its ON and OFF labels describe fixture variants only.

### Historical OFF declaration chain

PI ran [the pinned graph audit](../../../../Tools/AssemblyShadow/Maintenance/resource_off_graph.py) in both Python modes. The graph at the archived ON path was absent. The matched OFF graph contained 1,051 nodes. Every one of the 427 declared compiler actions had a matching output argument. None supplied the checked dependency-file options. The C and C++ precompiled headers accounted for 67 and 221 declared uses. All 425 object paths matched the link argument multiset, input list membership and direct build edges. The zero-based link node 631 feeds dylib signing at 633, then package copy at 638, then bundle signing at 1049. Each edge exists both in the declared build dependencies and the input paths. These declarations cannot establish which commands actually ran or what they read.

The next live proposal must capture both PCH producers and consumers, header content at action time, tool identities, the link inputs including baselib, intermediate signed and copied bytes, final bundle and running process. Preserve ON independently before OFF. Keep the clean source and bounded writer requirements, ordinary cap, four holds, paused work and separate release. Neither High finding closes here.

## Unity Bee actions and write limits

**15 December 2026.** These experiments use Unity 2022.3.62f2 on macOS arm64. They do not use the main project, a Player, the paused work or protected evidence. The [Bee probe](../../../../Tools/AssemblyShadow/Maintenance/resource_bee_probe.py) creates two independent graphs with three actions each. The PCH digest must match the object compiler input. The object digest must match the linker input. The linker requests ad hoc signing and codesign verifies the resulting test dylib. This fixture does not load the library.

PI corrected the first experimental link after it failed without libSystem and had a mismatched deployment target. The successful command uses libSystem.tbd and macOS 13 for both steps. A test expecting different graph hashes also failed. The graph is the same because each variant supplies its mode through separate action specifications. Compare the combined identity covering inputs, specifications and tool file pins. Preserve both records independently of reused names.

IR `a000958d` and LV `ab8e7dc0` reviewed the first implementation at `91398ea25`. At `f1dd1c353` the recorder hashes declared headers at both PCH and object boundaries, the action spec, recorder, Python and invoked tool before and after each action. PI and LV `08e96945` passed 33 tests in both modes without skips. Use `python3 -B -m unittest test_resource_bee_probe test_resource_action_probe test_resource_writer_probe test_resource_ledger test_resource_capacity test_space_policy` in Maintenance and repeat with `-O`. These are file observations around actions. They do not identify every loaded binary, helper, library or delegated writer.

### Limits observed

1. At `91398ea25`, a 256 KiB per-file limit stopped the Clang frontend. A temporary PCH file was exactly 262,144 bytes. Bee returned 3. No object or link action ran. Diagnostic preprocessing also failed. The external record survived.
2. In an owner-approved 384 MiB sparse bundle with 1 MiB bands, both fixture variants completed. The six compiler and linker processes exited zero. Each variant reported 925,696 bytes across its directory entries. The host backing went from 14,688,256 bytes to 15,663,104 and 16,621,568. Both joins held in each variant. Output hashes remained unchanged after the independent Editor attempt.
3. With 524,288 bytes free inside the volume after temporary padding, Clang reported no space left on device for the PCH. Bee returned 3 and only the PCH action ran. Its failure receipt and event log were readable. No object or linked output was produced. The backing reached 402,407,424 bytes across 384 bands. Removing the test padding increased inner free space to 391,245,824 bytes without reducing host allocation. Do not credit inner cleanup against the pool.
4. The isolated Editor project used no package dependencies. PID 95730 returned 1 without the expected marker after about 2.54 seconds. No time or space stop was recorded. Unity reported the project or disk read-only. The system recorded denied writes to the volume's TemporaryItems area outside the allowed project directory, the preferences lock, host metrics database and other paths. Neither the exact cause nor compilation stage was proved. The Editor and Bee process-name sample was empty afterward. The image was detached and deleted after externalizing diagnostics. The harness completion flag verifies preserved Bee outputs and cleanup only.

IR `a3474ee6` reconciled the six action receipts and constrained failure at record scope. The host free samples were 83,779,084,288 bytes before the image and 83,778,076,672 after. A locked check then matched 86 protected rows, 21,307,920,384 allocated bytes and 83,778,236,416 free. Peak host allocation was not continuously measured. The ordinary limit and four holds remain unchanged.

### Local evidence index

Retain the following records under coordination maintenance for review. The two scripts and result directories together used 60 KiB. Do not replay the mounted experiment without new authority.

| File | SHA-256 |
|---|---|
| bee-limit-FED40B68-AE80-4414-9AD1-248B982F72CD.py | b6a21b21c8df38cac9e09ef4d753ad55895ce233b1833b3a10f7c85ba4aa049d |
| bee-limit-81fba63f-a29c-479d-9206-9ffe9daec3e7/result.json | c3f338b89213eff485a51764eb6c6f4d78701ce8a25615a36e9656d153739c93 |
| bee-volume-266FCB48-5425-4452-952C-2088F3F93A5D.py | ae4276756440e8160e863a41b42738bdc3a2bf4279ea000b70e016899757e8cf |
| bee-volume-58316b07-44e9-4720-aaaf-2daac4ad4be8/record.jsonl | b0b3b58dfe123eec780030655309fc05fd0d6b2c008de1dbed8fbba0e85c7c7f |
| bee-volume-58316b07-44e9-4720-aaaf-2daac4ad4be8/denials.log | 0e139edc54fda2433fb24b51102ba4eab758e93ffd4c02a75ed434d7a882f6cb |

## Isolated Editor compilation and invocation

**15 December 2026.** The owner authorized subsequent image operations without repeated confirmation. This does not change storage limits, the LV13 pause, project execution releases or human decisions. PI used fresh 504 MiB HFS+ images with 1 MiB bands and a new empty project with an Editor script. No main project or Player ran.

| Attempt under coordination maintenance | Observation |
|---|---|
| editor-scope-f7c96d70 | Allowing the test volume, including its temporary directory, and the null device got past the earlier read-only dialog. Unity returned 1. UPM could not create its PID-specific local socket. |
| editor-ipc-286b8de4 | The UPM socket worked. The IL postprocessor socket was denied and Bee reported an IPC path longer than the platform limit of 104 characters. Exit 1. The initial detach was busy. PI verified that the fixture started adb PID 96733, held only the test log for its output and had no established connection. After stopping that process the normal detach succeeded. See the separate cleanup record. |
| editor-short-079a76bb | Short mount path and temporary IPC names for UPM and IL processing. Exit 0 and confirmation marker. The generated and copied 4,608-byte DLLs matched. |
| editor-bind-48406e46 | Exit 0. The managed method reported PID 96981, nonce, module ID and location digest. The first capture omitted the second response file. |
| editor-proof-6aa5eaf0 | Attachment reported no mountable filesystem. No Editor ran. The empty image was verified detached and removed. Cause undetermined. |
| editor-final-376125c1 | A fresh image with explicit GPT layout and a short mount path completed with exit 0. Both response files, compiler tool file digests, the graph, events, generated DLL, copy and managed observation are retained. |

All six images were removed. The corrected fixture allowed creation and removal of the PID-specific UPM socket and IL postprocessor socket names with a 32-hex suffix. It did not grant general host temporary-file writes. The IL name pattern is broader than a single action identity. Host metrics and preferences writes remained restricted. The diagnostic environment is not a supported isolation guarantee for all Editor services.

### Evidence replay

At demo `29dda19c8`, Editor PID 97170 ran Fixture.Confirm on Unity 2022.3.62f2. Compiler responses came from nodes 2 and 3, including the zero-byte second file. Node 4 compiled the 6,144-byte assembly and node 102 copied it. Of 103 run events, 102 had successful results. The unmatched node 6 is the ScriptAssemblies aggregate with no action or output. The graph has 105 nodes and the other two did not run. No claim of 103 successful commands follows.

The file SHA-256 was `488ec52b7874933b8f9efc2f2c3436329c27ad1084dbf91f73c408e6475e8163`. The module ID read from CLR metadata was `8e10229b-0810-47a4-969f-4dbfff9f3778`. Both DLL copies matched. The method reported the same module ID, the expected PID, nonce, path and hash of the file at Assembly.Location. This corroborates execution without independently measuring process memory. Unity added its revision to ProjectVersion.txt. The script and package manifest stayed unchanged.

Run [the read-only replay](../../../../Tools/AssemblyShadow/Maintenance/resource_editor_replay.py) from Maintenance with `python3 -B resource_editor_replay.py` and repeat with `-O`. IR `226c73e6` independently checked ordering and evidence. LV `f68a07f4` matched the result in both modes at verifier `b53abee5a`. PI rejected seven altered inputs in memory, then added response output and ordering checks and five tests in both modes. The verifier reads the pinned local receipt and does not run the DLL.

- Local evidence directory `maintenance/editor-final-376125c1-9075-43d3-a114-fc8390e2344b`. The record.jsonl SHA-256 is `2e732964126cd5688c71db7d45a57bf3044ba1038033be936b0fd3880a638918`.
- Local harness `maintenance/editor7-12BC0AF8-01AE-4586-9918-6D7553A25F94.py` SHA-256 `f81f1193ad39dc85b727e5b97396fd2c514e99387d4062675dd25ef984b9db20`. Retain prior attempts and logs in coordination for comparison. The six scripts and their records used about 1.14 MiB.
- The final Editor-loop maximum sample was 18,935,808 host bytes. Allocation grew to 19,460,096 at return and 19,525,632 on detach. Keep the larger observation. The true peak and delegated writes remain unproved. After cleanup the locked 86-row pool matched 21,307,920,384 bytes. Free space of 83,768,209,408 bytes exceeded the 78 GiB plus 8 MiB scenario by only 7,958,528 bytes. No reservation or pool credit.

### Main project admission remains separate

[The read-only source inventory](../../../../Tools/AssemblyShadow/Maintenance/resource_editor_inventory.py) restricts demo Git input to Assets, Packages and ProjectSettings at their unchanged trees. It counted 1,324 regular blobs totaling 10,564,195 bytes plus 570 regular blobs totaling 6,176,408 bytes in the sibling package tree. The lock lists 40 built-ins, 20 registry packages, one embedded package and one local package. The 20 local registry directories matched names and versions, with 12,539 files totaling 1,371,326,027 logical bytes. Two sorted JSON inventory digests matched `62ae149aa54eb1f9edd4fd43bc045451ea379cf378f2ae183b49f3db513a04a0` before the trailing newline. This inventory neither authenticates package origin nor stages a build.

Before any main-project run, independently bind installed package and tool bytes, prove the full writer and settlement budget, keep paused imports excluded and review a named one-use release. Preserve ON before OFF and join native compile, link, signing and Player evidence separately. Neither High finding, R03 nor H2 is closed by these isolated runs.
