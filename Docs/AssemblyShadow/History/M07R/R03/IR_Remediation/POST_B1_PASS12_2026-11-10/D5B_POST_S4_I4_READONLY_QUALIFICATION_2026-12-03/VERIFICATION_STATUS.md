# Verification status: post-S4 I4 read-only qualification tooling

Prepared 2026-12-04 UTC. **Primary source/evidence status: source-host and five exact-source CI groups passed. Independent source-only acceptance: pending. Physical qualification and Local execution: closed.** This is a verification inventory, not an independent review result.

## 1. Immutable source and preservation

Source T is `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56`, tree `7a221e353fa7e5921369b1c39a517547586fff7f`, with sole parent `f62c7c467574d2fb3d6222a64f88cd98a02d0d0c`, tree `338942ec6aae86c7fcc648130a47b4f62e605366`. [SOURCE_ADDITIONS.json](SOURCE_ADDITIONS.json) records all 12 added paths, exact bytes, SHA-256, Git blobs and regular mode `100644`. No existing file was modified or deleted in T. [SOURCE_TREE_DELTA.json](SOURCE_TREE_DELTA.json) captures the complete changed frontier and equal-subtree coverage: 29 nonrecursive tree originals, all 29 reconstructed Git tree IDs, 15 tree comparisons, 242 equal subtrees and 704 equal leaves. The new I4 documentation subtree was fully enumerated.

All 84 entries of [RETAINED_INPUTS.json](RETAINED_INPUTS.json) retain their exact prior blobs, including accepted runtime modules and the four existing workflows. Canonical Local-owned `Handoff/LOCAL_VALIDATION.md` and `Handoff/RETURN_TO_WEB.md` were unchanged; their containing Handoff tree is `d3cb3cd594b9ffe590073de80b88ca7221b4d3eb`. I4 adds a separate workflow and remains outside the accepted V4 execution graph of 18 runtime entries, 19 import edges and 11 declared dependency edges.

The later containing evidence commit must be a sole-parent Docs-only child of T, with canonical historical suffixes and Local-owned records preserved. Its externally supplied full commit is distinct from T; this committed document cannot contain its own commit hash. The reviewer must verify that child and the final four-repository handoff separately. All repositories below use `codex/assembly-shadow-r01b-h1`.

| Repository | Immutable tested source or unchanged sibling pin | Recorded Mac path; physical state unverified |
|---|---|---|
| `night-outlook/hybridclr_demo` | `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` |
| `night-outlook/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` |
| `night-outlook/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` |
| `night-outlook/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` |

The Mac checkout paths remain unverified historical locations. The source-host tests ran on Linux; no actual Mac, Unity, physical namespace custodian, production HTTPS/ref administrator, trusted decision channel or trusted clock was qualified.

## 2. Recorded execution results and count meaning

[HOST_METADATA.json](HOST_METADATA.json) preserves the exact isolated Python commands, runtime/platform, start times, exits, elapsed times and original log identities for the final source-host run. The four new files ran with `-I -S -B` and `-v`; all exits were zero and source bytes were unchanged. [CI_METADATA.json](CI_METADATA.json) preserves the five workflow/run/job identities, exact T heads, conclusions and raw-log identities. These are existing executions to inspect; independent reviewers are not authorized to rerun them.

| Recorded group | Methods executed | Final result | Exact-source CI run |
|---|---:|---|---|
| Source-host I4 | 121 | Passed; four isolated test files | Separate Linux source-host run; not physical qualification |
| CI I4 | 121 | Completed, success on T | [47291854503](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854503) |
| CI I3 | 105 | Completed, success on T | [47291854577](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854577) |
| CI I2 | 86 | Completed, success on T | [47291854452](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854452) |
| CI S4 | 253 | Completed, success on T | [47291854420](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854420) |
| CI retained | 315 | Completed, success on T | [47291854485](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854485) |

[METHOD_INVENTORY.json](METHOD_INVENTORY.json) derives fully qualified method identities from source AST and original log labels. The five CI groups contain 880 method executions, 841 distinct method identities and 39 repeated occurrences. The separate I4 source-host run repeats 121 of those identities, giving 1,001 captured host-plus-CI method executions and the same 841 distinct identities. Separately archived individual copies of the same log are not new executions. Pure-evidence 334 and observation 42 reported subtest rows are not additional unittest methods and are not added to these totals.

