# Independent adjudication of BC-IR-01

**PassBuildComparisonSourceOnly** · D5B-P01-BUILD-COMPARISON-R02 · 2026-12-11

**BC-IR-01 is closed as a documentation-only correction.** [R02 COMPARISON.md](../D5B_P01_BUILD_COMPARISON_R02_2026-12-11/COMPARISON.md) line 13 accurately states that each vector contains 30 tokens including the compiler and only the output path at zero-based index 29 differs. The proposed fixed inventory still contains 33 regular files. No material finding or required correction remains for this scope.

The pass applies to P’s Web comparison of supplied records for parts of F02 and F07, read with the corrected description at C. The [R01 finding](../D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) remains historically accurate for H. Its ReturnRequired verdict and original evidence are intact.

[Request](../D5B_P01_BUILD_COMPARISON_R02_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## Reviewed identities

| Role | Commit | Tree |
| --- | --- | --- |
| P · tested source | `ecd37c18281b2e680f98bf95a6aedcd146a49823` | `5c26b55ae56a511b6e48ef8e8abcad67a78c6242` |
| H · R01 evidence | `643af1aaab4957583a5d9973ec9c9ecf1d5a909d` | `635b5afbaef75304f216cd87ef247e27f4c3a2e2` |
| B · R01 independent return | `4cafefd1d11d19eb3030d0961d055928fce1b3c4` | `3c510d01ac929e52b46c050d6e6f214699644904` |
| C · R02 correction | `a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c` | `bae19f52e2afa7afa8fcc4b3ad366e4e5d1bb862` |

I verified all four remote heads on `codex/assembly-shadow-r01b-h1` and each sole-parent edge from P through C. The [independent identity record](IDENTITIES.json) contains the exact ten changed path pins, including the contract itself. C adds eight documentation and evidence files and prepends 1,412 bytes to README and 2,521 bytes to WEB_TO_LOCAL. Both original byte streams remain exact suffixes. All ten paths are mode 100644. All nine pins listed in the contract, ten base input pins, 36 protected Git objects and 65 retained state fields matched. The original 32 replay and eight context inputs remain unchanged.

| Preserved or reviewed object | Git tree |
| --- | --- |
| G1 source at P, H, B and C | `81b902e7f0b19690be5b9bcb0369de157712286f` |
| R01 checks at P, H, B and C | `14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8` |
| R01 publication at H, B and C | `b681c8c26f1dbb2bf5854abdd518f16eff32d8a4` |
| R01 independent packet at B and C | `633c159129a22557852d22142d48de1e85064f2e` |
| R02 correction packet at C | `6047901a026571fe48afc9aeb484268a9ec8b2e8` |

## Correction and independent derivation

I reconstructed the entire corrected file from [the original comparison](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/COMPARISON.md). Line 3 changes status. Lines 5, 11, 12, 13 and 19 redirect six links to the original matrix, three Python sources, JSON summary and replay instructions. Each resolves to its original Git object. Only the two sentences on line 13 change the technical description. Reversing all three kinds of edit recovered the exact H bytes. The original text and variants with 33 tokens, index 28 or 30 regular files each failed the corrected-text check.

The pinned Makefile has 18 literal recipe tokens on line 12. Replacing the single source placeholder at position 14 with the 13 translation units on line 3 gives **18 − 1 + 13 = 30**. Substitution preserves the compiler and SDK spellings with embedded spaces as individual tokens. I compared both expanded arrays element by element with the synthetic vectors returned by the direct probe.

| Position | Verified content |
| --- | --- |
| 0 | Compiler |
| 1–11 | Fixed switches and operands ending in `-isysroot` |
| 12–13 | SDK and `-pthread` |
| 14–26 | Ordered units including `fixture.c` at 23 |
| 27–28 | `-lproc` and `-o` |
| 29 | Output under build-a or build-b, the sole difference |

The [comparator](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/build_comparison.py) lines 190–194 checks each vector against the reviewed recipe. The [matrix](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/MATRIX.tsv) covers every position 0–29 exactly once per role. The 60 individual changes and six shared changes (duplicate, flags, include, replace, swap and target) account for all 66 `argument` refusals. Both roles have an extra-token and a split-token refusal. A shared omission gives the fifth `argument count` refusal.

The separate inventory consists of 27 staged inputs, three products and three witnesses. The 11 directories are counted separately. The proposed fixed reservation is 460,322 + 5 × 1,048,576 + 65,536 = **5,768,738 bytes**. No input, recipe, test outcome or ceiling changed.

## Fresh Web Linux replay

I ran B’s four published commands from verified Git objects. All four exited zero with empty stderr and matched their respective B outputs byte for byte. All eight child commands also exited zero with empty stderr. All 16 child stream records matched. The normal and optimized Python configurations agreed. The [fresh replay record](raw/replay.json) binds the commands and results.

| Check | Result per configuration |
| --- | --- |
| Original 708 cases | 701 expected refusals and 7 unadjudicated matches |
| Original vector lengths 30/30 | MatchedUnderAssumptions, authority None |
| Extended lengths 33/30, 30/33 and 33/33 | All three refused for `argument count` |
| Separate 674 cases | 662 expected refusals and 12 unadjudicated matches |

The four outputs comprise B’s original identity record, submitted replay, vector probe and independent reconstruction. The identity record still reports the historical 33-token claim, 30 expanded tokens and false agreement for H. The original summary and matrix were independently reconstructed again. The separate probe added three copies of fixture.c before position 27. These trials remain separate from the two case totals.

## Authority and handoff

The comparison assumes truthful supplied records. It establishes no actual toolchain, compilation, authenticated witness, deployment, custody or resource enforcement. F02 and F07 remain open. All earlier passes retain their scopes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly and N-01 remains resolved in documentation. Decoded witnesses remain Unadjudicated and EvidenceOnly. The conditional receipt rule still requires timely live clean controller acknowledgement and independently witnessed normal exit 0 by the same supervisor. The selected partial reader result separately requires normal child exit 2 and the wrapper gap.

**Return to Primary Implementation and stop.** Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 is independently required. No Local assignment or synchronization, Mac work, private inspection, provider contact, Make invocation, target build, deployment, live observation, supervisor or reader execution occurred.
