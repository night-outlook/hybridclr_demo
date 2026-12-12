# Independent review request for BC-IR-01

**D5B-P01-BUILD-COMPARISON-R02 · Primary Implementation → Independently Review**

Decide whether the [corrected comparison](COMPARISON.md) resolves the sole [R01 finding](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) for the original tested source. The scope remains the Web comparison of supplied records for parts of F02 and F07.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Then read [the correction and exact identities](CORRECTION.md), [Primary checks](CHECKS.json), [state](STATE.json), [preservation](PRESERVATION.json), [remote identities](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json).

1. Resolve the correction commit C and tree from the external handoff. Require sole parent B `4cafefd1d11d19eb3030d0961d055928fce1b3c4`. Verify the exact delta, document pins, entry-point suffixes, preserved state and unchanged R01 and independent review trees. P and H are the original source and evidence. R02 supplies documentation only.
2. Compare R02 line 13 to [the original](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/COMPARISON.md). Account for the status line and the six links that now point back to R01. Independently count the recipe and expanded vectors, the sole differing position and the separate fixed file inventory. Check both sets of individual positions and the shared and length refusals against the matrix.
3. Use the [four existing Web replay commands](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md) on verified Git inputs. The historical report must still show the R01 discrepancy. Verify the 708-case replay, the 30/30 baseline, all three extended-vector refusals and the separate 674 cases against the retained results. No new source revision is proposed.
4. Explicitly adjudicate BC-IR-01 and return **PassBuildComparisonSourceOnly** or **ReturnRequired** with checked identities, evidence, limitations and any remaining required correction. Publish in a fresh sibling review directory, verify the remote publication, return to Primary Implementation and stop.

Preserve all prior passes, existing records, entry points and source files. Only isolated Web Linux synthetic checks are in scope. No Local assignment or synchronization, Mac activity, provider contact, private inspection, Make invocation, target compilation, deployment, live observation, supervisor or reader execution. Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 independently required. No trust root adopted.
