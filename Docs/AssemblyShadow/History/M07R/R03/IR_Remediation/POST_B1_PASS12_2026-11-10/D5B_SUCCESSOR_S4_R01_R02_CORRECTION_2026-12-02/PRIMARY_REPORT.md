# Primary verification of the S4 return correction

**Primary verification passed. Independent S4 source rereview is pending. Local execution is closed.** Tested source [`8ed0d2a1b6921fd0c74a34986ea490da23e99286`](https://github.com/night-outlook/hybridclr_demo/commit/8ed0d2a1b6921fd0c74a34986ea490da23e99286), tree `c26ac1bae47d0490ecddc7a84d37cac6a5fbb00a`, is the direct child of independent return `d038cd46cd20b5b95a2c34ff9fabb8397ba1fde4`. The documentation-only commit containing this report has the tested source as its sole parent.

## Findings and observed outcomes

| Finding | Earlier evidence | Result on the corrected source |
| --- | --- | --- |
| S4-R01 · identity before and after configuration | The earlier positive unit fixture passed with a pinned sibling paired with a tree of forty ones and empty parents. Oversized counts and a directory reported as the Git executable were additional deductions from that source. | Equal invalid values in both passes reject the child. On the initial call configuration receives zero calls. When fresh post identity fails, the completed composition still contains the earlier identity and all three consumer returns, and no comparisons start. |
| S4-R02 · configuration artifact | Source inspection showed that a one-byte runner or the workspace inode at the runner path could survive child validation. The old three captured configuration inputs alone totaled 17,652 bytes. | Both cases reject after configuration returns and before storage. The parent keeps only its completed identity. Either corruption in a nested composition stops the outer observer before fresh identity. The real, individually valid Git configuration change still reaches and rejects at the runner comparison. |

The earlier executed case and the deductions have separate provenance in [the original independent review](../D5B_SUCCESSOR_S4_CONFIGURATION_IDENTITY_2026-12-01/INDEPENDENT_REVIEW.md). The exact corrected initial, sequential, nested and fresh-post traces are in the [host transcript](HOST_TESTS.log) and the [successor transcript](CI_SUCCESSOR.log). The machine evidence includes the source facts that account for each outcome.

## Verification

Host passed **523** distinct file-qualified methods. [Successor Actions run 46843890575](https://github.com/night-outlook/hybridclr_demo/actions/runs/46843890575) passed **253** and [retained Actions run 46843890578](https://github.com/night-outlook/hybridclr_demo/actions/runs/46843890578) passed **315**. The two jobs shared 39 methods and recorded 568 executions of 529 distinct methods. The correction adds 9 named methods to the successor suite. Every earlier successor method also ran on this source. The retained gate ran the same 315 methods as before. Ancillary source-push workflows had the following recorded statuses when verification was archived: 4 cancelled, 1 queued. Only the two named D5-B gates contribute to the totals.

| Successor file | Passed methods |
| --- | ---: |
| `test_d5b_plan_authority_contract.py` | 39 |
| `test_d5b_plan_authority_contract_v2.py` | 51 |
| `test_d5b_local_admission_v2.py` | 80 |
| `test_d5b_activation_publication_v2.py` | 11 |
| `test_d5b_runner_closure_v2.py` | 13 |
| `test_d5b_runner_imports_v2.py` | 13 |
| `test_d5b_runner_configuration_v2.py` | 18 |
| `test_d5b_identity_configuration_v2.py` | 14 |
| `test_d5b_post_configuration_identity_v2.py` | 10 |
| `integration_d5b_identity_configuration_v2.py` | 2 |
| `integration_d5b_post_configuration_identity_v2.py` | 2 |

The P-N01 tests at both public entries reran on this source. They checked original descriptor pins, full finite JSON parsing, duplicate keys, newly repinned unshared fields, and the recorded progress before a child can start. All 113 witness references across the prior 63-row case matrix resolved to methods that passed in the corrected successor job. [Case-by-case evidence](VERIFICATION_STATUS.md)

The returned configuration and identity cases have exact transcript anchors. [Configuration boundary](CI_SUCCESSOR.log#L537) · [Initial identity boundary](CI_SUCCESSOR.log#L588) · [Post identity boundary](CI_SUCCESSOR.log#L616) · [Complete stable maps](CI_SUCCESSOR.log#L1422)

The genuine stable run used all three pinned sibling stores and real source and runner checkouts. Each of the two identity observations read five refs twice through disposable file remotes. Its receipt contains complete checkout, location and remote maps, all twelve stage/pass digests and the configuration artifact. The persistent-change run changed the runner plan after genuine consumption and recorded the ensuing post failure. A separate writer fixture exercised the actual writer under synthetic approval. [Fixture evidence](PRIMARY_EVIDENCE.json) · [Verification matrix](VERIFICATION_STATUS.md)

### New named methods

- `test_d5b_identity_configuration_v2.py::D5BIdentityConfigurationV2.test_13_every_role_binds_immutable_object_index_totals_and_system_git`
- `test_d5b_identity_configuration_v2.py::D5BIdentityConfigurationV2.test_14_identical_invalid_AP5_passes_stop_before_configuration`
- `test_d5b_post_configuration_identity_v2.py::D5BPostConfigurationIdentityV2.test_09_invalid_repeated_post_AP5_rows_preserve_only_prior_composition`
- `test_d5b_runner_closure_v2.py::D5BRunnerClosureV2.test_closure_facts_match_real_git_indices_and_selected_sizes`
- `test_d5b_runner_closure_v2.py::D5BRunnerClosureV2.test_tree_facts_preserve_raw_paths_modes_and_each_blob_occurrence`
- `test_d5b_runner_configuration_v2.py::D5BConfigurationStageBoundaryV2.test_invalid_returned_configuration_rejects_before_completion_at_both_entries`
- `test_d5b_runner_configuration_v2.py::D5BRunnerConfigurationV2.test_AP2_preserves_unrestricted_histories_and_checks_recorded_ancestors`
- `test_d5b_runner_configuration_v2.py::D5BRunnerConfigurationV2.test_all_AP2_protected_role_pairs_are_checked_as_physical_identities`
- `test_d5b_runner_configuration_v2.py::D5BRunnerConfigurationV2.test_checkout_totals_and_index_match_the_tree_and_all_selected_files`

## Source and scope

| File | Tested Git blob |
| --- | --- |
| `DESIGN.md` | `280219e3d36f13ce54e727d31c591ceb3d264be2` |
| `d5b_runner_closure_v2.py` | `3849a1a24e0d8c315e2b2aac08cd9bf0327bd1e1` |
| `d5b_runner_imports_v2.py` | `f6272447c87a0ba834df6d4d7ab961dc64275d7f` |
| `d5b_runner_configuration_v2.py` | `6f649bcecb7c4edd8e8cc0c7556aa627215b648c` |
| `d5b_identity_configuration_v2.py` | `1f21f5dc12f6c7390f071926e9069efaba1e763a` |
| `d5b_post_configuration_identity_v2.py` | `875e67abedddfd5c511eb79a79d7217b85b0a384` |
| `test_d5b_runner_closure_v2.py` | `a33b264581b7521567718fe9c22a022d4b2d02ab` |
| `test_d5b_runner_configuration_v2.py` | `5fe5da207d4f51fee02a7e9852a10c0e4f2f4d80` |
| `test_d5b_identity_configuration_v2.py` | `d689df45a7e3ba7e66a6af1249f0c54858261fb1` |
| `test_d5b_post_configuration_identity_v2.py` | `799519a97bf02a568654c788134d1679a86a8263` |
| `integration_d5b_post_configuration_identity_v2.py` | `9482fa597ab6d939174d4e0364e9e4939fc4d47a` |
| `r03-b2-d5b-successor-source-host.yml` | `dfedc2a0ca944008b7299f3c10147bfc5f85071b` |

Full paths, preserved tree counts and the four-repository source tuple are in [machine evidence](PRIMARY_EVIDENCE.json). The design requires regeneration of the disposable closure descriptor and its external pin for corrected runs. Physical Mac paths and the installed toolchain remain unverified. Production HTTPS was outside the integration fixture. Production E/Q and Local execution remain closed. Current native, Unity and Player validation are NotRun and all 18 real Player cells retain NoCoverage. [Independent rereview request](INDEPENDENT_REVIEW_REQUEST.md)
