# Independent successor design and implementation-plan review

Date: **2026-11-30 (America/Los_Angeles)**  
Role: independent source/design reviewer, separate from Primary Implementation and physical Local execution  
Disposition: **PassSuccessorDesignOnly**  
Reviewed packet: **`0b4018c70f640e9143f2d93b44724a2b5167f724`**  
Inspected retained source baseline: **`2c83dc916c5ef68a9f791b1fe612330a068f400f`**

## 1. Decision and scope

**The published successor design and four-stage implementation plan pass this independent, source-only design review.** No material in-scope contradiction, preservation failure, identity mismatch or authority promotion was established. The eight questions in the [independent request][REQUEST] are answered below against actual retained source, the complete packet and fresh GitHub Connector metadata. Primary's internal peer review was treated as supporting material, not as the independent decision.

This accepts a proposed design. Successor implementation, normalized-policy consumption, successor AP5 compatibility, final executable closure and every planned verification case remain unestablished. **All 63 matrix rows remain `Planned_NotRun`; S1 is not authorized by this review.** The user must separately instruct continuation under the reviewed plan. The review does not authorize a production source freeze, executable E, runner activation, Q publication, approval repinning, Local admission, Unity/native/Player work, evidence promotion or the Human Review Gate.

One nonblocking implementation-review attention note is retained: **P-N01, complete C/I finite-value validation before either observer**. The new S4 composer must explicitly preserve that boundary. The packet's S1 compiler checks and unchanged AP6 R2 tests cannot establish it for new code. Section 10 explains the source evidence, why this is an implementation obligation rather than a demonstrated design contradiction, and the future evidence required.

The user's latest handoff expressly requests an additive, clearly labeled source-only result in `LOCAL_VALIDATION.md`. That authority resolves the packet's instruction to leave Local-owned records unchanged unless separately requested. This publication adds that source-only entry and preserves the complete prior body. It does not report physical Local validation. `WEB_TO_LOCAL.md` and `RETURN_TO_WEB.md` are unchanged by the independent publication.

Companion evidence: [INDEPENDENT_EVIDENCE.json](INDEPENDENT_EVIDENCE.json). It contains the complete 63-row inventory, all 276 inert provenance comparisons, source/document hashes, source-derived lifecycle facts, preserved identities, eight question adjudications, P-N01 and 16 additional reasoned-only scenarios. Those counts are not executed subject tests.

## 2. Exact identities and review method

### 2.1 Distinct source, documentation and publication identities

| Role | Commit | Tree / interpretation |
|---|---|---|
| Accepted AP8 CI-tested source T | `6ecef5766809a1b2aebf74314931b565919ebbcb` | `40a75e3d6b10eb037b95941df50c6467a09b5ef0`; historical AP8 implementation |
| AP8 Primary documentation child | `bc012a30385dcd9e7fa9aa24a13579579af68f34` | Sole child of T; documentation/evidence |
| B, accepted AP8 independent publication and inspected retained source baseline | `2c83dc916c5ef68a9f791b1fe612330a068f400f` | `576d2f6766aa87f10fe70189c24388e5042001b0`; sole child of the AP8 Primary child |
| M, reviewed successor design packet | `0b4018c70f640e9143f2d93b44724a2b5167f724` | `2efff020e461d725c1dee0c52429a999a274f7b4`; sole child of B |
| Independent publication containing this report | Resolved externally from Git | Must be a documentation-only sole child of M with the exact five-path delta in section 13; it is not a tested implementation |

The M/B commit objects, the AP8 ancestry and the complete B-to-M comparison were retrieved through the Connector. M has exactly one parent, B. The compare returns one commit ahead, zero behind, eight additions, three modifications and zero deleted lines. None of these later documentation commits becomes a CI-tested source merely because it contains the accepted code. [M commit][MCOMMIT] · [B-to-M compare][COMPARE] · [retained AP8 independent decision][AP8REVIEW].

All four feature branches are `codex/assembly-shadow-r01b-h1`. Fresh pre-publication reads matched:

| Repository | Reviewed feature head |
|---|---|
| `night-outlook/hybridclr_demo` | `0b4018c70f640e9143f2d93b44724a2b5167f724` |
| `night-outlook/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` |
| `night-outlook/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` |
| `night-outlook/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` |

Repository metadata matched the four canonical HTTPS remotes. These are remote Git observations. The historical `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/` paths remain physically **Unverified**. No physical checkout, installed SDK, namespace, host or credential condition was inferred from them.

### 2.2 What was actually done

The review began with the current immutable README and `Handoff/WEB_TO_LOCAL.md`, then read the complete request, Primary report, source audit, design, plan, matrix and evidence JSON. Three read-only review tracks examined lifecycle/consumer semantics, plan/qualification topology and provenance/preservation. The final reviewer integrated their evidence and independently inspected the decision-critical writer, compiler, AP5 and AP6 R2 boundaries. All retained source observations refer to B unless expressly identified otherwise; source and all other non-Docs root entries are identical in M.

Permitted processing consisted of reviewer-authored inert text, JSON, AST and byte/hash analysis over Connector-returned snapshots. Git blob IDs were recomputed over `blob <byte-length> NUL <exact bytes>`; SHA-256 and byte lengths were computed independently. AST inspection examined syntax and literal values without importing or executing the subject modules. Stored scripts, functions, tests and counterexamples were never run. No CI was dispatched, no repository checkout was used for execution, and no Local preview/admission or Mac/Unity/native/Player/Q operation occurred.

