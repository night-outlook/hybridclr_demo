# D5-B AP6 Independent Source Review

Date: 2026-11-29 (America/Los_Angeles)

**Verdict: ReturnRequired**

**Blocking finding: D5B-AP6-IR-01 — early closure parsing does not reject every non-finite numeric conversion before observation stages.**

**Exact implementation reviewed: hybridclr_demo@c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb.**  
**Primary documentation/evidence packet reviewed: hybridclr_demo@519caa454f133f2461200d09f877c82532731c34.**  
**Reviewer role: independent source reviewer, separate from Primary Implementation and Local Validation.**

Companion: [independent machine evidence, complete method inventories, source receipts and raw-log identities](D5B_IDENTITY_CONFIGURATION_AP6_INDEPENDENT_EVIDENCE_2026-11-29.json).

## 1. Decision, impact and review scope

AP6 requires one correction to meet its declared early parsing contract. Its relation gate rejects the nonstandard NaN/Infinity tokens through an accepted helper, but leaves ordinary numeric tokens on Python's default floating conversion path. A value that becomes non-finite in a closure-only field is not checked by the shared projection and can allow AP5 observation before AP4/AP2 rejects the complete closure.

**Severity: low operational impact; blocking the exact AP6 source contract.** This finding does not establish successful malformed composition, candidate initialization, configuration consumption, Local admission, or execution authority. Later AP4/AP2 schema checking still rejects the affected closure before candidate initialization. AP6 retains closed authority and truthful completed AP5 progress. The defect is the earlier rejection boundary promised by the design and request.

The independent review found no separate material blocker in the helper identities, shared-field/fixed-sibling comparison, one-AP5/one-AP4 sequence, twelve-field runner comparison, complete location comparison, required CI integration, evidence association, or preservation. Those supporting checks do not waive the outstanding parsing requirement.

Review comprised exact-ref GitHub Connector retrieval, direct source/design/test inspection, independent composition and test-coverage analysis, inert AST/hash/log analysis, fresh Actions metadata/log retrieval, and independent preservation reconciliation. **No reviewed source, test, counterexample program, Local command, Unity/native/Player work, or Q operation was executed by this review.** The execution results below are independently checked retained host/CI evidence, not a new reviewer test-pass claim.

The prior accepted R5 and AP1–AP5 decisions remain in their original scopes. This return concerns AP6's new use of the inherited parser as a pre-observation gate. It does not repin or modify the accepted helper files, withdraw unrelated accepted decisions, or authorize a later milestone.

## 2. Exact source and publication identities

README and the closed WEB_TO_LOCAL checkpoint at M were read first. The review then read the [design](D5B_IDENTITY_CONFIGURATION_AP6_DESIGN_2026-11-27.md), [Primary report](D5B_IDENTITY_CONFIGURATION_AP6_PRIMARY_2026-11-27.md), [independent request](D5B_IDENTITY_CONFIGURATION_AP6_INDEPENDENT_REVIEW_REQUEST_2026-11-27.md), [Primary evidence](D5B_IDENTITY_CONFIGURATION_AP6_EVIDENCE_2026-11-27.json), new implementation/unit/integration/workflow files, accepted helpers and fixture construction, both raw logs, and the [accepted AP5 independent report](D5B_FIVE_IDENTITY_AP5_INDEPENDENT_REVIEW_2026-11-26.md). No missing project state was inferred from chat history.

| Role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| B: accepted AP5 publication | 943040c310808065751a26caf00c80e43d87f388 | 32a05b01e37954e3f9bcf878851384902c8ab68c | 02eb120f68d9ecee436c6269220d5d974a2bc769 |
| T: exact AP6 CI-tested source | c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb | a45681435483e4561917547f18f957e557002a9c | 943040c310808065751a26caf00c80e43d87f388 |
| M: Primary documentation/evidence packet | 519caa454f133f2461200d09f877c82532731c34 | ae1a681917e8b846aae070cede91c4e4e59acc98 | c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb |
| Independent publication | Git commit containing this report and companion evidence | Its containing Git tree | 519caa454f133f2461200d09f877c82532731c34 |

Fresh comparisons establish **one five-file source commit B→T** and **one eight-file documentation/evidence-only commit T→M**. The five source rows were independently read at T and M and are identical there. Their complete byte counts and hashes agree with the packet.

