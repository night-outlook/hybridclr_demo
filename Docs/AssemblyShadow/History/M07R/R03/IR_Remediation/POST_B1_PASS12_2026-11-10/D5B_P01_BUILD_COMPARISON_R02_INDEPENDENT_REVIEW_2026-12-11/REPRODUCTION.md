# Reproduce the BC-IR-01 adjudication

Run from a disposable Web Linux checkout of this return with the Git objects for C, B, H, P and the history used by the [original independent replay](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md). The original replay reads the earlier roster and G1 R05 objects. The recorded environment used Linux x86-64 and Python 3.12.16. No network query is part of either check. Use the versioned Python sources only. There is no Make invocation, target build or deployment.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11
T=$(mktemp -d)
export GIT_NO_LAZY_FETCH=1
timeout 90 python3 -I -S -B "$R/checks/review.py" > "$T/IDENTITIES.json"
cmp "$T/IDENTITIES.json" "$R/IDENTITIES.json"
timeout 400 python3 -I -S -B "$R/checks/review.py" replay > "$T/replay.json"
cmp "$T/replay.json" "$R/raw/replay.json"
~~~

[The verifier](checks/review.py) reads objects by commit. Its first mode checks the B → C publication contract, the H and B packet trees, original finding, preserved objects and state, entry-point suffixes and document contents. It independently expands the fixed recipe as text, compares the resulting arrays to the original probe, and derives the matrix categories and fixed layout. [IDENTITIES.json](IDENTITIES.json) retains those results and the historical finding.

The second mode verifies the ten indexed B artifacts, loads only B’s three review scripts in new scratch, and executes the four original Python commands in order. The child Git calls refer to the verified object database. Each command uses EOF on stdin, separate streams and the original timeout. B’s replay script creates separate disposable directories for the eight inner Python commands. The first four inner commands exercise the original summary and matrix in both interpreter configurations. Two run the direct vector probe and two run the separate reconstruction and 674-case suite. All four outer outputs must equal the retained B blobs byte for byte.

[The replay record](raw/replay.json) contains the exact four argument lists, deadlines, exit codes, output pins, all eight child stream pairs, both histograms and the captured vectors and trials. The retained streams are available under [B’s packet](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_EVIDENCE.json). The old report must still contain `claimMatches: false` for H. The new comparison must reproduce C by replacing exactly the status line, six link destinations and the two sentences at line 13, and reverse to H exactly. The verifier also checks four incorrect text variants.

[The review index](INDEPENDENT_EVIDENCE.json) binds every other file in this packet. Verify its containing Git tree and sole parent C separately. Recorded branch heads describe the snapshot before the review commit.
