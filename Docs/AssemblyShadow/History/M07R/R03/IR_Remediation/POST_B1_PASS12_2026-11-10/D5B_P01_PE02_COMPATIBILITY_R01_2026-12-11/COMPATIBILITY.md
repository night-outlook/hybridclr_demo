# PE-02 compatibility with the accepted G1 supervisor

**D5B-P01-PE02-COMPATIBILITY-R01 · 2026-12-11 · Primary Implementation · Independent review pending**

**Result for the current installation — Unknown.** No independent PE-02 record is available in this submission. For a future assessment, preserve the authoritative installation facts before preparing either declaration. A successful generic plan cannot establish that G1 can express those facts. Even a G1 round trip cannot establish their authenticity. The tests below show exactly where information can be lost.

This is a focused Web source comparison of the [accepted G1 implementation](../D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/OBSERVER.md) and [generic plan](../D5B_P01_RUNTIME_PLAN_VALIDATOR_R01_2026-12-08/DESIGN.md) against [F10](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json). It adds two inert tests and evidence. Neither accepted validator, the supervisor, the reader, the intake nor a production policy changes. This work creates no new operational gate.

## What the paired tests establish

[Native](native.tsv) and [generic](generic.tsv) results share the same first two columns for 15 cases. Each side constructs its own declarations. The digest covers the four reader pins, ancestor paths, ordered files with lengths and hashes, and a graph with the same named roles, object assignments, roots and edges. All paired forms are whole NativeImage files. All cases are fabricated, including the three-byte image and the roles of the twelve Python modules. No declaration describes a real package. [Replay details](REPLAY.md) define the projection and its limits.

| Outcomes on those common facts | Cases | Interpretation |
| --- | --- | --- |
| Both structurally successful | `direct`, `startup_other`, `max_file` | Both roles select file zero. A distinct startup image is possible. A file exactly 1,048,576 bytes fits these examples. |
| Generic only | `links78`, `indirect`, `no_exec`, `no_pe02` | The generic profile and plan bytes match `direct` exactly. Explicit native fields change. The respective native reasons are PATH, UNSUPPORTED_DISPATCH, METADATA and UNBOUND_PREREQUISITE. A fixed opaque reference cannot tell us which case is true. |
| Generic only | `split_equal`, `split_other`, `over_file` | A second selected interpreter file fails native dispatch even at equal digest. One byte over the G1 file ceiling fails SCHEMA even within the generic budgets. |
| Native only | `later_candidate` | A second present file after the selected one counts as used in G1. The generic declaration has no selection group to preserve that fact and rejects a file referenced by no component. |
| Both refused | `unused`, `wrong_path`, `empty`, `two_launchers` | Check unused files, the exact launcher path, nonempty images and unique roles. The two formats need not diagnose them identically. |

The native-only success and `unused` share **identical** generic input bytes. Dropping the later file would lose a declared alternative. Inventing a component to satisfy the generic check would change the graph. Keep the independent record and each missing mapping explicit. There is no automatic converter, no equivalence claim and no new requirement to invoke both validators.

## How to assess an existing record

Apply the [accepted method, sections 3–5](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/RUNTIME_ADMISSION_METHOD.md) and [feasibility limits](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/PE02_FEASIBILITY.md). Use only already authenticated evidence within its admitted scope. Track the issuer, immutable record and section, independent verification basis, coverage and exclusions, applicable build, session, interval, replacement and expiry for each fact. Keep private material in its admitted channel. Distinguish each of these outcomes.

1. **Unknown or incomplete.** Missing origin, scope, coverage, link count, selection or evidence of applicability keeps that fact open. An unbound or malformed declaration is insufficient to diagnose an installed incompatibility. A missing member witness can even produce UNSUPPORTED_REPRESENTATION. Record the missing witness.
2. **Conflict.** Inconsistent applicable records require a resolution of authority, scope or supersession. Do not pick the input that validates. Do not combine unrelated builds or observation intervals.
3. **Demonstrated mismatch.** A reliable, applicable fact alone may exclude G1, even with the rest of the roster incomplete. Retain the exact rule and all known independent conflicts. Multiple defects may yield only the first reason. For instance, `indirect_and_links78` reports dispatch before file policy. Do not infer that links passed.
4. **Fits the declaration limits.** Every required fact and its evidence must survive representation, every precedence branch and budget must fit, and the independent review must address completeness. This supports separate planning only. E-05 current comparison, actual admission, continuity, caller qualification and authorization remain separate.

