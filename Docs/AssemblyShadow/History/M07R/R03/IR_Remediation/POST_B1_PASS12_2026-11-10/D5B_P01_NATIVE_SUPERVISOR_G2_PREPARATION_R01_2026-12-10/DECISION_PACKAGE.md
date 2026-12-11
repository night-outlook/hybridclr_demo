# G2 preparation for the reviewed native supervisor

**D5B-P01-NATIVE-SUPERVISOR-G2-PREPARATION-R01** · Primary Implementation · 2026-12-10 · America/Los_Angeles

**Recommendation — hold G2.** The exact G1 source is available for build planning. No authenticated target description, control path or complete effects record binds it to a Mac. This publication is ready for independent review of the preparation. It requests no adoption or permission to operate.

The first useful check is whether independently authenticated evidence can describe the fixed launch within G1's limits. [C01-R01](../D5B_P01_CAPTURE_C01_R01_SYSTEM_ENTRYPOINTS_2026-12-04/CORRECTION.md) records an earlier report of 78 links on an inode shared by `/usr/bin/python3` and `/usr/bin/git`. G1 requires exactly one link per ordinary file and a direct interpreter at the launcher path. A repeat of that layout would block this observer. Current applicability is unknown. [PE-02 feasibility](PE02_FEASIBILITY.md) details the decision before spending effort on a build.

## Basis and scope

| Record | Immutable commit | Scope |
| --- | --- | --- |
| [G0 design](../D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/PROPOSAL.md) and [gate plan](../D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/EVIDENCE_AND_GATES.md) | `189af31a9da0d72fa0e212cca0ce40198101cb3a` | Accepted conditional design |
| [G1 source P](../D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/SOURCE_RELEASE.md) | `395c90ccd2144c6c20ff5f603cdfa425458fbcb1` | One selected native release |
| [G1 evidence H](../D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/SOURCE_IDENTITY.json) | `8e38bf0537325ec49157a56f8aff126fee7c3611` | Source-host evidence |
| [Independent return](../D5B_P01_NATIVE_SUPERVISOR_G1_R05_INDEPENDENT_REVIEW_2026-12-10/INDEPENDENT_REVIEW.md) | `19e95b49a210954eabb969136d1a1299c2c9b3bc` | PassNativeSupervisorSourceOnly |
| [Primary acceptance](../D5B_P01_NATIVE_SUPERVISOR_G1_R05_PRIMARY_ACCEPTANCE_2026-12-10/PRIMARY_ACCEPTANCE.md) | `730442d0291e6b43db6c00f7b9397a272f951336` | Sole input parent, tree `98731607ddeda723c42b37b3c3ac9645983015f7` |

All four G1 findings retain their specific Closed_SourceOnly scopes. N-01 remains resolved for documentation. The five earlier passes stand. E-02 is satisfied at source level. The independent Linux record remains historical. No suite or native build was rerun here. [State](STATE.json) retains the accepted gate sequence, prior identities, conditional receipt rule, five implementation obligations and historical evidence boundaries. The blocked G2 entry denotes the operational decision. This Web preparation is recorded separately.

## Proposed trust decision

Each row is a distinct assumption. No row is adopted. A later decision must identify the exact subject, owner, evidence, limits, validity interval and exclusions of every row. A missing or declined row keeps this route blocked. [Open inputs](MISSING_INPUTS.json) identifies the supporting records and the point at which each is needed.

| Premise | Proposed reliance | Evidence and limit |
| --- | --- | --- |
| T-01 | Selected Darwin arm64 base correctly provides the named kernel, loader, native process, clock and filesystem services | F01 and F04. Bind OS build, architecture, resolved images, storage and API applicability. Exclude Python, its modules and any assumption of universal platform integrity. |
| T-02 | Named toolchain and build procedure faithfully translate the reviewed project inputs | F02 and F07, then F09. Pin each tool and transitive input, compare both builds and witness deployment. Agreement under one compiler cannot establish compiler honesty. |
| T-03 | An independently identified owner-controlled facility selects and starts that image and preserves private channels and records | F03 and F04. Establish authority outside the process, including terminal observation. Any dependency on the old service for delivery, execution, cancellation, private input or retention remains explicit and unresolved until independently evidenced or separately adopted. |
| T-04 | One accountable authority controls changes from preflight through final retrieval | F05. Freeze selection, mounts, ancestry, toolchain, configuration, image, writer and wait ownership. Record the time basis, interval and rechecks. Drift or an unexplained gap ends applicability. Point checks give no continuous custody guarantee. |
| T-05 | An approved private handover can preserve the original facts and supply stable eligibility | F06, then F13. Bind the custodian, immutable references, old-to-new session relation, decision and attempt. Preserve all five prior facts. Only the separate prior index length may be null. No replacement anchors, fresh archive or retrospective approval. |

