# Reproduce the independent attempt eligibility review

Use a disposable Web Linux workspace with this sibling packet and the Git objects named in [IDENTITIES.json](IDENTITIES.json) and [the source manifest](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/SOURCE_HOST_EVIDENCE.json). Include the pinned G1 release, frozen store packet, prior custody history, B, P and H. The checks disable Git replacements and lazy fetching. The reference host used Linux x86_64, Python 3.12.16 and Git 2.56.1. Interpreter and platform versions are part of the recorded output.

Read [the object verifier](checks/review.py), [the independent probe](checks/challenge.py) and the [three submitted Python files](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/checks) before reproduction. Start at the repository root. Only the synthetic Python comparisons run. No native compilation, device, private record, Local task or operational command is needed.

~~~bash
set -euo pipefail
export GIT_NO_LAZY_FETCH=1
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_ATTEMPT_ELIGIBILITY_R01_INDEPENDENT_REVIEW_2026-12-11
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

All four commands must exit 0 with empty stderr. The first checks raw object hashes and single parents, the custody index and correction, preservation, publication paths and pins. The second executes the [four submitted commands](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/REPLAY.md) in separate fresh directories, with only the three P sources and P's historical STORE.tsv. Each has EOF stdin, a 30-second limit and separate captured streams. Both configurations must match H byte for byte. The [replay record](raw/replay.json) gives each command and both stream pins.

The last two commands each run the same independent summary and matrix with and without optimization. Each child has a 60-second limit and the same four blobs plus the independent probe. It imports only the comparator from P and reads only the frozen Web table as fixture data. Fixture commitments use a separate ASCII encoder. The probe reconstructs H's two expected outputs using the named scenario definitions, set partitions of the store rows and independent counts. The parent checks lengths and SHA-256 against H. Only the parent reads H. Count each scenario once across repeated runs.

[Challenge output](raw/challenge.json) contains the per-length enumeration, full-result hashes, reconstructed pins, store partition, representative complete results and supplemental counts. [Additional cases](raw/additional.tsv) uses the same seven columns as H, in order of case name, disposition, sorted issues, zero-based first stop, attempts, consumption reports and reset claims. A dash marks no issues or no stop. The two digests of full results use the deterministic JSON encodings in the probe, including the eligibility, authorization and retry fields.

For publication verification use the immutable review commit supplied in the return. Check its raw tree and sole parent H, compare the exact list of added paths and mode 100644 with the [index](INDEPENDENT_EVIDENCE.json), then compare each indexed artifact's byte count, SHA-256 and Git blob. The containing tree binds the index itself. The four pre-publication branch heads in the index describe a point in time. Later branch movement does not change the reproduction inputs.