| Open row | Independent facts and the corresponding G1 limit |
| --- | --- |
| RA-02 · provenance | Bind issuer, exact OS build, architecture, installation, CPython configuration, and complete manifest. Syntactically matching installation, capability, inventory, selection and PE-02 digests are references only. |
| RA-03 · selection | Trace the unchanged seven arguments, three replacement entries and cwd through startup. Bind path, selected object, each FirstPresent or FixedMember rule, ordered candidates, required absences and exact ancestry. The direct flag is an assertion. A selected interpreter at a different object index is excluded. |
| RA-04 · imports | Account for startup, transport, normal, fallback, refusal and finalization, including conditional, transitive and earlier alternatives. Root reachability, seed names and coverage bits cannot show omitted imports. |
| RA-05 · forms | Keep distinct file paths even at identical hashes. Bind source and bytecode to complete ordinary files. For built-ins, frozen code and archive members bind the named member, authoritative membership evidence and full ordinary image or archive. A generic container seal supplies no ordinary file by itself. |
| RA-06 · native closure | Bind loader choices and transitive dependencies, including extensions, applicable precedence and actual containing images. A cache-only or opaque object cannot be replaced by another accessible image. Supervisor dependencies and reader dependencies need their own evidence. |
| RA-07 · current binding | Retain change controls and exact interval limits. Existing records can establish expected facts within scope. Actual E-03/E-05/E-07 and continuing applicability are unresolved. |
| RA-08 · capabilities | Check exact-build evidence for isolation, startup, encodings, transport, descriptor-relative operations, stable identity, timing, stdin/EOF, output and terminal behavior. Restrict claims to the evidence level in the accepted method. |
| RA-09 · finite costs | Recompute the complete roster, including later candidates, earlier absences, overflow probes, short-read allowance, validation and cleanup. Use the actual ABI and full request and result limits. Never prune a branch to make a plan fit. |

## Resolving the launcher question

The [C01 history](../D5B_P01_CAPTURE_C01_R01_SYSTEM_ENTRYPOINTS_2026-12-04/CORRECTION.md) reports two names for one inode with 78 links. It does not establish current dispatch or make Git part of the reader. The [earlier exception](../D5B_P01_CAPTURE_C01_R01_SYSTEM_ENTRYPOINTS_2026-12-04/LOCAL_DEPLOYMENT.md) stays confined to Capture. A declaration of 78 links fails G1 file policy. If the declaration instead says one and the actual regular file has 78, `observer.c` lines 406–416 and 447–450 would reject the metadata if reached. The latter is a source inference. No such comparison ran.

- If only a multiple-link conflict is established, a distinct design review would have to cover exactly which named roles, identities, alias relationships, origin, change controls, expected link counts and stability checks could be relied upon. G1 has no expected inode/alias graph. Equal digests alone cannot express common identity. A link rule change alone leaves dispatch unresolved.
- If dispatch involves a shim, service or separate target, first account for the complete resolver, selection inputs, selected image, argv, environment and cwd at each stage. Reassess whether a direct child still represents the interpreter, whether any extra process can outlive it, what wait status means and which effects are added. Any different mechanism or reader launch would require separate design and source review. No substitute path is selected.
- If the launcher is a single-link direct image, continue the evidence checks above. The [historical parent](../D5B_P01_CAPTURE_C01_R03_TOOL_ENVIRONMENT_2026-12-05/DIAGNOSIS.md) and [child](../D5B_P01_CAPTURE_C01_R04_CHILD_ENVIRONMENT_2026-12-05/DIAGNOSIS.md) reports distinguish submitted environment from startup state. They identify neither a current producer nor an R05 exception. No additional launcher hop, key removal or allowlist transfers.

**Present disposition.** The [existing intake](../D5B_P01_PROVIDER_EVIDENCE_CONTINUATION_R02_2026-12-08/PE_DEPENDENCY_STATUS.md) remains one private index of at most 16,384 ASCII bytes and six existing references total across PE-01/02/03. No index, request, response, new channel or supplier contact was created. The user's PE-01/03 access statement cannot establish PE-02 availability. Early assessment is optional. Independent PE-02 is mandatory before G3 observation. Actual fit remains unknown.

The [G2 preparation acceptance](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_PRIMARY_ACCEPTANCE_2026-12-10/PRIMARY_ACCEPTANCE.md) stands. F01–F07 remain prerequisites for a complete adoption proposal and F08 needs a separate user decision. No decision is requested. F09–F13 remain open. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. All 25 actual RA/CQ rows are open. No trust root, Local assignment, Mac operation or later gate entry.

[State](STATE.json) · [Source and results](REPLAY.json) · [Review request](INDEPENDENT_REVIEW_REQUEST.md) · [Publication contract](PUBLICATION_CONTRACT.json)
