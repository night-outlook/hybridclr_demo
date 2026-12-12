# Independent review request for build custody

**D5B-P01-BUILD-CUSTODY-R01 · Primary Implementation → Independently Review**

Assess whether the model correctly detects breaks in supplied custody evidence for one synthetic build pair from preflight through retrieval. This covers part of [F05](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) only.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Then read [build comparison acceptance](BUILD_COMPARISON_ACCEPTANCE.md), [acceptance evidence](CONSUMED_REVIEW_CHECKS.json), [scope and interpretation](CUSTODY.md), [replay](REPLAY.md), [summary](CUSTODY.json), [matrix](MATRIX.tsv), [pins](SOURCE_HOST_EVIDENCE.json), [state](STATE.json), [preservation](PRESERVATION.json), [remote identities](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json).

| Role | Commit | Tree |
| --- | --- | --- |
| Build comparison independent return B | `6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0` | `e0adf0f790a82289cf672159d435da0f2dece077` |
| Tested custody source P | `e12b8335fa3c83114f58f8c66b4680018bd301e3` | `17793f52b6266eb47acdaea70ce340886bba8370` |
| Evidence H | Resolve from the remote handoff | Verify externally and require sole parent P |

1. Verify exact changes, parents, Git modes and pins. Check both original entry-point suffixes. Compare Primary acceptance with the [R02 findings](../D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) and confirm the historical R01 return, BC-IR-01 closure and all earlier scopes remain intact. Check the previous source and scope under `acceptedBuildComparison`.
2. Inspect the [model](checks/custody.py), [scenarios](checks/check_custody.py) and [interval oracle](checks/interval_cases.py). Compare them with [T-04](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md), the [build proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md), [effects](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) and the accepted [R01 comparator](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/build_comparison.py).
3. Replay the four isolated checks. Add independent bounded cases for gaps at boundaries and between snapshots, malformed records, mixed references, time ordering, expiry, ties, stops and revocation, unsigned endpoints and simultaneous issues. Verify each subject separately and the grouping of records. Check that unadjudicated results cannot establish truth, continuous observation, accountable roles, authorization or physical enforcement.
4. Return **PassBuildCustodySourceOnly** or **ReturnRequired** with independent evidence, exact identities, limits and any required corrections. Publish in a fresh sibling review directory, verify the remote result, return to Primary Implementation and stop.

Web Linux synthetic source review only. Preserve original packets, source, entry points and Local records. No Local assignment or synchronization, Mac operation, private inspection, provider contact, Make invocation, target build, deployment, live observation, supervisor or reader execution. Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 independently required.
