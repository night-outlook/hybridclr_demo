# Can the G1 storage roster represent every required identity?

**D5B-P01-ROSTER-COVERAGE-R01 · Web source only · F04 remains open**

Under the [ledger's conditional example](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/LEDGER.md), one Observe and four Qualify scopes before a hypothetical Call leave 33 + 2 + 4 × 7 = 63 regular files. If all 63 require distinct individual entries, two more required directory identities distinct from those files and each other raise the count to 65. G1 has 64 slots. Even a single required identity can conflict if it is on the output walk from root through parent. No actual roster, applicability decision or fit has been established.

[Examples](COVERAGE.json) · [Storage rows](STORAGE.tsv) · [Wire rows](WIRE.tsv) · [Reproduction](REPLAY.md) · [Review request](INDEPENDENT_REVIEW_REQUEST.md)

## What the comparison means

[roster.py](checks/roster.py) takes immutable synthetic tuples for one output operation during one assumed stable interval. It accepts no paths and does no I/O. It never generates a roster, assigns a scope, chooses an exclusion or decides eligibility. All results have null actual fit and authority None. The possible dispositions are ConflictUnderAssumptions and Unresolved.

- **Required references.** Each claim has an object label and an unsigned 64-bit device/inode pair. Repeated mentions of the same label and pair count once for identity, with all reference positions retained in the comparison. Different labels explicitly mean different objects. A shared pair across those labels is an alias conflict. Multiple pairs for one label contradict the stable-interval assumption. Object and pair shortfalls are separate diagnostics. Neither resolves contradictory evidence.
- **Supplied slots.** Count every supplied row, including duplicates. Count exact pairs separately. A 64-row roster containing a repeated pair in place of the 64th distinct requirement leaves one identity missing. Unexplained extras and duplicates are reported even when they do not displace a requirement. Zero components and values through 2⁶⁴ − 1 test representation only. No identity is inferred from a name, digest, zero or unknown value.
- **Walk and creations.** The walk includes root, every component and the final parent. A hypothetical creation sequence is one Observe result, or the attempt directory followed by six files in store order. Check both sequences separately against required and supplied sets. An omitted required root is still a conflict. An extra supplied parent can independently stop storage. New objects cannot reuse a directory or each other under the fresh layout assumption. Repeated walk positions are reported for external analysis. Directory policy, real ancestry and alias interpretation remain unproved.
- **First supplied match.** With all other checks assumed to succeed, a walk hit precedes any creation. A creation hit occurs after that entry is created. A count above 64 refuses representation, so no native match or creation count is predicted. Later positions are hypothetical intersections only. A missing required pair may produce no native match. Such a case still conflicts with the stated coverage requirement. A match-free storage prediction never establishes complete coverage.

Indices in the report and tables start at zero. The explicit example limit of 1,024 claims or supplied rows bounds only the test workspace. Labels and reported scalar population counts use exact JSON integers through 2⁵³ − 1. Pair components remain integers in memory and are never emitted as numeric identities. Strict integer checks reject booleans, subclasses, floats and strings.

## Population uncertainty

For two groups of individually distinct required objects, sizes A and B, a stipulated common population S gives A + B − S entries, where 0 ≤ S ≤ min(A,B). With unknown overlap the range is max(A,B) through A + B. Subtract 64 from each endpoint and clamp at zero for the shortage interval. Only a positive lower bound proves a capacity conflict regardless of overlap. Distinctness and overlap need an external basis. Counts alone cannot prove that a required object is absent from the output walk.

| Conditional groups | Required identities | Shortage | Conclusion |
| --- | ---: | ---: | --- |
| 63 files and two files of unknown overlap | 63–65 | 0–1 | Unresolved |
| 63 files and two distinct additional directories | 65 | 1 | Insufficient |
| 88 individually required, distinct historical files alone | 88 | 24 | Insufficient |
| 64 required pairs, one duplicated slot replacing another | 64 | 0 | Supplied coverage incomplete |
| A required forbidden root alone | 1 | 0 | Walk conflict |

The first two rows represent different premises. The historical case stands alone. No presumed deletion, aliasing, merging of scopes or directory shortcut reduces the [accepted reservations](LEDGER_ACCEPTANCE.md). A lost, partial or uncertain prior attempt remains relevant until independently accounted for.

## Source behavior and evidence

All C references below are under `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1`, unchanged at tree `81b902e7f0b19690be5b9bcb0369de157712286f`. The [replay](checks/replay.py) links only test programs in Web Linux scratch. Storage and private I/O use the earlier in-memory operation models. The wire program runs the request codec and validation on synthetic data.

| Layer | Source | Observed or inspected boundary |
| --- | --- | --- |
| Request | request.c 13–41, 73–115 and store.h 20–67 | One little-endian u32 count followed by ordered pairs of u64 values. Each duplicate uses 16 bytes. The roster field occupies 1,028 bytes at 64 entries. All three modes refused a complete 65-entry example on encode and decode. The original digest failed after reordering. A digest over the new bytes only binds those bytes. |
| Observe storage | private_io.c 110–125, 196–263, 317–391 and driver.c 817–847 | Checks root and components, retains the chain, checks the exclusively created result and rechecks the chain on the complete path. The model exercises output storage only. Input observations precede it and are outside this roster test. |
| Qualify and Call storage | store.c 71–99, 221–232, 271–358, 438–478, 623–649 and driver.c 924–989 | Checks root and each component before creation, retains the parent and checks the attempt directory and six new files. The final path works relative to retained descriptors. Absolute ancestry and intermediate ownership policy require external custody. The fixture stops after prepare, with cancellation on successful controls. |
| Other subjects | private_io.c 395–476 and driver.c 924–989 | Qualify's separate image comparison receives no storage scope. Call has a separate input channel. Neither the external witness nor the observed input roster is certified by these storage checks. |

Each of two builds ran each program twice. The two Python configurations agreed with each other and every C table. The 261 storage cases contained 45 controls, 81 walk conflicts and 135 conflicts after creation. All 216 conflicts wrote zero payload bytes. The 126 attempt conflicts after creation left one through seven simulated entries with consumption clear. The other nine occurred on creation of the Observe result. No absence, retry, cleanup, reuse or durability follows from those observations.

The 21 wire rows include all three modes. The [synthetic coverage checks](checks/check_roster.py) also compare 4,080 small cases against list scans, 3,033 explicit overlaps against set unions, 100 ranges against enumerated endpoints, one large scalar overlap, 13 named examples and 121 invalid inputs. These checks supply no runtime observation or storage-owner evidence.

## What still blocks an actual proposal

The [F04 and F05 records](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) still require an accountable owner, UID and parent identities, applicable ACLs, mounts, name equivalence, protected roots, prior attempts, complete coverage and justification of each exclusion, quota, allocation, flush behavior, retention and change control through retrieval. Include both historical capture and inventory scopes identified in the [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md). Recheck applicability if separately authorized provisioning ever occurs. A missing record remains unknown. An identified conflict stops the affected candidate for review.

The experiment covers no real aliases, relocation, concurrency, leak behavior, live timing, Darwin execution, finalization run or independent custody. No production code, operational limit or target permission changed. [Decision order](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md) and [current state](STATE.json) remain controlling.
