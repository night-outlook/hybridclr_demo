# D5-B successor S2 — verification status

Date: 2026-12-01 (America/Los_Angeles)  
Owner: Primary Implementation  
Status: Final host and exact-source CI evidence reconciled; independent S2 source review Pending  
Execution gate: CLOSED_NO_LOCAL_EXECUTION

## 1. Disposition and evidence boundaries

The final Primary host record contains **70 passing new S2 methods**, plus **51 retained S1 V2 semantic, 39 retained V1 semantic, and 94 retained R5 methods**: **254 host method executions** in four successful suites. Exact-source successor CI at **`543668f3ec97c11b29268b7d590ccc98a86abcca`**, tree **`2161134bc27496a1986b0e761d64c1c9b3e974c0`**, passes **160 methods** (39 + 51 + 70); the unchanged retained workflow passes **315 methods** in eleven suites. The two CI workflows contain **475 method executions, 436 distinct file-qualified methods, and exactly 39 shared V1 semantic methods**. Host and CI executions are separate records; neither matrix rows nor fault subcases are method counts.

The frozen new suite maps its 70 named methods to **44 S2 portions of the original 63-row matrix**. This document records those bounded results without changing the original matrix's historical `Planned_NotRun` labels. The other 19 rows retain the distinctions below: accepted S1 semantic requirements, preservation/evidence invariants, entry/parser boundaries, or later-stage qualification. No entire mixed-stage row is promoted by a passing S2 portion.

This status was prepared by inert AST/literal extraction, original-byte/hash comparison, raw-log reconciliation and receipt inspection. The preparation itself imported or executed no repository source or tests. The host transcript is Primary's recorded execution; CI status, attempt, source and job identities come from the supplied verified run records. This is Primary evidence, not independent S2 acceptance.

The host used Connector-derived exact-blob snapshots, not a Git checkout and not a Mac. Synthetic products live only in disposable test roots. Real compiler/consumer/writer/inspector behavior is separated from explicit private approval and host/source doubles. Native/Unity/Player validation, real Player coverage, Local permission, executable E/Q, namespace/physical qualification, and successor configuration/identity composition remain unqualified or NotRun.

Sources: [S2 design](DESIGN.md), [original 63-row matrix](../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md), [accepted stage plan](../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md), [S1 independent review](../D5B_SUCCESSOR_S1_CONTRACT_2026-11-30/INDEPENDENT_REVIEW.md), and the [frozen S2 suite with MATRIX_CASES and R5_SCENARIO_FAMILIES](https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py).

## 2. Exact source and recorded executions

Tested source T is `543668f3ec97c11b29268b7d590ccc98a86abcca` with sole parent `65b71bf557158a57f61ccd527f02e509d8166831` on `codex/assembly-shadow-r01b-h1`. T's source identities agree with the final host snapshot and successor CI input record. All 35 files in the host input manifest still match their recorded byte counts, Git blobs and SHA-256 values. This manifest check is narrower than the complete repository preservation proof, which belongs in the Primary evidence packet.

| Subject/data file | Bytes | Git blob | SHA-256 |
| --- | --- | --- | --- |
| `d5b_local_admission_v2.py` | 91620 | `bac577a870b46c10ba6f2186836f14c3fc860b2f` | `24f881f4dd246a6a86ded65bb0c59237d7fc194023d32e9f507de10ec04f82ec` |
| `run_d5_local_v2.py` | 517 | `a84d459bd183fdd3b4100ed34103c23d5628cd13` | `c98aefb6bc3f675a14af2904567f1d135b63b490af1bbd5673e891e1fbf4c7c6` |
| `test_d5b_local_admission_v2.py` | 134749 | `1ceae84d7399d616f77b6f8dc26ca42bea10e23c` | `95f01f7d94fbddd3b5b1cfd353b9ea83d813f0ed5c385387f577e607dd4e4a1a` |
| `d5b_plan_authority_contract_v2.py` | 33253 | `8d19e67aaff8896cd98af4e5102fc2c265b83fd0` | `1bfab8ecd01bc3daea42e23112310950dab3f0f498f0c701be1204fd66654d81` |
| `d5b_plan_authority_adapter_v2.json` | 9581 | `109b79368e6a4924e1f2c4bd70e8e35112c0b2eb` | `5d503e64bc0cf04e67ee2bdefd18cc3ae24a66bcdcebf7114b2191ee7f456ad8` |
| `d5b_local_admission_plan_v1.json` | 2948 | `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9` | `5f9b95430d5f163b24aa6bca222ac7fffe54835e110bad21bbb60f8fc48068d5` |

### 2.1 Final Primary host record

UTC interval: `2026-12-01T10:04:25.445699+00:00` through `2026-12-01T10:04:44.947886+00:00`. Python `3.12.14` at `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3`; platform `Linux-6.18.64-x86_64-with-glibc2.41`. Working directory: `/workspace/scratch/6a376458b719/s2_work/hybridclr_demo`. The three new/semantic invocations use `-I -S -B`; the unchanged R5 suite uses its recorded `-B` invocation. The latter is not described as isolated.

| Suite | Methods | Recorded flags | Exit / result | Raw log bytes | Raw log SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `test_d5b_local_admission_v2.py` | 70 | `-I -S -B` | 0 / Passed | 21663 | `06ca8dff0740902ff44f4a40437d9bba8d0b581058fbeb11b26c2f0603308529` |
| `test_d5b_plan_authority_contract_v2.py` | 51 | `-I -S -B` | 0 / Passed | 9768 | `1bfddd0bc2fe74fa6d34c2932a5ee2cdfe5f708c68ea394a3074eed18fbe02a4` |
| `test_d5b_plan_authority_contract.py` | 39 | `-I -S -B` | 0 / Passed | 7535 | `02161f01b7196df35458638da5c9a5b7cd4652c69b91bec5c2f2bf17c809da02` |
| `test_d5b_local_admission.py` | 94 | `-B` | 0 / Passed | 13850 | `561bdd32cb5ad63c9dc5fd9e4da19cdc9931a1868f17b62cf466c70a2cd65b05` |

