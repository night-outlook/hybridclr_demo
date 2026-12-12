# Reproduce the independent build comparison review

Use disposable Web Linux scratch with the review packet and the immutable Git objects for the [submission](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/REPLAY.md), its roster predecessor and G1 R05. The recorded host was Linux x86_64 with Python 3.12.16. Git must be able to read the pinned history including the roster base, R05 source commit, its manifest and all referenced blobs. The replay requires no live branch access. No Make, compiler, target binary, Local host, private record or provider is used.

From the verified Web repository root run the following four review commands. The second runs the four submitted checks. Each Python child has a separate new scratch directory, a 30-second timeout, EOF on stdin and separately captured stdout and stderr. All checks use explicit exceptions under optimization.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11
T=$(mktemp -d)
timeout 90 python3 -I -S -B "$R/checks/identities.py" > "$T/IDENTITIES.json"
cmp "$T/IDENTITIES.json" "$R/IDENTITIES.json"
timeout 145 python3 -I -S -B "$R/checks/replay.py" > "$T/replay.json"
timeout 75 python3 -I -S -B "$R/checks/replay.py" vectors > "$T/vectors.json"
timeout 75 python3 -I -S -B "$R/checks/replay.py" independent > "$T/comparison.json"
for name in replay vectors comparison
do
    cmp "$T/$name.json" "$R/raw/$name.json"
done
~~~

## Reading the evidence

- [IDENTITIES.json](IDENTITIES.json) is produced by [identities.py](checks/identities.py). It verifies immutable commits, control records, protected objects, all 54 R05 manifest entries, full source and staged input pins, literal include closure, fixed layout and reservation. Under `release`, `claimedTokens` is 33, `expandedTokens` is 30 and `claimMatches` is false. The expected mismatch is retained. The pre-review remote heads are historical observations. Live publication identity is established by separate remote readback.
- [raw/replay.json](raw/replay.json) retains the four original command records, output hashes, full decoded summary and per-role argument position lists. [replay.py](checks/replay.py) reads the exact 32 inputs from P, verifies H equivalence, stages only those inputs and checks their contents again after each run. Each command’s output is compared to its H blob byte for byte, including the final LF. Matching output bytes reproduce the experiment, including the intended refusals.
- [raw/vectors.json](raw/vectors.json) records the exact two diagnostic commands and their source text. The probe calls the unmodified P scenario, observes both 30-element tuples, then inserts three copies of the existing fixture.c token immediately before index 27 for A alone, B alone and both. Each call must produce the first reason `argument count`. The probe records the baseline, both vectors, differing positions and all three outcomes. It never submits a compiler command.
- [raw/comparison.json](raw/comparison.json) uses [challenge.py](checks/challenge.py) in place of Primary’s check_comparison.py. This process receives only the remaining 31 verified inputs plus the independent script. It reconstructs the sorted case names and expected first reasons, histogram, logical byte totals, boundary records and exact output pins without access to H outputs or Primary’s runner. The parent checks both reconstructed length, SHA-256 and Git blob triples against H. The reconstruction is a calculation of expected outputs. The additional 674 cases directly exercise P’s comparison routines. Their sorted tab-separated names and outcomes are in `independent.additional.tableTSV`, with a separate pin, group counts and reason counts.

Both diagnostic commands and both independent commands require equal stdout within each normal and optimized pair. Their stdout can be reconstructed by serializing the corresponding `probe` or `independent` value as sorted JSON with two-space indentation and a trailing LF. All eight child command records include exit status and both stream identities. The [independent index](INDEPENDENT_EVIDENCE.json) binds the evidence, scripts and report. Resolve the index itself from the verified containing review tree.
