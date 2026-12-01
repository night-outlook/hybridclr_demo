# D5-B successor S1 verification status

Date: 2026-11-30 (America/Los_Angeles)  
Owner: Primary Implementation  
Result: **Primary observed S1 semantic checks passed at the exact source below. Independent S1 source acceptance: Pending.**

This is the stage-specific execution mapping required by the [accepted plan][PLAN] and [S1 design](DESIGN.md). It leaves the original [63-row planning matrix][MATRIX] unchanged, including its historical `Planned_NotRun` labels. A passing S1 semantic portion does not complete a row's later physical, consumer, publication or composition boundary. No independent verdict is supplied here.

## 1. Exact source and executed evidence

| Identity | Value |
|---|---|
| Tested source T | `95bfc35af48637d305fe891824efcc2b23b201dd` |
| T tree | `52a13ec63b5268d292c36bce8bd875d0de151645` |
| Sole parent / S1 entry | `772ecc1a1d8be421286b4c713be37bae3638ff5e` |
| Immutable accepted preservation baseline | `2c83dc916c5ef68a9f791b1fe612330a068f400f` |
| V2 compiler blob | `8d19e67aaff8896cd98af4e5102fc2c265b83fd0` |
| V2 adapter blob | `109b79368e6a4924e1f2c4bd70e8e35112c0b2eb` |
| V2 test blob | `add5793ff9dff95a0a7525425e0097ccea2f910e` |

The [T source delta][DELTA] contains five new paths: the V2 compiler, adapter and test under `Tools/AssemblyShadow/R03IR/D5Local/`, the separate `.github/workflows/r03-b2-d5b-successor-source-host.yml`, and this packet's `DESIGN.md`. This verification record belongs to the later evidence child; it is not part of T. The retained workflow and accepted artifacts are preserved. Complete identities, preservation receipts and the full V1/V2 method inventories are recorded in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json).

| Execution | Actual methods | Observed result and scope |
|---|---:|---|
| Final Primary source-host V2 suite, Python 3.12.14 | 51 | Exit 0; Passed. Connector-derived exact blob snapshots on Linux, not a Mac checkout. |
| Final Primary source-host retained V1 semantic suite, Python 3.12.14 | 39 | Exit 0; Passed. Retained semantic regressions only. |
| Successor CI run `46569934289`, job `142378269713`, attempt 1, Python 3.11.18 | 51 V2 + 39 V1 = 90 | Completed/success at exact T; all 10 returned steps succeeded. Source identities and method inventories match the final host evidence. |

The actual host interpreter was `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3`; each script was invoked with `-I -S -B` and `-v`. The [new workflow at T][WORKFLOW] ran the same real scripts with those flags, under its `_demo` checkout, checked HEAD against the event SHA, printed source/tree and blob identities, matched verbose methods and `Ran`/`OK` results to source definitions, and checked that the checkout stayed clean. The source host likewise recorded unchanged subject bytes after its runs.

Evidence: [HOST_TESTS.log](HOST_TESTS.log), [CI_SUCCESSOR.log](CI_SUCCESSOR.log), [completed CI job][CIJOB] and [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json). The combined host-log SHA-256 is `83330883b22c4b1687cc3be7fe7675bf0439ccc26408878182d7a1ae5c39c3dd`; the successor CI raw-log SHA-256 is `ee5b9efeaa4b4870f818a5e6d1bc4f73fd4b5ccb3fb654585a352dc3837dbe1d`.

**51 is the number of new V2 unittest methods; 39 is the number of retained V1 methods.** Their separate host and CI executions do not create 180 distinct methods. The original 63 matrix rows, mutation subtests, 18 cell IDs and 10 CI steps are different inventories. Broader retained-workflow evidence is reported separately, when verified, and contributes no S1 successor case coverage in this document.

## 2. S1 portions mapped to exact executed methods

`M01`–`M51` identify the exact V2 method inventory in section 5. Each listed method passed in the final host run and the completed successor CI job. These labels are document references, not new test methods or matrix rows. Multiple methods can support one row, and one method can support several rows.

