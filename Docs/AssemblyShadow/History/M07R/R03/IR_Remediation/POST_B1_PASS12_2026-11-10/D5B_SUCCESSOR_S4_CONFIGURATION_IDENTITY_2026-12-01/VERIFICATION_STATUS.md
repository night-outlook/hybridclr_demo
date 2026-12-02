# Successor S4 verification by case

The accepted matrix defines 63 cases. Each row below identifies methods in the tested source that exercise its requirements. Several methods can cover one case, and the same method can appear in multiple rows. The measured execution counts, test-file and class inventories, commands, source pins, and raw outcomes are recorded separately for this revision. Independent review owns the S4 source verdict. [Accepted matrix](../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md) · [Primary evidence](PRIMARY_EVIDENCE.json) · [Primary report](PRIMARY_REPORT.md)

## Reading the evidence

The semantic and writer suites rerun the accepted subjects, including the S2-R01 and S2-R02 correction methods. Publication, closure and imports rerun against S4’s final helper roster and updated dependent pins. The S2 suite’s literal `MATRIX_CASES` mapping supplies the complete per-case method list for its portion. The rows below select a direct witness for each retained case and add S4 methods where the plan requires new observations. [S2 case index](../D5B_SUCCESSOR_S2_WRITER_2026-12-01/VERIFICATION_STATUS.md) · [S2-R01](../D5B_SUCCESSOR_S2_R01_CORRECTION_2026-12-01/VERIFICATION_STATUS.md) · [S2-R02](../D5B_SUCCESSOR_S2_R02_CORRECTION_2026-12-01/VERIFICATION_STATUS.md) · [S3 case index](../D5B_SUCCESSOR_S3_PUBLICATION_CLOSURE_IMPORTS_2026-12-01/VERIFICATION_STATUS.md)

Suite labels identify files under `Tools/AssemblyShadow/R03IR/D5Local/`. Method names below are exact. The identity-integration file contains both the pinned five-checkout test and a separate writer-product test.

- **Semantic** — [test_d5b_plan_authority_contract_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract_v2.py)
- **Writer** — [test_d5b_local_admission_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission_v2.py)
- **Publication** — [test_d5b_activation_publication_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_activation_publication_v2.py)
- **Closure** — [test_d5b_runner_closure_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_closure_v2.py)
- **Imports** — [test_d5b_runner_imports_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_imports_v2.py)
- **Configuration** — [test_d5b_runner_configuration_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_configuration_v2.py)
- **Composition** — [test_d5b_identity_configuration_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration_v2.py)
- **Post** — [test_d5b_post_configuration_identity_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/test_d5b_post_configuration_identity_v2.py)
- **Identity integration** — [integration_d5b_identity_configuration_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration_v2.py)
- **Post integration** — [integration_d5b_post_configuration_identity_v2.py](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_post_configuration_identity_v2.py)

Configuration tests exercise the real S2 reader, fresh nested S1 compiler, and retained profile validator in a disposable A checkout. Composition unit tests model the four source checkout responses and the remote wire while retaining real AP5 control flow, actual runner Git observations and real configuration. The pinned integration uses actual sibling revisions and temporary Git refs through private file transport. Its mutation case changes the runner after consumption. The writer-product fixture uses separate synthetic approval and host boundaries, the genuine writer revalidation, and a real temporary output. The raw receipts label these boundaries.

## Schema and completion

| Case | Direct retained or refreshed witness | S4 witness and scope |
| --- | --- | --- |
| SC-01 · exact lifecycle contract | Semantic · `test_lifecycle_has_exact_eight_roles_five_final_files_and_four_ledger_members` | Retained subject and scope. |
| SC-02 · failure diagnostic disposition | Semantic · `test_failure_diagnostic_is_optional_partial_and_cannot_prove_no_output_or_success` | Retained subject and scope. |
| SC-03 · closed name and phase sets | Semantic · `test_repinning_cannot_change_lifecycle_names_cardinality_order_roles_or_phases` | Retained subject and scope. |
| SC-04 · exact final physical roster | Writer · `test_07_genuine_seal_has_exact_five_files_four_actual_hashes_and_no_coverage` | Retained subject and scope. |
| SC-05 · manifest cardinality and byte binding | Writer · `test_10_four_member_ledger_rejects_cardinality_identity_size_and_hash_changes` | Retained subject and scope. |
| SC-06 · cells and unperformed evidence | Writer · `test_11_cells_reject_reordered_missing_duplicate_promoted_and_extra_material` | Retained subject and scope. |
| SC-07 · explicit completion projection | Writer · `test_76_s2_r02_exact_owned_precommit_and_one_field_control_reject_terminal_zero` | Retained subject and scope. |
| SC-08 · incompatible version and malformed input | Writer · `test_12_rehashed_products_reject_wrong_versions_types_json_and_extra_keys` | Retained subject and scope. |
| SC-09 · visible publication claim only | Writer · `test_65_recovered_reappearing_veto_does_not_inherit_prior_visible_or_command_success` | Retained subject and scope. |