The provenance track completed **276 inert comparisons**, all matching expected values. Independent source/AST analysis also established the lifecycle sets, nine legacy top-level fields, 77 scalar leaves and 94 retained writer test definitions. These are document/source facts, not a new 94-method test result. The matrix was counted independently twice and remains 63 planned cases, not a forecast of unittest method or subtest counts.

The Connector's file wrapper returned metadata but no inline body for the large `LOCAL_VALIDATION.md`. An exact blob read returned its full **1,268,329 bytes**, and independent hashing reproduced its path blob. Complete prior bodies were used for preservation checks; there was no truncation-based edit. Initial shorthand-path GETs that returned 404 and two reviewer-only processing issues were corrected before their results were used. They produced no subject execution or unresolved evidence gap.

Existing Actions metadata for `head_sha=M` returned zero runs at review time. No successor raw CI log or successful successor test claim exists in this packet. The retained AP8 report records historical **312 host / 315 CI methods** at T; those logs were not rerun or newly requalified here, and their outcomes are not assigned to M or the successor. [Primary report][PRIMARY] · [Primary evidence][PRIMARYEVIDENCE] · [AP8 decision][AP8REVIEW].

## 3. Question 1 — V2 split and genuine compiler-to-operation consumption

**Accepted as a design requirement; implementation proof remains NotRun.** A separate V2 contract is justified by actual retained source. The V1 adapter permits seven lifecycle names and omits `FAILURE.json`. The retained writer can create that eighth name. More importantly, the AP8 compiler contains its own exact expected adapter literal and compares the complete parsed adapter against it after authenticating supplied original bytes. Repinning an edited V1 data file cannot extend that accepted semantic contract. The selected V2 compiler, adapter, writer and entry preserve the accepted V1 files and their earlier claims. [Adapter lines 25–33][ADAPTER] · [compiler lines 121–156 and 395–419][COMPILER] · [DESIGN lines 30–68][DESIGN].

The new pure compiler is required to retain original immutable byte inputs, authenticate all pins before parsing, reject duplicate keys and non-finite values, use exact types/keys/ordered lists, and preserve the legacy nine-field/77-leaf mapping. The unresolved legacy source placeholder is not silently converted into authorization. The compiler's normalized output distinguishes lifecycle, final, manifest, failure, publication and uncertainty policy rather than widening an old success claim. The old AP8 report continues to state that accepted-runner consumption, closure inclusion and actual output observation were not established. [Compiler lines 339–364][COMPILER] · [DESIGN lines 47–68][DESIGN].

The actual retained writer calls its legacy `read_plan`; it does not invoke the AP8 compiler. The proposed `read_bound_plan` must call the genuine pinned V2 compiler on the selected original plan/adapter bytes. The operation specification and canonical policy digest must derive from that normalized result. Writer filename choices, final roster, manifest membership and failure classification must derive from or exactly agree with it. Calling the compiler and discarding its result is expressly insufficient. A caller-supplied successful report or a parallel literal dictionary is also insufficient. Original code and input identities remain separate from the normalized digest. [Writer lines 120–184 and 396–429][WRITER] · [DESIGN lines 99–107][DESIGN].

The captured-configuration observer must select a single verified snapshot, authenticate its expanded code/data/helper graph, initialize the actual bound callables, pass the original selected bytes and report nested activity truthfully. The separate profile consumer remains genuine. A future synthetic writer fixture must revalidate original bound bytes through the real boundary before output preparation; the read-only configuration observation itself grants no write permission. S1 owns pure semantics, S2 owns the actual consumer/writer/inspector and S4 owns genuine configuration/composition integration. [PLAN lines 30–52 and 74–84][PLAN] · [matrix AC-01–AC-08][MATRIX].

This is a concrete data-flow contract capable of distinguishing real consumption from lookalike success. It is not yet evidence that new code implements that contract. The accepted AP4 or AP8 result cannot supply the missing successor observation.

## 4. Question 2 — eight lifecycle names, five finals, four manifest members

**The three sets are complete and consistently separated in the selected design.** Inert AST inspection of the retained writer finds seven exclusive-write names plus one rename destination. Its actual success inspector requires five final files, with four non-manifest files described by the manifest. The source and proposed classification agree:

| Lifecycle name | Successful final roster | Manifest member | Meaning / restriction |
|---|---|---|---|
| `INCOMPLETE.json` | No | No | Presence vetoes success, including malformed marker contents |
| `ADMISSION.json` | Yes | Yes | Actual bound admission product |
| `CELLS.json` | Yes | Yes | Exactly the ordered 18 real D5 cells; no coverage promotion |
| `POSTFLIGHT.json` | Yes | Yes | Actual bound postflight product |
| `MANIFEST.json` | Yes | No | Four unique other final members; no self-entry |
| `LOCAL_BATCH_STAGING.json` | No | No | Pre-publication staging; presence vetoes success |
| `LOCAL_BATCH_RESULT.json` | Yes | Yes | Final rename destination and bound result product |
| `FAILURE.json` | No | No | Optional, incomplete pre-unlink failure diagnostic; prohibited in success |

The exclusive writes occur at writer lines 754, 761, 766, 777, 797, 810 and 857; the final rename is at 831–832. The success inspector's exact roster and four-member check are at 646–676. The manifest initially describes expected final bytes before the final pathname exists, explicitly as expected-only evidence. A correct anticipated hash is not proof of publication. [Retained writer][WRITER] · [DESIGN lines 57–85][DESIGN].

