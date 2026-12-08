# Independent graph, representation, path, operation and budget subreview

## Bounded disposition

**Supports `PassRuntimePlanValidatorSourceOnly` within this delegated scope. No material implementation deviation from the declared contract was found.** The source validates supplied declarations and does not establish their authenticity, actual completeness, current selection, provider capability or runtime admission.

Reviewed source: `night-outlook/hybridclr_demo@b9296a3866ab42afdde55047d1f64278866dc161`; source tree supplied for the coordinating review is `2dabc16de58a756d0fb56c56d220a8813b31af3d`. Evidence publication: `041c8d38be2714fbe9273f8e37a02827730dedc7`. This subreview consumed the coordinating review's exact GitHub Connector copies; the coordinating review separately owns commit/tree/full-delta and before/after execution proof.

Inspected:

- `Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/runtime_plan_v1.py`, all source, with emphasis on lines 262–579.
- `Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/test_runtime_plan_v1.py`, literal profile/plan and assertion helpers, graph/representation/path/operation/budget/ceiling regressions.
- `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_PLAN_VALIDATOR_R01_2026-12-08/DESIGN.md`, complete declared contract.

All source positions below refer to those immutable originals. No fetched source, probe, fixture, reader or project test was executed by this subreview. The coordinating reviewer may replay the separately authorized pure suite. Only inert source reads and an own AST/hash analysis were performed; the latter is recorded in `graph_plan_static.json`.

## Source-to-contract checks

| Contract area | Source evidence | Independent assessment |
| --- | --- | --- |
| Bounded component graph | `_components`, lines 386–455; design lines 54–65 | At most 256 components and roots, unique component IDs, unique PythonModule names, required roles/seeds, valid roots and resolved edge targets are enforced. Per-record edges and the total edge count are bounded at 4,096. Each component expands once; cycles cannot cause recursive or unbounded graph traversal. |
| Declared reachability versus actual completeness | Lines 432–455; design lines 9, 50, 63–65 | Every component must be reachable from declared roots, and every object must be referenced. Multiple independent roots and declared supersets are intentionally allowed. This proves the declared graph is closed/reachable, not that the installation's true dependencies were inventoried. |
| Representations and containing objects | `_representation`, lines 365–383; design lines 58–62 | Source/Bytecode require File with null container/member; ArchiveMember requires an Archive Container; BuiltIn/Frozen require an Image Container. NativeImage accepts a positive-length File or Image Container. Container IDs must equal the referenced object ID and members must satisfy the bounded relative grammar. Launcher is a NativeImage File at `/usr/bin/python3`; a Container cannot replace that role. |
| Object identity and container consistency | `_objects`, lines 297–334; `_record_id`, lines 283–288; design lines 64, 67–71 | Object IDs are unique, and Container locators are unique regardless of seal equality. File paths share a uniqueness set with ancestors/absences. Distinct object IDs with equal digests remain distinct acquisitions; shared logical roles reference a single explicit object. |
| Canonical absolute and relative declarations | `_path`, lines 262–272; `_member`, lines 275–280; design lines 60, 69, 71 | Exact strings, UTF-8 byte ceilings, control ranges, slash/dot/dotdot/backslash rules and root restrictions match the contract. Container locators are opaque ASCII names, not dereferenced URLs or paths. These checks deliberately do not normalize filesystem case, Unicode or symlinks. |
| Exact ancestry and absence consistency | `_path_records`, lines 337–344; `_path_closure`, lines 347–362; `_validate_profile`, lines 498–507 | The shared ID/path sets and exact parent-prefix closure reject missing/extra ancestors, duplicate paths and any File/absence used as a required directory. `/` is required by every leaf and cannot be declared as a File/absence. Ancestor plus absence records are limited to 1,024. |
| One canonical operation sequence | `_derive_operations`, lines 467–482; `_validate_operations`, lines 513–524 | Ancestors sort by depth then path; objects sort by ID; absences sort by path. Each File contributes exactly expectedBytes+1, each Container contributes a zero-explicit-File-byte verification intent, and all declared metadata counts are retained. Supplied operations have exact keys and exact integer counts before full sequence equality. No omitted/reordered/repeated/discovery/retry/fallback operation can pass. |
| Exact numeric accounting | `_validate_plan`, lines 569–578; `_validate_budgets`, lines 527–553 | Counts are derived from the independently validated profile and exact operation sequence. Metadata is summed across all phases; acquisition bytes include every distinct File and every probe. Integer arithmetic does not overflow or deduplicate hashes. Each supplied budget must meet the actual declared requirement while remaining within its format ceiling. |
| Chunk/time/result cross-bounds | Lines 538–544; design lines 86–94 | Chunk is positive and at most both 1 MiB and per-object budget. Total/cleanup/private-result fields enforce their stated exact integer bounds; cleanup cannot exceed total. The code performs no clock read, sleep, observation or supervision. Actual enforcement and acquisition feasibility remain provider obligations. |
| Abstract Container costs | Module documentation lines 1–6; `_derive_operations` lines 478–479; design lines 13, 84 | `VerifyContainer.byteLimit == 0` means no explicit File acquisition in this format. It is not evidence that real seal validation reads no data. Real provider I/O and evaluator dependencies remain open PE inputs; the implementation does not claim otherwise. |

The maximum derived operation list is additionally bounded by the accepted profile ceilings: at most 256 objects plus at most 1,024 ancestor/absence records. The separate 2,048 supplied-operation ceiling is a format ceiling, not permission to add operations beyond the exact derived sequence.