## Actual consumption

| Case | Direct retained or refreshed witness | S4 witness and scope |
| --- | --- | --- |
| AC-01 · actual compile-to-consumer path | Writer · `test_44_real_compiler_consumer_writer_inspector_call_order_and_evidence_receipt` | Configuration · `test_01_real_nested_contract_and_retained_profile_from_captured_bytes`, Identity integration · `test_unchanged_ap5_and_real_v2_configuration_consume_original_inputs`. Real read_bound_plan and its fresh nested compiler receive the captured originals. Bound output carries operation, normalized policy, and their digests. |
| AC-02 · actual consumption and separate writer fixture | Writer · `test_45_original_bound_bytes_are_revalidated_before_parent_open_and_creation` | Identity integration · `test_unchanged_ap5_and_real_v2_configuration_consume_original_inputs`, Identity integration · `test_real_writer_revalidates_same_original_contract_bytes_in_a_separate_product_fixture`, Post integration · `test_two_fresh_ap5_observations_agree_across_real_consumption`. Non-authorizing configuration and the separate synthetic writer product each exercise their actual boundary. |
| AC-03 · compiler failure blocks effects | Writer · `test_47_missing_real_compiler_result_or_normalized_policy_rejects_before_writer_effects` | Retained subject and scope. |
| AC-04 · missing or bypassed compiler result | Writer · `test_46_writer_uses_original_bytes_instead_of_forged_cached_bound_report` | Retained subject and scope. |
| AC-05 · normalized-output substitution | Writer · `test_48_actual_compiler_handoff_rejects_identity_and_scope_substitutions` | Configuration · `test_full_child_rejects_widened_or_weakened_nested_facts`, Composition · `test_08_complete_configuration_revalidated_including_nested_semantics`. The complete normalized report is validated against the accepted contract, including dynamic writer provenance. |
| AC-06 · consumption scope is enforced | Writer · `test_01_real_bound_plan_consumes_pinned_inputs_and_detaches_policy` | Configuration · `test_01_real_nested_contract_and_retained_profile_from_captured_bytes`, Configuration · `test_rejection_after_writer_return_preserves_compiler_and_writer_completion`. The three call frontiers are recorded independently. Configuration yields no writer entry, admission or execution authority. |
| AC-07 · wrong consumer or writer callable | Imports · `test_07_callable_ownership_checks_reject_aliases_and_foreign_globals`, Imports · `test_12_repinned_descriptor_cannot_select_another_consumer_or_import_edge` | Composition · `test_04_repinned_unshared_C_fields_reject_before_AP5_or_configuration`, Configuration · `test_equal_reallocated_contract_bytes_reject_at_actual_writer_entry`. An altered callable declaration rejects before AP5. The genuine call witness also checks code ownership, caller and original arguments. |
| AC-08 · physical outcome is consumed | Writer · `test_57_actual_files_writer_return_and_external_command_observation_project_closed_completion` | Identity integration · `test_real_writer_revalidates_same_original_contract_bytes_in_a_separate_product_fixture`. The separate writer product revalidates original contract bytes and supplies an actual product inspection. |
| AC-09 · structural success with command uncertainty | Writer · `test_60_real_after_unlink_and_writer_return_faults_preserve_sealed_command_uncertainty` | Retained subject and scope. |
| AC-10 · accepted AP8 report is not upgraded | Writer · `test_50_accepted_v1_semantic_report_is_unchanged_and_not_a_v2_bound_input` | Composition · `test_11_planned_source_read_and_historical_records_cannot_replace_actual_consumption`. Recorded historical evidence cannot serve as the fresh V2 configuration child. |

## Writer lifecycle