The new inspector must check actual projected products, the versioned product kind, admission/postflight/contract bindings and every ordered cell. It must reject extra or missing final entries, marker/staging presence, duplicate/missing manifest members, mismatched sizes/hashes and evidence promotion. This is a new proposed requirement; it does not retroactively claim that the old V1 inspector already supplies every V2 binding. Matrix SC-08 explicitly adds the reverse-version check: the retained V1 inspector must reject a V2 product. [DESIGN lines 109–126][DESIGN] · [SC-01–SC-09 and SC-08 amendment][MATRIX].

`FAILURE.json` is permitted as a possible failure write, not required as proof that every failed operation was recorded. Its inclusion in lifecycle policy cannot make it a sixth success file or a fifth manifest member. These distinctions resolve the source-audit mismatch without widening accepted V1 semantics.

## 5. Question 3 — partial roots, missing diagnostics and uncertain outcomes

**The design conservatively separates effects, recorded observations and unknown state.** The retained writer arms creation before `mkdir` and records successful return afterward. It then opens the root. A recorded creation followed by open failure can leave an empty consumed root, with no `INCOMPLETE.json`. An effect followed by interruption before recording may leave creation unknown. The subsequent pathname cannot restore ownership or justify reuse. [Writer lines 744–760, 896–900 and 1034–1050][WRITER] · [DESIGN lines 83–93][DESIGN] · [WL-04, WL-08–WL-11 and WL-20][MATRIX].

Failure handling attempts diagnostics only when creation is recorded, commit is not recorded and final veto removal has not been attempted. File creation and ledger refresh are best effort. Consequently, neither a missing diagnostic nor a missing ledger entry proves that no root, write or failure existed. A partially populated ledger is not an exhaustive current inventory. The design preserves these distinctions, and the matrix adds explicit initial-marker failure coverage that is not present in retained writer test 60's later-write fault range. This observation concerns test definitions, not a rerun or demonstrated current failure. [Writer lines 850–870][WRITER] · [retained tests lines 751–779][WRITERTESTS] · [SOURCE_AUDIT][AUDIT].

The success path checks staging bytes, fsyncs, closes the parent descriptor, rechecks the root binding, performs ordinary rename, fsyncs the root, rechecks the path, attempts final veto removal, records commit and performs a final path check. There is no no-replace rename primitive and no directory fsync after final veto unlink. The proposal therefore retains visible publication under a separately qualified namespace. It does not promise crash durability, exclusive ownership, no-overwrite semantics or continuous custody from this code sequence. [Writer lines 808–844][WRITER] · [DESIGN lines 43 and 91–93][DESIGN] · [SC-09 / RA-10][MATRIX].

After the final unlink attempt, the writer performs no diagnostic product writes. If the unlink took effect but commit recording did not, publication remains uncertain. If commit was recorded but a subsequent path/close observation failed, the known commit fact and uncertain later observation remain distinct. A new success/status file after unlink would change those semantics; the selected design disallows it. [Writer lines 839–895 and 1004–1032][WRITER] · [DESIGN section 7][DESIGN].

The command boundary is separate again. The CLI records writer entry before invocation; an unrecorded return is not proof that the writer did nothing. JSON output and flush can fail after products were sealed. A full success-shaped JSON message may already have escaped before a flush error; stderr may also be unavailable. A later valid structure cannot establish earlier process return, exit status or response delivery. The matrix correctly includes late return, stdout, stderr and partial-delivery cases without repair, replay or authority inference. [Writer lines 927–960, 991–996 and 1052–1073][WRITER] · [retained tests 82–84 and 90][WRITERTESTS] · [AC-09 / RA-04–RA-07][MATRIX].

## 6. Question 4 — physical completion, hypothetical conformance and authority

**The selected projection makes the required distinctions.** A V2 inspector observes actual bytes/entries and emits a versioned structural result. Semantic conformance to a proposed outcome remains a different result. Command completion additionally requires trustworthy invocation, return and response observations. Authorization remains an independent decision based on exact executable review, explicit user approval, Q and physical prerequisites. [DESIGN lines 109–126][DESIGN].

The proposed projection specifies the provenance of fields such as `oneUseOutputCount`, `runtimeEvidence`, `nativeBuildAndLink`, `D5LocalValidation`, `H2Passed` and cells. They cannot be invented from the old CLI's returned object or inferred from a five-file directory. The physical consumer checks actual admission/postflight/manifest/result bindings and rejects contradictory observations. Unperformed native, Unity and Player work remains unperformed; all `D5-C01` through `D5-C18` cells remain `NoCoverage`/`NotRun`. [SC-06–SC-08 / RA-01–RA-12][MATRIX].

The current writer's approval constant is literally `None`. Its direct sealing gate validates the executable envelope, and execute mode rejects before reading user-supplied envelope paths while approval is closed. The custody authority's separate approval constant is also `None`. Source-only compiler/configuration reports do not supply either approval. S1–S4 keep those production gates closed; private synthetic fixtures must explicitly disclose host/source/approval doubles and cannot expose a public bypass. [Writer lines 47, 454–476, 715 and 974–982][WRITER] · [custody authority line 25][CUSTODY] · [PLAN lines 26, 50 and 84][PLAN].

