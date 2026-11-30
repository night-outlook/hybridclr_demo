# D5-B AP6 R2 Independent Source Re-review

Date: 2026-11-29 (America/Los_Angeles). Retrieval timestamps in the evidence use UTC.

**Verdict: PassIdentityConfigurationCompositionSourceOnly**

**D5B-AP6-IR-01: ClosedInCorrectedSource for T_R2 3c89be0d2a8955155a84a1f554d3b72e4f0c55a3.**

**Exact tested implementation:** hybridclr_demo@3c89be0d2a8955155a84a1f554d3b72e4f0c55a3, tree 78801ffb44855638e2f26f4e738226b6d3a69d7a.  
**Reviewed Primary documentation packet M_R2:** 6a392aecae9e4f0b6c901f13d233737cbdab7f04.  
**Role:** Independent source reviewer, separate from Primary Implementation and Local Validation.

Companion: [independent machine evidence, complete method inventories, file hashes and Connector readbacks](D5B_IDENTITY_CONFIGURATION_AP6_R2_INDEPENDENT_EVIDENCE_2026-11-29.json).

## 1. Decision and review method

The correction satisfies the early finite-value boundary that caused the original AP6 return. Complete parsed C and I values are now checked before either public observer can be attempted. Original proposal bytes, external pins, accepted helpers, full identity-schema validation and deferred finite closure validation remain intact. The retained composition, progress reporting, exact-source integration evidence and preservation checks meet the requested source-only contract. No new material in-scope blocker was established.

The original **ReturnRequired** decision remains unchanged for source **c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb**, reviewed with packet **519caa454f133f2461200d09f877c82532731c34** and published independently in **bf1eb9b0384bc83f20adc31948765208fefab7b1**. The [original report](D5B_IDENTITY_CONFIGURATION_AP6_INDEPENDENT_REVIEW_2026-11-29.md) and [original evidence](D5B_IDENTITY_CONFIGURATION_AP6_INDEPENDENT_EVIDENCE_2026-11-29.json) retain their exact blobs. Closure applies only to corrected T_R2; it does not assign a retrospective pass to the predecessor.

README and WEB_TO_LOCAL at M_R2 were read first, followed by the [R2 request](D5B_IDENTITY_CONFIGURATION_AP6_R2_INDEPENDENT_REVIEW_REQUEST_2026-11-29.md), original finding, [R2 design](D5B_IDENTITY_CONFIGURATION_AP6_R2_DESIGN_2026-11-29.md), [Primary report](D5B_IDENTITY_CONFIGURATION_AP6_R2_PRIMARY_REPORT_2026-11-29.md), [Primary evidence](D5B_IDENTITY_CONFIGURATION_AP6_R2_PRIMARY_EVIDENCE_2026-11-29.json), exact source/tests/workflow/integration, necessary accepted helper boundaries and raw logs. Project state was derived from committed Git objects and fresh remote reads.

Review comprised GitHub Connector retrieval, direct source/control-flow inspection, independent source/test/evidence subreviews and inert AST, text, hash and log analysis. **No reviewer executed the reviewed implementation, tests, observer APIs, a new counterexample or a predecessor reproduction.** Host and CI results below are independently reconciled retained execution evidence, not a new reviewer test-pass claim. Inert evidence checks are not additional candidate test methods.

This pass does not establish executable admission, production transport, physical Mac inputs, continuous custody or later execution authority. All Local/Q/Unity/native/Player, approval and milestone gates remain closed.

## 2. Exact source and publication identities

| Role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| Original AP6 tested source T | c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb | a45681435483e4561917547f18f957e557002a9c | 943040c310808065751a26caf00c80e43d87f388 |
| Original independent publication | bf1eb9b0384bc83f20adc31948765208fefab7b1 | 7041a1314ae828a212bb5829dc42730f133143ca | 519caa454f133f2461200d09f877c82532731c34 |
| Corrected tested source T_R2 | 3c89be0d2a8955155a84a1f554d3b72e4f0c55a3 | 78801ffb44855638e2f26f4e738226b6d3a69d7a | bf1eb9b0384bc83f20adc31948765208fefab7b1 |
| Primary documentation M_R2 | 6a392aecae9e4f0b6c901f13d233737cbdab7f04 | 63f9d52ce70ae236622fe738672d3f845fcc7a0a | 3c89be0d2a8955155a84a1f554d3b72e4f0c55a3 |
| This independent publication | Enclosing Git commit | Enclosing Git tree | 6a392aecae9e4f0b6c901f13d233737cbdab7f04 |