| Case | Direct retained or refreshed witness | S4 witness and scope |
| --- | --- | --- |
| WL-01 · genuine synthetic successful seal | Writer · `test_07_genuine_seal_has_exact_five_files_four_actual_hashes_and_no_coverage` | Retained subject and scope. |
| WL-02 · production approval remains closed | Writer · `test_04_production_cli_and_direct_writer_stop_before_protected_work` | Retained subject and scope. |
| WL-03 · preexisting unrelated candidate | Writer · `test_13_preexisting_candidate_preserves_unrelated_identity_and_bytes` | Retained subject and scope. |
| WL-04 · interruption after arming, before mkdir | Writer · `test_14_trace_after_arming_before_real_mkdir_keeps_creation_unknown` | Retained subject and scope. |
| WL-05 · real mkdir effect before recorded creation | Writer · `test_15_trace_after_real_mkdir_before_recording_does_not_adopt_empty_root` | Retained subject and scope. |
| WL-06 · raced collision at mkdir | Writer · `test_17_raced_mkdir_collision_preserves_unrelated_candidate` | Retained subject and scope. |
| WL-07 · replacement after unrecorded creation | Writer · `test_18_unrecorded_creation_replacement_preserves_both_unowned_roots` | Retained subject and scope. |
| WL-08 · root-open failure after recorded mkdir | Writer · `test_19_root_open_failure_records_created_empty_consumed_root_without_reopening` | Retained subject and scope. |
| WL-09 · initial incomplete-marker faults | Writer · `test_21_initial_marker_real_open_write_flush_fsync_close_faults_are_consumed` | Retained subject and scope. |
| WL-10 · exclusive receipt-write faults | Writer · `test_22_every_observation_manifest_and_stage_exclusive_io_fault_retains_consumed_bytes` | Retained subject and scope. |
| WL-11 · failure diagnostic unavailable or partial | Writer · `test_23_failure_diagnostic_create_write_flush_fsync_close_is_optional_and_never_success` | Retained subject and scope. |
| WL-12 · source or custody drift after creation | Writer · `test_25_repeat_source_history_and_host_drift_consumes_root_at_each_precommit_check` | Retained subject and scope. |
| WL-13 · stage bytes and fsync failure | Writer · `test_27_changed_actual_stage_bytes_reject_before_rename` | Retained subject and scope. |
| WL-14 · rename failure before and after effect | Writer · `test_28_rename_before_and_after_effect_faults_keep_veto_and_never_claim_commit` | Retained subject and scope. |
| WL-15 · post-rename directory-fsync failure | Writer · `test_29_postrename_directory_fsync_fault_with_missing_diagnostic_keeps_veto` | Retained subject and scope. |
| WL-16 · final-unlink attempt uncertainty | Writer · `test_30_final_unlink_before_and_after_effect_faults_have_no_later_mutation` | Retained subject and scope. |
| WL-17 · parent and root close failures | Writer · `test_32_root_close_after_effect_failure_preserves_visible_commit_and_cleanup_uncertainty` | Retained subject and scope. |
| WL-18 · approved pathname identity changes | Writer · `test_34_path_relocated_after_unlink_preserves_visible_moved_product_and_uncertainty` | Retained subject and scope. |
| WL-19 · unexpected output entry | Writer · `test_35_unexpected_file_directory_or_symlink_precommit_prevents_publication` | Retained subject and scope. |
| WL-20 · consumed candidate is never retried | Writer · `test_36_consumed_success_partial_empty_and_uncertain_roots_are_never_retried` | Retained subject and scope. |

## Publication, closure and identity