The plan's positive writer fixtures and read-only composition fixtures are intentionally different evidence obligations. A real compiler result alone does not authorize writing; a synthetic writer product alone does not qualify production configuration, command success or physical custody. This division is sufficient for a bounded design, provided future evidence preserves those actual fixture boundaries.

## 7. Question 5 — versioned qualification boundaries and exact AP5 reuse

**Separate V2 qualification policies are justified by fixed retained source contracts.** They are not satisfied by new blob pins alone:

| Retained boundary | Actual source constraint | Selected successor obligation |
|---|---|---|
| AP1 publication | Fixed R5 writer path/blob, exactly one closed assignment transformation, sole parent and complete two-path delta | Separate V2 publication policy for the new writer and designated proposal E |
| AP2 closure | Four fixed files plus writer/proposal form an exact six-artifact selection | New complete runtime/data inventory and authenticated helper graph |
| AP3 imports | Three fixed module paths, exact six-record roster and specific direct imports/owners/bindings | New exact private bootstrap and import routing for V2 modules |
| AP4 configuration | Only old writer `read_plan` and retained `checked_profile` | Genuine `read_bound_plan`, nested pinned compiler and normalized operation/digest |
| AP6/AP7 composition | Fixed helper pins, joins, consumer roster and child schemas | New exact schemas, complete child validation and full post-configuration comparison |

These conclusions come from the real AP1 transformation/audit, AP2 catalog, AP3 authentication/bootstrap, AP4 consumer selection and AP6/AP7 schemas, not from filenames or Primary's summary. [AP1 lines 30–35, 135–145 and 419–440][AP1] · [AP2 lines 37–42 and 232–270][AP2] · [AP3 lines 35–60, 177–201 and 234–292][AP3] · [AP4 lines 31 and 173–214][AP4] · [AP6 lines 23–25 and 197–215][AP6] · [AP7 lines 20–45, 282–312 and 441–464][AP7].

The design therefore names separate V2 publication, closure, imports, configuration, identity/configuration and post-configuration policies, in addition to the semantic/compiler/writer work. Helper identities belong in the external complete descriptor. Merely inheriting files in a Git tree does not select, authenticate, import or consume them. Complete child reports must be validated before a parent marks a stage complete; rejected or partial stages must preserve already observed activity without promoting it. [DESIGN lines 131–149][DESIGN] · [PLAN lines 58–84][PLAN].

**AP5 has a narrower candidate reuse path.** Its unchanged public observer authenticates original I bytes, loads pinned AP2, which loads pinned AP1, then uses their Git/topology/location primitives. That identity-observation path does not invoke AP2's old six-artifact closure or AP1's old publication audit. This supports conditional reuse of the identity-only projection, but it retains all exact I schema, four source roles/ref, separate runner ref, sole-parent, location and administrative-root requirements. The transitive accepted AP2/AP1 dependencies remain part of the final helper binding. [AP5 lines 116–168, 205–266, 334–346 and 443–480][AP5] · [AP2 lines 117–143][AP2].

AP5's existing candidate-module accounting names only three old modules. It cannot account for the new V2 module set. The outer V2 observer must add that accounting while preserving the old I projection. C owns successor-specific configuration bindings; I remains the compatible identity proposal. If any exact role/ref/schema/location/admin-root/parent requirement is incompatible, S4 must stop and return to design. It may not silently broaden AP5, drop fields, substitute a report, or relabel old acceptance. PI-07/PI-08 require actual future positive and negative compatibility evidence. [DESIGN lines 145–149 and 181][DESIGN] · [PLAN line 78][PLAN] · [matrix PI-07/PI-08][MATRIX].

This is a coherent conditional design. **AP5 successor compatibility has not been executed or established.** Repeated readers and full comparisons do not establish atomicity, exclusion of change-and-restoration, continuous custody, interpreter attestation or future currency. Those limitations remain explicit.

## 8. Questions 6 and 7 — publication order and final descriptor refresh

### 8.1 Closed fixture E and acyclic dependencies

**The selected H/E/A/C/I/Q order has no future/self-pin requirement.** The design fixes which objects may depend on already known objects:

| Object | Time and binding | Explicit limit |
|---|---|---|
| H | Frozen candidate source after relevant tests and independent review | No self-commit or future A/C/Q pin embedded in H |
| E | Created after H; binds known source tuple and operation/contract policy | No A or Q pin; S3/S4 E is a closed proposal fixture |
| A | Distinct-ref sole child of H | Exact two-path change: one writer literal substitution and one new E file |
| C / I | External original-byte proposals after A | C covers final runtime/data/helpers/imports/consumers/locations; I retains exact AP5 projection |
| Q | A later production approval stage after concrete inputs, executable review and explicit user decision | Not implemented or authorized by S1–S4; publishing Q/handoff cannot advance H/A |

The designated fixture E is exactly `Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication_proposal_v2.json`, kind `R03D5BActivationPublicationProposalV2`. It must be absent in H, new and regular/non-executable in A. A's other change is the one permitted writer approval-literal substitution. The complete tree delta, not just two inspected file contents, must be checked. [DESIGN lines 173–189][DESIGN] · [PLAN lines 60–68][PLAN].

A fixture literal equal to E's hash does not convert a proposal into an executable envelope. PI-03 requires the executable parser to reject that proposal kind even with the matching literal. S3/S4 use closed temporary Git fixtures and do not publish production runner or approval refs. No production E/Q protocol, revocation system or custody qualification is smuggled into a source-only fixture. [DESIGN lines 179–185][DESIGN] · [PI-03, PI-10, PI-11 and RA-12][MATRIX].