The new I4 method roster is 48 pure evidence, 27 host, 15 observation and 31 collector/CLI methods. The complete AST-derived roster is below. Exact source files and test blobs are bound by [SOURCE_ADDITIONS.json](SOURCE_ADDITIONS.json); exact method/log mappings and invocation orders are in [METHOD_INVENTORY.json](METHOD_INVENTORY.json).

[EVIDENCE_RECONCILIATION.json](EVIDENCE_RECONCILIATION.json) records inert decoding, hash joins, counts and archive consistency. [EVIDENCE_FORMAT.md](EVIDENCE_FORMAT.md) explains original-byte reconstruction; [EVIDENCE_ARCHIVES.json](EVIDENCE_ARCHIVES.json) indexes complete lossless fixture/receipt originals. A successful inert audit establishes byte and index consistency within the recorded evidence. It does not import project modules, semantically replay them, authenticate fixture actors or qualify a live control mechanism.

## 3. Host evidence versus outstanding physical requirements

The matrix records what the final source and fixtures exercise. Exact method names cited here are members of the complete roster below; the original logs determine their recorded outcomes. Existing integration evidence is fresh CI on T, not new I4 runtime authority.

| Matrix area | Source-host / recorded integration evidence | Qualification still outstanding |
|---|---|---|
| M05: decision, review, origin and time | `test_subject_review_operation_and_interval_mismatch`, `test_each_origin_principal_channel_and_record`, `test_start_inclusive_end_exclusive_and_future_issue`, `test_unavailable_regressing_wrong_machine_or_boot_clock`, and independent-principal tests check exact declared bindings and `[start,end)` edges. | Authenticated original decisions/reviews through independently configured channels; actual subject/review semantics; trusted current time, machine/boot provenance, freshness and at-use revocation. Matching caller strings or hashes supply none of these. |
| M15: all-required evidence | All four outer pins before parsing, exact schemas/UTF-8/bounds, missing/false inputs, exact ten obligations/ten bindings/eight non-substitutes and closed all-positive output. `test_assessor_does_not_validate_opaque_collector_stage_payloads` explicitly preserves the opaque-stage boundary. | Retrieve and validate referenced E/C/I/Q, subject/review/decision/control originals and actual live integration/physical facts. Pure declared-binding consistency cannot satisfy production `AllRequired`. |
| M16: paths, histories, candidate and changed identity | Genuine disposable Git/index/worktree and filesystem fixtures cover aliases/overlap, six histories, strict original-S policy, symlink/dangling-symlink/file/directory collisions, target/path changes and differing parent samples. | Inspect and bind the actual Mac sources/runner/histories/parent/candidate, evidence-volume equivalence profile and exclusion mechanism under separate authorization. No existing recorded Mac path is physically verified. |
| M17: namespace custody and both replacement windows | `test_namespace_excludes_both_replacement_windows`, `test_detection_only_custody_and_process_loss_are_insufficient`, `test_lost_unknown_or_interrupted_namespace_and_ref_custody` and real parent rename/replacement test claim checks and counterexamples. | Independently demonstrate continuous exclusion at mkdir/open and after the last sample, covering parent/candidate/relevant ancestors through teardown and outcome capture. Matching points, held strings and later detection establish no M17 physical exclusion qualification. |
| M18: receipt structure and outcome separation | Genuine retained V2 projection plus exact original byte capture; five-file/four-member/eighteen-cell checks; missing/empty/invalid/replaced receipts; current path mismatch with unknown movement history; writer/command outcomes stay unknown when unobserved. | Independently observe any future real writer's creation, ownership, final visibility, cleanup, return, command exit and delivery. Structure cannot supply these facts or power-loss durability. No real Player coverage is gained. |
| M19: bounded host tooling and target observations | `HostMetadataDoubles` tests target/tool errors and identity changes. `BoundedDisposableSubprocesses` uses actual inert child processes for streams, environment, timeout, kill/reap and closed-pipe deadlines. The whole collector uses genuine host-reader code with explicit Mac/tool metadata doubles. | Actual macOS arm64, machine/boot UUIDs, installed Unity bytes/hash, evidence-volume space, Xcode/license, SDK/clang and tool/runtime provenance. Unity version execution, IL2CPP build and Player remain NotRun. |
| M20: five refs, interval and mutation routes | Exact five tuple bindings, distinct runner/approval refs, ordinary/privileged/recovery route claims, loss/interval gaps, and real private file-Git move-and-restore. `test_11_actual_move_and_restore_is_not_continuous_ref_qualification` rejects promotion of equal endpoints. | Qualified production HTTPS for all five refs and continuous control over ordinary/admin/recovery/restoration paths; live reads and authoritative intervals at use. File transport and endpoint agreement cannot supply that qualification. |
| Retained M06–M09: executable/import/configuration closure and publication | Fresh I2/S4/I3/retained CI records accepted helper/closure/configuration integration and fixture H/E/A/C/I regeneration on the unchanged V4 graph. Source-tree and 84-input proofs establish no I4 graph insertion. | A future V4 dependency on any I4 module would require new closure/configuration review and affected integration evidence. Recorded fixture publication is not actual H/E/A/Q publication. |
| Retained M10–M14: authority and dry writer integration | Fresh I3 105-method CI includes accepted claim/withdrawal/dispatch/restart/one-use and actual retained dry writer/inspector integration on T. Inspect original fixture and transition evidence rather than an inherited prior-run pass. | Real production identity, durable authority/custody/recovery mechanism and separately authorized one-use operation remain unqualified. These fixture transitions grant no current claim, dispatch or write authority. |

