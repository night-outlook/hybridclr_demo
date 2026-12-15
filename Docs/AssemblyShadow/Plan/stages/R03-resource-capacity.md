# PI recovery and resource capacity · 15 Dec 2026

The owner authorized administrative recovery of the old lock. The prior PI session was inactive and PID 35906 was absent. No assignment was active. Process and writable-handle samples showed no project writer. Those samples are point-in-time checks.

PI archived the original lock directory, took a new exclusive lock, copied the ten uncommitted files outside the repositories, checked SHA-256 before and after, and released the recovery lock. The files remain in place and LV13 stays paused. No tests or builds used those files. Preserve the local recovery folder `maintenance/pi-recovery-a0710929-5eb3-42c8-b99b-cdf5aab79333` under coordination until the owner resolves the paused work. It contains the prior registration, both lock records, backup, file manifest, inventories, policy checks and report. No output root was created, moved or retired.

## What fits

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