This distinction also avoids treating H, the future candidate freeze in the design, as the currently inspected historical baseline B. No future H/A/C/I/Q value is supplied by this independent report.

### 8.2 S3 descriptors cannot be reused unchanged after S4

**The plan explicitly requires regeneration and affected-policy rechecks.** S3 binds its then-existing runtime/data/helper graph, with verifier identities in external C after those sources exist. S4 adds actual configuration/composition helpers and must construct fresh final C/I, rerun affected S3 publication/closure/import checks and review dependent policies and pins. Earlier intermediate passes remain tied to their own source revision. Any source correction invalidates downstream bindings and requires a fresh sequence. [DESIGN lines 149 and 187–189][DESIGN] · [PLAN lines 64–66 and 80][PLAN].

Reusing an earlier S3 descriptor after new S4 helpers exist would violate the committed plan. The final descriptor must include the complete final executable and data graph and the exact declared helper relationships, without verifier self-pinning or placeholders for future artifacts. This is a specified future gate; this design review does not claim such a final descriptor currently exists.

## 9. Question 8 — stages, commands, case coverage and review stops

**The four-stage plan and 63-case matrix support the selected design-only scope.** Each stage has concrete files, a bounded responsibility, required evidence and an independent stop. Later implementation requires the user's continuation after the relevant review. [PLAN][PLAN].

| Stage | Planned work | What that stage cannot establish by itself |
|---|---|---|
| S1 | Separate V2 compiler/adapter, semantic tests and a separate workflow | Actual writer consumption, closure, configuration or permission |
| S2 | Closed V2 entry/writer, genuine compiler consumption, physical product inspector and command projection | Complete publication/import/configuration qualification or physical Local permission |
| S3 | V2 publication, closure and import policies; temporary real Git fixtures | Final S4 helper roster, actual configuration/composition or production activation |
| S4 | V2 configuration, identity/post-identity composition, unit work and two new integrations; final descriptor refresh | Q, physical namespace/custody, production HTTPS qualification, Local/runtime authorization |

Eight future unit commands use isolated Python options `-I -S -B`. The plan names two future integration entries and requires their exact setup/commands and pinned inputs in S4 evidence; it does not invent runnable Mac commands today. S4 also requires retained source suites and all three retained AP6/AP7 integration methods at the actual final source and pinned siblings. Historical AP8's 315 CI methods are not a substitute for a fresh method inventory. [PLAN lines 82–107][PLAN].

The complete row inventory, including source line, future test-file mapping, genuine/doubled boundary, expected facts and amendments, is embedded in the companion JSON:

| Group | Rows | IDs | Main obligation |
|---|---:|---|---|
| SC | 9 | SC-01–SC-09 | Semantic contract, exact physical roster, cells, versioning and visible-only claims |
| AC | 10 | AC-01–AC-10 | Genuine compiler/consumer data flow and bound original bytes |
| WL | 20 | WL-01–WL-20 | Writer lifecycle, fault boundaries, partial/unknown roots and one-use scope |
| PI | 12 | PI-01–PI-12 | Publication, inventory/import topology, AP5 reuse and deferred approval dependencies |
| RA | 12 | RA-01–RA-12 | Reporting, response uncertainty, authority and no evidence promotion |
| **Total** | **63** | **63 unique IDs** | **Every row remains Planned_NotRun** |

All rows map to known future-file keys, supply boundary/expected-fact descriptions and match the packet's ten proposed unit/integration filenames. Those ten future files are absent from the current D5Local source directory. S2 owns physical-consumer checks even when the matrix groups them with semantic cases. The separate SC-08 reverse-version amendment and WL-01 private-approval-double amendment are included in the inventory and must survive future method mapping. [Matrix lines 60–66, 72–158 and 162–164][MATRIX].

The matrix forbids a successful dictionary double from proving actual compiler or writer integration. Private synthetic host/source/approval doubles are permitted only where disclosed as fixture dependencies. Configuration-only composition is read-only, while separate synthetic writer cases use actual V2 writer functions and original-byte revalidation. Future exact-source evidence must count actual executed methods and show those boundaries; 63 rows do not imply 63 passing methods. [PLAN lines 84–88][PLAN] · [matrix AC-02 and WL-01 amendment][MATRIX].

PI-10/PI-11 retain later Q/custody obligations as explicit dependencies without authorizing their production implementation during S1–S4. Every stage remains capable of returning for correction. No future test execution, changed approval, production fixture or later milestone is inferred from this pass.

## 10. Findings and additional independent reasoning

### 10.1 Material findings

**None established within the requested design-only scope.** There is no material ReturnRequired request. This says nothing about unimplemented successor correctness or a future physical execution result.

### 10.2 P-N01 — complete C/I finite validation before either observer

**Disposition: nonblocking implementation-review obligation for S4.**

The corrected retained AP6 implementation validates finite values over the complete C and I objects before validating proposal/shared joins; the relation finishes before either AP5 or configuration observer begins. This is an established source ordering at AP6 lines 197–215 and 355–357. [Corrected retained AP6][AP6].

DESIGN line 51 expressly requires finite JSON for the S1 semantic compiler. DESIGN line 147 requires original C/I pins before initialization, exact common joins and successor-only binding validation before AP5/configuration. PLAN line 78 requires complete child-report validation, which is downstream. Neither statement expressly repeats the complete finite-value C/I pre-observer invariant for the new composer. Those are different boundaries. [DESIGN][DESIGN] · [PLAN][PLAN].

