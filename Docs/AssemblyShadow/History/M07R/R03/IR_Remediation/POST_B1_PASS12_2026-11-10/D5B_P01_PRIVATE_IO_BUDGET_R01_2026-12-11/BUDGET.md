# Private I/O operation counts and request lengths

**D5B-P01-PRIVATE-IO-BUDGET-R01 · proposed source analysis for part of F07**

The largest possible count in one of the three private helpers is **2,097,155**, leaving **125** of the 2,097,280 available operations. Two paths reach that count with different descriptor outcomes. At most **409,331 bytes** are needed for the fields of an Observe request that passes G1 request validation. Neither number changes an existing cap or supplies an operational budget.

[Replay and limitations](REPLAY.md) · [Calculated cases](OPERATIONS.tsv) · [Wire controls](WIRE_LENGTHS.tsv) · [Prior effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) · [Open inputs](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json)

## Counter semantics

Source references below are relative to `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1`, the unchanged G1 tree `81b902e7f0b19690be5b9bcb0369de157712286f` from `395c90ccd2144c6c20ff5f603cdfa425458fbcb1`. See [input pins](SOURCE_HOST_EVIDENCE.json).

- `private_io.h` lines 6–36 and `private_io.c` lines 31–81 define one counter per helper invocation. Each `begin` passing the before guard and the limit adds one, including failed and interrupted operations. Each corresponding `end` calls the after guard even on error. A refused before guard or a limit refusal adds no operation. The before guard was still sampled. An after failure can be recorded before the operation error. The first reason and first positive native error have separate fields.
- With a supplied guard, count two callbacks per operation plus any unpaired before sample. Self hashing also has a before sample and, if allowed, an after sample outside the counter. The cleanup argument is one only for result storage. Identity queries via `getuid` and `geteuid`, formatting, hashing and work inside the guard are outside the count.
- `private_io.c` lines 127–193 and 196–263 record an open in its slot before the after guard. Close the object or pipe in slot 33 first, then directories from deepest to root in slots 0–32. A refused before guard leaves the slot open. An attempted close removes the numeric descriptor before the after guard. Success remains a known close even on a later guard failure. Error records uncertainty, never retries, and stops the sequence. Remaining open slots are unattempted. Earlier failures need not reach close at all.
- `driver.c` lines 89–96, 247–270, 817–856, 924–950 and 1017–1035 place the helpers in the orchestration paths. The worker copies thread-local status before another call resets it. Completion requires a successful helper, no reason or guard failures, no unresolved or unattempted slots and evidence of close. Further byte counts, request decoding and mode checks still apply. Neither a low count nor known closure establishes receipt authority.

## FD3 and FD4

In `private_io.c` lines 266–315 let N = 1,048,576, R be read attempts including EOF and retries, and Q be polls. Each read requests at most 4,096 bytes. Each retryable read (EINTR, EAGAIN or EWOULDBLOCK) can cause one poll. An interrupted poll consumes that poll. R ≤ N. Three setup operations cover the initial stat and two flag operations.

| Path after setup | Count | Bound |
| --- | --- | --- |
| No attempted close | 3 + R + Q | Q ≤ R, at most 3 + 2N |
| EOF and attempted close | 4 + R + Q | Q ≤ R − 1, at most 3 + 2N |
| Successful payload of L positive bytes | 4 + R + Q | Q ≤ R − 1 − ceil(L / 4096), at most 3 + 2N − ceil(L / 4096) |

Shorter failure prefixes obey the same overall ceiling. With all N reads retried, N polls leave the descriptor open at exhaustion. With N − 1 retry pairs and an empty EOF, the helper can close successfully at exactly the same count. Empty data cannot pass the driver. A final positive byte without room for another read cannot prove EOF. A successful nonempty transfer costs at most 2,097,154 operations.

| Channel | Payload ceiling | Full chunks then EOF and close | One extra byte with full chunks |
| --- | ---: | ---: | ---: |
| FD3 request, all modes | 524,288 | 133 | 132 |
| FD4 input, Call only | 4,096 | 6 | 5 |

The extra byte fills the refusal buffer. No EOF or close follows there. Acquired bytes remain in status and returned length stays zero. Qualify uses internal fixture input. The FD3 ceiling applies before any request decoding, including to malformed bytes.

## Self comparison and private result

Let D count held directories including root (1–33). Root takes three operations. Each additional directory takes four. The chain therefore costs 4D − 1 to open and 2D to recheck. With D + 1 successful closes this contributes 7D operations. The object operations below are additional.