| Source increment | Exact Git blob | Bytes |
| --- | --- | ---: |
| [d5b_identity_configuration.py](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py) | 94f1e30a51c1165b54b0392801853bcb7b9e3557 | 18,633 |
| [test_d5b_identity_configuration.py](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py) | fdb81d073c9da09e7313568e32833102e09b7a8a | 32,373 |
| [integration_d5b_identity_configuration.py](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py) | 0119bb0bd4d471f456fd400a3f46abdf78d69810 | 11,500 |
| [r03-b2-d5b-local-admission-source-host.yml](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/.github/workflows/r03-b2-d5b-local-admission-source-host.yml) | 63ac6dcbe2881429ebf2177104c9ad4f15ef5f5e | 11,467 |
| [D5B_IDENTITY_CONFIGURATION_AP6_DESIGN_2026-11-27.md](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_DESIGN_2026-11-27.md) | 6de97f0da257cd7433eb550221137037e1b83513 | 25,710 |

The eight M paths are README, Plan/CURRENT_STATUS, Handoff/WEB_TO_LOCAL, the Primary report, independent request, Primary JSON, host log and CI log. All three canonical documents retain their complete accepted B suffix. The M additions are 5,190 bytes in README, 5,202 in CURRENT_STATUS and 9,300 in WEB_TO_LOCAL.

This review freshly establishes the packet's stated subsequent publication-readback facts: actual M and sole parent T, all eight document identities, the five source identities, preserved accepted files, protected Local records, and four feature heads. The packet itself properly marks that later readback as not self-attested. Neither M nor this independent publication is relabeled as the CI-tested source.

## 3. D5B-AP6-IR-01: early finite-value rejection gap

### Required behavior

