# Independent review of the G1 build comparison

**ReturnRequired** · D5B-P01-BUILD-COMPARISON-R01 · 2026-12-11

One published statement about the exact compiler argument boundary needs correction. The three Python sources enforce the reviewed 30-token recipe. All four Web checks reproduced their outputs. I found no required source change. This review covers synthetic comparisons for parts of F02 and F07 only.

[Request](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## BC-IR-01 · Compiler vector length in the evidence

**Required documentation correction.** [COMPARISON.md](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/COMPARISON.md) line 13 at H states that each vector has 33 tokens including the compiler. Both vectors have **30**, indexed 0 through 29. The distinction affects the stated criterion for accepting each exact record. A 33-token record fails even if the two records share the same additional tokens.

I counted the literal recipe at G1 Makefile lines 3 and 12. Its 18 tokens include a single source placeholder. Replacing that placeholder with 13 ordered translation units gives 18 − 1 + 13 = 30. The compiler, SDK and output each occupy one position. Spaces inside a supplied spelling do not create more positions. The fixed layout has 33 regular files, a separate count.

| Zero-based positions | Contents | Width |
| --- | --- | ---: |
| 0 | Compiler | 1 |
| 1–11 | C11, optimization, warnings, Darwin feature, architecture, deployment minimum and sysroot switch | 11 |
| 12–13 | SDK and pthread switch | 2 |
| 14–26 | Ordered C units including fixture.c at 23 | 13 |
| 27–29 | libproc switch, output switch and output path | 3 |

[build_comparison.py](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/build_comparison.py) lines 11–12 and 190–194 build and check this vector. [check_comparison.py](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/check_comparison.py) lines 61–75 and 176–180 tokenize the pinned recipe and exercise every position. The [matrix](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/MATRIX.tsv) has 30 individual argument changes per role. Six shared substitutions, duplicating, changing flags, changing the include, replacing, swapping and changing the target architecture, bring the `argument` histogram to 66. The five `argument count` rows cover one extra and one split per role and a joint omission.

The [direct probe](raw/vectors.json) captured the unmodified P scenario, then inserted three copies of fixture.c before index 27. Both Python configurations returned the same results. The test command, script text, input pins, vectors and both stream identities are retained in that record.

| A tokens | B tokens | Observed comparison |
| ---: | ---: | --- |
| 30 | 30 | MatchedUnderAssumptions, only position 29 differs |
| 33 | 30 | ValueError, argument count |
| 30 | 33 | ValueError, argument count |
| 33 | 33 | ValueError, argument count |

**Correction for Primary** — Publish a correction referring to H, stating “Each argument vector has 30 tokens including the compiler. Only the output path at index 29 differs.” Keep the documented count consistent with the actual vector lengths and per-position matrix coverage. Preserve the original P/H evidence and the 33-file layout total. No change to the recipe, compiler flags, comparator, expected outcomes or operational thresholds is indicated. This review leaves the original packet intact.

## Immutable source and acceptance

| Role | Commit | Tree |
| --- | --- | --- |
| B · prior independent return | `8ac111e40b26ca069441dadecee37ff3b4f93315` | `86cc6dd9f23673de276b89e2c66a7935aa4826a0` |
| P · tested source | `ecd37c18281b2e680f98bf95a6aedcd146a49823` | `5c26b55ae56a511b6e48ef8e8abcad67a78c6242` |
| H · evidence | `643af1aaab4957583a5d9973ec9c9ecf1d5a909d` | `635b5afbaef75304f216cd87ef247e27f4c3a2e2` |

All four handoff heads were confirmed on `codex/assembly-shadow-r01b-h1`. The [identity record](IDENTITIES.json) verifies both sole-parent edges and the 17-path contract. P adds only the three checks. H adds twelve files and prepends 1,458 bytes to README and 2,860 to WEB_TO_LOCAL. Both prior documents remain exact byte suffixes. All changed paths are mode 100644. All 32 replay and eight inspection inputs, two outputs, 34 protected objects and 58 retained fields matched. The H packet tree is `b681c8c26f1dbb2bf5854abdd518f16eff32d8a4`. P and H share checks tree `14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8`.

Primary’s [roster acceptance](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/ROSTER_ACCEPTANCE.md) agrees with the [previous findings](../D5B_P01_ROSTER_COVERAGE_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). I checked the 22-path roster submission, 20 source and eight inspection inputs, 32 protected objects, 53 retained fields, 12 prior review additions, the index and all eleven indexed pins. I checked the four recorded Primary comparisons and the prior logs containing 76 command and 152 stream records. These were checks of existing evidence. No earlier native test ran here. PassRosterCoverageSourceOnly remains accepted within its F04 scope. All 135 prior post-creation conflicts and the obligation to reserve partial or uncertain work in full remain relevant. No actual fit or custody is established.

### Release and staged subset

G1 commit `395c90ccd2144c6c20ff5f603cdfa425458fbcb1` has tree `1319dbd7b29577f12255e135a931a7f61bd15554`. Its `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1` tree is `81b902e7f0b19690be5b9bcb0369de157712286f` at release, B, P and H. All recursive listings agree. I checked the R05 source identity and manifest pins, all 48 source and six documentation entries, mode 100644, lengths, SHA-256 and Git blob IDs. The source total is 663,568 bytes.

The [source check](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/source_set.py) lines 12–86 requires the pinned G2 listing and each supplied origin row exactly once. My independent walk began at the Makefile’s ordered units and followed quoted project includes. The staged set contains the Makefile, 13 units, 12 headers and r05_literal.inc, totaling 27 files and 460,322 bytes. The 21 exclusions total 203,246 bytes. The 23 direct system include spellings leave actual transitive platform dependencies open. The fixture supplies a Git mode string. The independent checks verified the actual Git modes separately. No Make evaluation or preprocessing occurred.

## Reproduction and independent challenges

Each original command used a fresh Web Linux x86-64 scratch directory with exactly the prescribed 32 P blobs. Python 3.12.16 ran normally and with optimization. All four commands exited zero, stderr was empty and every input remained unchanged. Both original outputs matched H byte for byte in each configuration. [Submitted replay](raw/replay.json) includes command records, position lists and the complete histogram.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| COMPARISON.json | 3,309 | `b794025a89fd9e1d04463d74e6cddb71455562e54fd86ce265ea0c5fb46ba82e` |
| MATRIX.tsv | 28,298 | `e9a51c40ae70a3b793ff0c9cfef7729e9b40ac1d06fa0db5ae2438a67a4459e2` |

[Independent reconstruction](checks/challenge.py) generated the expected names, first refusal reasons, histogram, baseline and boundaries without the submitted test driver or expected outputs. Both reconstructed output pins matched H. The original 708 unique rows consist of 465 baseline and inventory cases, 154 pair and per-build cases, 13 basis cases, 14 shared changes, 60 product and delivery cases and two limits. The seven matches stayed Unadjudicated. All 701 expected refusals matched.

[Additional results](raw/comparison.json) cover **674 separate cases per configuration**, with 662 expected refusals and 12 unadjudicated matches. The separate 33-token diagnostic is excluded from this count. The independent fixture uses a different UID, rotated source inventories, asymmetric counters, separated device/inode coordinates, distinct opaque witness contents and adjacent clocks at the unsigned limit.

| Group | Cases | Result |
| --- | ---: | --- |
| Control and origin | 82 | Alternate control matched. Each of 27 incorrect Git modes, path substitutions and mutable inputs failed. |
| Checkpoints | 420 | All 135 phase/file combinations rejected changed permissions, shortened content and changed inode independently. Each phase also rejected wrong order, list shape and identity collision. |
| Directories and identities | 63 | All eleven directory names and metadata were tested. Reusing an identity across paths failed. Equal inode on different devices remained distinct. |
| Paired records and paths | 80 | All 30 simultaneous substitutions and all 30 simultaneous deletions failed. Additional checks covered basis drift, shared output, lexical path limits and conflicts, time order and counters. |
| Products and delivery | 29 | A/B disagreement, stale references, changed final bytes, fresh digests, identity reuse, witness roles and source selection were checked separately. |

### Interpretation of the comparator

**Layout.** Lines 120–173 enforce exact membership and stable bidirectional path and pair assignments. Each of the five phases, arrival, before A, after A, before B and after B, must supply the same 27 owner-only 0600 files. The single directory inventory has eleven entries at 0700. A substitution at arrival is detected against later snapshots when the original pair reappears. The inventory does not measure continuous custody between samples.

**Build records.** Lines 175–206 compare A and B separately to the prior basis and fixed recipe, require the two distinct temporary and output paths and require normal exit zero. Touching intervals of 300 seconds each ending at 2⁶⁴ − 1 matched. Overlap or excess duration by one nanosecond failed. The per-build ceilings are 64 process starts, peak 128 threads, 128 temporary entries and 67,108,864 cumulative temporary bytes. Across two runs this gives up to 128 starts, 256 entries and 134,217,728 bytes. Thread peaks stay separate. The asymmetric control returned 65 starts, peaks [128, 1], 128 entries and 67,108,864 bytes.

**Delivery.** Lines 131–143 and 208–225 require exact lengths, digests and final bytes, with a distinct destination and the identity and digest of A. Selecting B failed even with identical bytes and the same inode on a different device. Recomputing a digest after a final-byte change did not repair a byte mismatch. Changing both products together left a stale source digest, then a different destination after refreshing the source reference. Updating all records consistently produced only a conditional match. Opaque witness changes can also match. Neither result authenticates a witness or establishes provenance.

**Fixed limits.** The 33 regular files comprise 27 staged inputs, three single-link 0700 products and three single-link 0600 witnesses. Product sizes range from one byte to 1,048,576 bytes. Each build witness is capped at 1,048,576 bytes and the delivery witness at 65,536. The fixed reservation is 460,322 + 5 × 1,048,576 + 65,536 = 5,768,738 bytes. Baseline logical bytes are 460,322 + 3 × 286 + 18 = 461,198. With full witness allowances the two image endpoints yield 2,623,013 and 5,768,738. No staging repetition multiplies retained source bytes. Temporary writes and physical allocation remain separate.

## Limits and handoff

The [proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md), [effects](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) and [open register](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) remain controlling. F02 needs actual host, environment, tool and helper identities, SDK, transitive dependencies, signing, search and reproducibility evidence. F07 needs named components, exhaustive effects, justified enforceable bounds, transfer, failure and custody through retention. Lexical comparisons and supplied totals cannot establish path resolution, absence, observation completeness, Mach-O validity, independent custody or deployment durability.

All accepted passes retain their scopes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly and N-01 remains resolved in documentation. All four external witness questions stay open. Decoded witnesses remain Unadjudicated and EvidenceOnly. Receipt consideration still requires timely live clean controller acknowledgement and independently witnessed normal exit 0 of the same supervisor. The selected partial reader result separately requires actual normal child exit 2 and the wrapper gap. Stored records confer no authority.

**Return to Primary Implementation for BC-IR-01 and stop.** Operational G2 stays blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 remains independently required. No Local assignment or synchronization, Mac work, provider contact, private inspection, Make invocation, target compilation, deployment, live observation, supervisor or reader execution.