| Complete helper path | Count | Upper bound at D = 33 | Example at D = 5 with full chunks |
| --- | --- | ---: | ---: |
| Self comparison | 7D + 5 + R | 1,048,812 | 57 at 1,048,576 bytes |
| Private result on Linux | 7D + 7 + W | 65,774 | 52 at 37,124 bytes |
| Private result on Darwin, by inspection | 7D + 8 + W | 65,775 | 53 at 37,124 bytes |

**Self** (`private_io.c` lines 395–476) uses a named check, open and held check, then final held and named checks. Successful reads satisfy ceil(L / 65536) + 1 ≤ R ≤ N. One-byte reads of N − 1 bytes plus EOF reach the upper bound. At N one-byte reads of N bytes there is no EOF sample left. Length fails after 4D + 2 + N operations with all D + 1 slots open. An interrupted self read is terminal.

**Result** (lines 182–193 and 317–393) uses open, held and named checks, file sync, final held and named checks and parent sync. Only the ordinary file has the additional Darwin `F_FULLFSYNC` call. Successful writes satisfy ceil(L / 4096) ≤ W ≤ 65,536 including EINTR attempts. Exhausting the loop short of L costs 4D + 2 + 65,536 and leaves all slots open. A zero write fails immediately. Failure before finishing either helper takes a prefix of the bounded work. The 65,536-byte helper limit is distinct from the [37,124-byte encoded envelope bound](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/PE02_FEASIBILITY.md) and the separate working-capacity and ABI requirements.

## Sums along the driver paths

An FD3-only attempt costs at most 2,097,155. Reaching a second helper requires a nonempty successful FD3 read. Add at most one other context, including a possible failure there.

| Mode | Second helper | Conservative private operation sum |
| --- | --- | ---: |
| Observe | Private result, Darwin formula | 2,162,929 |
| Qualify | Self comparison | 3,145,966 |
| Call | FD4 pipe | 4,194,309 |

If both Call payloads succeed and are positive, the sum is at most 4,194,308. These are upper bounds. Simultaneous attainability, elapsed time and live enforcement are unproved. Thread-local counter reset does not imply release of other resources. In particular, do not assume observer and private descriptor lifetimes are disjoint. Driver, controller, observer, backend, store, external parent, child, metadata outside these helpers, storage allocation and durability need separate accounting. F07 remains open.

## Request representation

See `request.c` lines 13–103, `request.h` lines 5–18, `store.h` lines 20–23 and 49–69, `observer.h` lines 7–25 and 61–113, and `observer.c` lines 226 and 292. Count wire bytes, excluding string terminators, structure padding and the runtime-only `store.reviewed_request_sha256`.

Common bytes = 102 + self and parent path lengths + the lengths of eight outer and nine store digest strings + 16 per forbidden identity. The fixed 102 is 8 magic bytes, five 32-bit values, nineteen 16-bit string lengths, three 64-bit identity/owner values and three 32-bit mode, authorization and count values. Each path is at most 4,095 bytes, each digest string at most 64, and the roster has at most 64 identities.

| Validated mode | Common bound | Additional fields | Total bound |
| --- | ---: | ---: | ---: |
| Qualify | 10,404 | 0 | 10,404 |
| Call, empty self path and digest | 6,245 | 0 | 6,245 |
| Observe, also empty input digest | 6,181 | ≤ 403,150 | 409,331 |

The validated Observe suffix has 974 fixed bytes (3 × 4 + 14 × 66 + 5 × 2 + 6 × 4 + 2 × 2). Add the following variable bytes. All lengths are payload lengths.

| Row | Count limit | Bytes per row |
| --- | ---: | --- |
| Object | 64 | 104 + path, at most 1,128 |
| Component | 128 | 18 + name + member + membership digest + 2 per dependency, at most 402 before dependencies |
| Ancestor | 128 | 30 + path, at most 1,054 |
| Absence | 128 | 2 + path, at most 1,026 |
| Selection | 128 | 72 + 4 per candidate |

At 512 total dependencies and 512 total candidates the bound is 974 + 64 × 1,128 + 128 × (402 + 1,054 + 1,026 + 72) + 512 × (2 + 4) = 403,150. Fixed short paths such as `/` prevent simultaneous saturation of the independent widths. Even ignoring mode restrictions and using 2,048 entries each for dependencies and candidates, a complete field walk fits 422,770 bytes. This last bound excludes trailing or unparsed data. Neither bound narrows the refusal buffer or the outer witness proposal.

The six controls exercise real request encode, digest-bound decode and byte-identical re-encode on synthetic declarations. The wide cases deliberately use a 4,094-byte path component. Request round trips do not establish usable paths, disjointness, roster completeness, permission, installed compatibility or admission. No actual PE-02 profile, external identity, private input or entitlement was supplied.
