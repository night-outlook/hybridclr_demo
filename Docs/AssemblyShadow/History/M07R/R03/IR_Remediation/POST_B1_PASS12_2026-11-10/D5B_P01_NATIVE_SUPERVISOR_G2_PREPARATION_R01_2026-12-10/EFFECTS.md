# Proposed effects and source limits

**Authorized Mac effects in this publication are zero.** [EFFECTS.json](EFFECTS.json) separates current authorization, source limits and proposed planning ceilings. The proposed locations and caps are design choices for review. Their availability, suitability and enforceability are unknown. They do not specify executable inputs.

## Proposed new layout

The proposed fixed root R is `/Users/ah/P01NativeG2R01`. The spelling uses the historical home prefix for precision. No such location was inspected or reserved. R and every newly provisioned destination must be absent before its own creation. Existing ancestors up to the home directory must already be independently approved. A collision or unresolved identity ends this proposal without an alternate name. A separate decision would cover provisioning. Subsequent mode parents must already exist with bound owner, device and inode when a mode starts.

| Relative names under R | Regular files | Logical payload cap in bytes |
| --- | ---: | ---: |
| `src/` with exact [project input listing](BUILD_INPUTS.json) | 27 | 460,322 |
| `build-a/p01-supervisor` and `build-b/p01-supervisor` | 2 | 2,097,152 |
| `bin/p01-supervisor`, the entire proposed runtime deployment | 1 | 1,048,576 |
| `witness/build-a.bin` and `witness/build-b.bin` | 2 | 2,097,152 |
| `witness/deploy.bin` | 1 | 65,536 |
| **Fixed subtotal before mode and temporary effects** | **33** | **5,768,738** |

The 11 directory names are R itself and its ten children `src`, `build-a`, `build-b`, `tmp-a`, `tmp-b`, `bin`, `observe`, `qualify`, `call` and `witness`. Propose private 0700 directories, single-link 0600 records and staged files, and single-link owner-only 0700 executable products. No general permission relaxation. The frozen G1 self check requires 1–1,048,576 bytes, owner execute, no bits in octal 07022, exact owner/path/length/hash, and protected ancestry. Source transport must preserve content and record the Git mode separately. All stored data stays private.

These are proposed rejection ceilings. Each of the two sequential builds has its own output, private temp area and framed evidence record. Allow at most 128 additional temporary entries created and 67,108,864 cumulative temporary file bytes written per build, including any caches. Count transient entries even when removed by the tool. No implicit deletion or cleanup by an operator. Propose 300 seconds per build from submission through evidence retention, 64 process starts including make and helpers, and 128 simultaneous threads across those processes. A future witnessed record must retain exact input identities, command data, environment, build tree, separate streams, exit, artifact and comparisons within the individual cap. An incomplete or oversized record is unusable. Actual helper lists, transient names or deterministic naming rules, compiler side effects, read and allocation budgets, metadata changes, monitor capability, timing and failure enforcement remain F02/F07. No unexplained cache, signature service, network, system log or additional helper is implicitly allowed. No claim that a Mac build fits these choices.

## One separately scoped mode

Let K denote the externally bound, nonzero lowercase 64-hex stable scope digest. K is never allocated here. Observation and each qualification case have distinct purposes and keys. One R05 entitlement must keep its key across process, session, release, approval serialization and restart. Changing the directory, request or nonce cannot reissue that entitlement.

| Effect | Observe | Qualify or Call |
| --- | --- | --- |
| Project startup | One supervisor, controller plus storage and orchestration threads | Same three threads, then one backend worker |
| Subject | No child | At most one directly owned child after consumption. One native fixture for Qualify or the R05 reader for Call |
| New native storage | One `observe/observe-K.bin`, at most 65,536 bytes | One `qualify/p01-K/` or `call/p01-K/` with six files, at most 73,730 bytes |
| Separate proposed external record | One `witness/observe-K.bin`, 16,384 bytes | One `witness/qualify-K.bin` or `witness/call-K.bin`, 16,384 bytes |
| Total incremental payload ceilings | 81,920 bytes in two files | 90,114 bytes in seven files and one directory |

No extra anchor copy or stored raw request is proposed. External approvals, input, identity roster, PE-02 and plan evidence require their own admitted channel. A missing channel blocks use. Witness files are proposed independent records, outside the supervisor schema. For each mode budget one already identified parent process with one participating thread and no additional helper. Its four private pipes cover EOF stdin, separate outputs and FD3, with a fifth pipe only for Call FD4. Bind every endpoint, block, writer, close, backpressure and terminal state. Propose up to 4,097 captured bytes per outer output, including overflow detection, and 8,190 bytes for all framing, identities, timing, status and close evidence within 16,384 bytes. Require empty outer outputs for clean acceptance. An overflow, uncertain capture or incomplete terminal evidence invalidates the observation. Any partial data stays private. This is a proposed external policy independent of reader stream sizes.