| Original row | Primary S1 observation and executed methods | Remaining boundary / acceptance |
|---|---|---|
| **SC-01** | Semantic pass: exact eight ordered lifecycle records, five finals and four non-manifest members; normalized output remains non-authorizing. M02, M06, M07, M08. | Independent S1 acceptance Pending. No physical roster was inspected. |
| **SC-02** | Semantic pass: `FAILURE.json` is an optional, possibly incomplete pre-unlink diagnostic; removing it, making it mandatory, or admitting it in success rejects after repinning. M07, M08, M10, M12. | Independent S1 acceptance Pending. Actual diagnostic faults are later writer work. |
| **SC-03** | Semantic pass: missing, duplicate, extra, reordered, path-bearing and incorrectly phased names/roles reject; final/manifest sets remain exact. M07, M08, M09, M18, M19, M40. | Independent S1 acceptance Pending. No writer invocation or physical write-name observation. |
| **SC-06** | Compiler portion passed: exactly `D5-C01`–`D5-C18`, ordered `NoCoverage`/`NotRun`, zero passed; promoted counts, results or build/Player claims reject. M04, M21, M22, M23. | Actual `CELLS.json` projection is S2 NotRun; full row incomplete; independent S1 acceptance Pending. |
| **SC-08** | Compiler portion passed: exact pins/bytes, finite strict JSON, complete keys/types, bounded parsing and version rejection, including genuine V1 semantic APIs rejecting V2 inputs. M01, M18, M19, M24–M36, M41, M42, M48. | The reverse **physical** amendment remains S2 NotRun: the unchanged V1 inspector must reject actual V2 writer products. Semantic API rejection does not discharge it. Independent S1 acceptance Pending. |
| **SC-09** | Compiler portion passed: visible-only publication and independent inspection/command requirements cannot be replaced by claims of durability, locking, no-replace publication or an expected hash as observation. M11, M12, M13. | Consumer observations are S2 NotRun; full row incomplete; independent S1 acceptance Pending. |
| **PI-10** | Semantic portion passed: exact `AllRequired` requirements, bindings and non-substitutes remain mandatory; removal, reordering, duplication, weakened combination or unsupported satisfaction/authority fields reject. M02, M16, M17. | Composition validation remains NotRun. Executable E/Q and production Q/revocation validation remain deferred beyond S4. Independent S1 acceptance Pending. |
| **PI-11** | Semantic portion passed: future namespace/physical-custody requirements remain mandatory and unfulfilled; qualified namespace custody cannot be dropped from publication policy. M02, M11, M16, M17. | Composition validation remains NotRun; actual custody qualification/validator remains deferred. Independent S1 acceptance Pending. |
| **PI-12** | Compiler portion passed: fixed legacy bytes, unresolved source template, nine-field/77-leaf reconstruction and closed nontransferable authority are retained. M05, M15, M26, M27, M41, M42. | Successor closure binding remains S3 NotRun; full row incomplete; independent S1 acceptance Pending. |
| **RA-01** | Compiler-report portion passed: current authority and actual-consumption/output/physical/command/acceptance facts stay closed, distinct from hypothetical claims; reports and partial progress are detached and truthful. M02, M03, M04, M21, M37, M38, M39, M40. | Composition checks remain NotRun; independent S1 acceptance Pending. |
| **RA-02** | S1 version-separation evidence: genuine pinned V1 observations keep their V1 identity and no-consumption/no-authority facts, while V2 observations have a new kind. M02, M41, M42. The five-addition source delta separately preserves the accepted AP8 documents; preservation is not inferred from these methods. | The row's future publication/composition validator using immutable accepted report bytes remains NotRun. No retrospective upgrade of AP8 acceptance; independent S1 acceptance Pending. |
| **RA-12** | Compiler portion passed: validity, hypothetical intent/outcome, approval-looking fields, source-only/historical substitutes and semantic conformance do not supply authority. M02, M03, M04, M14, M15, M16, M17, M20, M21. | Successor production-gate/consumer/composition checks remain NotRun; independent S1 acceptance Pending. |

These are twelve original row IDs with S1 evidence or a stated S1 portion. SC-01/02/03 have the compiler assertions assigned to S1 executed; mixed-stage rows remain incomplete. No count in this table is an independent acceptance total.

