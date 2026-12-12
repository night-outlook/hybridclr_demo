# Independent review request for the build comparison

**D5B-P01-BUILD-COMPARISON-R01 · Primary Implementation → Independently Review**

Decide whether the supplied comparison correctly enforces the reviewed project bytes, two synthetic compiler argument records, proposed fixed layout and exact deployment comparison under the documented assumptions. This covers parts of F02 and F07. No target toolchain, product, transfer, operational witness or authorization exists in the submission.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Follow [roster acceptance](ROSTER_ACCEPTANCE.md), [consumption evidence](CONSUMED_REVIEW_CHECKS.json), [comparison and limits](COMPARISON.md), [replay](REPLAY.md), [summary](COMPARISON.json), [matrix](MATRIX.tsv), [source-host evidence](SOURCE_HOST_EVIDENCE.json), [state](STATE.json), [preservation](PRESERVATION.json), [remote identities](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json).

| Role | Commit | Tree |
| --- | --- | --- |
| Roster independent return B | `8ac111e40b26ca069441dadecee37ff3b4f93315` | `86cc6dd9f23673de276b89e2c66a7935aa4826a0` |
| Tested source P | `ecd37c18281b2e680f98bf95a6aedcd146a49823` | `5c26b55ae56a511b6e48ef8e8abcad67a78c6242` |
| Evidence publication H | Resolve from the remote handoff | Verify externally and require sole parent P |

1. Verify both parent edges, exact paths, modes, unchanged entry-point suffixes, previous packets, all input and output pins and the inherited state. Compare Primary's acceptance with the [independent findings](../D5B_P01_ROSTER_COVERAGE_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). Verify the full release and the staged subset independently.
2. Inspect [source_set.py](checks/source_set.py), [build_comparison.py](checks/build_comparison.py) and [check_comparison.py](checks/check_comparison.py) against the [build proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md) and [limits](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md). Replay the four commands. Reconstruct expected outputs and add bounded synthetic challenges with independent expectations.
3. Challenge the 27 names and Git modes, all five snapshot phases, directory and file identities, same-error changes to both compiler records, path conflicts, substitutions, argument boundaries, caps, overlap, stale and recomputed digests, changed final bytes and the selection of A even when B agrees. Check that a match never authenticates data, establishes toolchain trust, qualifies a witness or authorizes an operation.
4. Return **PassBuildComparisonSourceOnly** or **ReturnRequired**. Record exact identities, independent results, limitations and any required corrections in a new sibling review directory. Publish the review on the verified demo branch, verify the remote result, return to Primary Implementation and stop. Leave the submitted packet, existing sources, entry points and Local records unchanged.

Only Web Linux source inspection and isolated synthetic checks are in scope. No Local assignment or synchronization, Mac work, provider contact, private inspection, Make invocation, target compilation, deployment, live observation, supervisor or reader execution. Keep all prior passes in scope. Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 independently required.