Complete V2 schema/binding validation before the calls can satisfy that invariant without prescribing AP6's exact traversal. No necessary contradiction in the selected design has been established. Nevertheless, **S4 source review must verify that malformed or non-finite values anywhere in the original C/I, including an unshared closure subtree, reject before either observer**, with a closed, serializable rejection and truthful partial progress. Map these cases to actual new-composer tests. S1 finite parsing and retained AP6 tests alone do not prove this behavior in a new module. This note is not a claim that such a test exists or passed, and it does not reopen the corrected AP6 decision.

### 10.3 Additional reasoned-only cases

These are independent analysis, not executed counterexamples, new passing tests or evidence of failures in nonexistent V2 code. Each is addressed by the selected requirements or an explicit limit. All remain `Reasoned_NotRun` in the companion evidence.

| ID | Combination examined | Required interpretation / design connection |
|---|---|---|
| LC-R01 | `FAILURE.json` write completes, but ledger refresh fails | An earlier ledger is incomplete; absence from it is not proven file absence. Keep created/partial facts. WL-11; writer 854–868. |
| LC-R02 | Complete success JSON escapes, stdout flush and stderr both fail, and later structure is valid | Retain structural success separately from failed/unknown delivery and terminal outcome. No replay or authority. AC-09 / RA-04 / RA-05. |
| LC-R03 | Different original bytes normalize to equal policy digests | The normalized digest cannot substitute for original-byte/code provenance. DESIGN 49–51/105; AC-05. |
| LC-R04 | Nested compiler completes, then the public consumer rejects derivation/provenance | Preserve nested activity without declaring the outer consumer complete or authorized. DESIGN 99–105/147. |
| LC-R05 | An operation representation changes after compilation and before writer use | Bind/detach or revalidate original bytes and exact scope; an earlier digest is insufficient. AC-05/AC-06. |
| LC-R06 | A root-open or descriptor-close effect is not recorded before interruption | Preserve known creation and uncertain cleanup; do not recover ownership or retry blindly from pathname state. WL-08/WL-17. |
| LC-R07 | Individually correct inspector reads straddle unrelated changes | Captured structure is not an atomic snapshot, continuous custody or durability proof. DESIGN 43/93/197; PI-11. |
| LC-R08 | Creation was uncertain, but the root is later absent | Later absence cannot erase the consumed-attempt fact or supply reuse permission. Cross-invocation enforcement belongs to later approval/revocation/custody work. WL-04/WL-20. |
| CE-P01 | A new V2 writer is passed to the unchanged AP1 transformation | Its fixed R5 source cannot qualify V2 publication; use the separately reviewed V2 boundary. PI-03. |
| CE-P02 | New files are inherited but omitted from old AP2/AP3 selection | Tree presence is not authenticated selection/import; the complete new catalog is required. PI-04–PI-06. |
| CE-P03 | Old AP4 success is offered as proof of compiler use | Its old plan/profile consumers never prove new nested compiler data flow. AC-01–AC-07; PI-09. |
| CE-P04 | I is broadened or old AP5 module accounting is reused for new names | Preserve exact I/AP5 compatibility and require outer V2 accounting; otherwise stop S4. PI-07/PI-08. |
| CE-P05 | S4 reuses an unchanged S3 C/I after adding helpers | Regenerate the final descriptor and recheck affected S3 boundaries. PLAN 80. |
| CE-P06 | Proposal E's hash matches a fixture approval literal | Closed proposal kind must still reject execution; a hash does not confer semantic authority. PI-03 / RA-12. |
| CE-P07 | A lookalike policy/report replaces genuine compiler output | Require actual bound invocation and derivation; old AP8 acceptance remains old semantics only. AC-04–AC-07/AC-10. |
| CE-P08 | A source correction retains old downstream passes/pins | Restart dependent bindings and evidence at the corrected source; no transfer of acceptance across revisions. DESIGN 187–189. |

The full machine records preserve source/design references and the reasoning status for each case. None authorizes reproduction or additional work in this task.

## 11. Provenance and preservation results

### 11.1 Exact reviewed packet

The complete B-to-M changed set equals the eleven paths declared by Primary: eight new packet documents and additive prefixes to README, CURRENT_STATUS and WEB_TO_LOCAL. All are under `Docs/AssemblyShadow`. The compare has no deletion. No source, test, workflow, package, project, native or build path changes. [Complete compare][COMPARE] · [Primary evidence][PRIMARYEVIDENCE].

| Packet file at M | Bytes | Independently reproduced Git blob |
|---|---:|---|
| `DESIGN.md` | 19358 | `032949353b009e662934028f82ece2db0bb2a096` |
| `EVIDENCE.json` | 19328 | `fbb3e58cbf2c431d116d7a979f1453c876b361a9` |
| `INDEPENDENT_REVIEW_REQUEST.md` | 3332 | `c9a31046d9aa14fca02ee9720f6020df7046cd32` |
| `PLAN.md` | 11713 | `ddb4bc1296b7dfe8574629e00ce656c1ae0dc867` |
| `PRIMARY_REPORT.md` | 5237 | `3c32af2ae2235dd295c3394b0f5ad784ae348265` |
| `README.md` | 2517 | `6d6987e1a9be45547ad709c3533daf26064514d6` |
| `SOURCE_AUDIT.md` | 6487 | `de98f5ee63c420bfe87630e855de18b864b7bc99` |
| `VERIFICATION_MATRIX.md` | 40471 | `391ce1305f37a513b3203b4ba6920f5960911600` |

