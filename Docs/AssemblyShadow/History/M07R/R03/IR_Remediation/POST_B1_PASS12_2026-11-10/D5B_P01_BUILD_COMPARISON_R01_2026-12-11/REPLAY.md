# Web replay of the build comparison

Use verified Web Linux Git objects. Do not run the Makefile, a native build or any target program. This procedure is for independent source review only. No Local work is assigned.

## Verify before replay

1. Resolve B, P and H from the [review request](INDEPENDENT_REVIEW_REQUEST.md) and the supplied GitHub handoff. Verify the branch heads, sole parents, [publication contract](PUBLICATION_CONTRACT.json), protected objects and [preserved fields](PRESERVATION.json). Check the complete delta and the contract itself against the externally verified H tree. Confirm that P and H have the same `checks` tree `14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8`.
2. Recompute the length, SHA-256 and Git blob ID of each of the 32 source inputs and eight inspection inputs in [source-host evidence](SOURCE_HOST_EVIDENCE.json). Check 100644 blob mode independently from Git. The synthetic runner supplies this mode as a constant. It cannot inspect Git history.
3. Start with the [G2 listing](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_INPUTS.json) and follow its [G1 identity](../D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/SOURCE_IDENTITY.json) and [source manifest](../D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/SOURCE_CONTENT_MANIFEST.json). Verify both pins. Check commit `395c90ccd2144c6c20ff5f603cdfa425458fbcb1` and tree `1319dbd7b29577f12255e135a931a7f61bd15554`. Recursively list the G1 native source subtree in this commit, B, P and H. Its ID must be `81b902e7f0b19690be5b9bcb0369de157712286f`. Verify all 48 mode 100644 blobs and pins, 663,568 bytes, and partition the exact names into 27 inputs and 21 exclusions. Compare the literal Makefile recipe and includes against the listing.
4. For each command, use a fresh Web scratch directory populated with the 32 verified raw P blobs under their exact repository-relative paths. They comprise the 27 build inputs, two G2 JSON files and the three new Python files. Do not include the expected outputs. Inspect all three Python sources before executing. Use the scratch root as working directory, closed input or EOF, separate output streams and a 30-second timeout per command.

## Run the four checks

Primary used Linux x86_64 and Python 3.12.16. The exact argument vectors are in the evidence record.

```sh
python3 -I -S -B Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/check_comparison.py
python3 -I -S -B Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/check_comparison.py matrix
python3 -I -S -B -O Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/check_comparison.py
python3 -I -S -B -O Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/check_comparison.py matrix
```

Expect normal exit 0, empty stderr and unchanged input files for each command. Capture stdout byte for byte, including final LF. Running the script without arguments produces [COMPARISON.json](COMPARISON.json). The `matrix` argument produces [MATRIX.tsv](MATRIX.tsv), with one unique case name and the observed result per row, tab separated and sorted by name. Both interpreter configurations must agree.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| COMPARISON.json | 3,309 | `b794025a89fd9e1d04463d74e6cddb71455562e54fd86ce265ea0c5fb46ba82e` |
| MATRIX.tsv | 28,298 | `e9a51c40ae70a3b793ff0c9cfef7729e9b40ac1d06fa0db5ae2438a67a4459e2` |

Check that all 708 rows agree with the JSON histogram, with 701 refusals and seven Unadjudicated results. Recompute the matrix length and digest in the JSON. The two configurations repeat the same cases. Report any difference with the commit, input identity, exact arguments, disposition, exit and separate stream evidence. Preserve the original inputs and results.
