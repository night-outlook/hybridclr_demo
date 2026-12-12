# BC-IR-01 · Corrected compiler argument count

**Each argument vector has 30 tokens including the compiler. Only the output path at index 29 differs.** Positions are zero-based. This replaces the corresponding two sentences in [R01 COMPARISON.md](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/COMPARISON.md) line 13 at H. Use [R02 COMPARISON.md](COMPARISON.md) for the current reading. The [R01 verdict](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) remains ReturnRequired in history. Independent closure is pending.

| Immutable record | Commit | Tree |
| --- | --- | --- |
| Tested source P | `ecd37c18281b2e680f98bf95a6aedcd146a49823` | `5c26b55ae56a511b6e48ef8e8abcad67a78c6242` |
| R01 evidence H | `643af1aaab4957583a5d9973ec9c9ecf1d5a909d` | `635b5afbaef75304f216cd87ef247e27f4c3a2e2` |
| Independent return B | `4cafefd1d11d19eb3030d0961d055928fce1b3c4` | `3c510d01ac929e52b46c050d6e6f214699644904` |

## Counting the arguments

The [build listing](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_INPUTS.json) and the pinned G1 Makefile agree. Makefile line 12 has 18 tokens before expansion, including one `$(SOURCES)`. Replacing that token with the 13 C units from line 3 gives **18 − 1 + 13 = 30**. Substitution keeps the compiler, SDK and output path at one token each, even when a spelling contains spaces.

| Position | Contents |
| --- | --- |
| 0 | Compiler |
| 1–11 | Fixed flags ending in `-isysroot` |
| 12–13 | SDK path and `-pthread` |
| 14–26 | Thirteen ordered C units, with `fixture.c` at 23 |
| 27–28 | `-lproc` and `-o` |
| 29 | Role-specific output path |

The **33 regular files** in COMPARISON.md line 12 comprise 27 staged inputs, three products and three witness files. The 11 directories and 5,768,738-byte fixed reservation remain unchanged.

## Verification

Primary repeated all four [review commands](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md) from B. Their outputs matched the committed [identity record](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/IDENTITIES.json), [submission replay](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/raw/replay.json), [vector probe](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/raw/vectors.json) and [independent cases](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/raw/comparison.json) byte for byte. All eight child commands exited zero with empty stderr. Both interpreter configurations gave identical results.

- The 708 original cases still give 701 expected refusals and seven unadjudicated matches. In [MATRIX.tsv](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/MATRIX.tsv), the `argument` count of 66 covers 30 single-position changes for A, 30 for B and six shared changes. The five `argument count` cases cover an extra token and a split compiler spelling in each role plus one shared omission.
- The separate probe matched the 30/30 baseline under assumptions. Adding three copies of `fixture.c` before position 27 produced the length pairs 33/30, 30/33 and 33/33. Each was refused for `argument count`. The 674 additional cases comprise 662 refusals and 12 unadjudicated matches per configuration.
- [CHECKS.json](CHECKS.json) binds the original document, exact replacement, expanded template, positions, probe outcomes, stream identities and corrected document. Primary compared the full text after accounting for the status line and six links redirected to R01. Only the two sentences in line 13 changed meaning. The check also rejected the original wording, a 33-token variant, an index-28 variant and a 30-file variant.

The [historical identity record](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/IDENTITIES.json) deliberately reports the mismatch at H. Keep that result intact. Review the corrected text against the two actual vectors and the per-role mutation positions. No code, recipe, test outcome, threshold or operational decision changed. Actual build provenance, toolchain identity, deployment and witness evidence remain unbound.