All seven document hash claims inside Primary evidence match independently fetched bytes, Git blobs and SHA-256 values. `EVIDENCE.json` itself was authenticated externally from M's tree and independently hashed; its containing-commit/self-blob convention does not self-attest a future commit. All eight complete identities are in the companion JSON.

### 11.2 Retained source audit

All 13 declared source entries were fetched at B and independently reproduced; the M D5Local directory returns the same blobs. The writer, compiler and V1 adapter were also fetched at accepted T and found byte-for-byte identical to their B versions. The additional custody constant was inspected at M. [Source audit][AUDIT].

| Inspected source file at B | Bytes | Independently reproduced Git blob |
|---|---:|---|
| `d5b_activation_publication.py` | 22533 | `ecf36a7a51f1750c6e8425ee79e9ac8938102b54` |
| `d5b_five_identity.py` | 25854 | `ab4e9cbf796d4ab91602a14a9294d3773e75879c` |
| `d5b_identity_configuration.py` | 19497 | `6965ba4a09c13a87efcaba7268e6bc636db2fca4` |
| `d5b_local_admission.py` | 50512 | `99746fe64976da313cbd0e1625f0fcc5a67bca62` |
| `d5b_local_admission_plan_v1.json` | 2948 | `5c0ab7a6d788ebd5adf57f1fddc567ba700632e9` |
| `d5b_plan_authority_adapter_v1.json` | 5741 | `82c1832dad544f33f7213ffef371e1b2999a5dcc` |
| `d5b_plan_authority_contract.py` | 28900 | `26dc13684c3a2cb44a67f28b306ba56f9ef7361c` |
| `d5b_post_configuration_identity.py` | 25460 | `a075b2f43b8d49ef81c168a86791c9c7043416cb` |
| `d5b_runner_closure.py` | 30031 | `2535bc14c31f1ff2d73fdb8c7be1d7dab605d990` |
| `d5b_runner_configuration.py` | 18268 | `5263742017950a28bd9750eeeaefe50df4f4fa49` |
| `d5b_runner_imports.py` | 20050 | `22ad93598131a59b2d5c46174a45187aede848a6` |
| `run_d5_local.py` | 460 | `519e6a4a8a11e3c821adb02fe1bf9e9d5b685b39` |
| `test_d5b_local_admission.py` | 85467 | `06aaf4f3ef4df3cc7306fe8d83d56f35ce1e0e0c` |

The entire `Tools` root tree is unchanged at B and M: `f0efcbf4b8c06217a9a4f58315ad4110ee5f3a37`. Every non-Docs root entry is unchanged, including `.github`, Assets, Packages and ProjectSettings. This bounds preservation beyond the inspected files. All 23 accepted source/configuration/test identities recorded by AP8 match fresh directory/file readbacks, and all three retained AP6/AP6-R2/AP7 design identities match complete retrieved bodies. The companion records all 23 accepted Git blob identities, plus complete byte-length, Git blob and SHA-256 receipts for the 13 inspected source files and all three retained designs.

The original AP6 `ReturnRequired` remains tied to `c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb`; the separate corrected AP6 R2 decision remains tied to `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3`. Neither history was rewritten. AP8 remains `PassPlanAuthorityContractSourceOnly` at T, and R5/AP1-R2/AP2/AP3/AP4/AP5/AP6-R2/AP7 retain only their earlier scopes. The successor design adds no retrospective coverage or authority. [Retained AP8 decision][AP8REVIEW] · [complete B-to-M compare][COMPARE].

### 11.3 Canonical history and Local-owned bodies

Whole-body byte comparison confirms that each M canonical file ends with the complete B body. No selected excerpt was substituted for that check:

| Path | B bytes | Prefix added by M | M bytes | Prior body retained |
|---|---:|---:|---:|---|
| `Docs/AssemblyShadow/README.md` | 395,362 | 1,953 | 397,315 | Exact full suffix |
| `Docs/AssemblyShadow/Plan/CURRENT_STATUS.md` | 290,905 | 1,578 | 292,483 | Exact full suffix |
| `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` | 333,448 | 4,667 | 338,115 | Exact full suffix |

M leaves both Local-owned files unchanged: `LOCAL_VALIDATION.md` is **1,268,329 bytes**, blob `80db8716fe87f7f69bc64112ddcf5ba6cafa6daf`, SHA-256 `ca439edb225769d7667656f0cca9b91771f58342f589f81c428fada3c39f4520`; `RETURN_TO_WEB.md` is **696,171 bytes**, blob `411948c65d0ab04a36ed0f43a8944b6c8291ed30`. The independent publication prepends only the expressly requested source-only Local result; the entire 1,268,329-byte old body remains an exact suffix. RETURN_TO_WEB and WEB_TO_LOCAL remain identical to M. The historical Native B1 oneuse-12 PASS is preserved with its own original scope.

### 11.4 Retained transport receipts

Fresh reads confirm the four recorded smoke branches, exact smoke commits, sole parents, one-marker deltas and marker hashes. They remain on `codex/assembly-shadow-smoke-20261130-plan-mx35lfl8` and outside the feature change set. Their scope is transport readiness only. The independent reviewer did not repeat the smoke writes or delete branches. Exact receipts are included in the machine evidence.