| Case | Direct retained or refreshed witness | S4 witness and scope |
| --- | --- | --- |
| PI-01 · accepted-file preservation | Publication · `test_02_every_reviewed_H_identity_and_regular_file_mode_is_enforced`, Publication · `test_03_all_tree_changes_outside_two_designated_leaves_reject` | Closure · `test_01_selected_bytes_helper_graph_and_closed_observation_receipt`. The external descriptor measures the final helper roster. Feature-branch and immutable-baseline preservation are separately verified in the machine evidence. |
| PI-02 · distinct successor entry | Imports · `test_01_observe_genuine_entry_writer_dynamic_compiler_and_preflight`, Imports · `test_02_distinct_accepted_entry_remains_bound_to_its_closed_writer` | Configuration · `test_01_real_nested_contract_and_retained_profile_from_captured_bytes`. The private V2 modules initialize before either configuration consumer runs. The retained entry and the V2 entry remain distinct. |
| PI-03 · closed E and exact two-path fixture delta | Publication · `test_01_exact_tree_delta_contract_and_genuine_writer_reject_proposal`, Publication · `test_05_proposal_addition_and_both_target_modes_are_required` | Configuration · `test_reviewed_H_contract_matches_A_except_the_two_measured_writer_identities`. E binds the original H writer. Genuine consumption reports A’s transformed writer; the two measured fields are checked separately. |
| PI-04 · exact successor executable closure | Closure · `test_missing_extra_duplicate_reordered_substituted_runtime_and_helper_roles` | Closure · `test_01_selected_bytes_helper_graph_and_closed_observation_receipt`, Composition · `test_04_repinned_unshared_C_fields_reject_before_AP5_or_configuration`. Fresh C binds eight runtime/data files and nine qualification helpers. The authenticated roster is checked before either observer. |
| PI-05 · actual import closure agrees | Imports · `test_01_observe_genuine_entry_writer_dynamic_compiler_and_preflight`, Imports · `test_07_callable_ownership_checks_reject_aliases_and_foreign_globals` | Configuration · `test_01_real_nested_contract_and_retained_profile_from_captured_bytes`, Configuration · `test_ambient_modules_paths_and_existing_profiler_survive_private_consumption`. The nested S1 code is initialized again by the S2 reader. The profile and contract call sites carry their source and input identities. |
| PI-06 · frozen tuple and distinct runner | Publication · `test_06_E_binds_the_four_source_tuple_and_known_contract_and_operation`, Publication · `test_08_exact_distinct_direct_local_refs_and_sole_parent_required` | Composition · `test_05_repinned_identity_only_shape_fixed_pins_runner_ref_and_joins`, Identity integration · `test_unchanged_ap5_and_real_v2_configuration_consume_original_inputs`. Original C and I must agree on the source tuple, runner, locations and authority. The integration observes five real checkouts. |
| PI-07 · AP5 identity-only positive compatibility | S4 obligation | Identity integration · `test_unchanged_ap5_and_real_v2_configuration_consume_original_inputs`, Post integration · `test_two_fresh_ap5_observations_agree_across_real_consumption`. The unchanged AP5 observer supplies only identity observations. Separate genuine V2 configuration supplies the consumption facts. |
| PI-08 · AP5 incompatible or overbroad reuse | S4 obligation | Composition · `test_05_repinned_identity_only_shape_fixed_pins_runner_ref_and_joins`, Composition · `test_06_unchanged_AP5_report_contract_rejects_overclaims_and_malformed_complete_rows`. Reject incompatible original proposals and returned AP5 scopes, fields, tuples or authority claims. |
| PI-09 · successor consumer/composition closure | S4 obligation | Composition · `test_03_entire_original_C_and_I_reject_nonfinite_duplicates_and_non_objects_before_helpers`, Composition · `test_04_repinned_unshared_C_fields_reject_before_AP5_or_configuration`, Composition · `test_08_complete_configuration_revalidated_including_nested_semantics`, Post integration · `test_persistent_runner_plan_change_after_consumption_rejects_fresh_post_identity`. P-N01 checks both complete original documents, including unshared fields. Persistent drift after real consumption rejects while preserving completed work. |
| PI-10 · retain AllRequired future authority obligations | Semantic · `test_all_future_requirements_bindings_and_non_substitutes_are_fixed_and_mandatory` | Configuration · `test_full_child_rejects_widened_or_weakened_nested_facts`, Composition · `test_12_missing_future_Q_review_revocation_or_physical_custody_obligations_reject`. The complete AllRequired list and closed status survive composition. Production Q, approval/revocation and qualification remain future obligations. |
| PI-11 · retain future namespace/custody obligations | Semantic · `test_all_future_requirements_bindings_and_non_substitutes_are_fixed_and_mandatory` | Configuration · `test_full_child_rejects_widened_or_weakened_nested_facts`, Composition · `test_12_missing_future_Q_review_revocation_or_physical_custody_obligations_reject`. Namespace and independent physical-custody obligations must remain present and unsatisfied. Directory observations cannot establish physical custody. |
| PI-12 · legacy constraints remain immutable | Semantic · `test_legacy_identity_disposition_and_closed_authority_cannot_be_reinterpreted`, Closure · `test_real_committed_third_path_and_legacy_changes_reject` | Configuration · `test_01_real_nested_contract_and_retained_profile_from_captured_bytes`, Configuration · `test_equal_reallocated_contract_bytes_reject_at_actual_writer_entry`. The exact original immutable legacy bytes enter the genuine writer and nested compiler, with no authority transfer. |