The [design's proposal contract](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_DESIGN_2026-11-27.md#L30-L36) requires strict parsing of both byte-pinned proposals, rejection of non-finite values, and completion of the relation gate before either observation stage. Its [failure-timing clarification](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_DESIGN_2026-11-27.md#L111-L117) deliberately defers closure-specific schema/catalog/publication validation to AP4/AP2. The independent request likewise distinguishes early strict C parsing from the later complete closure validation.

That deferral permits an ordinary closure-specific schema defect to fail after AP5. It does not explicitly waive the separate finite-value parsing requirement. This review interprets “non-finite values” as the resulting parsed values, including overflow during numeric conversion, rather than only the nonstandard named constant tokens.

### Actual source path and static evidence

[AP6 _relation, lines 179–195](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L179-L195), calls AP1 strict_json_object for C, then validates I and compares exactly five shared fields. [AP1 strict_json_object, lines 88–110](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication.py#L88-L110), supplies a duplicate-key hook and parse_constant, but no parse_float override or complete finite-value check. The function's own stated contract includes non-finite-number rejection.

Python's [3.11 JSON documentation](https://docs.python.org/3.11/library/json.html#json.load) distinguishes ordinary JSON real-number conversion through float from parse_constant handling of NaN/Infinity tokens. The separately retrieved CPython v3.11.18 [float conversion implementation](https://github.com/python/cpython/blob/v3.11.18/Objects/floatobject.c) passes a null overflow exception to [PyOS_string_to_double](https://github.com/python/cpython/blob/v3.11.18/Python/pystrtod.c); that path permits an infinite floating result on overflow. These are primary-source semantics used in static reasoning, not attestation of the installed CI interpreter or a new application execution.

The bounded counterexample class is an otherwise matching, correctly byte-pinned pair where a numeric token in a **C-only field** converts beyond the finite host-float range. The five shared fields and valid I remain unchanged. A closure-only schemaVersion value is one such location. The exact payload and an executable reproduction are not part of this review; **the behavior is established by source/control-flow analysis, not a newly run case**.

| Source step | Consequence for this input class |
| --- | --- |
| AP6 lines 326–332: raw byte/pin checks | Correct external pins can pass; hashing does not establish numeric validity. |
| AP1 lines 102–104: strict_json_object | Named non-finite constants are rejected; the ordinary float-conversion route has no finite-result guard. |
| AP6 lines 184–192: complete I, shared fields, fixed siblings | A C-only value lies outside the five-field relation; valid shared values can pass. |
| AP6 lines 193–194: detached projection | allow_nan=False serializes the projection from I, not all of C; it does not check the C-only value. |
| AP6 lines 335–338: identity then configuration | AP5 may perform its complete checkout/ref observation before the closure is rejected. |
| AP4 lines 322–323; AP2 lines 511–523 | AP4 requests its fresh AP2 snapshot. AP2's complete expected-closure comparison rejects the wrong parsed field type before AP4 initializes candidate modules. |

The later rejection follows the actual [AP4 snapshot-before-initialization boundary](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_configuration.py#L310-L340) and [AP2 full closure comparison](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_closure.py#L505-L523). AP2 can also perform its ordinary preliminary location/checkout reads before that full comparison. The finding therefore concerns avoidable observation work before rejection; it does not imply that candidate initialization or the configuration consumers run on the malformed closure.

### Why current passing tests do not close it

AP6 [test_05](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L256-L268) covers duplicate schemaVersion keys in C/I, an array C root, an explicit NaN token in I, and invalid UTF-8 in I. It does not cover numeric conversion overflow in C-only fields. The retained AP1 non-finite cases cover named NaN/Infinity tokens, which take a different decoder path.

AP6 also has no dedicated C-only schema/catalog negative case that asserts completed AP5 progress followed by AP4's pre-initialization rejection. Existing generic child-failure and partial-consumer tests exercise other paths. That absence is a supporting coverage limitation, not a second standalone finding.

The strongest alternative interpretation is that an overflowing exponent remains legal JSON syntax and belongs entirely to deferred closure schema validation. The review considered that interpretation and rejected it for this gate: the declared contract separately requires finite parsed values before stages. Later schema rejection limits the impact but does not fulfill the stated timing.

### Required Primary correction and closure evidence

Primary must enforce finite parsed numeric values at AP6's early proposal/relation boundary, including C-only fields and nested values, before either public observer can be attempted. Preserve the original immutable bytes and pins forwarded to AP5/AP4 and preserve all seventeen accepted files and helper pins; this can be an AP6-owned correction.

Focused regression evidence should distinguish named non-finite constants, conversion-overflow results, and ordinary finite but schema-invalid C values. For values forbidden by the early parsing contract, assert no identity/configuration stage attempt and no observation capability use. For intentionally deferred finite schema defects, assert retained AP5 progress and rejection before candidate initialization. Retain the required real integration and existing baseline evidence against the corrected exact source.

No implementation correction was made by this reviewer. D5B-AP6-IR-01 remains **Open / ReturnRequired** pending a corrected source packet and independent adjudication.

## 4. Proposal, helper and process boundaries otherwise verified

The [public API](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L317-L346) has four exact inputs. It requires POSIX and checks the isolated, no-site and no-bytecode-write process settings expected from Python -I -S -B, lowercase forty-character pins, immutable bytes and a 1 MiB bound per proposal. Both pins are checked before helper loading or proposal interpretation. There is no public report, bundle, callback, transport, context, alternate policy or execution-mode parameter.

The CLI's [input reader](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L74-L112) uses canonical absolute parent paths, directory descriptors and no-follow reads. It requires bounded, non-executable, single-link regular files, and compares file fingerprints plus parent identities around the read. These checks observe installed/input bytes; they do not establish continuous installation custody.

Direct AP6 helper initialization authenticates captured bytes before compile/exec, uses private names, and removes owned registrations through finally. The relation parser also reaches authenticated AP2/AP1 bytes through AP5. The accepted chain is unchanged:

| Helper | Exact blob |
| --- | --- |
| AP5 five-identity observer | ab4e9cbf796d4ab91602a14a9294d3773e75879c |
| AP4 configuration observer | 5263742017950a28bd9750eeeaefe50df4f4fa49 |
| AP3 private initialization/context helper | 22ad93598131a59b2d5c46174a45187aede848a6 |
| AP2 closure/snapshot verifier | 2535bc14c31f1ff2d73fdb8c7be1d7dab605d990 |
| AP1 publication/parser helper | ecf36a7a51f1750c6e8425ee79e9ac8938102b54 |

Identity proposal I is fully validated by AP5. AP6's five-field relation covers sourcePins, sourceRef, runner, locations and authorization with exact scalar types and dictionary key sets. It includes all four source pins, all runner fields, workspace, runner root, evidence parent and all six historical roles. The three fixed AP1 sibling pins are then checked independently of mutual proposal equality. Equal unsupported sibling pins in C and I cannot pass.

The complete closure-specific schema and artifact/publication validation is intentionally later. This review does not recast the early projection as full C validation. After the finite-value correction, that existing division of responsibilities can remain.

The actual sys.path object/content and the three ambient candidate-module slots are checked on success and ordinary failure. These checks detect unexpected changes; they are not a general process-state repair facility. Helper cleanup covers owned registrations and selected tested outcomes, not termination, hostile trusted-process modification, or every possible resource failure. [Helper/process implementation](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L115-L177).

## 5. Sequence, observations and reporting

Exactly one accepted AP5 public call precedes exactly one accepted AP4 public call. Original proposal byte strings and pins are forwarded unchanged. An AP5 rejection prevents AP4. AP4 obtains its own fresh AP2 snapshot and same private AP3 context; AP6 does not substitute an earlier bundle. The actual captured consumers remain read_plan with its blob check enabled and checked_profile with its blob check enabled. [Sequence](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L333-L340); [AP4 consumers](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_configuration.py#L173-L214).

The comparison is explicitly **AP5AfterObservation_VersusAP2BeforeCandidateInitializationOnly**. AP4 freezes its AP2/AP3 observation before the consumers, then returns it afterward. AP6 compares that earlier frozen observation after AP4 returns. It does not check current checkout state after consumption, freeze remote refs, or perform a second AP5 call.

The [twelve runner fields](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L28-L32) are head, branch, origin, gitDir, commonDir, configSha256, indexFlagsSha256, indexStagesSha256, worktreeInventorySha256, worktreeFiles, worktreeEntries and worktreeBytes. AP6 projects every field from AP5's final runner observation and compares the complete expected AP2 dictionary. Missing fields, extra AP2 keys, changed values and Boolean/integer substitutions do not silently disappear into an intersection.

The second comparison covers the complete location map: thirteen recorded rows for runner root, workspace, evidence parent, six historical roles and four derived source roots, with path/device/inode values. AP5's additional runner fields, including its administrative roots, remain nested AP5 facts. AP4 does not newly recheck all fifteen AP5 administrative identities. [Comparison implementation](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L226-L245).

Reports distinguish attempted, normally returned and validated-completed stages. A child Rejected report is retained without pretending the call returned normally. Runner and location comparisons record separate attempts/completions. A late location failure can therefore retain completed AP5/AP4 and runner comparison while leaving the location comparison incomplete.

The possibility flags retain known child Boolean facts. If an attempted child fails without a usable report, AP6 conservatively records possible network or candidate-code capability rather than fabricating a successful child record. Nested AP5 and AP4 meanings remain separate: AP5 has network observation capability; AP4 can initialize candidate modules and invoke its captured configuration functions. Their entry-point/admission and authority fields stay closed.

The matched proposal projection and nested reports are detached JSON. Successful and rejected observations store serialized bytes and return fresh decoded values. The two internal Primary corrections—separate comparison progress and a detached matched projection—are present in T and are substantiated by source and focused assertions. Ordinary failures yield closed progress; argparse errors, BaseException, exhaustion, serialization failure and unavailable output are not promised unconditional JSON. [Reporting and result construction](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L198-L346).

## 6. Focused tests and actual coverage

The unit suite has **twenty methods**. Its fixture deliberately doubles AP5: the simulated identity report takes real AP2 runner/location observations, while normal configuration paths call the unchanged real AP4 public API. These positives exercise real AP2 snapshots, private AP3 initialization and AP4 consumers, but are not five-real-checkout/ref integration positives.

The exact unit method/coverage inventory follows. The companion JSON retains the assertion sites, helper assertions and source hashes; method counts are not assertion counts or exhaustive state-space coverage.

| Unit | Exact method | Actual scope and limits |
| --- | --- | --- |
| 01 | [test_01_public_api_is_four_exact_inputs_and_has_no_execution_mode](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L199-L203) | Public signature has exactly closure_raw, expected_closure_blob, identity_raw, expected_identity_blob; success and rejected constants retain NoExecutionAuthority. Does not test every invalid argument binding. |
| 02 | [test_02_stage_order_preserves_raw_inputs_and_real_ap4_consumers](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L205-L231) | One identity call then one configuration call with original bytes and pins; attempted/returned/completed lists agree; relation/fixed pins/projection and both comparisons succeed; nested reports equal captures; both real AP4 consumers completed; top and child closed-authority checks. No real AP5 sibling scans or remote calls in this unit positive. |
| 03 | [test_03_bad_external_pins_reject_before_helper_loading](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L233-L240) | Four pin cases reject before helper loading and before any stage attempt: zero C pin, zero I pin, malformed uppercase non-hex C pin, Boolean I pin. Four selected pin cases, not every malformed SHA string. |
| 04 | [test_04_changed_raw_bytes_reject_before_stages](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L242-L254) | Six immutable-input/bound cases reject before helpers or stages: appended byte changes in C/I, C text, I bytearray, oversized pinned C/I. No mutable bytes subclass or every non-bytes type matrix. |
| 05 | [test_05_strict_json_rejects_duplicates_nonfinite_and_nonobjects](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L256-L268) | Five strict-JSON cases reject before stages: duplicate top-level schemaVersion in C and I, C array root, I NaN schemaVersion, I invalid UTF-8. No exponent-overflow, Infinity/-Infinity literal, nested duplicate, or closure-only numeric-field case in this AP6 method. |
| 06 | [test_06_each_shared_proposal_field_must_match_before_stages](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L270-L299) | Each of 28 declared shared-field mutations rejects before stages; proposalFieldsMatched stays false; matchedProjection stays null; no comparison attempt. These are declared proposal locations, not the later observed directory maps. |
| 07 | [test_07_matching_arbitrary_sibling_pins_do_not_replace_the_ap1_tuple](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L301-L315) | Asserts exact AP1 three sibling constants; equal unsupported pin in both C and I for each sibling rejects before stages. Does not change production policy. |
| 08 | [test_08_exact_schema_and_closed_authority_types_are_required](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L317-L334) | I Boolean schemaVersion, I numeric false authority alias, same numeric alias in both proposals, and extra I field all reject before stages. No C-only full-schema/catalog defect progress case; C schema validation is intentionally deferred to AP4/AP2. |
| 09 | [test_09_both_installed_helper_pins_are_checked_before_stages](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L336-L353) | Both installed direct helper file blobs equal accepted pins; appending newline to each helper read rejects before stages. Selected byte-drift cases; not a comprehensive filesystem-race matrix. |
| 10 | [test_10_identity_rejection_preserves_child_progress_and_stops_configuration](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L355-L373) | Simulated AP5 rejection retains exact child partial progress; only identity attempted; neither returned nor completed; no configuration observation or comparison. Simulated child progress, not real remote failure; top-level capability booleans are not specifically asserted here. |
| 11 | [test_11_real_ap4_partial_consumption_survives_in_composition_rejection](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L375-L389) | Real AP4 partial failure retains only identity returned/completed; configuration child records all candidate modules initialized and read_plan attempted/completed; checked_profile not attempted; candidate functions/top-level possible, entry points false. Does not establish every partial-initialization failure path. |
| 12 | [test_12_generic_child_failure_does_not_fabricate_child_observation](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L391-L403) | Generic exception from either stage records correct attempted/returned/completed lists and no fabricated child report for that stage. Does not directly assert conservative network/candidate possibility flags. |
| 13 | [test_13_every_common_runner_field_participates_in_the_stage_comparison](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L405-L419) | Every one of 12 runner fields is independently changed in doubled AP5-after runner report; both stages complete, runner comparison attempted but none completed, shared match false. Report-field negative matrix, not 12 filesystem mutation cases. |
| 14 | [test_14_location_drift_and_boolean_integer_aliases_reject](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L421-L439) | evidenceParent.inode drift rejects after runner comparison completes but locations comparison does not; separate int 1 versus Boolean true worktreeFiles mismatch rejects at runner comparison. Only one observed-location inode drift; type alias is a runner count. No exhaustive observed-location-map key/path/device/inode or location-type negative matrix. |
| 15 | [test_15_comparison_uses_ap5_final_and_ap4_preinitialization_observations](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L441-L453) | Deliberately different AP5 before observations do not affect success; nested AP2 scope and AP6 comparison scope are exact; no after-consumer/post-init checkout recheck flags. Scope assertion is supplemented by actual pathname drift test_20. |
| 16 | [test_16_success_and_rejection_reports_are_fresh_detached_json](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L455-L474) | Success report remains equal to original after caller mutates returned nested configuration/authorization and captured identity; successive reports have different identities; frozen success dataclass assignment raises; rejection child report copies are detached. Does not mutate matchedProposalProjection directly; its equality is asserted in test_02 and immutable JSON storage is inspected in source. |
| 17 | [test_17_private_helpers_and_ambient_candidate_slots_are_restored](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L476-L499) | Success and real AP4 partial rejection restore helper registry, sys.path object/content, and preexisting candidate module sentinel objects. Tests ordinary success/rejection paths, not BaseException/termination. |
| 18 | [test_18_real_cli_pre_stage_denials_do_not_claim_observation](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L501-L532) | Actual CLI subprocess cases for bad pin, missing -S, relative C path, and --execute all exit 2; --execute has argparse stderr and empty stdout; other cases have rejected closed JSON and no attempted/completed stages. Missing isolation case removes -S only; full isolation predicate is source-inspected. |
| 19 | [test_19_real_runner_directory_change_between_stages_rejects_comparison](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L534-L549) | Real runner root mode bit change between stages persists until assertion; both stages complete; real AP2 inventory digests differ; runner comparison rejects with no comparison completion. Real metadata drift, not directory replacement, inode swap, or real AP5 transport. |
| 20 | [test_20_real_path_change_after_capture_preserves_bounded_consumer_semantics](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L551-L578) | After real AP2 capture, plan pathname is rewritten; captured bytes remain original; AP6 succeeds and real AP4 plan equals original JSON; both consumers complete; pathname reopening/post-consumer recheck/current identity claims remain false. Proves bounded captured-byte semantics for this plan mutation, not current pathname state or continuous custody. |

The observed-location negative case changes only evidenceParent.inode. Its separate Boolean/integer alias concerns runner worktreeFiles. There is no exhaustive per-location-field/type negative matrix. Every runner comparison field is varied through a returned-report double; twelve separate disk-drift cases are not claimed.

The real runner-directory test changes a mode bit before AP4's scan; it does not replace the directory or prove inode-replacement coverage. The real post-capture pathname test changes the plan file after AP2 capture and verifies that real AP4 consumers still use captured original bytes. Its success is correct within the reported scope and is not evidence of current post-consumer checkout equality.

### Required actual-source integration

The separate integration class has exactly one method, [test_real_pinned_sources_and_unchanged_helpers_compose](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py#L196-L202). It inherits fixture construction helpers, not earlier test methods. Missing required sibling inputs fail; there is no successful-skip path.

The fixture checks actual fixed sibling HEADs and non-shallow inputs, clones ordinary temporary checkouts without target alternates, attaches exact source refs, and creates real temporary bare refs. Demo H and runner A are compatible fixture commits constructed from accepted candidate bytes and AP1's allowed child publication transformation. H/A are distinct from T/M. The production approval constants remain unchanged.

The integration calls real AP6, real accepted AP5/AP4, real checkout scanners, AP2 closure verification, AP3 initialization and actual consumers. Its wrapper invokes the real authenticated helper loader and adapts only AP5's private remote subprocess transport. It validates selected original command properties, canonical endpoints, exact refs, HTTPS protocol selection and the null Git directory before routing to real temporary file remotes and calling the original subprocess function. It does not double observations, snapshots, consumers or comparison. [Construction and routing](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py#L27-L125).

The exact workflow checks out the three siblings with fetch-depth 0 and persist-credentials false, supplies the required input parent, invokes integration with -I -S -B, and requires both the actual one-test footer and exact OK. Pipefail preserves Python failure. Unit and integration labels remain distinct. [Required workflow step](https://github.com/night-outlook/hybridclr_demo/blob/c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb/.github/workflows/r03-b2-d5b-local-admission-source-host.yml#L124-L174).

Integration source assertions and the raw receipt establish two completed stages, all shared/projection/comparison flags, both real consumers, ten ordered before/after file-ref queries, twelve-field/full-location agreement, and closed authority. The receipt describes actual file transport even though nested production-request metadata originated as HTTPS. Production HTTPS, production live refs and historical Mac inputs remain unqualified.

## 7. Raw CI and host evidence reconciliation

Fresh run and attempt-specific metadata identify [Actions 45984884119 / job 140457825344](https://github.com/night-outlook/hybridclr_demo/actions/runs/45984884119/job/140457825344), attempt **1**, exact source T, completed/success. The job list has total_count=1. All **21 returned steps** succeeded; their step numbers are 1–15 and 26–31. Gaps in numbering do not add returned steps.

The actual checkout output identifies T, followed by the three fixed sibling commits. The run was created at 2026-11-27T10:46:13Z. The ordinary run endpoint records updated_at 10:47:20Z; the attempt-specific record records 10:47:21Z. Those separately retrieved metadata values are retained as returned.

| Suite | Host methods | CI methods | Actual host footer seconds | Actual CI footer seconds |
| --- | ---: | ---: | ---: | ---: |
| R5 | 94 | 94 | 0.122 | 0.191 |
| AP1 R2 | 22 | 22 | 6.387 | 4.238 |
| AP2 | 25 | 25 | 10.775 | 6.816 |
| AP3 | 20 | 20 | 6.799 | 4.342 |
| AP4 | 18 | 18 | 6.201 | 4.323 |
| AP5 | 31 | 31 | 14.311 | 10.211 |
| AP6 unit | 20 | 20 | 14.223 | 9.463 |
| AP6 required integration | Not run | 1 | Not run | 2.593 |
| Total | 230 | 231 | 7 actual OK footers | 8 actual OK footers |

All 231 ordered CI class/method identities match exact-source AST and Primary JSON, and each actual result is ok. The host has exactly the same first 230 identities. Its integration entry explicitly says NotRun_RequiredPinnedSiblingCheckoutsUnavailable and requiredPositiveExecuted=false; it is not a passing skip. The complete integration receipt exactly equals the Primary JSON.

| Raw record | Bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| [Host](D5B_IDENTITY_CONFIGURATION_AP6_SOURCE_HOST_2026-11-27.log) | 43,902 | f2369c69529782678c211e265dff71a8839a08229a8c579b5ea761bcf8e0f741 | 957ad5b6cc15cc7cb7b998f15eb3e4d5be87b8c9 |
| [Committed CI / fresh decoded CI](D5B_IDENTITY_CONFIGURATION_AP6_CI_45984884119_JOB_140457825344.log) | 164,391 | 4e94a7b48c7409915cce5702d1f970228f876b244e83220ad1d7dc16f1834298 | 66ed93a81c77948bd45178c184304b7d4db77c93 |

Fresh Connector-decoded CI text encoded as UTF-8 equals the committed archive byte for byte, including the leading UTF-8 BOM. This does not attest original ZIP bytes. The artifact endpoint returned zero artifacts; committed transcripts and fresh job evidence supply the reviewed record.

The required integration actually passed in 2.593 seconds. Its receipt records fixture demo H **b826f155ddfae8356c30e3d717d93de3ca26a270**, runner A **05ca23fbb43f2c206952f7f17c191721c87a65ea**, all three fixed actual sibling pins, ten file-ref rows, both real AP4 consumers, observationDoublesUsed=false and productionHttpsExercised=false.

Host Python was 3.12.14; ambient fixture Git was /usr/local/bin/git 2.56.1, while the system/AP5 observer selection was /bin/git 2.47.3. CI Python was 3.11.18, ambient fixture Git /usr/bin/git 2.56.1, and system observer/integration Git /bin/git 2.56.1. Host integration tool entries describe selection only because integration was not run. Exact recorded commands and versions are retained in the evidence.

Seven explicit host suite exits are zero. CI success is supported by actual footers/results and successful pipefail steps, not separately printed per-suite exit integers. The old wrapper retains exit-2/NotAuthorized denial and no created envelope. Host prints its numeric exit and absence check; CI's successful final shell assertions substantiate those facts. This reviewer did not rerun that wrapper.

Eighty independently downloaded decoded records and eighty-two inert reconciliation checks found no evidence/preservation discrepancy. The root review separately recomputed all twenty-two source/design/workflow file identities and both raw-log identities. This reconciliation success is distinct from the open source finding.

## 8. Preservation and current refs

All seventeen accepted files were fetched at B, T and M and compared byte for byte; their recomputed hashes match the accepted blobs. The workflow/source delta and exact T checkout associate those unchanged tests with CI. No separate seventeen-file hash audit inside the CI job is claimed.

Paths below are relative to Tools/AssemblyShadow/R03IR/.

| Protected path | Git blob at B/T/M |
| --- | --- |
| D5Admission/d5b_custody_authority.py | 185c1bd6603a8c43e4222d30ed8bb057ab94824a |
| D5Admission/d5b_rr5_source_preflight.py | 81e7c3a2eaccb77bff2515c91b173558e4eeba2f |
| D5Admission/d5b_rr5_source_preflight_v1.json | 9956ea49656dc8337f9ab177c40faf29ea20c397 |
| D5Local/d5b_activation_publication.py | ecf36a7a51f1750c6e8425ee79e9ac8938102b54 |
| D5Local/d5b_five_identity.py | ab4e9cbf796d4ab91602a14a9294d3773e75879c |
| D5Local/d5b_local_admission.py | 99746fe64976da313cbd0e1625f0fcc5a67bca62 |
| D5Local/d5b_local_admission_plan_v1.json | 5c0ab7a6d788ebd5adf57f1fddc567ba700632e9 |
| D5Local/d5b_runner_closure.py | 2535bc14c31f1ff2d73fdb8c7be1d7dab605d990 |
| D5Local/d5b_runner_configuration.py | 5263742017950a28bd9750eeeaefe50df4f4fa49 |
| D5Local/d5b_runner_imports.py | 22ad93598131a59b2d5c46174a45187aede848a6 |
| D5Local/run_d5_local.py | 519e6a4a8a11e3c821adb02fe1bf9e9d5b685b39 |
| D5Local/test_d5b_activation_publication.py | ef0b562951afd5deb49528e5b8acf013a015eadb |
| D5Local/test_d5b_five_identity.py | 28945bc7bd29ac5404996f2c40cf81e2600917f4 |
| D5Local/test_d5b_local_admission.py | 06aaf4f3ef4df3cc7306fe8d83d56f35ce1e0e0c |
| D5Local/test_d5b_runner_closure.py | ed503a5d5eeeeff07a2e5c11be38bf7aba6b5976 |
| D5Local/test_d5b_runner_configuration.py | 595ba10093825d4d1c3940587ede8aa66bc6ac83 |
| D5Local/test_d5b_runner_imports.py | 86840e72285b99ea885469390b66c42d1f3d681f |

Both Local-owned records retain exact B/T/M identities: LOCAL_VALIDATION.md is **cbc4141a1f79c16c920d1723a81c5507b87b7e5f**, 1,265,383 bytes; RETURN_TO_WEB.md is **411948c65d0ab04a36ed0f43a8944b6c8291ed30**, 696,171 bytes. The full large validation blob was fetched by its unchanged SHA and rehashed; an empty inline contents response was not treated as its bytes.

Primary-owned WEB_TO_LOCAL at M is **286b8430667a6dc384f7b8499c64648d507e92eb** and is preserved by this independent publication. The accepted AP5 report/evidence remain **fc45afadc6bbe14221d6b5b8d2d5db19cd9eca9f** and **d1f6f01e7311aea62fc94549b3ad37f4c60b13e6**. No historical Native B1 result is promoted into AP6 qualification.

Fresh Connector feature-ref reads returned M for demo and the three fixed siblings. Every row uses codex/assembly-shadow-r01b-h1:

| Repository | Reviewed input feature HEAD | Historical candidate path | Physical state |
| --- | --- | --- | --- |
| night-outlook/hybridclr_demo | 519caa454f133f2461200d09f877c82532731c34 | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo | Unverified |
| night-outlook/hybridclr | c3c232023724cbad565b85e9b2c3beea8ce2789a | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr | Unverified |
| night-outlook/hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity | Unverified |
| night-outlook/il2cpp_plus | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 | /Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus | Unverified |

These GETs are review/publication bookkeeping, not production AP5 HTTPS qualification or physical checkout verification. The independent documentation update changes only demo's feature HEAD; final heads and exact remote readback are reported on delivery.

## 9. Authority, limitations and publication disposition

| Boundary | Preserved state |
| --- | --- |
| Production APPROVED_EXECUTION_ENVELOPE_BLOB / APPROVED_LOCAL_HANDOFF_BLOB | None / None |
| Approved envelope / execution authority | null / false |
| WEB_TO_LOCAL | CLOSED_NO_LOCAL_EXECUTION |
| Local execution, Local validation and explicit Local approval | NotAuthorized |
| R03Accepted / H2Passed / ReadyForHumanReviewGate | false / false / false |
| Unity/native/Player work | NotRun; native/Player permissions false |
| Real Player cells | 18 NoCoverage; 0 passed |
| Q, approval repinning, production activation, evidence promotion, later milestones | Not authorized |
| Current post-consumer state, simultaneous snapshot, frozen refs, continuous/exclusive custody | Not established |
| Semantic source admission, executable closure and future runtime configuration binding | Not established |

The two production None assignments were checked in actual preserved source. A child-fixture proposal literal is a publication-test artifact, not approval. Nested runtime independent-review Pending fields are unchanged; external review documentation does not turn those observations into execution authority.

The trusted Python/Git/OS assumption remains. Isolation is not a sandbox or standard-library identity proof. Existing 1 MiB proposal/helper, per-file/inventory, depth and subprocess limits retain their bounded meanings. Captured-output checks occur after subprocess capture; no hard network-byte/process-memory/global filesystem-time guarantee is inferred. Equality of sequential observations does not exclude change-and-restoration between observations.

The independent publication contains only this report, its companion machine evidence, and new current-verdict prefixes in README and Plan/CURRENT_STATUS. Their complete M-era suffix bytes remain intact. Implementation, tests, workflow, Primary handoff, all Local-owned records, prior evidence and sibling repositories are preserved.

**ReturnRequired remains binding for exact AP6 source T until D5B-AP6-IR-01 is corrected and independently adjudicated.** No AP6 pass is assigned. Publication uses M as sole parent and a non-forced expected-head update. Completion requires readback of all four published files, protected identities and four feature refs. Stop after that publication/readback; source correction belongs to Primary and no later milestone or execution is opened.