Exact recorded host commands, in execution order:

```text
/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py -v
/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract_v2.py -v
/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -I -S -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract.py -v
/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission.py -v
```

The machine record is `host_evidence.json` (`R03D5BSuccessorS2HostEvidenceV2`). Combined transcript `HOST_TESTS.log`: **62,798 bytes**, SHA-256 **`ba96ac2d80892476aa9f75d938bf91ac025ed3fb1e722cf9e937e9d5aa5e4e05`**. Each individual log appears exactly once in the combined transcript. Every recorded method list equals its frozen source AST inventory and actual verbose unittest method lines; every suite has one matching `Ran` footer, one successful `OK`, and exit 0. Source bytes are recorded unchanged after the host execution.

### 2.2 Exact-source CI

| Workflow | Run / attempt | Job | Returned successful steps | Methods / suites | Result |
| --- | --- | --- | --- | --- | --- |
| [Successor](https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742682) | 46623742682 / 1 | [142559925914](https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742682/job/142559925914) | 11 | 160 / 3 | completed / success |
| [Retained](https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742905) | 46623742905 / 1 | [142559926739](https://github.com/night-outlook/hybridclr_demo/actions/runs/46623742905/job/142559926739) | 24 | 315 / 11 | completed / success |

Both run heads equal T. Step counts use returned step objects, not the largest step number. Successor CI prints T and its tree, uses Python 3.11.18, and records thirteen exact source/data identities matching the same files used on the host. Its three method inventories equal the host/frozen inventories; all 70 new S2 methods passed on both platforms.

| Transcript | Bytes | SHA-256 |
| --- | --- | --- |
| CI_SUCCESSOR.log | 87567 | `d0f2471ed247136665bd2ca98b490cdcd0fd616eda0b67df8c731de7e6b8950c` |
| CI_RETAINED.log | 208844 | `6e26d0e2eaa9b4fd91cf38f315122b12c27fdf986fc03ff6fee41c7e9837b20c` |

The verified CI method totals are 160 successor + 315 retained = 475 executions. Only `test_d5b_plan_authority_contract.py` is shared: 39 identical file-qualified methods. Removing that overlap yields 436 distinct CI methods. These are fresh counts for T, not a reuse of a historical 315-method result.

| Retained CI suite | Actual methods |
| --- | --- |
| `test_d5b_local_admission.py` | 94 |
| `test_d5b_activation_publication.py` | 22 |
| `test_d5b_runner_closure.py` | 25 |
| `test_d5b_runner_imports.py` | 20 |
| `test_d5b_runner_configuration.py` | 18 |
| `test_d5b_five_identity.py` | 31 |
| `test_d5b_identity_configuration.py` | 23 |
| `test_d5b_post_configuration_identity.py` | 40 |
| `test_d5b_plan_authority_contract.py` | 39 |
| `integration_d5b_identity_configuration.py` | 1 |
| `integration_d5b_post_configuration_identity.py` | 2 |

The retained three AP6/AP7 integration methods passed in CI and were **NotRun on this host**:

- `integration_d5b_identity_configuration.py::D5BIdentityConfigurationPinnedSources.test_real_pinned_sources_and_unchanged_helpers_compose`
- `integration_d5b_post_configuration_identity.py::D5BPostConfigurationIdentityPinnedSources.test_persistent_plan_change_after_real_consumers_rejects_post_identity`
- `integration_d5b_post_configuration_identity.py::D5BPostConfigurationIdentityPinnedSources.test_real_pinned_sources_reobserved_after_real_configuration_consumers`

Their three recorded receipts retain the old consumers `d5b_local_admission.read_plan` and `d5b_rr5_source_preflight.checked_profile`, fixed sibling pins, and source-only authority. The stable post-consumer case records twenty file-ref calls and six complete comparisons; the persistent-mutation case retains ten earlier calls and completed consumers before its post-identity rejection. They supply no successor-consumption or production HTTPS qualification. S3/S4 obligations remain NotRun despite these retained passes.

## 3. Emitted real-fixture receipts

The new suite emits two machine receipts after its corresponding real-subject assertions. Both are present in the host and exact-source successor CI logs. Their source/input identities and invariant observations reconcile; disposable paths and the product hashes incorporating those paths are expected to differ between host and CI.

| Receipt / method | Observed facts | Scope |
| --- | --- | --- |
| `R03D5BS2SyntheticWriterFixtureEvidenceV2` / M44 | Three attempted and completed real compiler calls and three attempted and completed real consumer calls, in nested order; six exclusive writes; one staging-to-final rename; exactly five final files; four actual-byte ledger joins; fresh V2 structural inspection. | PrivateCopyApprovalFacts and SyntheticHostAndSourceObservations are explicit doubles; production approval remains null. |
| `R03D5BS2SyntheticUncertainFixtureEvidenceV2` / M60 | After a real final unlink and before recorded return: outputCreated=true, physicalStructureVerified=true, publicationVisible=null, commitOutcome=UnknownAfterFinalUnlink; observed command exit 2 and commandCompleted=false; reconciliation required and retry forbidden. | Adds only the named AfterEffectUnlinkFault boundary; sealed structure does not resolve publication/command uncertainty or authority. |

Both receipts bind legacy `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9`, adapter `109b79368e6a4924e1f2c4bd70e8e35112c0b2eb`, compiler `8d19e67aaff8896cd98af4e5102fc2c265b83fd0`, and consumer source file `bac577a870b46c10ba6f2186836f14c3fc860b2f`. The normalized-policy SHA-256 is `333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d`; the operation-specification SHA-256 is `af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be`; canonicalization is `JSON_SortKeys_Compact_EnsureASCII_NoNewline`. `consumerExecutedCodeIdentityAuthenticated` remains false; the receipts do not claim an externally captured executable closure.

M44 records the ordered exclusive writes INCOMPLETE, ADMISSION, CELLS, POSTFLIGHT, MANIFEST, and LOCAL_BATCH_STAGING, followed by the real staging-to-LOCAL_BATCH_RESULT rename. Its manifest rows match the inspector's actual byte counts and hashes for ADMISSION, CELLS, POSTFLIGHT and LOCAL_BATCH_RESULT; the last row retains `expectedOnlyUntilAtomicCommit=true`. The inspector separately leaves output creation/count unknown and writer-return, response, command and publication observations unestablished. The eighteen exact ordered cells remain NoCoverage/NotRun. No positive fixture result grants Q, Local execution, physical custody, R03/H2 acceptance or Human Review Gate readiness.

## 4. Matrix status legend

| Label | Meaning |
| --- | --- |
| `HostCI_Pass_S2Portion` | Every mapped new method passed in the final host run and successor CI at T. Only the stated S2 source/fixture portion is established; later portions remain NotRun. |
| `RetainedS1_NoNewS2Row` | Accepted S1 semantics are preserved. The complete 51-method S1 suite passed again on host and successor CI, but no new S2 method is assigned to this original row. |
| `Invariant_NoS2RowClaim` | A preservation or closed-evidence invariant applies to S2. The frozen MATRIX_CASES literal assigns no new S2 row execution; formal later validators remain NotRun. |
| `Boundary_FullRowNotRun` | S2 preserves the separate entry/parser boundary, but the original import/publication row is not qualified here. |
| `EvidenceInvariant_FullRowNotRun` | Truthful evidence accounting is retained; the later evidence/composition validator is NotRun. |
| `NotRun_LaterStage` | The original row's formal successor qualification belongs to S3/S4 and has not run. |

M01–M70 below are exact one-to-one aliases for the named methods in section 6. They are not matrix IDs or fault-subcase counts. A dash in the later-exclusion column means no additional later portion is assigned by this scope map; all global production/runtime/authority exclusions still apply. Every nonempty later-exclusion entry is **NotRun or explicitly out of S2 scope**, not a passing claim.

## 5. All 63 original matrix rows

The exact row titles and ordering below come from the unchanged original matrix. The mapping is read as inert literal data from the frozen S2 suite. SC-08 includes the mandatory reverse physical-version check in M08; S1 semantic version checks alone are not substituted for it.

### 5.1 SC — Semantic and physical contract

| Original ID | Exact original title | S2 status | New named methods | Later exclusions / remaining NotRun |
| --- | --- | --- | --- | --- |
| SC-01 | exact lifecycle contract | `RetainedS1_NoNewS2Row` | — | — |
| SC-02 | failure diagnostic disposition | `RetainedS1_NoNewS2Row` | — | — |
| SC-03 | closed name and phase sets | `RetainedS1_NoNewS2Row` | — | — |
| SC-04 | exact final physical roster | `HostCI_Pass_S2Portion` | M07, M09, M12, M66 | — |
| SC-05 | manifest cardinality and byte binding | `HostCI_Pass_S2Portion` | M07, M09, M10, M51, M63 | — |
| SC-06 | cells and unperformed evidence | `HostCI_Pass_S2Portion` | M07, M11, M51, M53 | — |
| SC-07 | explicit completion projection | `HostCI_Pass_S2Portion` | M01, M51, M52, M53, M57, M58, M62, M63, M70 | — |
| SC-08 | incompatible version and malformed input | `HostCI_Pass_S2Portion` | M02, M06, M08, M12, M49 | — |
| SC-09 | visible publication claim only | `HostCI_Pass_S2Portion` | M51, M53, M65 | Future qualified namespace and physical custody remain prerequisites beyond S4; source fixtures do not qualify them. |

### 5.2 AC — Actual normalized-policy consumption

| Original ID | Exact original title | S2 status | New named methods | Later exclusions / remaining NotRun |
| --- | --- | --- | --- | --- |
| AC-01 | actual compile-to-consumer path | `HostCI_Pass_S2Portion` | M01, M44, M45, M51, M67 | S4 owns the genuine runner-configuration consumer path and configuration/identity integration. S3 owns the reviewed closure and private import graph; S2 evidence does not qualify them. |
| AC-02 | actual consumption and separate writer fixture | `HostCI_Pass_S2Portion` | M03, M07, M44, M45, M46, M54, M67 | S4 owns genuine read-only identity/configuration and composition integrations and their separation from the product fixture. Executable E/Q protocols, live host qualification and Local authorization are outside S1-S4. |
| AC-03 | compiler failure blocks effects | `HostCI_Pass_S2Portion` | M02, M45, M47, M49 | — |
| AC-04 | missing or bypassed compiler result | `HostCI_Pass_S2Portion` | M03, M46, M47 | — |
| AC-05 | normalized-output substitution | `HostCI_Pass_S2Portion` | M46, M48, M52, M55, M70 | S3/S4 independently qualify complete closure/import/configuration and identity/composition bindings; a local handoff check is not that qualification. |
| AC-06 | consumption scope is enforced | `HostCI_Pass_S2Portion` | M01, M02, M48 | — |
| AC-07 | wrong consumer or writer callable | `NotRun_LaterStage` | — | S3 owns exact import/callable ownership and closure mismatch validation. S4 owns actual runner-configuration dispatch binding and its integration. |
| AC-08 | physical outcome is consumed | `HostCI_Pass_S2Portion` | M07, M23, M44, M52, M57, M59, M63, M70 | — |
| AC-09 | structural success with command uncertainty | `HostCI_Pass_S2Portion` | M30, M34, M40, M58, M60, M61, M64, M65, M69 | — |
| AC-10 | accepted AP8 report is not upgraded | `HostCI_Pass_S2Portion` | M50 | S4 owns the equivalent protection in successor configuration/identity composition; S2 consumer evidence does not complete that portion. |

### 5.3 WL — Writer lifecycle and uncertainty

| Original ID | Exact original title | S2 status | New named methods | Later exclusions / remaining NotRun |
| --- | --- | --- | --- | --- |
| WL-01 | genuine synthetic successful seal | `HostCI_Pass_S2Portion` | M07, M44 | — |
| WL-02 | production approval remains closed | `HostCI_Pass_S2Portion` | M04, M05, M06, M42, M68 | — |
| WL-03 | preexisting unrelated candidate | `HostCI_Pass_S2Portion` | M13, M69 | — |
| WL-04 | interruption after arming, before mkdir | `HostCI_Pass_S2Portion` | M14, M16 | — |
| WL-05 | real mkdir effect before recorded creation | `HostCI_Pass_S2Portion` | M15, M16 | — |
| WL-06 | raced collision at mkdir | `HostCI_Pass_S2Portion` | M17 | — |
| WL-07 | replacement after unrecorded creation | `HostCI_Pass_S2Portion` | M18 | — |
| WL-08 | root-open failure after recorded mkdir | `HostCI_Pass_S2Portion` | M19 | — |
| WL-09 | initial incomplete-marker faults | `HostCI_Pass_S2Portion` | M20, M21 | — |
| WL-10 | exclusive receipt-write faults | `HostCI_Pass_S2Portion` | M22 | — |
| WL-11 | failure diagnostic unavailable or partial | `HostCI_Pass_S2Portion` | M20, M23, M24, M29 | — |
| WL-12 | source or custody drift after creation | `HostCI_Pass_S2Portion` | M25, M26, M56 | — |
| WL-13 | stage bytes and fsync failure | `HostCI_Pass_S2Portion` | M22, M27 | — |
| WL-14 | rename failure before and after effect | `HostCI_Pass_S2Portion` | M28 | — |
| WL-15 | post-rename directory-fsync failure | `HostCI_Pass_S2Portion` | M29 | — |
| WL-16 | final-unlink attempt uncertainty | `HostCI_Pass_S2Portion` | M30, M60 | — |
| WL-17 | parent and root close failures | `HostCI_Pass_S2Portion` | M31, M32, M43 | — |
| WL-18 | approved pathname identity changes | `HostCI_Pass_S2Portion` | M33, M34, M56, M64 | — |
| WL-19 | unexpected output entry | `HostCI_Pass_S2Portion` | M09, M35, M66 | — |
| WL-20 | consumed candidate is never retried | `HostCI_Pass_S2Portion` | M36, M69 | — |

### 5.4 PI — Publication, closure, import and identity

| Original ID | Exact original title | S2 status | New named methods | Later exclusions / remaining NotRun |
| --- | --- | --- | --- | --- |
| PI-01 | accepted-file preservation | `Invariant_NoS2RowClaim` | — | S3 owns the new publication/change/closure validator implementing this matrix row; S2 preservation evidence does not qualify that validator. |
| PI-02 | distinct successor entry | `Boundary_FullRowNotRun` | — | S3 owns genuine reviewed import/dispatch and callable-identity validation over the successor graph. |
| PI-03 | closed E and exact two-path fixture delta | `Boundary_FullRowNotRun` | — | S3 owns closed proposal E publication and the exact two-path source-writer-plus-E transformation, full tree-delta and byte binding checks. The fixture literal/E-kind parser rejection within that publication graph is an S3 obligation; no S2-only observation completes the full row. Executable E/Q, production publication and execution remain outside S1-S4. |
| PI-04 | exact successor executable closure | `NotRun_LaterStage` | — | S3 owns the complete exact role/path/mode/blob closure and negative catalog checks. S4 owns final helper roster/descriptor regeneration and affected checks at the final source. |
| PI-05 | actual import closure agrees | `NotRun_LaterStage` | — | S3 owns actual private import graph, module/callable ownership and shadowing/mismatch validation. |
| PI-06 | frozen tuple and distinct runner | `NotRun_LaterStage` | — | S4 owns genuine tuple/ref/location identity and composition validation. Fixture agreement does not qualify live remote state. |
| PI-07 | AP5 identity-only positive compatibility | `NotRun_LaterStage` | — | S4 owns the explicit unchanged-AP5 positive compatibility gate and genuine identity/configuration integration. |
| PI-08 | AP5 incompatible or overbroad reuse | `NotRun_LaterStage` | — | S4 owns incompatible/overbroad AP5 reuse rejection and its design-return gate if unchanged reuse fails. |
| PI-09 | successor consumer/composition closure | `NotRun_LaterStage` | — | S4 owns genuine runner-configuration and post-configuration identity validators and integration against the S3 closure. |
| PI-10 | retain AllRequired future authority obligations | `Invariant_NoS2RowClaim` | — | S4 owns complete source-only closed-report composition checks. Executable E/Q and production Q/revocation validation are explicitly beyond S4. |
| PI-11 | retain future namespace/custody obligations | `Invariant_NoS2RowClaim` | — | S4 owns the obligation-retention checks in complete composition. Actual physical/namespace custody validator implementation and qualification are beyond S4. |
| PI-12 | legacy constraints remain immutable | `Invariant_NoS2RowClaim` | — | S3 owns complete successor closure binding to the immutable legacy data. |

### 5.5 RA — Report and authority preservation

| Original ID | Exact original title | S2 status | New named methods | Later exclusions / remaining NotRun |
| --- | --- | --- | --- | --- |
| RA-01 | new compiler report is non-authorizing | `Invariant_NoS2RowClaim` | — | S4 owns complete child-report validation and non-authorizing composition. |
| RA-02 | accepted AP8 report remains unchanged | `Invariant_NoS2RowClaim` | — | S3 owns publication-policy report preservation checks. S4 owns report-identity and scope validation in composition. |
| RA-03 | outcome projection preserves state distinctions | `HostCI_Pass_S2Portion` | M13, M14, M15, M16, M17, M18, M19, M20, M24, M30, M32, M43, M58, M59, M60, M61, M62, M64, M69, M70 | — |
| RA-04 | stdout write/flush failures after success | `HostCI_Pass_S2Portion` | M37, M38, M61 | — |
| RA-05 | both response streams fail | `HostCI_Pass_S2Portion` | M39 | — |
| RA-06 | writer-return boundary is unknown | `HostCI_Pass_S2Portion` | M40, M60 | — |
| RA-07 | partial-failure response delivery fails | `HostCI_Pass_S2Portion` | M41 | — |
| RA-08 | denial response delivery fails | `HostCI_Pass_S2Portion` | M04, M42, M68 | — |
| RA-09 | physical structure never grants authority | `HostCI_Pass_S2Portion` | M44, M51, M53, M57, M58 | S4 owns the same protection in complete report/obligation composition. No production Q or physical-custody validator is implemented or qualified in S2. |
| RA-10 | crash-state interpretation stays bounded | `HostCI_Pass_S2Portion` | M09, M53, M65 | S4 owns bounded crash-state interpretation in composition. Power-loss durability experiments or stronger protocol guarantees are outside the reviewed successor scope. |
| RA-11 | existing tests are not newly passed evidence | `EvidenceInvariant_FullRowNotRun` | — | S4 owns the genuine evidence-schema/report-composition validator for this row. |
| RA-12 | approval-looking data is not authority | `HostCI_Pass_S2Portion` | M03, M04, M05, M06, M54, M68 | S4 owns complete composition rejection of unsupported approval-looking data. Production execution authority and executable E/Q are outside S1-S4. |

Row accounting: **44 HostCI_Pass_S2Portion**, **3 retained-S1-only rows**, **6 preservation invariants**, **2 entry/parser boundaries**, **1 evidence invariant**, and **7 later-stage-only rows** = **63 original rows**. All twenty WL rows have mapped host/CI evidence. No new S2 named-method mapping is inferred for PI rows merely because some related entry, parser, provenance or authority assertion occurs elsewhere in the suite.

## 6. Complete new-method inventory and exact row ownership

File: [`Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py`](https://github.com/night-outlook/hybridclr_demo/blob/543668f3ec97c11b29268b7d590ccc98a86abcca/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py). Class: `D5BLocalV2SourceOnly`. Every listed method appears exactly once in the source AST, final host method lines and successor CI inventory, and passed in both final records. The table preserves the frozen `MATRIX_CASES` ownership exactly.

| Alias | Exact named method | Original matrix IDs | Final host / successor CI |
| --- | --- | --- | --- |
| M01 | `D5BLocalV2SourceOnly.test_01_real_bound_plan_consumes_pinned_inputs_and_detaches_policy` | AC-01, AC-06, SC-07 | Passed / Passed |
| M02 | `D5BLocalV2SourceOnly.test_02_original_byte_and_semantic_failures_precede_output` | AC-03, AC-06, SC-08 | Passed / Passed |
| M03 | `D5BLocalV2SourceOnly.test_03_caller_report_and_lookalike_operation_never_supply_authority` | AC-02, AC-04, RA-12 | Passed / Passed |
| M04 | `D5BLocalV2SourceOnly.test_04_production_cli_and_direct_writer_stop_before_protected_work` | WL-02, RA-08, RA-12 | Passed / Passed |
| M05 | `D5BLocalV2SourceOnly.test_05_genuine_entry_subprocess_is_closed_and_has_no_public_override` | WL-02, RA-12 | Passed / Passed |
| M06 | `D5BLocalV2SourceOnly.test_06_proposal_and_approval_looking_data_stay_closed_even_if_pinned` | WL-02, SC-08, RA-12 | Passed / Passed |
| M07 | `D5BLocalV2SourceOnly.test_07_genuine_seal_has_exact_five_files_four_actual_hashes_and_no_coverage` | WL-01, SC-04, SC-05, SC-06, AC-02, AC-08 | Passed / Passed |
| M08 | `D5BLocalV2SourceOnly.test_08_unchanged_pinned_v1_inspector_rejects_actual_v2_product` | SC-08 | Passed / Passed |
| M09 | `D5BLocalV2SourceOnly.test_09_markers_extra_entries_and_missing_final_files_veto_physical_success` | SC-04, SC-05, WL-19, RA-10 | Passed / Passed |
| M10 | `D5BLocalV2SourceOnly.test_10_four_member_ledger_rejects_cardinality_identity_size_and_hash_changes` | SC-05 | Passed / Passed |
| M11 | `D5BLocalV2SourceOnly.test_11_cells_reject_reordered_missing_duplicate_promoted_and_extra_material` | SC-06 | Passed / Passed |
| M12 | `D5BLocalV2SourceOnly.test_12_rehashed_products_reject_wrong_versions_types_json_and_extra_keys` | SC-04, SC-08 | Passed / Passed |
| M13 | `D5BLocalV2SourceOnly.test_13_preexisting_candidate_preserves_unrelated_identity_and_bytes` | WL-03, RA-03 | Passed / Passed |
| M14 | `D5BLocalV2SourceOnly.test_14_trace_after_arming_before_real_mkdir_keeps_creation_unknown` | WL-04, RA-03 | Passed / Passed |
| M15 | `D5BLocalV2SourceOnly.test_15_trace_after_real_mkdir_before_recording_does_not_adopt_empty_root` | WL-05, RA-03 | Passed / Passed |
| M16 | `D5BLocalV2SourceOnly.test_16_mkdir_before_and_after_effect_faults_never_infer_ownership` | WL-04, WL-05, RA-03 | Passed / Passed |
| M17 | `D5BLocalV2SourceOnly.test_17_raced_mkdir_collision_preserves_unrelated_candidate` | WL-06, RA-03 | Passed / Passed |
| M18 | `D5BLocalV2SourceOnly.test_18_unrecorded_creation_replacement_preserves_both_unowned_roots` | WL-07, RA-03 | Passed / Passed |
| M19 | `D5BLocalV2SourceOnly.test_19_root_open_failure_records_created_empty_consumed_root_without_reopening` | WL-08, RA-03 | Passed / Passed |
| M20 | `D5BLocalV2SourceOnly.test_20_initial_marker_before_create_and_unavailable_diagnostic_leave_empty_consumed_root` | WL-09, WL-11, RA-03 | Passed / Passed |
| M21 | `D5BLocalV2SourceOnly.test_21_initial_marker_real_open_write_flush_fsync_close_faults_are_consumed` | WL-09 | Passed / Passed |
| M22 | `D5BLocalV2SourceOnly.test_22_every_observation_manifest_and_stage_exclusive_io_fault_retains_consumed_bytes` | WL-10, WL-13 | Passed / Passed |
| M23 | `D5BLocalV2SourceOnly.test_23_failure_diagnostic_create_write_flush_fsync_close_is_optional_and_never_success` | WL-11, AC-08 | Passed / Passed |
| M24 | `D5BLocalV2SourceOnly.test_24_failure_ledger_before_and_after_diagnostic_cannot_claim_exhaustive_inventory` | WL-11, RA-03 | Passed / Passed |
| M25 | `D5BLocalV2SourceOnly.test_25_repeat_source_history_and_host_drift_consumes_root_at_each_precommit_check` | WL-12 | Passed / Passed |
| M26 | `D5BLocalV2SourceOnly.test_26_precreation_source_drift_rejects_before_mkdir` | WL-12 | Passed / Passed |
| M27 | `D5BLocalV2SourceOnly.test_27_changed_actual_stage_bytes_reject_before_rename` | WL-13 | Passed / Passed |
| M28 | `D5BLocalV2SourceOnly.test_28_rename_before_and_after_effect_faults_keep_veto_and_never_claim_commit` | WL-14 | Passed / Passed |
| M29 | `D5BLocalV2SourceOnly.test_29_postrename_directory_fsync_fault_with_missing_diagnostic_keeps_veto` | WL-15, WL-11 | Passed / Passed |
| M30 | `D5BLocalV2SourceOnly.test_30_final_unlink_before_and_after_effect_faults_have_no_later_mutation` | WL-16, AC-09, RA-03 | Passed / Passed |
| M31 | `D5BLocalV2SourceOnly.test_31_parent_close_after_effect_failure_is_precommit_and_never_double_closed` | WL-17 | Passed / Passed |
| M32 | `D5BLocalV2SourceOnly.test_32_root_close_after_effect_failure_preserves_visible_commit_and_cleanup_uncertainty` | WL-17, RA-03 | Passed / Passed |
| M33 | `D5BLocalV2SourceOnly.test_33_path_relocated_after_parent_close_keeps_replacement_untouched` | WL-18 | Passed / Passed |
| M34 | `D5BLocalV2SourceOnly.test_34_path_relocated_after_unlink_preserves_visible_moved_product_and_uncertainty` | WL-18, AC-09 | Passed / Passed |
| M35 | `D5BLocalV2SourceOnly.test_35_unexpected_file_directory_or_symlink_precommit_prevents_publication` | WL-19 | Passed / Passed |
| M36 | `D5BLocalV2SourceOnly.test_36_consumed_success_partial_empty_and_uncertain_roots_are_never_retried` | WL-20 | Passed / Passed |
| M37 | `D5BLocalV2SourceOnly.test_37_completed_seal_stdout_first_write_failure_preserves_visible_commit` | RA-04 | Passed / Passed |
| M38 | `D5BLocalV2SourceOnly.test_38_completed_seal_stdout_flush_failure_does_not_certify_escaped_success` | RA-04 | Passed / Passed |
| M39 | `D5BLocalV2SourceOnly.test_39_completed_seal_both_stream_failures_make_only_bounded_reporting_attempts` | RA-05 | Passed / Passed |
| M40 | `D5BLocalV2SourceOnly.test_40_real_sealer_return_boundary_fault_keeps_caller_outcome_unknown` | RA-06, AC-09 | Passed / Passed |
| M41 | `D5BLocalV2SourceOnly.test_41_partial_failure_response_write_flush_or_both_failures_keep_created_accounting` | RA-07 | Passed / Passed |
| M42 | `D5BLocalV2SourceOnly.test_42_closed_denial_response_failures_do_not_read_compile_inspect_or_write` | RA-08, WL-02 | Passed / Passed |
| M43 | `D5BLocalV2SourceOnly.test_43_cleanup_failures_after_partial_output_preserve_created_state_and_do_not_double_close` | WL-17, RA-03 | Passed / Passed |
| M44 | `D5BLocalV2SourceOnly.test_44_real_compiler_consumer_writer_inspector_call_order_and_evidence_receipt` | AC-01, AC-02, AC-08, WL-01, RA-09 | Passed / Passed |
| M45 | `D5BLocalV2SourceOnly.test_45_original_bound_bytes_are_revalidated_before_parent_open_and_creation` | AC-01, AC-02, AC-03 | Passed / Passed |
| M46 | `D5BLocalV2SourceOnly.test_46_writer_uses_original_bytes_instead_of_forged_cached_bound_report` | AC-02, AC-04, AC-05 | Passed / Passed |
| M47 | `D5BLocalV2SourceOnly.test_47_missing_real_compiler_result_or_normalized_policy_rejects_before_writer_effects` | AC-03, AC-04 | Passed / Passed |
| M48 | `D5BLocalV2SourceOnly.test_48_actual_compiler_handoff_rejects_identity_and_scope_substitutions` | AC-05, AC-06 | Passed / Passed |
| M49 | `D5BLocalV2SourceOnly.test_49_private_copy_compiler_source_drift_is_rejected_before_module_execution` | AC-03, SC-08 | Passed / Passed |
| M50 | `D5BLocalV2SourceOnly.test_50_accepted_v1_semantic_report_is_unchanged_and_not_a_v2_bound_input` | AC-10 | Passed / Passed |
| M51 | `D5BLocalV2SourceOnly.test_51_complete_product_schemas_cross_file_hashes_and_original_provenance` | SC-05, SC-06, SC-07, SC-09, AC-01, RA-09 | Passed / Passed |
| M52 | `D5BLocalV2SourceOnly.test_52_rehashed_original_input_code_digest_and_cross_file_provenance_substitutions_reject` | SC-07, AC-05, AC-08 | Passed / Passed |
| M53 | `D5BLocalV2SourceOnly.test_53_rehashed_build_authority_and_durability_promotions_reject` | SC-06, SC-07, SC-09, RA-09, RA-10 | Passed / Passed |
| M54 | `D5BLocalV2SourceOnly.test_54_original_approval_and_observation_physical_bindings_must_match_prewrite` | AC-02, RA-12 | Passed / Passed |
| M55 | `D5BLocalV2SourceOnly.test_55_genuine_equal_semantics_other_input_observation_cannot_replace_original_binding` | AC-05 | Passed / Passed |
| M56 | `D5BLocalV2SourceOnly.test_56_parent_alias_changes_before_and_after_creation_cannot_write_into_history` | WL-12, WL-18 | Passed / Passed |
| M57 | `D5BLocalV2SourceOnly.test_57_actual_files_writer_return_and_external_command_observation_project_closed_completion` | SC-07, AC-08, RA-09 | Passed / Passed |
| M58 | `D5BLocalV2SourceOnly.test_58_sealed_structure_without_writer_or_command_observations_preserves_unknowns` | SC-07, AC-09, RA-03, RA-09 | Passed / Passed |
| M59 | `D5BLocalV2SourceOnly.test_59_real_denied_preexisting_unknown_and_owned_partial_outcomes_remain_distinct` | AC-08, RA-03 | Passed / Passed |
| M60 | `D5BLocalV2SourceOnly.test_60_real_after_unlink_and_writer_return_faults_preserve_sealed_command_uncertainty` | AC-09, RA-03, RA-06, WL-16 | Passed / Passed |
| M61 | `D5BLocalV2SourceOnly.test_61_real_delivery_fault_projection_preserves_visible_commit_and_nonzero_command` | AC-09, RA-03, RA-04 | Passed / Passed |
| M62 | `D5BLocalV2SourceOnly.test_62_projection_rejects_contradictory_creation_publication_path_and_command_observations` | SC-07, RA-03 | Passed / Passed |
| M63 | `D5BLocalV2SourceOnly.test_63_actual_success_shaped_receipt_or_observations_cannot_replace_missing_physical_product` | AC-08, SC-05, SC-07 | Passed / Passed |
| M64 | `D5BLocalV2SourceOnly.test_64_moved_sealed_root_retains_structure_but_never_approved_path_completion` | WL-18, AC-09, RA-03 | Passed / Passed |
| M65 | `D5BLocalV2SourceOnly.test_65_recovered_reappearing_veto_does_not_inherit_prior_visible_or_command_success` | RA-10, SC-09, AC-09 | Passed / Passed |
| M66 | `D5BLocalV2SourceOnly.test_66_exact_final_names_cannot_hide_nonregular_linked_or_unbounded_physical_material` | SC-04, WL-19 | Passed / Passed |
| M67 | `D5BLocalV2SourceOnly.test_67_original_captured_contract_bytes_are_consumed_without_reopening_changed_data_files` | AC-01, AC-02 | Passed / Passed |
| M68 | `D5BLocalV2SourceOnly.test_68_preview_cli_is_closed_before_reads_even_in_privately_pinned_copy` | WL-02, RA-08, RA-12 | Passed / Passed |
| M69 | `D5BLocalV2SourceOnly.test_69_preexisting_valid_structure_does_not_become_this_invocations_output` | WL-03, WL-20, AC-09, RA-03 | Passed / Passed |
| M70 | `D5BLocalV2SourceOnly.test_70_genuine_parent_and_child_source_recapture_mismatch_rejects_projection_join` | AC-05, AC-08, SC-07, RA-03 | Passed / Passed |

## 7. Retained R5 scenario migration audit

The following family labels and successor assignments are the frozen `R5_SCENARIO_FAMILIES` literal. Old numbers refer to retained R5 method definitions; M numbers refer to the new inventory above. All referenced new methods passed on host and successor CI. The unchanged 94-method R5 suite also passed on both host and retained CI. Shared R5 source/host/custody checks 01–29 and 39–46 remain separately exercised by that retained suite; this document does not claim that all 94 methods were rewritten into the 70-method successor suite.

| Retained R5 scenario family | Successor methods | Final result / bounded interpretation |
| --- | --- | --- |
| 35/66 success structure | M07, M08, M44, M51, M57 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 30–38/47–55 production gate and approved binding | M03, M04, M05, M06, M45, M54, M68 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 56–59/62–64 source custody and alias drift | M25, M26, M33, M34, M54, M56 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 60–61/65 exclusive failure and optional diagnostic | M19, M20, M21, M22, M23, M24, M41 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 67–70 stage fsync rename unlink | M22, M27, M28, M29, M30 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 71–73 descriptor close and CLI cleanup | M31, M32, M43 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 74–76 structural veto and missing final | M09, M10, M63, M65 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 77–81 after-effect unlink and relocated paths | M30, M33, M34, M60, M64 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 82–84 stdout write flush both streams | M37, M38, M39, M61 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 85–89/93–94 creation uncertainty collision trace replacement | M13, M14, M15, M16, M17, M18, M36 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 90 sealer return boundary | M40, M60 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 91 partial delivery | M41 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |
| 92 closed denial delivery | M42, M68 | Host and CI passed; real subject/fault boundaries remain those defined by each named method. |

### 7.1 Intentional differences and added coverage

| Area | Intentional S2 difference or retained behavior | Relevant new methods |
| --- | --- | --- |
| Consumer and provenance | Separate V2 read_bound_plan invokes authenticated captured S1 compiler bytes, validates the complete handoff and derives the operation. Original bytes are revalidated before preparation; cached reports/specifications cannot replace them. The old R5 reader and accepted source remain unchanged. | M01–M03, M44–M50, M55, M67, M70 |
| Production entry and approval | Both V2 execute and preview deny before protected reads/admission; even a privately repinned proposal reaches no executable E/Q schema. Positive writer fixtures privately double the entire approval/host boundary. The retained entry/parser behavior is not rewritten. | M04–M06, M42, M54, M68 |
| Lifecycle semantics and products | V2 explicitly models all eight lifecycle names, including optional FAILURE, while retaining five successful finals and four manifest members. Complete V2 schemas and original contract/code bindings are new; unchanged V1 physical inspection must reject actual V2 products. | M07–M12, M44, M51–M53, M66 |
| Initial-marker and diagnostic frontier | The retained R5 exclusive-receipt fault family starts at ADMISSION. S2 explicitly adds empty-root/root-open and initial INCOMPLETE open/write/flush/fsync/close boundaries, plus partial/unavailable FAILURE and stale inventory cases. Diagnostic absence never proves absent output or success. | M19–M24, M29, M41 |
| Publication and cleanup | Material R5 order remains: exclusive writes, anticipated final ledger row, staging, parent close, ordinary rename, root fsync while veto remains, final-unlink attempt, read-only checks and descriptor closes. S2 records parent-close uncertainty structurally; no receipt mutation or retry follows the unlink attempt. No stronger durability or namespace guarantee is introduced. | M25–M36, M43, M56, M60, M64 |
| Physical versus command facts | New fresh physical inspection and explicit writer/command projection distinguish true, false and unknown. Receipt-declared candidate comparison is not independent approval. Missing response/return evidence is not recovered from files; incompatible observations and parent/child contract-binding drift reject. | M37–M43, M57–M65, M69–M70 |

The migration table is a source/fault-family audit, not an additional execution total. The explicit fixture receipts establish the stated synthetic boundaries. Current host/CI passes do not upgrade historic R5/AP8/S1 evidence, transfer their acceptance to changed bytes, or establish live Mac/Unity/Player behavior.

## 8. Remaining gates and unperformed work

| Item | Current disposition |
| --- | --- |
| New S2 source/fixture methods | 70 passed on final host and exact-source successor CI. |
| S2 mapped matrix portions | 44 passed within the recorded source/fixture scope; later portions remain NotRun. |
| Retained source regression evidence | 94 R5, 51 S1 V2 semantic and 39 V1 semantic methods passed on host; retained CI passed its complete current-source 315-method roster. |
| Retained AP6/AP7 integrations | Three methods and receipts passed in retained CI; NotRun on this host; old-consumer scope only. |
| Independent S2 source review | Pending. This Primary status document is not an independent verdict. |
| S3 successor publication/closure/private imports | NotStarted / NotRun in S2; no qualification claimed. |
| S4 successor configuration/identity/composition and P-N01 | NotStarted / NotRun in S2; no qualification claimed. |
| Production E/Q, approval/revocation and physical namespace/custody | Unimplemented or unqualified within this stage; source fixtures satisfy none of these obligations. |
| Local execution / validation | NotAuthorized; WEB_TO_LOCAL remains CLOSED_NO_LOCAL_EXECUTION. |
| Native / Unity / Player and real cells | NotRun; zero real Player cells passed, all eighteen NoCoverage. |
| R03Accepted / H2Passed / ReadyForHumanReviewGate | false / false / false. |

No unresolved source/method/log/receipt mismatch was found in this reconciliation. The deliberate host-command difference for retained R5 (`-B`, without `-I -S`) is recorded rather than normalized away. Stop after the S2 evidence publication and independent review handoff; these results do not start S3 or open Local work.