## Test expectation independence and arithmetic

The principal fixture at test lines 81–183 does not call the subject's graph/path/operation helpers to derive expected values. Its 14 operation records and budgets are literal, and its expected result counts at lines 55–61 are independently stated. The source-host fixture deliberately exercises all six representation forms, a shared launcher/interpreter object, distinct equal-digest File objects, Image and Archive Containers, unsorted declarations, ancestors and absences.

Independent arithmetic from that literal fixture is:

- Four File acquisitions: 16 + 16 + 8 + 32 = **72 bytes**, including four overflow probes.
- Ancestor metadata: 1 + 4 + 2 + 6 + 5 + 3 = **21**.
- Object metadata: 3 + 4 + 5 + 6 + 7 + 2 = **27**.
- Absence metadata: 9 + 8 = **17**.
- Total metadata: 21 + 27 + 17 = **65**.
- Six ancestors + six objects + two absences = **14 operations**, for **6 objects and 16 components**.

Relevant test classes contain 27 graph/representation methods, 10 path methods, seven operation methods, 15 budget/numeric methods and six schema-ceiling methods. These are source inventory counts, not executions by this subreview. The root reviewer owns the exact 101-method replay and raw streams.

Focused expectations cover cyclic graphs, independent roots, missing roots/edges/seeds, unreachable components, wrong forms/containers/members, duplicate locators, parent/absence conflicts, lexical normalization limits, every operation target/count/order, one probe per File and the Container abstraction. Budget tests adjust dependent valid fields when isolating an upper/lower boundary. Particularly useful controls include:

- Literal equal-digest File accounting and under-budgets of 68, 56 and 71 against the required 72 (lines 1113–1121).
- Zero-byte Source/Bytecode retaining one probe each, with exact 42-byte total and a failing 41-byte budget (1123–1133).
- Zero-byte NativeImage refusal even after plan totals are updated consistently (1135–1143).
- Exactly 1 GiB per-file acquisition including its probe, and exactly 4 GiB aggregate acquisition (1145–1168).
- 256 components and 256 objects, 1,024 combined path records, 4,096 dependency edges and 65,536 metadata operations, each with a nearby refusal case (1205–1307).

The 2,049-operation test expressly allows multiple applicable ceilings rather than claiming it isolates one particular reason (1309–1315). This is accurately scoped in its source comment. It does not replace the exact-sequence regressions, which separately exercise reordered, missing, extra and repeated operations on the small valid fixture.

## Inert counterexamples adjudicated

These are logical source scenarios, not executed probes or actual provider events. Each is rejected or explicitly accepted only within the stated declaration-only limitation; no new material defect remains.

| Scenario | Source result and reasoning |
| --- | --- |
| An unknown component is reachable only through a nonexistent dependency. | `ReferenceInvalid`: all edge targets resolve before traversal, lines 438–440. |
| A disconnected cycle contains all the omitted modules but is unreachable from the declared roots. | `DeclaredCoverageInvalid`: bounded traversal terminates and reached IDs must equal all component IDs, lines 446–455. |
| A second root is used to include a disconnected declared superset. | Structural acceptance is intentional when all other rules hold. It conveys no actual dependency completeness or authenticity; design lines 9 and 63 explicitly allow this declaration shape. |
| Two distinct equal-digest Files are accounted as one read or their probes are omitted. | `PlanOperationMismatch` for changed operation sequence/limits, or `BudgetInsufficient` for insufficient aggregate budget. Object-ID traversal and expectedBytes+1 preserve both acquisitions, lines 474–479 and 545–553. |
| A Source component references a sealed Image Container, or a Frozen component references an Archive Container. | `RepresentationInvalid`, lines 369–380. |
| A second Container uses an existing locator with a different or equal seal. | `RepresentationInvalid` before component traversal, lines 326–328. Role sharing must use the existing object ID. |
| `/a` is a File or absent leaf while another declared leaf is `/a/b`. | Parent closure requires `/a` as an ancestor; declaring it conflicts in the shared path set, while omitting it fails exact closure, lines 291–294 and 347–362. |
| An extra unrelated ancestor is included as an exploratory metadata observation. | `PathDeclarationInvalid`: required parent prefixes must equal the ancestor set, lines 361–362. |
| A budget equal to the correct numeric value is supplied as bool or float. | Refused by exact-int checks before accounting/equality, lines 129–131, 519–522 and 536–541. |
| A plan adds a retry, discovery operation, larger probe or different metadata count while keeping aggregate totals valid. | `PlanOperationMismatch`: exact canonical sequence equality is required after type checks, lines 513–524. |
| Real container verification has additional I/O, or an actual runtime needs an undeclared dependency. | No actual qualification follows from structural success. The module and design explicitly leave both facts unproved, and fixed admission gates remain false. This is a preserved limitation, not a claim that the validator detects external facts. |

## Remaining limits and ownership

This review does not authenticate the supplied observer/provider/installation declarations or infer a current selected dependency graph. It does not implement the unavailable adapter, bound actual Container-internal I/O, establish physical path identity, enforce deadlines, or close PE-01/02/03 or any RA/CQ row. Those remain actual candidate inputs and obligations under the accepted method.

No Mac path, private anchor, archive, reader, provider fixture or Local record was accessed or executed. No repository original was modified. Existing R05 acceptance and the accepted generic method are preserved. **No bounded Primary correction is requested from this graph/plan subreview.** Production and all Local authorization gates remain closed; parent integration/publication is the stopping point.