Fresh [source comparison](https://github.com/night-outlook/hybridclr_demo/compare/bf1eb9b0384bc83f20adc31948765208fefab7b1...3c89be0d2a8955155a84a1f554d3b72e4f0c55a3) establishes one commit and exactly four changed paths. The [documentation comparison](https://github.com/night-outlook/hybridclr_demo/compare/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3...6a392aecae9e4f0b6c901f13d233737cbdab7f04) establishes one sole-child commit and exactly eight documentation/evidence paths, with zero deletions.

| Corrected-source delta | Git blob | Bytes |
| --- | --- | ---: |
| [r03-b2-d5b-local-admission-source-host.yml](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/.github/workflows/r03-b2-d5b-local-admission-source-host.yml) | e5799ed238bd0ac07affefac7d5f2c33713ee298 | 11,467 |
| [D5B_IDENTITY_CONFIGURATION_AP6_R2_DESIGN_2026-11-29.md](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_R2_DESIGN_2026-11-29.md) | feaa440e66ef1e87185a050118b703ebe1c487ed | 11,023 |
| [d5b_identity_configuration.py](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py) | 6965ba4a09c13a87efcaba7268e6bc636db2fca4 | 19,497 |
| [test_d5b_identity_configuration.py](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py) | 53f13c578795e1b1fd304f4a6b034848ea45f2d5 | 42,941 |

The eight M_R2 paths are README, Plan/CURRENT_STATUS, Handoff/WEB_TO_LOCAL, the R2 Primary report, request, machine evidence, host log and CI log. The R2 design already belongs to T_R2. All four changed source files are identical at T_R2 and M_R2. This independently resolves the actual publication identity and readback facts which the Primary packet left as a subsequent gate. Neither M_R2 nor this review publication is the CI target.

The observer diff is limited to the math import, one progress field, the new finite helper and its two relation calls. Nineteen original functions/classes remain AST-identical, including public orchestration, CLI, readers/loaders, stage/comparison logic, cleanup and closed serialization. Only the existing progress/relation functions change; one helper is added.

## 3. D5B-AP6-IR-01 adjudication

The original finding concerned failure timing: C-only data could escape the early shared projection after ordinary numeric conversion produced a non-finite float, permitting AP5 observation before AP4/AP2 rejected the complete closure. The original static finding did not establish malformed successful composition, candidate initialization, consumer execution or authority escalation. Its historical scope and impact are preserved.

In corrected `d5b_identity_configuration.py` lines **181–194**, the AP6-owned helper first invokes authenticated AP1 `strict_json_object` on the original bytes. It then traverses the complete parsed object using a pending list. Every dictionary value and list element is visited. Each exact float must pass `math.isfinite`; dictionary keys need no numeric check because JSON decoding produces string keys. A role is appended to the completed-role list only after the pending list is exhausted.

The original parser remains byte-identical: AP1 lines **88–110** reject invalid UTF-8, duplicate keys at any object depth, named non-finite constants, parser-recursion errors and non-object roots. AP6 now supplements the ordinary numeric-conversion path with a complete finite-result check. It no longer relies on the five shared fields or serialization of their projection to cover C-only values.

Corrected `_relation`, lines **197–215**, completes C finiteness first and I finiteness second; only then does AP5 parse and validate the complete I schema, compare shared fields and require the fixed AP1 sibling pins. The public function, lines **337–366**, cannot reach either `_observe_stage` call until `_relation` returns. Thus a non-finite parsed value anywhere in C or I fails before either public observer attempt. Trusted helper initialization occurs earlier; the claim is not that all code execution or installed-helper reads are absent.

There is no new coercion of arbitrary-precision integers. Exact integers and booleans are not passed to `math.isfinite`; finite float underflow and signed zero satisfy finiteness and still face the existing schema/type checks. String spellings resembling numeric constants remain strings subject to schema validation. Empty containers and other ordinary finite JSON values likewise gain no schema validity from this traversal. The walk cannot encounter a caller-supplied custom scalar/container because it receives only the unchanged authenticated decoder's parsed JSON graph.

The role-completion order is truthful:

| Point reached | `finiteJSONProposalsValidated` |
| --- | --- |
| C parse or finite traversal fails | `[]` |
| C finishes; I parsing or traversal fails | `["closure"]` |
| Both checks finish; a later boundary fails or succeeds | `["closure", "identity"]` |

The rejected value itself is not copied into progress or the report. This avoids turning the new numeric rejection into a secondary report-serialization failure. Pins are retained; child observations and all stage/comparison arrays remain untouched for an early relation rejection. `_possibility` therefore reports false observer-related network and candidate capabilities on this path.

The source-owned correction closes the AP6 finding. It does not claim that the unmodified standalone AP1 parser now independently rejects every non-finite numeric conversion in every other caller.

Source references: [corrected finite helper/relation](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L181-L215), [public ordering](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L337-L366), and [unchanged AP1 parser](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication.py#L88-L110).

**Disposition: D5B-AP6-IR-01=ClosedInCorrectedSource at T_R2.** No newly executed predecessor failure is claimed.

## 4. Deferred finite errors and preserved composition

Finiteness is separate from closure schema/catalog/publication correctness. Corrected `_relation` still compares only the five shared fields; C-only finite defects remain available to the later configuration stage. The AP5 full schema check on original I bytes remains mandatory.

Unchanged AP4 `observe_runner_configuration`, lines **310–360**, calls AP3 `_verified_snapshot` at line **322**, before `_initialize_snapshot_context` at line **323**. AP3 lines **152–174** authenticate AP2 and request its closure verification. AP2 `_verify`, lines **506–563**, parses the complete C, performs preliminary location/checkout observations and constructs its expected closure before exact full comparison at line **523**. An ordinary finite schema/catalog defect can consequently preserve completed AP5 progress and a configuration attempt while rejecting before candidate initialization or consumers.

This path is intentionally later than the new finite gate. AP2 can perform its own ordinary preliminary reads before full closure rejection. The review does not recast that behavior as an early full-C validation guarantee.

The four-input public API is unchanged. Both lowercase SHA-1 pins and immutable bytes bounded to 1 MiB are verified before helper loading and proposal interpretation. The caller cannot supply reports, transport, contexts, callbacks, alternate helper pins or execution modes.

AP6 authenticates AP5 and AP4 captured bytes before private initialization. The fetched helper identities match the fixed chain:

| Helper | Blob |
| --- | --- |
| AP5 | ab4e9cbf796d4ab91602a14a9294d3773e75879c |
| AP4 | 5263742017950a28bd9750eeeaefe50df4f4fa49 |
| AP3 | 22ad93598131a59b2d5c46174a45187aede848a6 |
| AP2 | 2535bc14c31f1ff2d73fdb8c7be1d7dab605d990 |
| AP1 | ecf36a7a51f1750c6e8425ee79e9ac8938102b54 |

AP5 authenticates AP2, which authenticates AP1; AP4 authenticates AP3, which independently acquires authenticated AP2 snapshots. AP6 retains fixed AP1 sibling enforcement in addition to C/I equality.

Exactly one AP5 call receives the original I bytes/pin. After its successful validated report, exactly one AP4 call receives the original C bytes/pin. AP5 rejection still prevents AP4. The finite helper does not rewrite raw bytes, modify proposal schema or forward the parsed I in place of raw input.

The unchanged comparison, lines **246–265**, still uses exactly twelve runner fields: head, branch, origin, gitDir, commonDir, configSha256, indexFlagsSha256, indexStagesSha256, worktreeInventorySha256, worktreeFiles, worktreeEntries and worktreeBytes. It compares AP5's final runner projection to AP2's complete observedCheckout and compares the complete location map. AP4's artifact observations were captured before candidate initialization and frozen before the two real captured-byte consumers. AP6 compares them only after AP4 returns. There is no new AP5 observation or post-consumer checkout scan.

AP4's fixed consumers remain `read_plan(verify_blob=True)` and `checked_profile(..., check_blob=True)`, with the same private-context ownership checks and four recorded configuration operations (AP4 lines **173–214**). AP6 cannot infer ongoing checkout equality from their completion.

Attempted, returned and completed stage arrays retain separate meaning. Child rejection reports are detached and retained; a normal return is recorded before validating the report. Comparison attempts/completions remain separately tracked. A generic attempted child failure without a usable report remains conservatively possible in capability reporting. Success and rejection reports remain serialized immutable bytes with newly decoded presentation dictionaries.

Owned helper-registration cleanup and selected sys.path/candidate-cache checks remain unchanged. They verify normal/failing trusted-process paths; they are not a hostile-process sandbox, complete process-state rollback or survival guarantee for termination/resource exhaustion. The added iterative walk does not claim stronger resource bounds than the inherited input/parser/trusted-environment limitations.

Source references: [AP4 snapshot-before-initialization and frozen observation](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_configuration.py#L310-L340), [AP2 full closure comparison](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_closure.py#L506-L523), [AP6 comparison/progress](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L218-L315). The complete location comparison covers thirteen rows; AP5's additional fifteen administrative-root facts remain AP5 facts rather than new AP4 rechecks.

## 5. Regression assertions and retained test coverage

[Shared early-negative helper, unit lines 580–633](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L580-L633) uses the real AP6 helper loader. It wraps each authenticated public observer in a fail-on-call mock and checks both mocks were never called. This prevents a swallowed observer-guard exception from falsely satisfying the rejection test. The helper also verifies both external pins, the exact rejected proposal blob, empty stage attempted/returned/completed lists, empty comparison lists, absent child observations, false relation/stage capability facts, no matched projection, and exact completed finiteness roles. It expects no completed role for C parse/traversal failure and closure only for I failure. Both direct helpers are authenticated and initialized before the early relation gate; their owned registrations and the AP5 relation helper registration are subsequently removed. The fixture independently compares owned helper registrations before/after the call, while process-state fields must report unchanged paths/candidate slots. Retained test 17 separately checks actual sys.path and candidate-module sentinel identities.

[Method 21, lines 635–644](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L635-L644) supplies all three named nonfinite tokens in each proposal's schema field: six subcases. The exact inherited parser reason is asserted, so the added walker does not supplant AP1's named-token parser behavior. [Method 22, lines 646–668](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L646-L668) supplies both signs at schema positions, a nested dictionary position, and a nested list position in each proposal: eight subcases. C's nested values are in closure-only catalog data; I's nested values are in its scope field. The expected reason identifies complete parsed-value finiteness, rather than a later schema mismatch. Both methods call the same guarded helper and therefore assert early ordering, closed reporting and cleanup throughout their fourteen subcases.

[Method 23, lines 670–746](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L670-L746) adds five finite controls: schema float/type mismatch, large integer schema mismatch, finite underflow schema mismatch, incorrect finite catalog pin, and nested finite catalog data. The integer control is an arbitrary-precision integer large enough that an unnecessary float coercion would be inappropriate; the corrected source does not coerce it. These controls deliberately remain schema-invalid. They do not claim that such values satisfy AP2's closure schema.

The test's AP5 double obtains its real runner/location snapshot from the fixture's original valid self.raw. Only the new C passed to AP6/AP4 contains each finite defect. C is decorated with leading/trailing whitespace and repinned, and recorded calls must retain those exact C bytes/pin together with original I bytes/pin. Both finite roles, identity schema, shared-field relation and fixed sibling relation must complete. Identity is attempted, returned and completed; configuration is attempted but neither returned nor completed; no comparison begins. The nested identity observation remains retained. Real AP4 rejects through its closure path before candidate compilation/initialization or any configuration binding, artifact consumption, operation or consumer call. All network/candidate possibility flags are false in this particular doubled-AP5 case, and cleanup/closed authority are checked.

The result is **three new unittest methods containing nineteen subcases (6 + 8 + 5)**. It is not nineteen new methods. Both signs are tested at schema positions; the nested dictionary/list cases do not form an exhaustive sign-by-depth-by-field matrix. The full traversal of dictionary values and list elements in [observer lines 181–215](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L181-L215) supplies the general source argument. The source calls complete C and I validation before retained AP5 schema/relation and before the public stages at [lines 337–358](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py#L337-L358).

All twenty original AP6 method bodies are byte- and AST-identical. The complete original imports/fixture/method prefix through line 578 remains unchanged: **32,324 bytes**. Exactly two helpers and three methods were appended; the original main footer remains. The matrix records actual coverage and limits; the companion JSON retains exact identities, source spans, assertion sites and preserved body hashes.

| Unit | Focus and actual assertion scope | Limits |
| --- | --- | --- |
| [01](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L199-L203) | Public four-input API and closed result names. inspect.signature checks exactly closure_raw, expected_closure_blob, identity_raw, expected_identity_blob; no mode or injected context. | Signature/result-name checks; not an integration case. |
| [02](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L205-L231) | One AP5 double, then unchanged real AP4 consumers. Checks original raw bytes/pins, attempted/returned/completed order, detached shared projection, runner/location comparisons, both real consumers, closed child/top reports. | AP5 public observation is replaced by explicit unit double built from real AP2 runner/location observations. |
| [03](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L233-L240) | Bad exact external pins reject before helper loading. Four cases: mismatched closure/identity pins, malformed uppercase pin, Boolean pin. Loader mock must remain uncalled; no stage attempt. | Does not exercise any helper on those failures. |
| [04](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L242-L254) | Raw byte/type/size input gate. Changed bytes without repinning, text, mutable bytearray, and correctly pinned over-1MiB bytes reject before loader/stages. | Bounded input negatives only. |
| [05](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L256-L268) | Retained strict JSON inputs. C/I duplicate keys, C array root, I named NaN, I invalid UTF-8 reject with zero public stages. | Original test alone did not cover ordinary numeric conversion finiteness; new tests 21–22 add that boundary. |
| [06](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L270-L299) | Exact shared-proposal relation. Mutates four source pins, source ref, three runner fields, three root paths, six historical paths, and eleven authority fields; asserts no stages, no completed relation/projection/comparisons. | 28 constructed mutations; identity schema can reject some before exact shared equality. |
| [07](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L301-L315) | Fixed AP1 sibling tuple. Checks exact accepted three sibling pins, then changes each pin equally in C/I; no public stages. | Three fixed-policy negatives. |
| [08](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L317-L334) | Exact JSON schema and closed types. I Boolean schema, numeric false in I, numeric false in both proposals, and extra I field reject before stages. | Four construction cases; preserves Boolean/integer distinctions. |
| [09](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L336-L353) | Both installed direct-helper identities. Verifies disk-byte Git blobs of AP5/AP4, then changes each returned helper byte string; rejects with zero stage calls. | Read seam is patched; does not modify installed helper files. |
| [10](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L355-L373) | AP5 rejection retains child progress and stops AP4. Builds an explicit AP5 Rejected with partial local/remote progress, checks one attempted identity call, absent configuration, zero comparison. | Synthetic child failure and child progress; no actual remote request in this unit case. |
| [11](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L375-L389) | Real AP4 partial-consumer rejection. Interrupts captured profile read after real read_plan; retains initialized modules and completed plan consumer, no profile consumer completion or final comparison. | AP5 doubled; actual AP4 captured-read seam interrupted. |
| [12](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L391-L403) | Generic child failures preserve attempted/completed distinction. For identity and configuration, generic RuntimeError yields accurate attempts/completed arrays and no fabricated child report. | Does not directly assert every conservative top-level capability flag; source logic must be separately reviewed. |
| [13](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L405-L419) | All twelve common runner fields compared. Alters each AP5 final runner report field and requires runner-comparison attempt without completion after both stages finish. | Twelve report mutations; not twelve physical checkout drifts. |
| [14](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L421-L439) | Location comparison and Boolean/integer alias rejection. Changes evidenceParent inode in AP5 final locations; runner comparison completes before locations fail. Separate runner worktreeFiles 1 vs True case rejects. | One location-field negative, not exhaustive per-location/per-field matrix. |
| [15](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L441-L453) | Correct observation-time selection. Changes AP5 before-pass report only and observes success; asserts final AP5 vs AP2-before-initialization scope and no postconsumer recheck. | Distinguishes selected earlier reports; does not establish simultaneity or continuing custody. |
| [16](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L455-L474) | Detached success/rejection JSON observations. Mutates returned/captured child data and checks stable fresh reports; frozen dataclass blocks ordinary reassignment; rejection report also detached. | No Python sandbox or resistance to arbitrary privileged process mutation claimed. |
| [17](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L476-L499) | Private registration and ambient import-state preservation. Tests success and profile failure with three ambient candidate-module sentinels; checks helper registry, sys.path identity/content, actual sentinel identities. | Bounded owned private registrations and three candidate slots; not a whole-interpreter restoration guarantee. |
| [18](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L501-L532) | Real CLI pre-stage denial cases. Trusted subprocess under fixture environment checks bad pin, missing no-site flag, relative path, unsupported execution option; exit2, zero stages/closed reports where parseable. | These are existing CI fixture subprocesses; independent reviewer did not run them. |
| [19](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L534-L549) | Real between-stage runner directory-mode change. Changes runner mode, then real AP4 returns distinct inventory digest; both stages completed but runner comparison rejects; finally restores mode. | Physical mode-bit change, not inode/root replacement. |
| [20](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L551-L578) | Real post-capture pathname change preserves captured consumption. Changes plan pathname after capture; real AP4 consumers use original captured bytes; final comparison succeeds with bounded stale-observation flags. | Deliberately demonstrates no postconsumer/current-state guarantee; original file restored. |
| [21](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L635-L644) | Named nonfinite constants rejected before either observer. Six C/I x three named-token cases use real helper loading and shared public-observer fail-on-call guards. Asserts inherited parser reason, pins, completed-role progress and cleanup. | 6 subcases within 1 method; added guard checks make accidental observer calls visible even if exception wrapped. |
| [22](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L646-L668) | Conversion finiteness across complete C/I object graphs. Eight C/I x four position/sign cases: schema positive/negative, nested dictionary positive, nested list negative. C nested data is in closure-only files/gitBlob; I nested data is scope. Exact early reason and zero-stage assertions. | 8 subcases within 1 method; not every sign at every nesting depth or every C-only field. Full dict/list traversal provides generality. |
| [23](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_identity_configuration.py#L670-L746) | Finite C-only defects remain deferred to real AP4. Five finite schema/catalog variants, including large integer and underflow, preserve whitespace-bearing exact C bytes/pin; explicit AP5 double completes, real AP4 rejects before initialization/consumers; both finiteness roles recorded. | 5 subcases within 1 method. AP5 double obtains valid original self.raw snapshot; mutated C is supplied only to AP6/AP4. Not real five-identity/network evidence. |

Additional static cases considered included values outside the shared projection, nested dictionary/list values, incomplete parse/traversal progress, large integers, finite underflow and signed zero, numeric-looking strings, later identity-schema failures, deferred C-only errors, child/generic failure, late comparisons and cleanup. No additional material defect was established. The focused cases are not an exhaustive sign/depth/field matrix; complete traversal supplies the general source argument. Retained location negatives also remain bounded cases rather than an exhaustive per-field matrix.

## 6. Required real integration and workflow

The integration file is exactly unchanged at Git blob `0119bb0bd4d471f456fd400a3f46abdf78d69810`, SHA-256 `41a28ddf784f3d1ef7da47578245e912727f3f11e6aeb819d0458c5407a4d6e3`, 11,500 bytes. The integration class inherits **unit._AP6Fixture**, not the twenty-three-method test class. That fixture inherits an adapter directly derived from unittest.TestCase; neither fixture base defines test methods. Thus integration contributes exactly one method, with no inherited test inflation.

[Integration lines 47–84](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py#L47-L84) requires the three actual sibling sources at the fixed AP1 pins and nonshallow repositories. Ordinary temporary clones use --no-hardlinks and must have no alternates, correct HEAD and attached exact ref. Fixture demo H and runner A are created from accepted artifacts and the AP1 publication transform; they are test fixture identities, not the demo CI-tested commit or production approvals. Temporary bare refs are built from these commits and checked for the exact expected ref roster.

[Lines 89–125](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py#L89-L125) uses the real helper loader and leaves AP4 unchanged. The only behavioral adaptation is AP5's private remote subprocess routing: a production-derived endpoint/ref must match the expected allowed target; the command uses the selected system Git, ls-remote flags and null administrative root; its production HTTPS allowance is observed, then the endpoint/transport is changed to the corresponding temporary file URI. The real subprocess runs. No public AP5 API, checkout scanner, observed report or AP4 consumer double replaces real observations in integration.

[Lines 127–193](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py#L127-L193) requires actual AP5/AP4 success, two completed local and remote passes, exactly ten real ref queries in expected order, the two completed real AP4 consumers, exact twelve-field runner comparison, full locations comparison, and empty protected output/evidence locations. The V1 receipt states file transport and unqualified production HTTPS. [Lines 196–202](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py#L196-L202) requires AP6_PINNED_SIBLINGS and ordinary sibling checkouts; missing inputs assert failure. There are no skip calls/decorators.

This is independent from unit orchestration: unit success paths explicitly replace AP5 with a constructed observation based on real AP2 runner/location reads. New test 23 also uses that explicit double. The integration's unchanged fixture-only inheritance means the new early-negative unit cases do not replace or multiply the one actual integration method.

The exact [workflow](https://github.com/night-outlook/hybridclr_demo/blob/3c89be0d2a8955155a84a1f554d3b72e4f0c55a3/.github/workflows/r03-b2-d5b-local-admission-source-host.yml) differs only in the AP6 unit actual-footer expectation and receipt count, 20 to 23. Fixed full-history sibling checkouts, disabled persisted sibling credentials, required integration, Python isolation/no-site/no-bytecode settings, pipefail, actual one-method/OK checks and the closed wrapper gate remain unchanged.

The actual CI V1 receipt records fixture H **b826f155ddfae8356c30e3d717d93de3ca26a270** and runner A **05ca23fbb43f2c206952f7f17c191721c87a65ea**, the fixed sibling pins, ten real file-ref queries, real AP5/AP4 observers and both real AP4 consumers. H/A are neither T_R2 nor M_R2 and confer no production approval. The unchanged V1 receipt has no new finite-progress field; this review does not invent one.

## 7. Fresh Actions and raw-log reconciliation

Fresh [Actions run 46351078976 / job 141624505520](https://github.com/night-outlook/hybridclr_demo/actions/runs/46351078976/job/141624505520), **attempt 1**, identifies T_R2 on the requested branch and contains **one successful job and 21 successful returned steps**. Returned step numbers are 1–15 and 26–31; the highest number is not the step count.

The actual raw checkout log prints T_R2 and the three exact sibling commits. The source tree **78801ffb44855638e2f26f4e738226b6d3a69d7a** is established by the Git commit object and fresh run/attempt head-commit metadata, not by a claimed literal tree-hash line in the raw log. Run creation is 2026-11-30T04:05:57Z; ordinary run update is 04:07:04Z and attempt update is 04:07:05Z. That one-second difference is retained. The artifacts API returns zero artifacts; evidence comes from decoded job logs and committed transcripts.

| Suite | Host methods / seconds | CI methods / seconds | Result |
| --- | ---: | ---: | --- |
| R5 | 94 / 0.112 | 94 / 0.186 | OK / OK |
| AP1 R2 | 22 / 6.700 | 22 / 4.139 | OK / OK |
| AP2 | 25 / 10.809 | 25 / 6.661 | OK / OK |
| AP3 | 20 / 6.803 | 20 / 4.218 | OK / OK |
| AP4 | 18 / 6.827 | 18 / 4.146 | OK / OK |
| AP5 | 31 / 14.625 | 31 / 9.664 | OK / OK |
| AP6 unit | 23 / 16.531 | 23 / 10.577 | OK / OK |
| Required AP6 integration | NotRun | 1 / 2.570 | NotRun / OK |
| **Total** | **233, seven suites** | **234, eight suites** | **Seven / eight actual OK footers** |

All 233 shared ordered class/method identities agree across exact-source AST inventory, host log, fresh CI and the packet. CI adds the unchanged required integration method. Parsing accounts for interleaved output before standalone ok results. Counts are not inferred only from workflow echo receipts. The separately retained focused corrected-only 23-method Primary attempt is not counted again in either total.

| Raw record | UTF-8 bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| [Fresh and committed CI (identical)](D5B_IDENTITY_CONFIGURATION_AP6_R2_CI_46351078976_JOB_141624505520.log) | 165,108 | ad36000fa1eba2812c1ec90e0e51da2d430beefb1b3ea484bf104f2984c01713 | 36d2900eab40a44444e5d551c74858fa14f72e19 |
| [Committed host](D5B_IDENTITY_CONFIGURATION_AP6_R2_SOURCE_HOST_2026-11-29.log) | 44,944 | eb9483ad292fe06dd7fa6ca29e473a1265a25a6e4116ff5a915d35cb596955bc | 23be0ec9fe0494cf96727d0625a3ca3e81ed5819 |

Fresh decoded CI exactly matches the committed transcript, including its UTF-8 BOM. These hashes describe UTF-8 encoding of Connector-decoded text, not original archive bytes. Host evidence is the retained Primary capture, not an independent rerun. Matching host source digests, fresh corrected-source readback and exact commit comparisons bind the tested files to T_R2; the source-host directory is not a historical Mac checkout.

The host reports Python 3.12.14, ambient fixture Git /usr/local/bin/git 2.56.1 and system-path observer Git /bin/git 2.47.3. CI reports Python 3.11.18, ambient fixture Git /usr/bin/git 2.56.1 and system-path observer/integration Git /bin/git 2.56.1. Host integration-selection entries describe source selection only because integration was NotRun there. Installed interpreter/standard-library identity is not independently attested.

Successful final CI shell assertions establish wrapper exit 2 and absence of the unapproved-envelope file; actual JSON reports NotAuthorized, outputCreated=false and CLOSED_NO_LOCAL_EXECUTION. The host log explicitly records exit 2 and envelope absence. This reviewer did not invoke the wrapper. No separate nineteen-file in-job hash audit is claimed: preservation is established by the exact checkout and fresh remote byte/blob comparisons.

## 8. Accepted blobs, original history and Local ownership

All **17 accepted files plus 2 retained AP6 files** retain their immutable blobs across original independent publication, T_R2 and M_R2. Complete downloaded contents were rehashed; exact-ref comparisons establish the narrow source/documentation deltas.

| Preserved file | Git blob |
| --- | --- |
| Tools/AssemblyShadow/R03IR/D5Admission/d5b_custody_authority.py | 185c1bd6603a8c43e4222d30ed8bb057ab94824a |
| Tools/AssemblyShadow/R03IR/D5Admission/d5b_rr5_source_preflight.py | 81e7c3a2eaccb77bff2515c91b173558e4eeba2f |
| Tools/AssemblyShadow/R03IR/D5Admission/d5b_rr5_source_preflight_v1.json | 9956ea49656dc8337f9ab177c40faf29ea20c397 |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication.py | ecf36a7a51f1750c6e8425ee79e9ac8938102b54 |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_five_identity.py | ab4e9cbf796d4ab91602a14a9294d3773e75879c |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission.py | 99746fe64976da313cbd0e1625f0fcc5a67bca62 |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_plan_v1.json | 5c0ab7a6d788ebd5adf57f1fddc567ba700632e9 |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_closure.py | 2535bc14c31f1ff2d73fdb8c7be1d7dab605d990 |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_configuration.py | 5263742017950a28bd9750eeeaefe50df4f4fa49 |
| Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_imports.py | 22ad93598131a59b2d5c46174a45187aede848a6 |
| Tools/AssemblyShadow/R03IR/D5Local/run_d5_local.py | 519e6a4a8a11e3c821adb02fe1bf9e9d5b685b39 |
| Tools/AssemblyShadow/R03IR/D5Local/test_d5b_activation_publication.py | ef0b562951afd5deb49528e5b8acf013a015eadb |
| Tools/AssemblyShadow/R03IR/D5Local/test_d5b_five_identity.py | 28945bc7bd29ac5404996f2c40cf81e2600917f4 |
| Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission.py | 06aaf4f3ef4df3cc7306fe8d83d56f35ce1e0e0c |
| Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_closure.py | ed503a5d5eeeeff07a2e5c11be38bf7aba6b5976 |
| Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_configuration.py | 595ba10093825d4d1c3940587ede8aa66bc6ac83 |
| Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_imports.py | 86840e72285b99ea885469390b66c42d1f3d681f |
| Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_identity_configuration.py | 0119bb0bd4d471f456fd400a3f46abdf78d69810 |
| Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_IDENTITY_CONFIGURATION_AP6_DESIGN_2026-11-27.md | 6de97f0da257cd7433eb550221137037e1b83513 |

The original independent report remains **03ee470fc63e742b7ffad9cea645eb8b278f5ced**; its machine evidence remains **458bd45407b60ae7f2ea8709865923ca31a3e884**. Both Local-owned records remain unchanged: LOCAL_VALIDATION.md **cbc4141a1f79c16c920d1723a81c5507b87b7e5f** and RETURN_TO_WEB.md **411948c65d0ab04a36ed0f43a8944b6c8291ed30**. Historical Native B1 evidence is not promoted into AP6 R2 qualification.

M_R2 preserves complete original independent-publication suffixes: README 368,638 bytes plus a 6,253-byte prefix; CURRENT_STATUS 264,139 plus 6,265; WEB_TO_LOCAL 298,053 plus 9,408. This independent publication prepends current verdict links to the complete M_R2 README and CURRENT_STATUS, preserving their full history. Primary-owned WEB_TO_LOCAL remains unchanged at **78d06dcfc26206e96bf37e13f2c89d7e915c0654**. Its Pending text remains the Primary checkpoint; the new independent decision governs corrected T_R2.

Accepted scopes remain R5 **PassDryAdmissionSourceOnly**, AP1 R2 **PassActivationPublicationProposalOnly** with **D5B-AP1-IR-01=ClosedInCorrectedSource**, AP2 **PassRunnerArtifactClosureSourceOnly**, AP3 **PassRunnerImportBootstrapSourceOnly**, AP4 **PassRunnerConfigurationBindingSourceOnly**, and AP5 **PassFiveIdentityObservationSourceOnly**.

## 9. Remote identities and physical-state limits

Fresh feature-ref reads at review time matched:

| Repository | Branch | Pre-publication remote HEAD |
| --- | --- | --- |
| night-outlook/hybridclr_demo | codex/assembly-shadow-r01b-h1 | 6a392aecae9e4f0b6c901f13d233737cbdab7f04 |
| night-outlook/hybridclr | codex/assembly-shadow-r01b-h1 | c3c232023724cbad565b85e9b2c3beea8ce2789a |
| night-outlook/hybridclr_unity | codex/assembly-shadow-r01b-h1 | 948c0e3b4f8891481301770115e8ba4945eea6de |
| night-outlook/il2cpp_plus | codex/assembly-shadow-r01b-h1 | 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3 |

Historical candidates under /Users/ah/GitHub/hybridclr/assembly_shadow_h1r remain physically **Unverified** for all four repositories. No listed path, package, overlay, native output or Player input was qualified. Sequential observations cannot exclude change-and-restoration or establish ongoing custody.

## 10. Closed authority and publication stop

Production **APPROVED_EXECUTION_ENVELOPE_BLOB=None** and **APPROVED_LOCAL_HANDOFF_BLOB=None** remain unchanged in the accepted writer/custody files at lines 47 and 25. Documentation records this independent source verdict; the implementation's own independent-review labels and executable-admission Pending fields are not repinned or self-promoted.

**WEB_TO_LOCAL remains CLOSED_NO_LOCAL_EXECUTION.** D5BLocalExecution, D5LocalValidation and explicit user Local approval remain NotAuthorized. R03Accepted, H2Passed and ReadyForHumanReviewGate remain false. Q, production activation, approval repinning, evidence promotion, native/Unity/Player execution and later milestones remain closed. Real environment work remains NotRun; **zero real Player cells passed and all 18 remain NoCoverage**.

Unestablished claims still include production five-checkout qualification, semantic source/data admission, complete executable closure, future runtime binding, post-consumer checkout currency, continuous/exclusive custody, full administrative-storage custody, raw index-byte proof, standard-library identity and a Python sandbox. Input/read limits do not promise unconditional JSON output or hard global memory/network/time bounds.

Publication is confined to this report, companion machine evidence and README/CURRENT_STATUS verdict prefixes. The enclosing commit is a documentation-only sole child of M_R2 and is not the CI-tested source. The feature update uses its checked expected HEAD without force, followed by exact four-file content/blob readback, protected-file identities and all four final refs. This prepublication record does not fabricate its own eventual SHA or a future completed-readback receipt; the enclosing Git object and final external Connector readback identify that publication.

**Stop after independent publication and remote readback. No executable Local handoff or next milestone is authorized.**
