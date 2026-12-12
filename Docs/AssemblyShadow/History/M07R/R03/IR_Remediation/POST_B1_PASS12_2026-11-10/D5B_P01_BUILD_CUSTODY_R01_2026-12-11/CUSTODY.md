# Build custody from preflight through retrieval

**D5B-P01-BUILD-CUSTODY-R01 · Web synthetic comparison for part of F05**

The five source snapshots can agree while the record has no coverage during build A. In the `points-only` case, even adding one tick each at preflight, delivery start, completed delivery and retrieval leaves the first gap at tick 13. A second case covers the entire interval up to retrieval but omits tick 22 itself. Both cases report discrepancies. These [examples](CUSTODY.json) use invented times and the reviewed project fixture.

## Scope and inputs

[T-04](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md) requires one accountable authority from preflight through retrieval. [F05](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) calls for a named interval, clock, excluded changes, stop and revocation, drift evidence and continuity. The [comparison](checks/custody.py) asks whether supplied claims are internally consistent for one proposed build pair. This is an offline check of already supplied values. It never issues an approval, starts a build or assigns a monitor.

- **Compared records.** The [accepted build comparison](../D5B_P01_BUILD_COMPARISON_R02_2026-12-11/COMPARISON.md) runs first after record shape checks. The inputs retain the original source, basis, directories, five checkpoints, ordered A and B records, and separate delivery from A. Wrong argument counts, invalid build order and inconsistent delivery still fail. No caller-supplied success flag bypasses comparison.
- **Times.** The model uses unsigned 64-bit nanosecond ticks on one assumed clock. In order, the events are preflight, arrival, before A, A start, A retention, after A, before B, B start, B retention, after B, delivery start, delivery completion and retrieval. The four build times come from the compared records. The other nine times are supplied separately. A tie is allowed in this logical order and provides no evidence of physical event ordering.
- **Scope.** Five nonzero lowercase 64-hex placeholders stand for a fixed plan, change owner, stop owner, witness and clock. The two owner references may agree. The witness reference must differ from both. Different strings cannot establish independence. Preflight must fall at or after the declared start of validity, and retrieval must precede expiry.
- **Grouping.** After validating the records, the model computes a SHA-256 reference over the exact ordered inputs, times and scope. This groups evidence after the fact. It cannot serve as a prior approval, stable eligibility key or independent proof. Even inventory permutations allowed by the original comparison require a new grouping reference. Every span and fault must carry the matching reference. It excludes the spans and faults themselves. Omitted or fabricated claims, or an entirely regenerated bundle, require external evidence to detect.

For independent reconstruction of the test reference, start with the ASCII bytes of `G1 synthetic custody R01` followed by one zero byte. Encode the outer tuple of inputs, times and scope recursively. The one-byte ASCII tags are `t` for tuples including named tuples, `i` for integers, `s` for ASCII strings and `b` for bytes. After each tag use an eight-byte unsigned big-endian count or integer value. A tuple count precedes that many encoded elements in declaration or row order. A string or bytes count precedes exactly that many raw bytes. Integers end after the value. Hash this stream with SHA-256. The digest is for comparing these fixtures only.

## Coverage and stops

The model checks each of eight T-04 subjects separately — selection, mounts, ancestry, toolchain, configuration, image, writer and wait. It also checks coverage for clock continuity and revocation monitoring. These labels represent continuing controls over the plan, permitted changes and applicable objects. An image need not already exist before its creation. No individual file inventory or per-process lifetime is inferred from a subject label.

A span `[begin, end)` covers its beginning and excludes its end. Each subject must cover `[preflight, retrieved + 1)`. Retrieval at the maximum unsigned tick is refused because the end would be unrepresentable. Spans may extend outside the required window. Scope validity is checked separately. The sweep starts at preflight, sorts intervals and moves the cursor to the furthest covered endpoint. Touching, overlapping, repeated or out-of-order claims can cover a window. A later span cannot fill an earlier hole unless it actually covers it. A missing subject has a gap at preflight. Coverage for one subject never substitutes for another.

The fault tuple is a required account of unresolved events for this scope through retrieval. An empty tuple assumes none were reported. Intervention, mount change, replacement, relocation, concurrent mutation, rollback, drift, clock break, stop, revocation or an unknown condition each remain visible, even if later observations match. Earlier unresolved events for the same scope count, including those before preflight. A future timestamp falls outside this record and is refused. The model has no clear, resume or retry event.

The test model permits up to 256 spans across all subjects and 64 reported faults. These are finite fixture bounds chosen for this comparison. They set no operational limits. All spellings, tick handling, the separate witness reference and the coverage categories are source assumptions for review.

| Result | Meaning |
| --- | --- |
| Refused | The first invalid structure, reviewed build mismatch, reference mismatch or out-of-model value raises `ValueError`. The harness records its reason. |
| Discrepancy | At least one subject has a gap, validity fails or an unresolved event exists. The report preserves the first gap per subject and every supplied stop, including ties and repeats. |
| Unadjudicated | No listed discrepancy appears under the supplied assumptions. Actual custody remains null and authority remains None. |

The earliest issue is the minimum of gap starts, reported effective times, preflight for a late start of validity, and expiry for an expired scope. It can precede preflight. It does not represent the time at which a real controller detected or acted on an issue.

## Verification and remaining evidence

The [scenario suite](checks/check_custody.py) exercises 527 cases. Across ten subjects and 13 ticks, all 130 one-tick omissions were detected and all 130 corresponding coverage repairs removed the gap in the synthetic inputs. Event cases remain separate. The suite also exercises simultaneous issues, stale references, invalid record shapes, expiry at retrieval, exact maxima, overflows and inherited build refusals. See the [matrix](MATRIX.tsv) and [replay guide](REPLAY.md).

The [pointwise oracle](checks/interval_cases.py) checks 10,298 interval examples separately from the 527 scenarios. This tests the sweep against small explicit sets of covered ticks. Neither suite observes a real clock, file, monitor, process or platform on the target.

## Boundary for a future witness

For each subject, a future independent witness would need to identify the governing plan and responsible parties, establish when control began, account for permitted changes and record the last instant for which it can attest continuity. A point check can support only the observed instant. Where coverage is missing, record the gap. Preserve the effective time of a stop or excluded change even when a later snapshot looks unchanged. During delivery and retrieval, account separately for transfers of control, moved ancestors and any interval without a known responsible party. This comparison cannot collect those facts or tell a controller how to intervene.

F05 remains open. A future decision still needs authenticated roles, a real clock basis and interval, an independently evidenced witness procedure, complete event and coverage records, treatment of gaps, stop and revocation enforcement, and proof of control through retrieval. This example covers the build and delivery record only. It establishes no continuity for later execution or the original session. The [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) remains unchanged. No new storage, observer or collection authority follows.
