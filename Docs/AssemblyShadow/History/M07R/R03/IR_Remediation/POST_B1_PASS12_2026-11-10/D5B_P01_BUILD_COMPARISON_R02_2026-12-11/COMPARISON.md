# Comparing the two proposed builds and the deployed copy

**D5B-P01-BUILD-COMPARISON-R02 · Web source only · [BC-IR-01 correction](CORRECTION.md) pending independent review**

Two identical results can share an error. For example, both compiler records could omit `fixture.c`, then produce equal images. The comparator checks each supplied argument vector against the reviewed recipe before comparing the images. The [test matrix](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/MATRIX.tsv) includes this omission, a shared test-only include, altered flags and a shared change of toolchain pin. Each is refused.

This implements part of the comparison described in [build and bootstrap](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md) and [proposed effects](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md). Everything after the repository inputs is synthetic. No build ran and no image was transferred.

## What is compared

1. **Release and source delivery.** Primary compared the complete 48-file, 663,568-byte G1 Git subtree with the R05 identity and manifest. The [source check](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/source_set.py) requires the exact [build listing](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_INPUTS.json). It accepts the 27 named origin files in any inventory order, once each, with Git mode 100644, length, SHA-256 and Git blob checks. The 460,322 bytes include the Makefile, 13 ordered C units, 12 project headers and the literal include. The 21 excluded files stay out. Literal include lines in these pinned bytes account for the project inputs and 23 direct system header spellings. Transitive platform inputs still need independent evidence.
2. **Five snapshots.** The [comparator](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/build_comparison.py) checks all 27 staged files on arrival and before and after A and B. Every file must keep its exact name, bytes, positive owner, 0600 mode, ordinary type, single link and device/inode pair. The 11 directory entries appear in one inventory with mode 0700. The 33 regular files and 11 directories use distinct pairs. Git mode and proposed staged permissions are separate. Reordered inventories are equivalent. Missing, duplicate, additional or replaced rows stop the check.
3. **Two records in order.** Each record must agree with a separately supplied basis for UID, compiler, SDK and three opaque pins for platform, tools and settings. The model rejects direct spelling conflicts between preexisting tools and the fresh root, and compiler names that also serve as directory ancestors. Both records name the proposed source working directory and target `native`. Each argument vector has 30 tokens including the compiler. Only the output path at index 29 differs. The two temporary paths are distinct. The comparator constructs the expected arguments from fixed flags and the reviewed ordered units. The [fixtures](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/check_comparison.py) instead tokenize the pinned recipe and substitute whole tokens. They never evaluate Make or shell commands.
4. **Per-build limits.** Each record reports normal exit 0. Retention must follow or coincide with submission. B starts at or after retention of A. The proposed inclusive limits per record are 300 seconds through retention, 64 process starts, 128 simultaneous threads, 128 temporary entries and 67,108,864 cumulative temporary bytes written. The counters are supplied totals. They cannot establish which processes ran, completeness, physical capacity, timing accuracy or actual enforcement.
5. **Products and delivery.** All three products must be distinct, single-link, owner-only 0700 files of 1 through 1,048,576 bytes. Check each supplied length and SHA-256 against the bytes. Require exact A/B and A/destination byte equality. The deployment record must identify A by its pair and digest even if B has equal bytes. No normalization, retry, third build or alternative selection. The three 0600 witness files carry opaque nonempty data with separate caps of 1,048,576 bytes for each build and 65,536 for delivery.

## What the evidence shows

[Results](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/COMPARISON.json) and [replay](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/REPLAY.md) cover 708 distinct cases in both Python configurations. The 701 expected refusals include 135 single-file byte changes and 135 identity substitutions across the five snapshots. Each refusal checks the first applicable reason. Seven examples match under assumptions, including adjacent builds, reordered inventory rows and the two size boundaries. Their classification remains **Unadjudicated**.

| Example | Bytes per product | Total fixed logical bytes |
| --- | ---: | ---: |
| Baseline with three six-byte witness examples | 286 | 461,198 |
| Smallest image with full witness reservations | 1 | 2,623,013 |
| Largest image with full witness reservations | 1,048,576 | 5,768,738 |

The fixed reservation stays 5,768,738 bytes in every example. Temporary writes are cumulative and separate. A one-byte product demonstrates the lower size boundary alone. Equal arbitrary bytes cannot establish a usable Mach-O image.

## What remains open

This is a pure comparison of supplied Python values. The model assumes truthful, complete, ordered snapshots and a basis chosen independently before the records. Neither the basis nor witness contents are authenticated. A matching result returns `MatchedUnderAssumptions` with authority `None` and null actual build, deployment and toolchain. Inconsistencies raise `ValueError`. The fixture runner reads only the specified public project files and its own Python sources plus the interpreter's standard library. It has no path for loading an operational record.

The ASCII tool spelling checks are lexical. The comparator cannot establish path resolution, absence before creation, aliases, custody between samples, independent observation or actual copy provenance. It does not evaluate shell expansion, toolchain defaults, Make variable origins, helper arguments, process trees, environment, SDK closure, signatures, architecture, loaded images or deployment durability. Opaque witness lengths cannot establish complete streams, exit, timing or retention. The input forms here are internal to the tests.

[F02 and F07](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) still need actual named components, complete dependencies, observed effects, justified enforceable limits and accountable independent evidence. All earlier approvals retain their original scope. No change to G1, the proposed limits, the provider route or the operational decision.
