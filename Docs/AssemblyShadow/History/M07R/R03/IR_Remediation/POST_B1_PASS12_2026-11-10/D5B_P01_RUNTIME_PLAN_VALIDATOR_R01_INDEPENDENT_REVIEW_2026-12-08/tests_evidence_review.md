# Independent regression and retained-evidence subreview

## Disposition and scope

**Regression/evidence subreview supports `PassRuntimePlanValidatorSourceOnly`. No material correction is required within this assigned scope.** This recommendation depends on the coordinating review's complete source/publication identity proof and authorized pure-suite replay; it does not claim this subreview ran the suite.

Exact implementation: `night-outlook/hybridclr_demo@b9296a3866ab42afdde55047d1f64278866dc161`, tree `2dabc16de58a756d0fb56c56d220a8813b31af3d`, sole parent `7e34273f69775ccf162a055b99e0c73e8fdc4ad3`. Evidence publication: `041c8d38be2714fbe9273f8e37a02827730dedc7`. The coordinating reviewer supplied exact GitHub Connector originals under the source-host review directory. All source line references below refer to these immutable bytes.

Source shorthand is `Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/`. Packet shorthand is `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_PLAN_VALIDATOR_R01_2026-12-08/`.

I read the complete new module and test file, DESIGN.md, REGRESSION_CASES.json, REGRESSION_EVIDENCE.json, both retained raw streams, SOURCE_IDENTITY.json, SOURCE_HOST_STATIC.json, SOURCE_CHECKS.json, SCOPE_STATE.json, INTERNAL_REVIEW.md and the review request. I performed only my own inert AST, JSON, byte and hash analysis. No fetched source, fixture, validator, reader, provider or Mac operation was executed by this subreview. No implementation or original evidence was edited.

## Method inventory and retained run reconciliation

The source AST, REGRESSION_CASES.json and all raw unittest progress records identify exactly the same **101 distinct class-qualified test methods**. There are no decorators on the methods, no skipped outcomes, and no missing/extra method identifiers in the log. The inherited `ContractCase` defines assertion/setup helpers and contains no `test_` method.

| Test class | Distinct methods |
| --- | ---: |
| PublicContractTests | 9 |
| ParsingTests | 15 |
| BindingAndSchemaTests | 12 |
| GraphAndRepresentationTests | 27 |
| PathDeclarationTests | 10 |
| OperationTests | 7 |
| BudgetAndNumericTests | 15 |
| SchemaCeilingTests | 6 |
| Total | **101** |

**Counting qualification:** there are 100 distinct normalized method bodies. `PublicContractTests.test_literal_mixed_representation_plan_has_independent_exact_counts` and `BudgetAndNumericTests.test_exact_required_budget_values_are_accepted` both consist of `self.assert_success(self.submit())`. They are equivalent baseline positive controls in different test families. This does not contradict the reported 101 executed methods, but the number should not be described as 101 unique behaviors or independently different proofs. Subtests are likewise not additional unittest methods. This is a factual count distinction, not a material defect or a request to change the suite.

The retained stderr ends with `Ran 101 tests in 0.798s` and `OK`. All 101 progress rows end in `ok`; no failure, error or skip record occurs. REGRESSION_EVIDENCE.json separately records process elapsed time 1.0016995710002448 seconds, normal exit 0, no signal, no timeout, complete separate capture and direct-child reap. The log's test-only duration and the receipt's process duration describe different intervals and do not conflict. Those process facts remain Primary's recorded execution evidence; this subreview independently reconciles the original bytes and identities rather than claiming to have observed that historical process.

| Retained stream | Bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| stdout | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| stderr | 16,638 | `095792f1c475292588a8a8de72a94536b6b62f228e2fab0d646c1b74fb3338e5` | `48ccad3c7bc8584cb6887abbcc86a72d28990beb` |

Both streams match every published pin. Their roles are explicit: unittest intentionally reports progress on stderr; this is not R05 reader output and is not subject to the reader's any-stderr refusal rule. The recorded runtime is Linux CPython 3.12.16, x86_64. The exact two Python files independently parse with Python 3.9 grammar settings, which does not establish a Python 3.9 runtime test or a 3.9–3.14 runtime matrix.

All three source files independently match SOURCE_IDENTITY.json and the identical sourceBefore/sourceAfter arrays in REGRESSION_EVIDENCE.json:

| Original | Bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| runtime_plan_v1.py | 23,528 | `7debe43437098df97fb9b4bee5f8d7cad136090bae34931e1e2ade02dd0ce0b5` | `bad94c52144ca0f1cbbc04966141ae56488d0c08` |
| test_runtime_plan_v1.py | 72,962 | `c3e6d5c207f17eee320cdf92983f3c82f154231f1ee67491a286664cc6618775` | `6f7aaaeed4eea587f07e70137a3b4412bb58909c` |
| DESIGN.md | 17,379 | `0fa6564602cb9f9125a0feb2f7b3f79a788048e2330e52b4ae965d327e70f3a6` | `a616f1b3694492a42037e48715c20b4c6e407b75` |

## Independence of expectations

The principal synthetic profile and expected plan are authored in the test file itself. `literal_plan` at lines 143–183 contains the full ordered 14-operation list and fixed budgets. The expected result keys, fixed binding values, refusal vocabulary and BASE_COUNTS are independently written test constants; they are not imported from implementation-private constants or obtained by calling the implementation's graph/operation/budget helpers.

Inert AST literal extraction independently confirms the principal arithmetic:

