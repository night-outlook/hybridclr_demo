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