## 4. Acyclic correction and pure-assessment limits

The pre-review request contains exactly `schemaVersion`, `kind`, `scope`, `identities`, `locations`, `candidateBasename`, `target`. It carries no future subject, review or decision pin. A collector observation binds the request. The later `R03D5BQualificationAssessmentBasisV1` binds request and observation, late qualification expectations and all obligation/binding inputs; claims bind that basis. Four original byte arrays and four expected Git blob pins are verified before any parse. The complete six-original fixture chain constructs request → observation → fixture review → fixture subject → basis → claims with actual hashes, eliminating the pre-collection future-reference cycle.

`test_pre_review_collection_request_needs_no_review_or_decision_reference`, `test_collection_request_rejects_late_review_and_decision_inputs`, `test_assessment_basis_is_required_and_pins_exact_prior_collection` and `test_actual_original_hash_chain_has_no_future_reference_in_collection` cover the pure contract. Collector regressions enforce the seven-field request, mandatory four-original CLI and all-before-parse pin checks.

The strongest accepted pure output remains `ConsistentDeclaredBindings_Unqualified`, with `assessmentScope=DeclaredBindingsOnly_CollectorStagePayloadsOpaque`, `suppliedStagePayloadsValidated=false` and `suppliedObservationStageStatus=ClaimsOnly`. All supplied status words are declarations. The pure API checks selected typed namespace and reference joins but leaves opaque host/AP5/helper stage semantics to the actual collector. It does not load or semantically revalidate referenced subject, review, operation, E/C/I/Q or control-record originals. A coherently repinned changed request/observation/basis/claims set does not prove an older review covers the new tuple, and the later assessment was not an upstream original covered by the earlier review.

`originAuthenticated`, actor-origin and pin-origin authentication, `trustedTimeAvailable`, `continuousCustodyQualified`, `productionHTTPSQualified` and `productionQualification` remain false. Reference lists are inventories, not fulfilled production duties. Held/Lost/Unknown and observed-loss checks compare supplied claims; they do not acquire a lease or authenticate a custodian.

## 5. Fixture substitutions and technical limits

Host-positive cases explicitly substitute platform/tool metadata and target identities; actual disposable subprocess cases exercise only the bounded capture mechanism. The observation fixtures use disposable file Git remotes, private installed helper copies and a named historical original-S substitution. Receipt products come from genuine retained V2 code with explicit fixture host/approval inputs; that receipt's retained tuple is not joined to the disposable AP5 tuple. The separate whole-collector fixture combines genuine source/history/location/AP5 and host-reader paths with named private file-transport and platform/tool doubles. No file-transport success is labeled production HTTPS, and no synthetic actor/clock is authenticated.

The collector authenticates the fixed new leaf bytes before executing those captured bytes in private module slots; the observation leaf captures nine retained helpers/configuration originals and retained helpers enforce their own pins. This assumes a trusted serial Python process, interpreter/standard library, installed tools and OS. Import-state restoration is not a sandbox. Cooperative filesystem read deadlines cannot bound an indefinitely blocked OS read. `ioreg` evidence intentionally retains selected UUID plus stream counts/digests, not unrelated hardware identifiers; bounded complete/prefix stream identities are labeled separately. None of these point observations proves simultaneous or continuous custody.