Durable Git objects do not reconstruct the historical pre-creation absence check or exact Connector call sequence. Those procedural statements remain Primary claims. The review independently verifies their retained results and explicitly avoids treating smoke transport as product acceptance, physical qualification or permission. No material discrepancy arose from this limitation.

## 12. Closed authority and unresolved work

| Item | State after this design decision |
|---|---|
| Independent successor design/plan review | **PassSuccessorDesignOnly** |
| Successor implementation / S1 | NotStarted; not authorized by this handoff or verdict |
| Successor tests / 63 matrix rows | NotRun / Planned_NotRun |
| Actual normalized-policy consumption | Unestablished until future implementation and exact-source review |
| AP5 successor compatibility / complete final closure | Unestablished |
| `WEB_TO_LOCAL` | `CLOSED_NO_LOCAL_EXECUTION` |
| `APPROVED_LOCAL_HANDOFF_BLOB` | `None`; unchanged |
| `APPROVED_EXECUTION_ENVELOPE_BLOB` | `None`; unchanged |
| `D5BLocalExecution` / `D5LocalValidation` | `NotAuthorized` / `NotAuthorized` |
| Explicit user Local approval / executable admission review | `NotAuthorized` / `Pending` |
| Q / production executable E / approval repinning | Unvalidated or unestablished; no authorization |
| Physical Mac paths / namespace / custody | Unverified or unqualified |
| Production HTTPS, atomicity, continuous custody | Unqualified or unestablished |
| Current D5 Unity/native/Player work | `NotRun` |
| Real D5 Player cells | 0 passed; all 18 `NoCoverage` |
| `R03Accepted` / `H2Passed` / `ReadyForHumanReviewGate` | `false` / `false` / `false` |

Both null approval literals were independently verified through inert AST inspection of their exact retained blobs. All other authority states are preserved from the committed handoff and accepted scoped decisions; the review does not manufacture a physical observation for them. The additive Local record states that no Local execution or physical validation occurred.

## 13. Independent publication and readback contract

This review is separately published from Primary. The expected sole parent is M, `0b4018c70f640e9143f2d93b44724a2b5167f724`. The exact independent change set is:

1. Add this packet's `INDEPENDENT_REVIEW.md`.
2. Add this packet's `INDEPENDENT_EVIDENCE.json`.
3. Prepend a current independent verdict/link section to `Docs/AssemblyShadow/README.md`.
4. Prepend a current independent verdict/link section to `Docs/AssemblyShadow/Plan/CURRENT_STATUS.md`.
5. Prepend the expressly requested, clearly labeled source-only result to `Docs/AssemblyShadow/Handoff/LOCAL_VALIDATION.md`.

The original Primary packet, complete prior canonical bodies, WEB_TO_LOCAL, RETURN_TO_WEB, source/tests/workflows/approval literals and sibling feature refs are preserved. The new current prefixes supersede only the successor-design-review Pending label in preserved history. They do not change earlier scoped decisions or the closed execution gate.

Prepared content hashes and whole-body suffix receipts are included in the companion JSON, excluding its own self-hash. The immutable containing publication commit is resolved externally; embedding a future containing commit or a post-publication result in its own bytes would be self-referential. The required final readback is the exact commit/tree/sole parent, complete five-document compare, full published contents and hashes, all preserved source/gate identities, and all four remote refs. A compare-and-update lease must require M as the previous feature head. The commit uses `[skip ci]`; no CI dispatch is part of publication.

The final external readback identifies the resulting publication commit and confirms those checks. No independent publication, readback or design pass is evidence of a successor execution. **Stop after independent publication and readback.**

## Immutable source references

All primary packet references resolve to M. Retained implementation references resolve to B, except the separately identified custody literal at M. Line ranges in the discussion identify inspected locations, not a claim that a link alone proves correctness. Full hashes and the actual checked claims are in the companion JSON.

[REQUEST]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/INDEPENDENT_REVIEW_REQUEST.md
[DESIGN]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/DESIGN.md
[PLAN]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md
[MATRIX]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/VERIFICATION_MATRIX.md
[PRIMARY]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PRIMARY_REPORT.md
[PRIMARYEVIDENCE]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/EVIDENCE.json
[AUDIT]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/SOURCE_AUDIT.md
[MCOMMIT]: https://github.com/night-outlook/hybridclr_demo/commit/0b4018c70f640e9143f2d93b44724a2b5167f724
[COMPARE]: https://github.com/night-outlook/hybridclr_demo/compare/2c83dc916c5ef68a9f791b1fe612330a068f400f...0b4018c70f640e9143f2d93b44724a2b5167f724
[AP8REVIEW]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_PLAN_AUTHORITY_CONTRACT_AP8_INDEPENDENT_REVIEW_2026-11-30.md
[CUSTODY]: https://github.com/night-outlook/hybridclr_demo/blob/0b4018c70f640e9143f2d93b44724a2b5167f724/Tools/AssemblyShadow/R03IR/D5Admission/d5b_custody_authority.py
[WRITER]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission.py
[WRITERTESTS]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/test_d5b_local_admission.py
[COMPILER]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract.py
[ADAPTER]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_adapter_v1.json
[AP1]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_activation_publication.py
[AP2]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_closure.py
[AP3]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_imports.py
[AP4]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_configuration.py
[AP5]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_five_identity.py
[AP6]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_identity_configuration.py
[AP7]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_post_configuration_identity.py
