# Reproducing the synthetic custody checks

Use only disposable Web Linux scratch. No Make invocation, compilation, platform query, real clock measurement or target activity is part of the comparison.

## Verify the inputs

1. Resolve B, P and H from the [request](INDEPENDENT_REVIEW_REQUEST.md) and externally supplied handoff. Check both sole-parent edges, the [publication contract](PUBLICATION_CONTRACT.json) and the [preserved objects and fields](PRESERVATION.json). The new checks tree `6c0e56b7ed6f2e32295f24e592b9950f5f31f8ad` must agree at P and H.
2. Recompute each Git blob ID, length and SHA-256 in [source-host evidence](SOURCE_HOST_EVIDENCE.json) using raw mode 100644 Git blobs. Verify the 35 source and ten inspection inputs, including the accepted R01 checks tree `14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8`. The [prior source evidence](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/SOURCE_HOST_EVIDENCE.json) supplies 32 of the source inputs. These are the three original Python files, 27 G1 project inputs and two G2 specifications. Use the [R02 correction](../D5B_P01_BUILD_COMPARISON_R02_2026-12-11/COMPARISON.md) when interpreting R01.
3. Confirm G1 subtree `81b902e7f0b19690be5b9bcb0369de157712286f` against the [release identities](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_INPUTS.json) and manifest. Primary rechecked all 48 release files. Only the 27 listed inputs go into the disposable scratch directory. Examine all imported sources before running.
4. For each command, populate a fresh directory with only the 35 source inputs from P at their exact repository-relative paths. Keep each checks directory inside its original packet. Run from the new directory root, with EOF on stdin, separate output streams and a 30-second limit per command. Primary used Linux x86_64 and Python 3.12.16.

```sh
python3 -I -S -B Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_CUSTODY_R01_2026-12-11/checks/check_custody.py
python3 -I -S -B Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_CUSTODY_R01_2026-12-11/checks/check_custody.py matrix
python3 -I -S -B -O Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_CUSTODY_R01_2026-12-11/checks/check_custody.py
python3 -I -S -B -O Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_CUSTODY_R01_2026-12-11/checks/check_custody.py matrix
```

Expect exit zero, empty stderr, unmodified inputs and no extra files. Compare complete stdout including the last LF. The standard and optimized pairs repeat the same cases.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| [CUSTODY.json](CUSTODY.json) | 2,450 | `7badd50f0c105d88c6b030da21ca200c3c28816b7b0d50859772d566cb099cde` |
| [MATRIX.tsv](MATRIX.tsv) | 23,431 | `f7bde5e0f12edfccf409ee869606c04de199a3b72ca726d2613e042fc8f535c2` |

The matrix has six tab-separated columns without a header. In order they give case name, disposition, refusal reason, earliest issue tick, first gaps by subject, and sorted stops. A dash denotes an absent field. Rows are sorted by case name. Validate the 527 unique rows against the JSON histogram of 149 refusals, 238 discrepancies and 140 unadjudicated results. Verify the matrix byte count and digest in the summary.

The separate interval check covers ten nonempty windows times 1,024 subsets of ten possible intervals on endpoints 0 through 4. It adds 48 ordering cases with duplicates and ten high-end cases. Of 10,298 checks, 9,641 have full coverage and 657 have a gap. Verify the first uncovered tick as well as the totals. The oracle checks discrete ticks only.

Report the exact input and command identities, exit status and both streams for any mismatch. Leave the source packet intact.