- **FD3** accepts at most 524,288 request bytes with one additional refusal byte and EOF. **FD4** accepts 1–4,096 Call bytes of exact approved UTF-8 with one additional refusal byte and EOF. Qualify instead uses the internal ten-byte synthetic input. No private input is released to a child before the reviewed handover. Private I/O has 34 slots, at most 33 held directories and 2,097,280 operations per context.
- **Observe** holds at most 128 ancestor and 64 object descriptors during comparison, plus baseline resources. Its [finite budgets](PE02_FEASIBILITY.md) are distinct from the process backend. The private result uses its own exclusive file. The supervisor records no raw observed contents.
- **Qualify and Call** retain eight store descriptors across backend setup, five internal pipes and a kqueue. With three standard descriptors this accounts for 22 descriptors at that point. The backend audit bounds its enumeration to 128, all numbers below 4,096. It does not establish exclusivity. No new opens, reassignment or competing reaper during the critical interval. Backend read/write/poll caps are 262,144 / 131,072 / 65,536. Each pre-exec child report allows up to 64 writes and the GO loop allows up to 64 reads. The 4,500 application operation ceiling is a conservative source estimate for pre-exec only. The store has 131,072 operations and 4,096-byte write chunks. These are separate counters, not a whole-machine call budget.
- **Campaign size** is unresolved. The twelve fixture IDs are a vocabulary. G4 still needs a frozen case roster including fault and lifecycle cases. For O observation scopes, Q synthetic scopes and C reader scopes, native plus witness payload is at most `81,920 × O + 90,114 × (Q + C)`. C is at most one for the original entitlement. All three authorized counts are currently zero.

## Clocks and terminal facts

The setup controller begins with 120 seconds. A decoded 1–120 second request can only tighten from the original setup start. Observe then has a separate 1–600 second total through persistence and 1–30 second first-fault cleanup allowance no greater than its declared total duration. Qualify and Call each have a maximum 300 seconds starting immediately before the sole submission through input, EOFs, wait and retention. The earliest original fault time τ controls the TERM phase end at τ + 5 seconds and final bound at τ + 10 seconds, tightened to κ + 5 seconds for an earlier KILL phase at κ. Tighter limits win, including polling and dispatch. First-winner diagnostics remain separate. Clock anomalies or observed final expiry mean terminal STOP and cancellation. No fresh allowance on late return.

Proposed external elapsed ceilings are 810 seconds for Observe and 490 for an attempt. They reserve 60 seconds in aggregate outside the conservative internal sums of 120 + 600 + 30 or 120 + 300 + 10. Measure once from before submission through real wait, final close and private witness retention. No extra slack accrues to internal phases. Unobservable internal transitions cannot reset the external clock. Expiry invalidates the evidence. Unknown creation, kernel stalls, late writes and shutdown stay unresolved. These bounds limit decisions and do not prove physical termination. Timely control, clock and suspend behavior, final observation, external cancellation semantics, and accounting for work after a timeout still require actual evidence.

## Storage and custody

| Exclusive file per attempt | Maximum bytes |
| --- | ---: |
| `attempt.json` | 4,096 |
| `stdout.bin` | 32,769 |
| `stderr.bin` | 4,097 |
| `events.bin` | 16,384 |
| `caller_receipt.json` | 8,192 |
| `manifest.json` | 8,192 |

Events are at most 256 fixed 64-byte records. Stdout accepts 32,768 bytes plus a refusal probe. Private stderr has room for 4,096 plus a probe. Any stderr invalidates clean acceptance. The store creates all six exclusively before backend setup. Flush the consumption record and directories before submission. The reviewed path requires ordinary-file fsync and Darwin F_FULLFSYNC, directory fsync, checked identity and once-only close. External witness and deployment durability require separate proof. A failed preparation or existing partial record is preserved. No overwrite, retry, reset, reuse, fallback flush, reattachment, cleanup or promotion from disk.

Before any creation, require complete accounting for prior deployments, admission, approval, verification, archive, inventory, checkout roots, attempts and other protected objects. Include the historical `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0` and `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01` scopes. Textual separation is insufficient. Resolve aliases, mounts, normalized names, hard links, ancestry and held identities under the admitted policy. Paths must meet the specific operation's constraints, including private parent length below 4,096 bytes, at most 32 components after root and at most 255 bytes per component. Require matching positive real/effective UID and private parent identity. Preserve non-writable-by-others root/owner ancestry and no-follow access.

The finite forbidden roster has 64 device/inode slots. Checks include traversal from `/`. A roster that would forbid a necessary shared ancestor cannot pass. Require all relevant protected directory ancestors and individual protected identities. An external account must justify relevance and every exclusion. If all 88 historical files need individual slots, the roster is short by at least 24 even before directories. A directory shortcut, path list or silently shortened roster is insufficient. Inability to demonstrate complete coverage is a stop. Final store operations use the held parent without re-resolving the full absolute ancestry. T-04 must cover relocation through retrieval. Earlier matching observations cannot prove continuing custody.

Logical payload excludes filesystem allocation, directory overhead, metadata, ACLs, inherited protection, quotas, snapshots, journal, logs, transit, runtime stacks, process memory and kernel resources. Before any operational decision, supply actual capacity and headroom, authorized readers, retention duration, expiry policy, incident handling and durable no-reset custody. Loss, rollback, ambiguous absence, corruption or reconstruction of an eligibility record does not create a fresh attempt. Preserve uncertain objects until a separately authorized disposition. No deletion authority follows from expiry.