- Six objects, sixteen components and fourteen operations.
- Four distinct File acquisitions: 16 + 16 + 8 + 32 = **72 bytes**, including four overflow probes.
- Ancestor metadata 21 + object metadata 27 + absence metadata 17 = **65 metadata operations**.
- Largest acquisition **32 bytes**.
- All fourteen literal expected operations match an independently derived depth/path, object-ID and absence-path ordering.

The baseline includes all six forms: Source, Bytecode, ArchiveMember, BuiltIn, Frozen and NativeImage. It exercises a shared launcher/interpreter object, both file-backed and image-container-backed native forms, and separate File objects with equal digests. The equal digests remain two acquisitions. The input records are deliberately unsorted so that sorting in the validator is independently exercised.

The only attributes accessed on the subject module in the test AST are its two public functions and `subject.json`. The single mock at test line 367 temporarily replaces `json.loads` with a throwing sentinel, and asserts it was **not called** when profile size or depth already exceeded its pre-parse bound. It does not supply a successful parser result, replace a validator predicate or fabricate core validation outcomes. All success/refusal expectations otherwise exercise the public byte-input API.

## Coverage assessment and isolated controls

| Requirement family | Actual tests and assessment |
| --- | --- |
| Pure fixed return contract | PublicContractTests verifies exact result keys, all four false gates, fixed claim/adapter/production values, canonical result <=2,048 bytes, no shared mutable result state, no stdout/stderr and no raw input/exception echo. The adapter has no provider/mock parameter. |
| Expected pin and exact payload types | Exact bytes are required on both sides; a bytes subclass cannot supply custom decode behavior. The external digest rejects non-str and hostile str subclasses, malformed/lowercase/length errors. Changed profile bytes and updated embedded plan digests cannot override the separate original expected pin. |
| Strict parsing | Both payload positions cover exact 131,072/131,073-byte limits; depth 24/25; duplicate decoded keys; invalid UTF-8/BOM/lone-surrogate inputs; valid surrogate-pair behavior; quoted brackets; malformed/nonfinite JSON; node limits counting containers/scalars/keys; decoded UTF-8 string sizes; and huge numeric-token redaction. Boundary-above tests use the appropriate fixed refusal where one isolated rule is intended. |
| Schema and bindings | Missing/extra keys are tested at every relevant profile/plan mapping level. Fixed R05 digests and every provider/installation field have mismatch tests. Identifier/digest grammars and exact integer types include bool/float negatives. |
| Graph and representation | Positive cycles, multiple roots and shared namespace distinctions accompany missing roots/edges/objects/seeds, unreachable components, duplicate IDs/modules, required roles and all six representation relationships. New underscored/dotted module-name positives and malformed/overlength negatives are present. Container locators, seals, members and conflicting duplicate locators are tested. |
| Paths and operation order | Required/extra ancestors, root restrictions, absence/presence conflicts, cross-record IDs/paths, UTF-8 path limits and intentional non-normalization are covered. Exact ordered operations are checked for missing/extra/repeated/reordered entries, unknown/discovery/retry/fallback intents, targets, metadata/byte limits and overflow probes. |
| Budget arithmetic | Positive exact totals, one-below resource budgets, every field's upper boundary/one-above, lower bounds, exact numeric types, chunk/per-object and cleanup/total relationships, equal-digest acquisitions, empty source/bytecode probes, nonempty NativeImage requirements, per-file limit and exact 4-GiB total all have controls. No implementation-derived expected budget helper is used. |
| Structural ceilings | Positive 256 components/objects, 1,024 combined ancestor/absence records, 4,096 edges and 65,536 metadata operations have boundary negatives. The 2,049-operation invalid case explicitly admits multiple possible ceilings and asserts a fixed refusal rather than misleadingly claiming one isolated rejection path. |

The four fixtures called out in INTERNAL_REVIEW.md are consistent with that record. Duplicate Launcher points to the valid launcher File before testing role multiplicity. Duplicate component ID copies a Startup rather than inadvertently creating a second Launcher. The combined ancestor/absence overflow recomputes the plan pin and otherwise aligns added operations/budgets. Total metadata overflow similarly preserves operation ordering and the updated pin, leaving the metadata requirement above its allowed budget. These changes improve isolation rather than weaken the expected invalid-input behavior.

The source-defined structural ceilings can overlap for deliberately invalid declarations; the documented contract promises a fixed refusal, not a universal priority ordering. The suite's generic refusal assertions on multi-defect cases are consistent with that scope. The source checks remain necessary: test-method counts alone are not proof that every schema/path/graph branch has been covered.

## Preserved limitations and disposition

The positive limitation regression at test lines 273–281 deliberately uses fabricated provider/installation identities and no hypothetical real dependency, yet expects structural success with false gates. This accurately tests the intended distinction: consistency of supplied declarations is not their authenticity, actual completeness, current selection or executable admission. The unavailable adapter remains separately checked.

SCOPE_STATE.json and the raw evidence keep candidate binding `BindingBlocked`, runtime/caller qualification `NotEstablished`, the reader decision `NotReady`, PE-01/PE-02/PE-03 missing, and all 25 actual qualification requirements open: twenty Unknown and five Unsupported only by the unchanged R04 recipe. The 101 synthetic methods close zero RA/CQ rows. Container verification's zero explicit File acquisition count is not presented as a bound on provider-internal I/O. Time arithmetic does not become an implemented clock or supervisor.

No new fixture or execution is requested by this report. The parent review owns the authorized exact pure-suite replay and complete Git provenance/preservation proof. `tests_evidence_audit.json` contains this subreview's inert byte/AST/log reconciliation and exact method inventory. The R05 pass, accepted method design, established private anchor/object facts and closed production/Local gates remain outside any change scope.

**Material test/evidence findings: none. Bounded Primary correction request from this subreview: none.**