## Decision order and minimum remaining work

1. **Review this publication.** Assess the [build and bootstrap proposal](BUILD_AND_BOOTSTRAP.md), [effects](EFFECTS.md), [PE-02 fit](PE02_FEASIBILITY.md), [25-row mapping](REQUIREMENTS.json) and [checks](SOURCE_CHECKS.json). The review can accept a candid blocked preparation. It cannot approve any unknown component.
2. **Resolve feasibility from existing authoritative records first.** Prefer the minimal facts in F10 about launcher, links, dispatch and storage forms. F10 is mandatory for G3. Screening early is a scheduling recommendation. If the native representation cannot fit, return a specific design question to Primary before any candidate activity. The current proposal makes no supplier request.
3. **Complete the future decision inputs.** F01–F07 require accountable evidence for a named host, build, control path, storage and effects. First use applicable records already available in an admitted channel. If physical observations are indispensable, the smallest separate request would identify just the missing versions, paths, selection metadata, custody, policy and capacity for named components. It must enumerate a trusted observer, actual objects and APIs, bounded counts, reads, time, private outputs and stop rules before consideration. No enumeration of a machine, new Python probe, prior archive reread or standing authority follows. Unknown observer or budgets leave even that request unready.
4. **Separate adoption from operation.** A complete independently reviewed revision may be presented for F08. A user could decline, defer, or adopt a precisely pinned T-01–T-05 set and effects envelope with expiry and exclusions. Later build or deployment also needs an express scope. Actual build identities, current deployment and bootstrap evidence (F09) can only follow authorized work or equivalent applicable prior records. Do not use a predicted binary hash or require an unapproved build to prepare the decision.
5. **Stop between later gates.** Independent E-03 assessment and E-04 support G3, with E-05 requiring its own finite observation scope. G4 concerns actual synthetic qualification only after the applicable runtime gate. Original-session continuity and stable eligibility must be established wherever relied on. G5 alone could consider the separate at-most-once R05 decision. An earlier pass never issues the next assignment.

## Minimum information before any physical proposal

| Narrow question | Smallest useful record | What remains outside it |
| --- | --- | --- |
| Could this release fit the selected installation? | Existing independent evidence for the exact launcher role, link policy, selection chain, image relationship and storage forms | A metadata observation alone cannot authenticate origin or complete PE-02. No Python execution. |
| Is a particular build candidate definable? | One named build host and one selected toolchain inventory, immutable version and dependency records, applicable platform and signing policy | No unbounded tool discovery, OS update, selection change, compilation or build trial. |
| Can a trusted parent witness the process? | One identified facility's API, owner, dependency, timing, channel and exact-wait guarantees with an independent evidence basis | No parent selected from the ability to launch a command. No diagnostic deployment. |
| Can the proposed private names be used? | Named parent and ancestor metadata, protected identity roster, absence or collision evidence, ACL/volume and quota records, interval owner and retention policy | No file contents from the historical archive, new anchor copies, directory creation or cleanup. |
| Can custody continue? | Named prior custodian and admissible handover and anti-reset procedure, with required private references remaining private | No new attempt identifier, active eligibility claim or republishing values. |

The evidence purpose, trust basis, applicability and limits must accompany each answer. An identified mismatch stops the affected candidate. A missing fact stays open. Any later change of target, input policy or admission method returns to the relevant review boundary.

## Disposition

G2 remains blocked. **BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION.** All 25 actual rows remain open. Twenty are Unknown. Only CQ-03, CQ-05, CQ-06, CQ-09 and CQ-10 are Unsupported by the unchanged historical R04 recipe. All other facility API availability remains unknown. PE-02 is independently required. No actual runtime admission or caller qualification, executable approval, Local assignment, provider contact, Mac action, reader invocation, Unity or Player work is authorized.

[Independent review request](INDEPENDENT_REVIEW_REQUEST.md) · [Source checks](SOURCE_CHECKS.json) · [Preservation](PRESERVATION.json) · [Repository inputs](REMOTE_STATE.json) · [Publication contract](PUBLICATION_CONTRACT.json)
