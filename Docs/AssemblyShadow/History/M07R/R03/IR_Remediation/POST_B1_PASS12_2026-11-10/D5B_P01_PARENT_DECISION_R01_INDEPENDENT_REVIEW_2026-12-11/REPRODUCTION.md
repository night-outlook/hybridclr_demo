# Reproduce the critical parent design review

Use Web Linux and a complete demo Git object database containing this review, B, P, H, the earlier Primary packet, the eleven accepted histories and their source, evidence, correction and review objects. Run from the repository root with this review directory available. The reference run used Linux x86_64, Python 3.12.16 and Git 2.56.1. Platform and Python version appear in the outputs. The verifier reads pinned objects with replacements and lazy fetch disabled.

Review [the verifier](checks/review.py), [the independent probe](checks/challenge.py), the [submitted model and tests](../D5B_P01_PARENT_DECISION_R01_2026-12-11/checks), [v1 reference](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/reference) and [earlier baseline commands](../D5B_P01_G2_PRIMARY_REVIEW_R01_2026-12-11/REPLAY.md) before running. Only the Web Python comparisons execute. Native files and build recipes serve as data.

~~~bash
set -euo pipefail
export GIT_NO_LAZY_FETCH=1
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PARENT_DECISION_R01_INDEPENDENT_REVIEW_2026-12-11
T=$(mktemp -d)
python3 -I -S -B "$R/checks/review.py" </dev/null >"$T/identities" 2>"$T/e1"
python3 -I -S -B "$R/checks/review.py" replay </dev/null >"$T/replay" 2>"$T/e2"
python3 -I -S -B "$R/checks/review.py" challenge </dev/null >"$T/challenge" 2>"$T/e3"
python3 -I -S -B "$R/checks/review.py" matrix </dev/null >"$T/matrix" 2>"$T/e4"
for stream in "$T"/e[1-4]
do
    test ! -s "$stream"
done
cmp "$T/identities" "$R/IDENTITIES.json"
cmp "$T/replay" "$R/raw/replay.json"
cmp "$T/challenge" "$R/raw/challenge.json"
cmp "$T/matrix" "$R/raw/additional.tsv"
~~~

Require exit 0, empty stderr and exact byte agreement on all four outputs. The scratch copies leave the packet unchanged.

1. **Identities** checks the [two publication contracts and object history](IDENTITIES.json), including raw Git object hashes, sole parents, source and context manifests, accepted attempt eligibility, entry-point suffixes, protected objects and inherited state. It also recomputes the logical ceilings. The four earlier source interfaces are read for comparison only.
2. **Replay** runs [the submitted commands](../D5B_P01_PARENT_DECISION_R01_2026-12-11/REPLAY.md). Each closeout child gets only four P files, EOF stdin and 30 seconds in its own new directory. Both normal and optimized runs must produce the exact H bytes for each output. The earlier check_all.py is run once at B and once at P using the four retained scripts and read-only access to Git objects. The outer timeout for each check_all.py is 600 seconds. Its own normal and optimized checks include the earlier 11 outputs across six suites. The [command record](raw/replay.json) binds the exit and both streams. The original B and P results have separate pins.
3. **Challenge** and **matrix** each run the same independent probe four ways in fresh directories with the four P files plus the probe, EOF and 60 seconds per child. The probe imports only the comparator and the v1 binding type from the project. It manually constructs the v1 bytes, BEGIN and END, generates the expected original names and labels, and reconstructs both original output pins without reading H or invoking the submitted test driver. The verifier compares the predictions to H.
4. [Challenge results](raw/challenge.json) include the mask sweep, supplemental groups and selected snapshot, BEGIN and END hashes. The mask digest streams the space-separated mode, success mask, failure mask, classification and sorted labels followed by LF in ascending nested order. The [supplemental matrix](raw/additional.tsv) gives name, classification and labels, separated by tabs. A dash means no listed issue. Discrepancy is a table label. Every returned Comparison remains Unadjudicated and EvidenceOnly with retry false. Repeated runs and the overlapping mask dimensions do not increase the distinct case count.

For publication readback, check that the returned commit has sole parent H, that its tree adds just the ten paths in the [index](INDEPENDENT_EVIDENCE.json) with mode 100644 and that all nine indexed artifacts match byte counts, SHA-256 and Git blobs. Its containing tree binds the index. Branch heads in the index describe the moment before publication. Later branch movement does not affect the immutable review inputs.