## 6. Receipt semantics and preserved closed state

| Required receipt fact | Preserved meaning |
|---|---|
| Eight lifecycle policy names | `INCOMPLETE.json`, `ADMISSION.json`, `CELLS.json`, `POSTFLIGHT.json`, `MANIFEST.json`, `LOCAL_BATCH_STAGING.json`, `LOCAL_BATCH_RESULT.json`, `FAILURE.json`. |
| Five successful physical files | `ADMISSION.json`, `CELLS.json`, `POSTFLIGHT.json`, `MANIFEST.json`, `LOCAL_BATCH_RESULT.json`; no extra entry. |
| Four ordered unique manifest members | `ADMISSION.json`, `CELLS.json`, `POSTFLIGHT.json`, `LOCAL_BATCH_RESULT.json`; manifest excludes itself. |
| Eighteen cells | Exactly D5-C01 through D5-C18, all `NoCoverage`/`NotRun`, zero passed Player cells. |
| Current path observation | `declaredCandidateMatchesInspectionPath` and `inspectionPathDiffersFromDeclaredCandidate` report current comparison. `relocationHistory=Unknown` does not infer movement, copying or original creation history. |
| Unobserved outcomes | Creation/output count, ownership, visibility, cleanup, writer return, command exit and response delivery remain unknown without separate original observations. Collector no-write fields apply to the collector only. |
| Final unlink | Retained final incomplete-marker-unlink boundary remains unchanged; no product mutation, diagnostic, repair or retry follows its attempted final unlink. Visible completion is not power-loss durability. |

No reconciler path adopts, resumes, reseals, repairs, cleans up, republishes or dispatches a writer. Missing and empty paths remain distinct observations. Matching bytes after a prior operation do not restore a spent destination or produce a fresh authorization.

Keep `approvedEnvelopeGitBlob=null`, `independentlyReviewedExecutableAdmission=Pending`, `explicitUserLocalApproval=NotAuthorized`, `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`, `D5BLocalExecution=NotAuthorized`, `D5LocalValidation=NotAuthorized`, `R03Accepted=false`, `H2Passed=false` and `ReadyForHumanReviewGate=false`. `canClaim`, `canDispatch`, `canWrite`, `allowNativeBuild`, `allowPlayerLaunch`, `productionQualification` and `originAuthenticated` remain false. Eighteen real Player cells remain `NoCoverage`/`NotRun`.

## 7. Review provenance and next gate

[INTERNAL_REVIEW_EVIDENCE.md](INTERNAL_REVIEW_EVIDENCE.md) records Primary's five contract findings and corrections: opaque-stage semantic overclaim, missing origin/independent-principal joins, non-UTF-8 input acceptance, missing held/lost state, and circular pre-review references. It also records the receipt mismatch/history distinction, missing-versus-empty receipt behavior and final observation byte bound. This work earns no independent acceptance credit.

The earlier four-finding RED log does not have archived complete original source bytes and cannot support exact-source replay claims. The fifth finding's RED source/test pair and pins are archived. Final-source GREEN evidence and final AST rosters govern the released behavior. Archive identities and the distinction are documented with the raw evidence; no reviewer needs to rerun those cases.

The next gate is [INDEPENDENT_REVIEW_REQUEST.md](INDEPENDENT_REVIEW_REQUEST.md): source and recorded-evidence inspection only, permitting inert JSON/AST/hash/Git arithmetic. Expected disposition is `PassPostS4ReadOnlyQualificationToolingSourceOnly` or `ReturnRequired`, written to `INDEPENDENT_REVIEW.md` and `INDEPENDENT_EVIDENCE.json`, with Local-owned records updated by the independent reviewer. No project execution, new CI dispatch, physical Mac/Unity/controller/writer work or Primary implementation change is authorized by that review.

## 8. Complete new-method roster from source AST

The following names were extracted using standard-library AST from the exact four test files at T, without importing project code. Each heading names its file and test class. Methods are counted once per fully qualified file/class/name identity. The archive and inventory carry exact blobs and original outcomes.

### test_d5b_qualification_evidence_v1.py

**QualificationEvidenceTests — 48 methods**

