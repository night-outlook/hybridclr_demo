# C01-R03 — account for the four observed parent tool-environment entries

**The returned R02 failure is explained exactly by its parent key policy: CPATH, LIBRARY_PATH, MANPATH and SDKROOT were present, while R02 allowed only the three required entries and an optional CoreFoundation entry.** R03 admits those four exact names solely so their values can be removed before unchanged-driver execution. Child behavior remains unobserved and its strict prerequisites remain unchanged.

## What the current return establishes

The user reports one pinned `verify-existing` invocation, process exit 2, `UnexpectedEnvironmentKeys`, complete status capture and empty stderr. PATH, LANG and LC_ALL were present and unchanged. The five extra names were CPATH, LIBRARY_PATH, MANPATH, SDKROOT and __CF_USER_TEXT_ENCODING. Inline source, command record, all four remote heads and all five deployed Capture 1.0.1 files matched their pins. Driver, child probe and fixture did not run; admission, approval, verification subtree and P01 sink remain absent. This is the user-returned prerequisite state, not a Primary observation of the Mac or a new Local result publication.

At exact R02 source `750c228d8bb1c742550b166ef49a24c42c4b08cc`, `require_parent_environment` first checks required presence/values, then requires every extra name to equal the optional CF name. The four additional names necessarily fail that set check regardless of their values. That check precedes CF value validation and deployment reads. Therefore the return does not establish the actual CF value shape/UID, any discarded-value length, or any later runtime/child outcome.

This correction addresses an incomplete R02 startup policy. No additional raw environment dump is needed to explain the named failure. The values remain private and unavailable to Primary.

## Launcher context and the limits of attribution

[Apple TN2339](https://developer.apple.com/library/archive/technotes/tn2339/_index.html) documents developer-tool shims in `/usr/bin` that select corresponding Xcode tools. The historical [Xcode 5 release notes](https://developer.apple.com/library/archive/documentation/Xcode/Conceptual/RN-Xcode-Archive/Chapters/xc5_release_notes.html) document `xcrun` passing an explicitly requested SDK selection to subcommands through SDKROOT. These facts support a launcher-stage explanation for environment entries appearing after `env -i` supplies its original mapping.

They do not establish the exact producing component for every reported name in this Mac invocation. In particular, no primary source inspected here proves that the installed Python launcher generated MANPATH, nor does the documented `--sdk` case establish default SDK selection for this launch. The correction is grounded in the reported exact key names and a removal policy; it does not claim authentication of their origin.

The inspected Apple consumer sources also show why the values should not be forwarded or casually rewritten. Historical [Clang Tools.cpp](https://github.com/apple-oss-distributions/clang/blob/8204159ac8569f29fddc48862412243c2b79ce8c/src/tools/clang/lib/Driver/Tools.cpp) maps CPATH to include paths and LIBRARY_PATH to library paths. A wholly empty string contributes nothing there, while empty components of a nonempty list contribute the current directory. [ToolChains.cpp](https://github.com/apple-oss-distributions/clang/blob/8204159ac8569f29fddc48862412243c2b79ce8c/src/tools/clang/lib/Driver/ToolChains.cpp) treats SDKROOT as a potential sysroot path. Apple's [man.1](https://github.com/apple-oss-distributions/man/blob/248fab9b46e4f2de53e002a2c341367c1f156c9e/man/man.1) and [man.sh](https://github.com/apple-oss-distributions/man/blob/248fab9b46e4f2de53e002a2c341367c1f156c9e/man/man.sh) give MANPATH empty components special default-search behavior. These are consumer semantics, not evidence that those programs ran or that the reported values contain any specific paths.

## The narrow correction

The parent procedure permits optional, exact, case-sensitive names CPATH, LIBRARY_PATH, MANPATH and SDKROOT in addition to its existing accepted shape. Each value must be an exact Python `str` of zero through 4,096 characters. Four names therefore permit at most 16,384 characters in total. This is a chosen policy cap, not a platform maximum or a measured Mac value length. Oversized or non-string values are refused before normalization or driver execution. The tool-value gate uses `ToolEnvironmentShape`; an earlier whole-map shape failure can instead report `EnvironmentMapShape`.

These values are opaque. The procedure checks type/length and retains its existing complete-snapshot stability comparison. It does not split or expand path lists, resolve paths, inspect referenced locations, execute value content, hash values, or serialize them. Empty strings, colons, relative-looking strings, whitespace and other bounded text are removed in their entirety. The policy is admission for removal, not permission to retain tool configuration.

Required PATH/LANG/LC_ALL values stay exact. Unknown names, case variants, missing/changed required entries and a changed pre-reset snapshot remain refusals. The prior CF shape/range/current-UID checks remain unchanged. After existing-file verification, the same-process replacement still installs exactly the original three-entry HOST_ENV and executes captured unchanged driver bytes. None of the five optional entries is added to HOST_ENV, CHILD_ENV, a child argument or the capture manifest.

The parent diagnostic identifies known tool names present and explicitly states that recognizing names is not provenance. It prints no values, value lengths, or value hashes. In-memory snapshots exist while the procedure runs; removing environment entries does not claim secure erasure, reversal of earlier startup effects or complete native-environment custody. Independent launcher/interpreter/stdlib/Git provenance remains required.

## Preserve the child boundary and existing deployment

R03 preserves the exact five Capture 1.0.1 files at `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0`. It is a new externally pinned inline source passed as `-c`, with no Mac helper, copy, overwrite, rename or deletion. Its descriptor, single-link, owner/mode, roster, size/hash, deadline and separation prerequisites remain as documented in [RESUME_EXISTING.md](RESUME_EXISTING.md).

The original verifier must pass, then the unchanged metadata-only child probe and unchanged environment fixture must both pass before admission. The child has its original exact four-entry environment contract and receives no R03 allowance or normalization. A child that independently acquires any tool or CF entry still fails and stops before admission/selfcheck/P01 writes. The actual Mac child remains unobserved; a corrected parent is not evidence about it.

Only the aggregate `ExistingDeploymentAndEnvironmentPreflightPassed` plus complete capture and actual exit 0 permits the already-approved admission → full selfcheck → P01 sequence. That remains a procedural prerequisite; `run-p01` does not itself attest a prior verification or repeat the read-only probe. Its original full selfcheck remains required.

## Evidence and authority

[VERIFICATION.json](VERIFICATION.json) records fresh synthetic R03 checks, including comparison against exact R02 source using synthetic values for the reported names. It does not reproduce unavailable Local values. [RESEARCH_REFERENCES.json](RESEARCH_REFERENCES.json) distinguishes primary-source context from observed Mac facts. All prior R02 source, commands, tests and documentation remain preserved, as do all capture originals.

The current user instruction requests a newly pinned continuation. C01-A/C01-B and the existing P01 approval remain in force for the same approved Mac session. Execute the new pinned verification once only after the authoritative handoff and current physical prerequisites are checked. Any remaining failure returns as a fact without automatic retry or policy expansion. Local result publication remains separate, and production remains CLOSED_NO_LOCAL_EXECUTION.