## 3. Every other original row remains future work

The following explicit groups account for the remaining original IDs. Together with section 2 they preserve all **9 SC + 10 AC + 20 WL + 12 PI + 12 RA = 63** unique rows, without editing the original matrix.

| Original IDs | Count | Current status and unperformed genuine boundary |
|---|---:|---|
| SC-04, SC-05, SC-07 | 3 | **NotRun:** S2 actual five-file structure, byte-bound four-member ledger and explicit completion projection. Semantic roster/veto tests do not inspect a product directory. |
| AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10 | 10 | **NotRun:** real writer `read_bound_plan`, operation derivation, writer revalidation, callable/closure binding, physical outcomes and actual configuration/composition integration. No AC implementation evidence is claimed from direct compiler calls. |
| WL-01, WL-02, WL-03, WL-04, WL-05, WL-06, WL-07, WL-08, WL-09, WL-10, WL-11, WL-12, WL-13, WL-14, WL-15, WL-16, WL-17, WL-18, WL-19, WL-20 | 20 | **NotRun:** every genuine V2 writer/physical lifecycle, creation, receipt, diagnostic, rename/fsync/unlink, cleanup and retry boundary. CLI fixture files are inputs created by the test harness, not writer products. |
| PI-01, PI-02, PI-03, PI-04, PI-05 | 5 | **NotRun:** new publication/closure/import validators, distinct writer entry and closed E/two-path fixture transformation. S1 source preservation receipts do not execute the future PI-01 validator. |
| PI-06, PI-07, PI-08, PI-09 | 4 | **NotRun:** successor tuple/identity/composition binding, positive and negative unchanged-AP5 compatibility, and the final consumer/composition closure. |
| RA-03 | 1 | **NotRun:** genuine physical outcome projection. M13 tests immutable uncertainty requirements only; it does not observe the writer states named by this row. |
| RA-04, RA-05, RA-06, RA-07, RA-08 | 5 | **NotRun:** completed/partial/denied writer command and stdout/stderr/return delivery boundaries. M51 is a read-only compiler-CLI stdout fault test and does not discharge any of these writer rows. |
| RA-09, RA-10, RA-11 | 3 | **NotRun:** physical structure/authority composition, recovered crash-state inspection and the future evidence-schema/report validator. Preserving scope in this document is not execution of that validator. |

**P-N01 remains unfulfilled S4 work.** The new composer must reject malformed or non-finite values anywhere in original C/I, including an unshared closure subtree, before either AP5 or configuration observer begins, with closed serializable rejection and truthful partial progress. S1 parser tests and retained AP6 evidence do not establish that behavior in a future module.

The SC-08 reverse physical-version amendment and WL-01's explicit private synthetic approval-double amendment remain applicable to their later fixtures. S1 neither constructs those writer fixtures nor implements an executable E/Q protocol.

## 4. Additional required S1 checks and fixture scope

| S1 requirement | Exact executed methods / observed boundary |
|---|---|
| Immutable original inputs, exact pins and representation binding | M01, M24–M29. All public APIs receive original bytes; changed formatting requires its own pin and claim binding. |
| All pins before any parser entry | M24 and **M25**. M25 wraps `_parse` with a recording function that forwards to the genuine parser, observes positive-control original-byte calls, and observes zero parser entries when any input pin fails, including a bad last claim pin after a malformed but correctly pinned adapter. It does not substitute a successful parser result. |
| Resource guard before the real JSON decoder | M30–M36. **M36** forwards to the genuine `json.loads`: depth 32 / 4,096-node boundary inputs reach it, while depth 33 / 4,097-node inputs do not. Inclusive fixtures can still reject later for incompatible semantics. |
| Truthful completed prefixes and detached observations | M37, M38, M39. A semantic claim rejection retains completed plan checks/digest; earlier pin or parse failures retain only their actual frontier. Mutating a returned nested report does not change a later report read. |
| Pure core | M40. Actual public API success and rejection run under a Python audit guard; forbidden I/O/process/network/import activity remains absent, and module/path inventories stay unchanged. This is bounded source-test evidence, not interpreter attestation or a sandbox. |
| Explicit, isolated, read-only CLI | M43–M50. Actual CLI/API behavior uses disposable input fixtures, isolated Python, explicit paths/pin pairs and constrained input reads; no approval/write mode or ambient candidate import is accepted. |
| Compiler-CLI response faults only | M51. A synthetic stdout object faults write or flush while the real read-only CLI runs; it returns nonzero and leaves fixture inputs unchanged. No writer is invoked, no writer product is sealed, and stderr/partial-writer/production-denial behavior is not tested. |
| One-use scope and operation restrictions | M14, M20. Repinned operation/intent effects, counts, scope and retry changes reject semantically; no future writer enforcement is inferred. |

