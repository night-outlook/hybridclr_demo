# Preliminary physical inventory proposal

**Status: proposed; no physical operation is authorized by this publication.** Scope ID: `D5B-PRELIMINARY-INVENTORY-20261204-P01`. Prepared December 4, 2026, America/Los_Angeles.

I4-R01 is independently resolved at source scope. The accepted source is `66a2c8ee0a624a6c1dd2628fc14430b492cfd789`, its evidence publication is `b8002c90b1948129b3cc26af41f242ecf2b80302`, and independent verdict publication is `61ffa7f007cdf1a1085a00e34b415cb85c194eb6`. The verdict is `PassPostS4ReadOnlyQualificationToolingSourceOnly`. No material source return remains. This continuation prepares the next concrete scope; it does not repeat the completed source review. [Independent verdict](https://github.com/night-outlook/hybridclr_demo/blob/61ffa7f007cdf1a1085a00e34b415cb85c194eb6/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_POST_S4_I4_R01_ANCESTOR_SEPARATION_2026-12-04/INDEPENDENT_REVIEW.md).

## 1. Decision to make

Approve, amend, or decline **one bounded preliminary inventory** on the user-assigned Local Validation Mac associated with `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r`. The approval must identify that actual Local session or operator; the same path spelling on an arbitrary machine is insufficient. The hardware and boot UUIDs are discovery outputs, so they remain unknown in this proposal. There is no remote Mac connection in the Primary environment.

The proposed action reads the named locations, four existing source-checkout metadata sets, historical Original-S metadata, and selected installed host/tool identities. It records findings in the exact separate sink `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01`. The only proposed new filesystem writes are exclusive evidence-file creation in that one fresh sink, after its location is checked. Input paths, histories, the future evidence parent and candidate are read-only. A sink collision is a stop, not a reason to add a suffix or overwrite it.

The existing I4 CLI cannot perform this bootstrap: `collect` requires five actual identities and starts with complete location checking. The host leaf also needs already-known machine/boot UUIDs and Unity hash. Therefore the preliminary work follows the fixed command/read protocol in [PRELIMINARY_INVENTORY.md](PRELIMINARY_INVENTORY.md). It must use an existing independently trusted Local capture facility. If that facility cannot perform the listed bounded private reads, return the precise unavailable prerequisites; do not invent a runner or improvise an executable wrapper. This proposal does not claim to ship a new preliminary CLI.

The separate decision is required by the accepted [PLAN, Later production decisions §1](https://github.com/night-outlook/hybridclr_demo/blob/61ffa7f007cdf1a1085a00e34b415cb85c194eb6/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_POST_S4_EXECUTABLE_ADMISSION_DESIGN_2026-12-02/PLAN.md) and [I4 OPERATOR_PROCEDURE §§1 and 3](https://github.com/night-outlook/hybridclr_demo/blob/61ffa7f007cdf1a1085a00e34b415cb85c194eb6/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_POST_S4_I4_READONLY_QUALIFICATION_2026-12-03/OPERATOR_PROCEDURE.md). The user's continuation permits Primary to prepare this proposal. It does not select a live physical session or authorize its operations. No extra independent proposal-review gate is introduced.

## 2. Exact existing repository leads

All four current source branches are `codex/assembly-shadow-r01b-h1` (full ref `refs/heads/codex/assembly-shadow-r01b-h1`). These are incoming remote planning snapshots. They are neither frozen production H nor claims about local checkouts. The latest pushed documentation HEAD of this proposal is delivered externally after publication; it is distinct from tested source T and independent review commit above.

| Repository | Recorded Mac root | Incoming remote commit | Incoming tree |
|---|---|---|---|
| `night-outlook/hybridclr_demo` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` | `61ffa7f007cdf1a1085a00e34b415cb85c194eb6` | `ae4ee4dc0a247d13824c05b4d0c64f973162e487` |
| `night-outlook/hybridclr` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `49a93f813700f18e05151f0abbdb34c071c89b08` |
| `night-outlook/hybridclr_unity` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa` |
| `night-outlook/il2cpp_plus` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `f9633c5087dc6754a46aef41d0f87e69c90b8b11` |

Canonical network endpoints are `https://github.com/night-outlook/<repository basename>.git`. Preliminary Local metadata compares actual origins with those repository identities without changing an SSH origin, rewriting Git configuration, fetching, checking out or resetting anything. The four HTTPS endpoints were inspected by the Connector as remote metadata; actual Mac Git-over-HTTPS and continuous freeze remain unqualified.

## 3. Exact location leads and proposed locations

| Historical role | Authorized read lead if scope is approved | Current classification |
|---|---|---|
| `originalS` | `/Users/ah/GitHub/hybridclr/r03-local-validation/OriginalS-20261026-fc55-oneuse` | Historical lead; not inspected |
| `b1EvidenceBase` | `/Users/ah/GitHub/hybridclr/r03-local-validation` | Historical lead; not inspected |
| `b1Oneuse12` | `/Users/ah/GitHub/hybridclr/r03-local-validation/R03IR-NativeB1-20261110-oneuse-12` | Historical lead; not inspected |
| `b1NativeHostRaw` | `/Users/ah/GitHub/hybridclr/r03-local-validation/R03IR-NativeB1-20261110-oneuse-12-native-host-raw` | Historical lead; not inspected |
| `b1B2HostRaw` | `/Users/ah/GitHub/hybridclr/r03-local-validation/R03IR-NativeB1-20261110-oneuse-12-b2-host-raw` | Historical lead; not inspected |
| `b1Preflight` | `/Users/ah/GitHub/hybridclr/r03-local-validation/Preflight-NativeB1-12` | Historical lead; not inspected |

The four B1 child paths come from the committed [B1 raw-path map](https://github.com/night-outlook/hybridclr_demo/blob/61ffa7f007cdf1a1085a00e34b415cb85c194eb6/Docs/AssemblyShadow/History/M07R/R03/local-validation-native-b1-20261110-oneuse-12/README.md). Original-S and the Unity path below are recorded in [LOCAL_VALIDATION](https://github.com/night-outlook/hybridclr_demo/blob/61ffa7f007cdf1a1085a00e34b415cb85c194eb6/Docs/AssemblyShadow/Handoff/LOCAL_VALIDATION.md). Original-S must eventually satisfy the current clean raw-index/worktree requirement at `fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b`. Historical records describe a sparse checkout; those old records establish neither its current state nor present qualification. Record a sparse or missing state as found, without materializing, repairing or cleaning it. This preliminary scope does not recursively hash histories or establish raw-worktree cleanliness.

| Proposed asset | Exact path or ref | Proposed inventory action |
|---|---|---|
| External inventory sink | `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01` | Check canonical ancestry, absence and separation; create only this sink if the approved start checks pass. |
| Future dry-receipt parent | `/Users/ah/GitHub/hybridclr/d5b-dry-receipts` | Read identity if it already exists; otherwise record missing. Do not create it. |
| Future candidate | `/Users/ah/GitHub/hybridclr/d5b-dry-receipts/R03-B2-D5-20261204-PQ01` | Look up without following its leaf. A collision is preserved. An absent parent does not establish absence under an existing qualified parent. |
| Future runner root | `/Users/ah/GitHub/hybridclr/assembly_shadow_d5b_runner_v4/hybridclr_demo` | Read existing ancestors and leaf status only; no checkout or repository creation. |
| Future runner ref | `refs/heads/codex/assembly-shadow-d5b-runner-v4` in `night-outlook/hybridclr_demo` | Proposed name only. Search returned no matching branch; no commit/tree has been observed. |
| Future approval ref | `refs/heads/codex/assembly-shadow-d5b-approval-v4` in `night-outlook/hybridclr_demo` | Proposed name only, separate from source and runner. Control is unqualified. |
| Unity executable lead | `/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/MacOS/Unity` | Read canonical executable identity and SHA-256; do not launch it. |

The basename matches the retained `R03-B2-D5-[A-Za-z0-9][A-Za-z0-9-]{5,63}` grammar. Names are proposed choices, not reservations, evidence of absence, or production namespace enrollment. The future parent and runner may be missing; that is useful preliminary evidence and supplies no authority to create either. All locations remain subject to actual alias/ancestor checks. Existing histories or the B1 base cannot become the fresh receipt parent.

## 4. What the preliminary result can establish

The inventory may establish observed local repository/ref/commit/tree metadata, physical endpoint and ancestor identities, named-path presence or collisions, a machine/boot sample, Unity executable bytes, installed Xcode/license/SDK/clang metadata, and free space on an existing proposed evidence parent. It may identify unavailable tools, missing locations, an unsuitable volume or absent administrative mechanisms. The exact byte requirement remains 21,474,836,480 free bytes on the actual evidence volume. If the proposed parent is missing, any ancestor-volume measurement is labeled provisional and does not satisfy that requirement.

The target constraints remain macOS arm64, Unity 2022.3.62f2, IL2CPP Release, diagnostics 2, Low stripping and developer Player. Reading a binary hash or its path is not an executed Unity-version check, native build, Player result or cell coverage. This work does not run project modules, tests, the full collector, assessor, reconciler, compiler, Unity or a Player.

Point samples cannot establish continuous namespace custody, move-and-restore exclusion, filename equivalence, trusted time or authenticated origin. Inspecting owner/mode metadata is not proof of sole mutation control. No probe names, locks, leases, service installation, permission changes or failure experiments are included. The full request is created only after four selected source refs and a real distinct runner exist. The planning JSON is deliberately not a seven-field I4 request and contains null future values.

## 5. Remote feasibility already inspected by Primary

[REMOTE_SNAPSHOT.json](REMOTE_SNAPSHOT.json) preserves the returned records and request URLs. All four source-branch records report `protected=false`, with protection disabled. Repository ruleset queries returned empty arrays. Detailed classic-protection reads returned `403 Resource not accessible by integration`; the earlier encoded-slash URL attempt was rejected by the Connector URL parser. That parsing failure and the 403 are not proof that a protection rule is absent. The ordinary branch metadata does report the current unprotected state.

These findings do not meet the accepted source-freeze/approval-control requirement. The eventual ref custodian must supply a concrete mechanism and evidence covering ordinary, privileged, administrator, recovery and restoration update routes. No ruleset or protection was changed. The planned runner and approval branch searches returned no matches, not a continuous absence guarantee. Current public read/write access is not evidence that a sole-publisher control exists.

## 6. Deliverables and stop

Record the actual approved scope/session, actual tools/capture facility, attempted/completed stages, command outcomes, partial results, original byte hashes and unavailable facts. Preserve raw originals in the named sink; retain `ioreg` only with the selected-UUID/digest distinction described in the protocol. A documentation result may contain the original-byte inventory and findings without publishing raw machine identifiers or unrelated local configuration. Its original sink records remain separate from a future production evidence channel.

Expected preliminary disposition is `PreliminaryInventoryRecorded_NoProductionQualification` or `PartialOrBlockedPreliminaryInventory`. Local records factual results append-only in `Handoff/LOCAL_VALIDATION.md`; material implementation/design issues additionally go to `RETURN_TO_WEB.md`. A later documentation-only evidence publication must retain source and existing review bytes. No implementation fix, source checkout change, candidate creation or retry follows from an incomplete inventory.

Stop after the inventory and evidence return. Primary then uses actual inputs and control feasibility to make the separate concrete publication proposal in [FUTURE_PUBLICATION.md](FUTURE_PUBLICATION.md). The current packet authorizes neither that publication nor full five-identity collection. `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`, both D5 Local execution flags remain `NotAuthorized`, approved envelope is null, executable admission remains Pending, and R03/H2/Human Review Gate flags remain false. All 18 real Player cells remain `NoCoverage`/`NotRun`.
