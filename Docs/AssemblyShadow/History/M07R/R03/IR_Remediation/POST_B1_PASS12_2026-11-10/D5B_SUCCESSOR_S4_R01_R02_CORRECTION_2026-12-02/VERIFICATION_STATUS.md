# S4 correction verification by case

S4-R01 returned the negative five-checkout compatibility case PI-08 and part of the composition case PI-09. S4-R02 returned the configuration child-completion boundary in PI-09. The independent return at `d038cd46cd20b5b95a2c34ff9fabb8397ba1fde4` describes the counterexamples against S4 source `dcfe119e801c6be5696152e6c04bd26c49c3aac2`. Independent source review of the correction remains pending. [Independent findings](../D5B_SUCCESSOR_S4_CONFIGURATION_IDENTITY_2026-12-01/INDEPENDENT_REVIEW.md) · [Correction design](DESIGN.md)

## What the parents recorded

The stage tests begin with the actual child result. Each substitution changes the designated value after the producer returns it. The identity negatives make matching substitutions in both AP5 passes. The configuration negatives preserve the three recorded consumer returns and change either the checkout byte total to one or the runner's device and inode to the workspace's. The observed plan, adapter and profile lengths were 2,948, 9,581 and 5,123 bytes. Those three inputs totaled 17,652 bytes. The correction fixture's 17 selected regular files totaled 355,954 bytes. Counting every tracked leaf in its authenticated runner tree gave 554,680 bytes across 25 files and 38 entries. [Host transcript](HOST_TESTS.log) · [Successor CI transcript](CI_SUCCESSOR.log)

| Public entry and returned child | What the parent attempted and received | Completed stages and retained data | Comparisons attempted |
| --- | --- | --- | --- |
| Sequential, invalid first AP5 | Identity | None. Both observation slots empty. Configuration had zero calls. | None |
| Post, invalid fresh AP5 | Composition, then post identity | Composition retained both earlier children and all three configuration consumer returns. Fresh identity slot empty. | None |
| Post, invalid initial AP5 nested in the returned composition | Composition | None. Both outer slots empty. Fresh identity had zero calls. | None |
| Sequential, invalid configuration snapshot | Identity, then configuration | Identity retained. Configuration slot empty for each substitution. | None |
| Post, invalid configuration nested in the returned composition | Composition | None. Both outer slots empty for each substitution. Fresh identity had zero calls. | None |
| Sequential control, real local Git configuration change between observations | Identity, then configuration | Both retained. Their observed local Git configuration digests differed. | The runner comparison began and rejected the difference. |
| Stable five-checkout integration | Composition, then fresh post identity | Both retained after genuine configuration consumption. | All six checkout, location and remote comparisons completed. |

The invalid initial AP5 and invalid fresh AP5 each exercise six substitutions across the five roles. A seventh post case configures the same impossible observation for both children and stops at the returned composition. The two configuration substitutions run at both enclosing boundaries. Each rejected run preserves the stage accounting reached in that run. [Primary evidence](PRIMARY_EVIDENCE.json)

## Regression methods

The two closure methods check the independently constructed inputs used by the new predicates. They compare actual Git indices and object sizes with the closure and exercise duplicate blob occurrences, regular and executable modes, symlinks, empty content, tabs and non-ASCII path bytes. The positive identity unit fixture observes the demo source checkout and runner through AP5 and supplies the pinned immutable facts for the three modeled sibling rows. The five-checkout integrations exercise the actual pinned sibling repositories and disposable private file refs. [Closure suite][closure] · [Sequential suite][sequential] · [Identity integration][integration] · [Post integration][post-integration]

| Added method | What it checks |
| --- | --- |
| Closure · `test_closure_facts_match_real_git_indices_and_selected_sizes` | Both authenticated trees' inventory totals and index digests, the 17 selected file sizes, and rejection of changed facts in a newly pinned closure. |
| Closure · `test_tree_facts_preserve_raw_paths_modes_and_each_blob_occurrence` | Correct path ordering, modes, leaf cardinality and byte totals for a multi-mode fixture. |
| Sequential · `test_13_every_role_binds_immutable_object_index_totals_and_system_git` | Eleven substitutions per role cover trees, ordered parents, totals, index digests and Git selection. A separate case exercises a protected path relationship. |
| Sequential · `test_14_identical_invalid_AP5_passes_stop_before_configuration` | The initial AP5 return is checked before configuration dispatch. |
| Post · `test_09_invalid_repeated_post_AP5_rows_preserve_only_prior_composition` | The fresh AP5 return is checked before comparison. The nested initial AP5 is revalidated before fresh dispatch. |
| Configuration · `test_checkout_totals_and_index_match_the_tree_and_all_selected_files` | The full selected byte floor, AP2 ceilings and exact immutable inventory and index values. |
| Configuration · `test_all_AP2_protected_role_pairs_are_checked_as_physical_identities` | Twelve runner/protected comparisons and seven evidence-parent/protected comparisons. An inode number on a different device remains a distinct identity. |
| Configuration · `test_AP2_preserves_unrestricted_histories_and_checks_recorded_ancestors` | AP2 permits the two specified history roles to use the same directory. An evidence parent that aliases a reported ancestor of a protected history is rejected. |
| Configuration · `test_invalid_returned_configuration_rejects_before_completion_at_both_entries` | Both reviewed substitutions stop the sequential and post entries at the boundaries recorded above. |