```text
test_all_positive_supplied_claims_stay_unqualified_and_emit_originals
test_authenticates_every_original_before_any_parse
test_pin_mismatch_each_original
test_duplicate_json_and_nonfinite_values_reject
test_depth_node_and_original_size_bounds
test_exact_types_missing_and_extra_request_fields
test_five_exact_ordered_identities_and_full_refs
test_runner_and_approval_refs_are_distinct
test_lexical_paths_and_candidate_grammar
test_subject_review_operation_and_interval_mismatch
test_each_origin_principal_channel_and_record
test_start_inclusive_end_exclusive_and_future_issue
test_unavailable_regressing_wrong_machine_or_boot_clock
test_unavailable_time_is_not_zero_or_false
test_self_nominated_key_or_provider_callback_has_no_schema_slot
test_unsigned_claims_and_valid_pins_do_not_authenticate_actors
test_custodian_cannot_nominate_controller_as_independent_principal
test_every_ref_commit_tree_repository_and_ref_is_bound
test_each_ref_requires_all_mutation_paths_and_publisher
test_each_ref_requires_interval_record_and_no_known_move_restore
test_matching_endpoint_or_detection_only_refs_cannot_qualify
test_namespace_parent_ancestor_basename_and_target_bindings
test_namespace_excludes_both_replacement_windows
test_detection_only_custody_and_process_loss_are_insufficient
test_namespace_interval_and_volume_profile_evidence
test_controller_approval_publication_restore_and_destination_policy
test_every_requirement_has_owner_input_and_verification_stage
test_each_missing_or_false_obligation_and_binding_rejects
test_each_absent_or_mismatched_obligation_and_binding_is_insufficient
test_all_required_combination_and_eight_non_substitutes_preserved
test_each_non_substitute_cannot_supply_extra_authority
test_changed_request_invalidates_observation_and_claims
test_prebuilt_positive_observation_cannot_grant_authority
test_incomplete_observation_stays_incomplete_and_not_fresh
test_no_report_or_input_mutation_and_all_eighteen_cells_no_coverage
test_non_utf8_original_is_rejected_even_with_matching_pin
test_custodian_is_independent_of_decision_and_review_principals
test_missing_review_origin_is_rejected
test_missing_namespace_held_state_is_rejected
test_assessor_does_not_validate_opaque_collector_stage_payloads
test_review_original_operation_and_observation_bindings
test_lost_unknown_or_interrupted_namespace_and_ref_custody
test_reviewer_is_independent_of_decision_principal
test_pre_review_collection_request_needs_no_review_or_decision_reference
test_collection_request_rejects_late_review_and_decision_inputs
test_assessment_basis_is_required_and_pins_exact_prior_collection
test_late_basis_types_and_each_obligation_binding_input
test_actual_original_hash_chain_has_no_future_reference_in_collection
```


### test_d5b_qualification_host_v1.py

**HostMetadataDoubles — 21 methods**

```text
test_host_doubles_match_exact_target_keep_closed_scope_and_originals
test_public_signature_has_no_runner_transport_or_authority_override
test_exact_target_fields_types_uuid_and_hash_reject_before_host_reads
test_actual_wrong_os_or_architecture_refuses_without_metadata_launch
test_wrong_unity_hash_retains_observation_and_detached_rejection
test_unity_symlink_hardlink_nonexecutable_and_empty_file_reject
test_noncanonical_parent_and_unity_ancestor_alias_reject
test_unity_change_during_metadata_keeps_earlier_genuine_file_observation
test_replaced_evidence_parent_does_not_reuse_matching_path
test_free_space_boundary_and_late_drop_are_checked_separately
test_each_missing_fixed_tool_reports_attempt_without_fallback
test_each_failed_metadata_command_preserves_exact_stdout_stderr_and_exit
test_malformed_xcode_version_does_not_claim_toolchain_version
test_sdk_symlink_resolves_but_missing_file_relative_and_multiple_paths_reject
test_clang_symlink_resolves_but_missing_nonexecutable_and_directory_reject
test_machine_uuid_wrong_case_malformed_missing_or_duplicate_refuses
test_boot_uuid_wrong_malformed_or_multiline_refuses
test_reboot_between_metadata_samples_keeps_original_boot_observation
test_metadata_tool_replacement_is_not_hidden_by_matching_output
test_timeout_double_retains_partial_stream_without_metadata_success
test_oversize_double_labels_prefix_digest_and_keeps_closed_result
```