Most semantic fixtures are immutable original or correctly repinned mutated JSON bytes with independently specified expected rules. The core, semantic APIs, parsers and tested read-only CLI remain genuine. Forwarding instrumentation and the narrow stdout fault are identified above; no host qualification, user approval, Q, production custody or successful-writer double supplies evidence in this S1 suite.

## 5. Exact new method inventory

All 51 entries below belong to class `D5BPlanAuthorityContractV2` in [`Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract_v2.py` at T][V2TEST]. The complete exact unittest identity is `D5BPlanAuthorityContractV2.` followed by the listed method. M-label order follows source declaration order; host/CI output inventories are sorted independently and contain the same method identities.

| Reference | Method |
|---|---|
| M01 | `test_public_apis_accept_only_original_bytes_and_explicit_pins` |
| M02 | `test_committed_contract_reports_only_completed_semantics_and_closed_facts` |
| M03 | `test_valid_intent_retains_hypothetical_scope_and_closed_authority` |
| M04 | `test_valid_outcome_has_eighteen_unperformed_cells_without_current_output` |
| M05 | `test_normalized_partition_losslessly_preserves_nine_fields_and_77_typed_leaves` |
| M06 | `test_lifecycle_has_exact_eight_roles_five_final_files_and_four_ledger_members` |
| M07 | `test_repinning_cannot_change_lifecycle_names_cardinality_order_roles_or_phases` |
| M08 | `test_success_and_manifest_rosters_reject_marker_staging_self_and_order_changes` |
| M09 | `test_success_vetoes_require_presence_regardless_of_marker_contents` |
| M10 | `test_failure_diagnostic_is_optional_partial_and_cannot_prove_no_output_or_success` |
| M11 | `test_visible_publication_cannot_claim_durability_locks_or_expected_hash_as_observation` |
| M12 | `test_final_unlink_attempt_forbids_any_later_mutation_diagnostic_repair_or_retry` |
| M13 | `test_uncertainty_rules_preserve_independent_creation_ownership_publication_path_and_response` |
| M14 | `test_repinning_cannot_expand_operation_effects_scope_count_or_retry` |
| M15 | `test_legacy_identity_disposition_and_closed_authority_cannot_be_reinterpreted` |
| M16 | `test_all_future_requirements_bindings_and_non_substitutes_are_fixed_and_mandatory` |
| M17 | `test_approval_looking_data_never_opens_current_authority` |
| M18 | `test_every_nested_object_rejects_missing_and_extra_keys_after_repinning` |
| M19 | `test_exact_scalar_types_reject_bool_integer_float_and_null_coercions` |
| M20 | `test_intent_effects_and_one_use_scope_cannot_be_expanded` |
| M21 | `test_outcome_cannot_promote_runtime_coverage_or_project_acceptance` |
| M22 | `test_each_of_eighteen_cells_preserves_identity_no_coverage_and_not_run` |
| M23 | `test_cells_require_exact_cardinality_order_and_unique_ids` |
| M24 | `test_all_input_pins_finish_before_any_parse_even_if_an_earlier_input_is_malformed` |
| M25 | `test_observed_genuine_parser_entry_occurs_only_after_every_input_pin_passes` |
| M26 | `test_external_pins_are_exact_lowercase_sha1_strings` |
| M27 | `test_core_rejects_mutable_coerced_and_subclassed_inputs` |
| M28 | `test_equivalent_json_formatting_requires_matching_original_byte_pins` |
| M29 | `test_claims_bind_exact_adapter_bytes_even_when_semantics_are_equal` |
| M30 | `test_strict_json_rejects_duplicate_keys_nonfinite_numbers_and_invalid_unicode` |
| M31 | `test_strict_json_requires_one_object_without_bom_comments_or_trailing_material` |
| M32 | `test_byte_bound_is_inclusive_and_applies_before_any_parse` |
| M33 | `test_json_depth_bound_is_inclusive_and_rejects_excess_before_semantics` |
| M34 | `test_json_node_bound_counts_containers_keys_and_values_with_inclusive_limit` |
| M35 | `test_json_shape_bounds_ignore_escaped_quotes_brackets_and_literals_inside_strings` |
| M36 | `test_observed_genuine_json_decoder_never_receives_over_depth_or_over_node_input` |
| M37 | `test_partial_progress_preserves_exact_pin_parse_and_semantic_frontiers` |
| M38 | `test_success_observations_are_frozen_and_deeply_detached` |
| M39 | `test_rejection_reports_are_deeply_detached_after_completed_plan_semantics` |
| M40 | `test_actual_core_performs_no_file_process_network_or_import_activity` |
| M41 | `test_v2_rejects_v1_semantics_even_when_v1_headers_are_relabelled_and_repinned` |
| M42 | `test_unchanged_pinned_v1_core_rejects_v2_adapters_claims_and_relabelled_semantics` |
| M43 | `test_read_only_cli_all_three_apis_match_core_and_preserve_every_input` |
| M44 | `test_cli_uses_only_explicit_inputs_and_does_not_import_ambient_candidates` |
| M45 | `test_cli_requires_isolation_flags_before_attempting_any_input_read` |
| M46 | `test_cli_has_no_implicit_paths_approval_write_mode_or_abbreviated_option` |
| M47 | `test_cli_claims_are_mutually_exclusive_and_require_exact_pin_pairs` |
| M48 | `test_cli_finishes_every_input_pin_before_any_json_interpretation` |
| M49 | `test_cli_rejects_missing_relative_directory_and_noncanonical_input_paths` |
| M50 | `test_cli_requires_bounded_nofollow_single_link_nonexecutable_regular_inputs` |
| M51 | `test_read_only_cli_stdout_write_and_flush_failures_return_nonzero_without_file_changes` |