## Reporting and authority

| Case | Direct retained or refreshed witness | S4 witness and scope |
| --- | --- | --- |
| RA-01 · new compiler report is non-authorizing | Semantic · `test_committed_contract_reports_only_completed_semantics_and_closed_facts` | Configuration · `test_full_child_rejects_widened_or_weakened_nested_facts`, Composition · `test_08_complete_configuration_revalidated_including_nested_semantics`. Genuine compiler output and closed flags are checked throughout the child report. |
| RA-02 · accepted AP8 report remains unchanged | Publication · `test_02_every_reviewed_H_identity_and_regular_file_mode_is_enforced`, Publication · `test_03_all_tree_changes_outside_two_designated_leaves_reject` | Composition · `test_11_planned_source_read_and_historical_records_cannot_replace_actual_consumption`. An accepted historical record cannot supply current-stage consumption. The actual AP8 report identity is separately pinned by publication. |
| RA-03 · outcome projection preserves state distinctions | Writer · `test_80_s2_r02_independent_writer_entry_witnesses_reject_incompatible_terminal_zero` | Retained subject and scope. |
| RA-04 · stdout write/flush failures after success | Writer · `test_38_completed_seal_stdout_flush_failure_does_not_certify_escaped_success` | Retained subject and scope. |
| RA-05 · both response streams fail | Writer · `test_39_completed_seal_both_stream_failures_make_only_bounded_reporting_attempts` | Retained subject and scope. |
| RA-06 · writer-return boundary is unknown | Writer · `test_40_real_sealer_return_boundary_fault_keeps_caller_outcome_unknown` | Retained subject and scope. |
| RA-07 · partial-failure response delivery fails | Writer · `test_41_partial_failure_response_write_flush_or_both_failures_keep_created_accounting` | Retained subject and scope. |
| RA-08 · denial response delivery fails | Writer · `test_42_closed_denial_response_failures_do_not_read_compile_inspect_or_write` | Retained subject and scope. |
| RA-09 · physical structure never grants authority | Writer · `test_57_actual_files_writer_return_and_external_command_observation_project_closed_completion` | Identity integration · `test_real_writer_revalidates_same_original_contract_bytes_in_a_separate_product_fixture`, Composition · `test_12_missing_future_Q_review_revocation_or_physical_custody_obligations_reject`. Physical structure is observed only in the separate synthetic writer fixture. That observation cannot confer identity, custody or Local authority. |
| RA-10 · crash-state interpretation stays bounded | Writer · `test_65_recovered_reappearing_veto_does_not_inherit_prior_visible_or_command_success` | Configuration · `test_full_child_rejects_widened_or_weakened_nested_facts`. The full preceding S2 result is checked, including its closed power-loss and authority facts. Crash recovery boundaries are exercised by the retained writer tests. |
| RA-11 · existing tests are not newly passed evidence | S4 obligation | Composition · `test_11_planned_source_read_and_historical_records_cannot_replace_actual_consumption`. A planned case, a source-read definition and a historical result cannot count as executed successor evidence. Exact test names, raw lines, run subjects and suite totals are independently reconciled. |
| RA-12 · approval-looking data is not authority | Semantic · `test_approval_looking_data_never_opens_current_authority`, Writer · `test_06_proposal_and_approval_looking_data_stay_closed_even_if_pinned` | Configuration · `test_public_cli_reports_closed_denial_for_an_external_pin_mismatch`, Composition · `test_12_missing_future_Q_review_revocation_or_physical_custody_obligations_reject`. The closed contract and composition reject missing obligations or claimed satisfaction. Local execution and production approval stay closed. |

## Limits

The post-consumer AP5 observer reads twice. S4 compares its before and after checkout, location and remote records to the earlier AP5 after records, for six sequential comparisons of disposable checkouts and refs. No continuous-custody or production HTTPS qualification follows. The matrix retains its historical planned labels. Only methods in the final-source transcripts contribute to this run’s inventory. Local execution is closed, native/Unity/Player remain NotRun, and all 18 real Player cells retain NoCoverage. [Independent review request](INDEPENDENT_REVIEW_REQUEST.md)
