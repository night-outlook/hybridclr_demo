# C01-R03 internal implementation review

Scope: the four observed parent tool-environment keys, new inline source/tests/commands, and the preserved existing-deployment continuation. This is Primary source review, not Mac acceptance or an independent executable-admission verdict.

## Decision and preserved boundaries

The current user return establishes that R02's parent-name check rejected CPATH, LIBRARY_PATH, MANPATH and SDKROOT while required PATH/LANG/LC_ALL remained unchanged. R02 source explains that refusal before driver and child execution. Source-host reproduction uses synthetic values for those names; actual Local values are not known.

The selected correction adds those exact names solely for removal. Each optional value is exact str, zero through 4096 Python characters, maximum 16384 total. A policy review favored opaque removal over path parsing: consumers give the strings differing semantics, and interpreting discarded values would add operational behavior without proving origin. Required values, unknown-name rejection, unchanged CF checks, complete pre-reset snapshot equality and exact HOST_ENV replacement remain enforced.

Type/length checks and snapshot comparison necessarily inspect the values. They are not interpreted as paths, followed, executed, hashed, serialized or forwarded in the driver environment. Existing in-memory snapshots remain; secure erasure and reversal of startup effects are not claimed. The cap is a policy choice, not an observed Mac size or platform maximum. Name recognition does not authenticate an Apple component.

A bounded independent review of the final four source hunks found no material issue. It did not rerun the captured test suite or observe the Mac. Only require_parent_environment and main differ as top-level functions/classes from R02; main's additional fields are bounded name-only metadata. VERIFICATION.json records the exact AST comparison. Child probe source bytes, original child environments, fixture, command limits, capture implementation, file reader, same-process driver execution and outcome names remain unchanged. The original R02 source/test/commands and all nine Capture 1.0.1 source/test/manifest files are preserved byte-for-byte.

The child remains an independent exact-environment gate. The metadata probe and original fixture must both pass before admission; run-p01 does not attest a prior verification and still performs the original full selfcheck. A child with any newly admitted parent name still refuses. No new Mac helper, deployment overwrite or fallback executable is introduced.

## Fresh evidence

[VERIFICATION.json](VERIFICATION.json) and original stdout/stderr record **44 passing distinct focused methods** on Linux x86_64 / Python 3.12.16, including the ported R02 cases and new parent-policy regressions. Real source-host child execution exercises the unchanged fixed probe/fixture. New tests cover the reported name set with synthetic values, exact R02 refusal versus R03 normalization, each optional key/subsets, inert empty/path-like/Unicode values,4,096/4,097-character bounds and type rejection, required-entry/name/CF negatives, snapshot drift, private value/digest exclusion, exact driver environment and unchanged child refusal/no-write behavior. Two Python 3.9 syntax parses pass without implying a runtime compatibility matrix.

All 12 retained tool inputs were compared before and after testing. The prior 92-method capture evidence remains reused, not rerun; historical R02 method executions are not added to the fresh R03 count. New source pin: 26525 bytes, SHA-256 `5693aca5f81e02e2e499b38ee048306381fbd1f0f35cd1993191c1cd09bf99e0`, Git blob `1c147d70b675507fb875fcf57d67993d3ebe05b5`.

Actual Mac values, CF validation, driver/runtime observations, child startup and full selfcheck/P01 results remain unobserved by Primary. Publication requires exact remote source readback and a new pinned handoff; no Local result or production acceptance follows from this evidence.