The 39 retained methods belong to `D5BPlanAuthorityContractFocused` in the [unchanged V1 semantic test file at T][V1TEST], blob `1acdbac75f19969e1c112aefd5ee2d5263601d50`. Their full identities are retained in [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) and the two execution logs. They are fresh retained-regression executions at T, not new V2 methods, writer qualification, or a transfer of historical acceptance.

## 6. Closed handoff

Independent S1 source review remains **Pending**. The handoff requests that review and stops before S2. Production approval literals remain `None`; `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; D5BLocalExecution and D5LocalValidation remain NotAuthorized. Current Local/native/Unity/Player work remains NotRun, all eighteen real Player cells remain NoCoverage, and R03Accepted/H2Passed/ReadyForHumanReviewGate remain false. No source-host/CI result in this record establishes production Q, physical namespace/custody, actual successor consumption, complete closure, or Local permission.

[PLAN]: ../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md
[MATRIX]: ../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md
[DELTA]: https://github.com/night-outlook/hybridclr_demo/compare/772ecc1a1d8be421286b4c713be37bae3638ff5e...95bfc35af48637d305fe891824efcc2b23b201dd
[CIJOB]: https://github.com/night-outlook/hybridclr_demo/actions/runs/46569934289/job/142378269713
[V2TEST]: https://github.com/night-outlook/hybridclr_demo/blob/95bfc35af48637d305fe891824efcc2b23b201dd/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract_v2.py
[V1TEST]: https://github.com/night-outlook/hybridclr_demo/blob/95bfc35af48637d305fe891824efcc2b23b201dd/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_plan_authority_contract.py
[WORKFLOW]: https://github.com/night-outlook/hybridclr_demo/blob/95bfc35af48637d305fe891824efcc2b23b201dd/.github/workflows/r03-b2-d5b-successor-source-host.yml