The stable and changed controls also exercise two different outcomes from valid individual observations. The updated `test_09_cross_check_all_overlapping_checkout_fields_and_locations` makes a real local Git configuration change. The separate persistent-plan-change integration records completed configuration, then observes the new runner failure in fresh AP5. [Sequential suite][sequential] · [Configuration suite][configuration] · [Post suite][post] · [Post integration][post-integration]

## Coverage of the original matrix

The prior S4 case index contains 63 rows and 113 references to 79 distinct test methods. Repeated references identify methods that witness more than one requirement. The table uses the accepted case IDs and the reference counts in that index. [Plan matrix](../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md) · [Original case-by-case map](../D5B_SUCCESSOR_S4_CONFIGURATION_IDENTITY_2026-12-01/VERIFICATION_STATUS.md) · [Independent per-row witness inventory](../D5B_SUCCESSOR_S4_CONFIGURATION_IDENTITY_2026-12-01/INDEPENDENT_EVIDENCE.json)

| Case IDs | Rows | Prior witness references | Additional correction evidence |
| --- | ---: | ---: | --- |
| SC-01 through SC-09 | 9 | 9 | The existing schema and completion witnesses cover this family. |
| AC-01 through AC-10 | 10 | 24 | The real S2 reader, its fresh nested S1 compiler and the profile validator supply the original configuration call records. The separate writer fixture exercises an actual disposable product. |
| WL-01 through WL-20 | 20 | 20 | The existing writer lifecycle witnesses cover this family. |
| PI-01 through PI-12 | 12 | 38 | Closure derivation and index controls support PI-04. Stable AP5 and configuration support PI-07. The rejected AP5 rows cover PI-08. The sequential and post child boundaries cover PI-09. |
| RA-01 through RA-12 | 12 | 22 | Each returned-child case records the actual progress reached and keeps execution authority closed. |

All 113 prior references resolve to a method definition in source commit `8ed0d2a1b6921fd0c74a34986ea490da23e99286`, tree `c26ac1bae47d0490ecddc7a84d37cac6a5fbb00a`. The successor CI transcript includes a passing execution for every one of the 79 distinct referenced methods. The host ran 76 of them. CI also ran the three V2 five-checkout integration methods. The machine evidence records the corrected source line and the transcript lines for each witness in each matrix row. [Primary evidence](PRIMARY_EVIDENCE.json) · [Successor CI job](https://github.com/night-outlook/hybridclr_demo/actions/runs/46843890575/job/143331140777)

| Run on the tested revision | Passed methods | Scope |
| --- | ---: | --- |
| Source-host replay | 523 distinct | Retained and successor suites, plus the separate V2 writer-product method. |
| Successor CI | 253 | Includes the 18 configuration, 14 sequential and 10 post unit methods, plus four V2 integration methods. |
| Retained CI | 315 | Retained source and integrations, including 39 V1 methods shared with the successor job. |
| Combined CI | 568 executions, 529 distinct | Both jobs completed successfully on the tested source. Six integration methods ran exclusively in CI across the two jobs. |

The nine added methods comprise two closure methods and seven S4 unit methods. The controls with many substitutions remain individual test methods in these counts. [Host transcript](HOST_TESTS.log) · [Successor transcript](CI_SUCCESSOR.log) · [Retained transcript](CI_RETAINED.log) · [Retained CI job](https://github.com/night-outlook/hybridclr_demo/actions/runs/46843890578/job/143331140187)

## Environment and limits

The fixture receipts describe non-authorizing source-host behavior. The unit fixture models sibling physical observations and the remote wire. Integration uses private Git file transport and a disposable workspace. The product test uses synthetic host and approval boundaries. Current Mac inputs, production HTTPS transport, independent physical custody, executable admission and explicit user approval remain unqualified. Native build, Unity and Player execution are `NotRun`. All 18 real Player cells remain `NoCoverage`. `WEB_TO_LOCAL` remains `CLOSED_NO_LOCAL_EXECUTION`. [Primary report](PRIMARY_REPORT.md) · [Independent review request](INDEPENDENT_REVIEW_REQUEST.md)

[closure]: ../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_closure_v2.py
[sequential]: ../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration_v2.py
[configuration]: ../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_configuration_v2.py
[post]: ../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_post_configuration_identity_v2.py
[integration]: ../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration_v2.py
[post-integration]: ../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_post_configuration_identity_v2.py