**BoundedDisposableSubprocesses — 6 methods**

```text
test_real_child_preserves_exact_bounded_stdout_stderr_and_exit
test_real_child_receives_fixed_environment_cwd_and_closed_stdin
test_real_nonterminating_child_is_timed_out_killed_and_reaped
test_real_closed_pipes_do_not_bypass_process_wait_deadline
test_real_stdout_and_stderr_oversize_are_bounded_and_reaped
test_private_capture_invalid_limits_refuse_before_popen
```


### test_d5b_qualification_observations_v1.py

**QualificationObservationTests — 15 methods**

```text
test_01_real_five_identities_locations_and_receipt_archive
test_02_request_rejects_extra_modes_callbacks_and_row_drift
test_03_history_ancestry_aliases_and_runner_overlap_reject
test_04_candidate_directory_file_and_broken_symlink_are_collisions
test_05_symlinked_parent_and_history_reject_without_following
test_06_original_s_pin_dirty_bytes_and_ambient_git_are_not_promoted
test_07_each_transitive_pin_rejects_before_helper_execution
test_08_helper_hardlinks_and_symlinks_reject_and_import_state_restores
test_09_request_tree_mismatch_preserves_completed_ap5_observations
test_10_remote_ref_failure_preserves_prior_stage_results
test_11_actual_move_and_restore_is_not_continuous_ref_qualification
test_12_parent_rename_and_replacement_changes_sample_without_exclusion
test_13_relocated_valid_receipt_retains_unknown_creation_and_command
test_14_invalid_receipt_roster_manifest_cells_and_link_types_reject
test_15_identical_byte_replacement_after_projection_rejects_capture
```


### test_d5b_readonly_qualification_v1.py

**CollectorProjectionDoubles — 21 methods**

```text
test_fixed_stage_order_complete_joins_detachment_and_closed_archive
test_bad_original_pin_or_request_schema_performs_zero_probes
test_collect_uses_exact_seven_pre_review_inputs_and_refuses_late_bindings
test_four_original_assessment_requires_basis_request_observation_and_claim_pin_joins
test_all_four_original_pins_authenticate_before_malformed_request_parse
test_observation_over_assessor_bound_is_rejected_without_truncating_leaf_reports
test_each_failed_leaf_stops_later_probes_and_preserves_previous_reports
test_after_namespace_change_preserves_before_and_failed_returned_original
test_protected_location_and_original_s_changes_between_outer_samples_reject
test_host_parent_target_and_observed_identity_mismatches_reject
test_each_five_identity_commit_tree_ref_or_root_mismatch_rejects
test_ap5_remote_transport_and_outer_location_mismatches_reject
test_positive_strings_empty_or_malformed_stage_payloads_cannot_collect
test_positive_authority_fields_in_nested_host_or_ap5_report_refuse
test_public_collect_does_not_accept_callback_transport_or_report_argument
test_receipt_structure_or_relocation_cannot_establish_writer_return_or_delivery
test_receipt_failure_projection_is_preserved_without_adoption
test_false_writer_completion_in_receipt_projection_is_rejected
test_cli_collect_validates_arguments_preserves_inputs_and_returns_scope_exit
test_cli_assess_uses_genuine_pure_parser_without_probes_and_scope_exit
test_cli_unknown_args_and_stdout_failure_do_not_probe_or_retry
```

**InstalledCaptureAndCLI — 9 methods**

```text
test_actual_leaf_catalog_authenticates_and_restores_aliases_and_import_paths
test_last_leaf_pin_mismatch_executes_no_leaf_or_request_parser
test_capture_passes_authenticated_bytes_without_rereading_leaf_paths
test_import_exception_or_path_mutation_restores_original_state
test_original_reader_rejects_symlink_hardlink_empty_and_oversize_files
test_real_cli_bad_pin_and_missing_isolation_refuse_without_host_or_remote_probe
test_genuine_retained_v2_empty_receipt_keeps_failed_projection_unknown
test_missing_receipt_rejects_before_projection_with_unknown_outer_outcomes
test_retained_v4_runtime_bytes_graph_and_closed_literal_are_preserved
```

**ActualCollectorComposition — 1 methods**

```text
test_whole_collect_real_locations_ap5_file_refs_and_genuine_host_reader
```

