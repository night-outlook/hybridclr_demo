# Primary acceptance of the build comparison review

**D5B-P01-BUILD-COMPARISON-R02 · PassBuildComparisonSourceOnly · 2026-12-11**

Primary accepts the [independent verdict](../D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) for the original comparison code read with the [corrected description](../D5B_P01_BUILD_COMPARISON_R02_2026-12-11/COMPARISON.md). [BC-IR-01](../D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) is Closed_DocumentationOnly. No material finding or required correction remains within the source scope for parts of F02 and F07.

| Record | Commit | Tree |
| --- | --- | --- |
| Original tested code | `ecd37c18281b2e680f98bf95a6aedcd146a49823` | `5c26b55ae56a511b6e48ef8e8abcad67a78c6242` |
| Original evidence | `643af1aaab4957583a5d9973ec9c9ecf1d5a909d` | `635b5afbaef75304f216cd87ef247e27f4c3a2e2` |
| Original ReturnRequired | `4cafefd1d11d19eb3030d0961d055928fce1b3c4` | `3c510d01ac929e52b46c050d6e6f214699644904` |
| R02 correction | `a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c` | `bae19f52e2afa7afa8fcc4b3ad366e4e5d1bb862` |
| R02 independent return | `6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0` | `e0adf0f790a82289cf672159d435da0f2dece077` |

The original evidence retains the historical error. Each reviewed argument vector has 30 tokens including the compiler. Only the output path at index 29 differs. The 33 regular files are a separate count. No change to the recipe, source, tests or ceilings followed.

[Primary checks](CONSUMED_REVIEW_CHECKS.json) verified the seven return additions including the [index](../D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_EVIDENCE.json) and its six artifact pins. Primary repeated both [R02 review commands](../D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md) on Web Linux. Both outputs matched byte for byte. The identity check covers ten correction paths, 36 protected objects and 65 retained fields. The second command reproduced all four R01 review outputs, with eight child commands and 16 matching child stream records. The 708 submitted cases and 674 additional cases agreed in both configurations. Three extended-vector cases per configuration were separately refused.

The accepted [comparison](../D5B_P01_BUILD_COMPARISON_R01_2026-12-11/checks/build_comparison.py) assumes truthful records. Even five identical staged snapshots cannot establish custody between observations. The [new submission](CUSTODY.md) addresses this part of F05. Actual toolchain, deployment, witness and enforcement evidence remains open. All earlier passes retain their scope. See [state](STATE.json) for the continuing restrictions.
