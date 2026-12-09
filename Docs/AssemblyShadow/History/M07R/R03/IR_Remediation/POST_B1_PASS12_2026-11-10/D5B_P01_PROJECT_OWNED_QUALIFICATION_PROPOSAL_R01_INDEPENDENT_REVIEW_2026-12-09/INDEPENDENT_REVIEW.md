# Independent review — project-owned qualification proposal R01

**Verdict: PassProjectOwnedQualificationProposalDesignOnly**

**Request:** D5B-P01-PROJECT-OWNED-QUALIFICATION-PROPOSAL-R01  
**Review date:** 2026-12-09, America/Los_Angeles  
**Role:** Independently Review; return to Primary Implementation after publication.

No material contradiction or required document correction was found. The proposal is coherent as a conditional design for a separately implemented and admitted native observer/caller. This verdict adopts no trust premise and establishes no native mechanism, running-binary identity, runtime admission, caller qualification, actual record authenticity or Local authority. **BindingBlocked / provider adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION remain unchanged.** All 25 actual qualification requirements remain open.

## 1. Exact subject and evidence boundary

| Identity | Independently checked value |
| --- | --- |
| Repository | night-outlook/hybridclr_demo |
| Branch at review | codex/assembly-shadow-r01b-h1 |
| Reviewed proposal H | e69f1970450ed1da80337c87d74cad063815587c |
| H tree | cd2a3e21712427b2196332ecbb52cb4e1d897a74 |
| Sole parent B | 0219de91f685f4bbea43a31fb1c7536f6b21c128 |
| B tree | 474fbddce6a51cd67ef42652a52f66084de99a3f |
| B sole parent | 92f05cfa29160a15ccd1d4288824e48cfa7a7238 |

GitHub Connector supplied the immutable commit, tree, file and comparison observations. The current README and WEB_TO_LOCAL were read first, followed by the requested packet and relevant retained methods. The review combined document inspection, independent JSON/hash/byte arithmetic and 20 paper counterexamples. The cases in [REVIEW_CASES.json](REVIEW_CASES.json) were reasoned about, **not executed**. Three focused review tracks examined trust/PE-02, supervision, and evidence/gates; their conclusions were reconciled with the independent integrity checks. No submitted project code was imported or run.

This review assesses whether the proposed obligations and gate boundaries are internally coherent. Exact Darwin creation/threading/pre-exec, ownership, clock, persistence and durability mechanisms remain intentionally unimplemented release blockers. An open implementation obligation is not treated as demonstrated feasibility. A later source release that cannot satisfy an invariant must fail the existing gate. [R] [C] [G]

## 2. Integrity and preservation

The complete B-to-H comparison has one commit, the stated sole parent, and exactly twelve changed paths: ten added packet files plus README and WEB_TO_LOCAL. There are no deletions or renames. The ten added files match the submitted publication contract, and their complete UTF-8 bytes were independently hashed, including Git blob framing. All four document pins declared by SOURCE_CHECKS match. The non-Docs root-tree entries are identical; the unchanged Tools tree is `205334b5d79cd169d63f22914db3f1c2eb9b60ee`. [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json) contains the complete comparison and file pins.

Full byte comparisons independently established the prepend-only updates:

| Entry point | Incoming bytes | Added prefix bytes | Proposal bytes | Complete incoming suffix preserved |
| --- | ---: | ---: | ---: | --- |
| README.md | 527635 | 3037 | 530672 | Yes |
| Handoff/WEB_TO_LOCAL.md | 652263 | 6706 | 658969 | Yes |

All 25 SOURCE_INPUTS entries are covered. Twenty-three unchanged inputs were freshly matched to H by Git blob identity and byte size; the two entry points were checked against their full incoming bytes and hashes. This is **not** a claim that all 23 unchanged inputs received a fresh SHA-256 recomputation. Six selected reference documents did receive full byte/hash checks. The previously retrieved public R05 reader and launch bytes were rehashed only after their blob identities and sizes matched fresh H metadata; the literal and canonical argument-array pins were then recomputed as inert data. No reader rereview or replay was substituted for this identity check.

Both Local-owned records remain identical by immutable blob and size: LOCAL_VALIDATION.md, blob `152930a2e75d6db8a5cb84285ac315056caa610e`, 1328869 bytes; RETURN_TO_WEB.md, blob `c071b44c9fd6429fafa3bb4707c0a0a5837bdc4a`, 731751 bytes. Their private evidence was not re-authenticated or accessed through a Mac. The complete delta also preserves every existing history file outside the two verified entry-point prefixes.

Eleven retained state objects/fields were compared for decoded equality with the incoming R02 STATE: binding, providerAdapter, acceptedReader, acceptedDesign, acceptedRuntimePlanValidator, acceptedInvocationDataValidator, carriedEstablishedEvidence, requirementCounts, unsupportedUnchangedR04RecipeIds, otherFacilityApis and gates. Every comparison passed. Thus the proposal preserves the accepted R05 source pass, method design pass, runtime-plan source pass and invocation-data source pass at their existing identities. [S] [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json)

## 3. Trust model, bootstrap and explicit policy changes

The five premises are clearly proposed and unadopted:

| Premise | What a later concrete package must bind | What this review does not establish |
| --- | --- | --- |
| T-01 Local platform base | Applicable kernel/process, filesystem, loader, clock and native library behavior | Authenticity of Python or its external dependency closure |
| T-02 Toolchain and build | Named compiler/linker/SDK, exact source/build inputs, binary and dependencies | Compiler honesty merely from matching hashes or reproducible output |
| T-03 Bootstrap and private retention | Actual deployment, initial execution selection, private control and retention | A supervisor authenticating its own initial launch |
| T-04 Change control/applicability | Applicable interval and control over relevant objects | Continuous custody or hostile-administrator resistance from point observations |
| T-05 Original-session continuity | A new continuity record tied to preserved old evidence | Retroactive admission or replacement of original private-anchor provenance |

These distinctions are explicit in PROPOSAL sections 3–4. E-01 requires a future root-adoption decision, E-02 an exact source release, and E-03 actual source/build/binary/deployment/bootstrap binding. No concrete root identities or evidence are supplied by this design pass. Source publication, a native process's self-reported digest and agreement between observer/caller records cannot substitute for those obligations. The observer and caller share an executable/platform root; they do not independently corroborate each other. [P] [G]

The residual opaque-service rule is adequate: any service still controlling delivery, launch, cancellation, private input or retention must be named and independently evidenced, or explicitly included in a separately accepted premise. Merely writing local native source does not erase a remaining dependency. The user's reported lack of access to PE-01/PE-03 records and knowledge of a supplier is retained as an access/knowledge statement, not proof of universal nonexistence or unsupported APIs. [P] (sections 1 and 3) [G] (G2)

The changes from the existing-facility approach are explicit: a new project-owned subject; a separate implementation/admission path despite the old no-new-helper scope; separately counted native startup; proposed private retention instead of the prior no-spool effects; and a new applicability/continuity decision. These are proposed future effects, not effects already authorized. The accepted caller method and provider proposal expressly place a newly created caller or observer/spool outside their old scope and require separate design/admission treatment. The new proposal uses that boundary without rewriting the accepted method. Existing Python validator passes also do not transfer automatically to a native port. [P] (section 4) [CM] [PE]

## 4. PE-02 and all actual requirements remain open

Independent PE-02 remains required for installation origin, exact-build selection, expected authenticated identities, startup/import/native closure, conditional/fallback/refusal/finalization paths, selectable representations, containing objects, precedence/absence and capabilities. The native observer may compare a finite independent profile with bounded observations; it cannot create the authenticated expected inventory from the same files it observes. The platform premise does not exempt overlapping native components from the runtime closure. This is consistent with the accepted runtime method's independent basis outside candidate Python. [RM] [P] (section 4) [C] (Observe) [G] (E-04 and RA rows)

The original PE-01/PE-02/PE-03 evidence route remains open and its records remain preserved. No historical PE-01/PE-03 evidence is manufactured by the new candidate. The alternative only proposes a different conditional assurance route for a new observer/caller; it leaves PE-02 independently necessary. Native source can therefore progress in a separately continued G1 scope while actual use remains blocked by missing PE-02. [S] (existingProviderEvidenceRoute) [G] (E-04 and G3)

Independent parsing found exactly RA-01 through RA-09 and CQ-01 through CQ-16, with no duplicate or closed row. The identities and dispositions match the retained REQUIREMENT_DISPOSITION data: **20 Unknown and five Unsupported only for the unchanged R04 recipe**, CQ-03/05/06/09/10. Those five labels do not classify all other facilities or the proposed native candidate as unsupported. Source/contract, synthetic source-host, actual candidate API and current-Mac evidence remain distinct S/H/A/M levels. [G] [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json)

## 5. R05 launch and process lifecycle

R05 remains version 1.0.3 at source commit `a9e0901e4675157a6bb5e19668aff215a9b8f31b`, tree `a02649b158112e78877a3b04849df0e6757ece5a`. The 156028-byte reader and 54191-byte launch specification retain their accepted byte/hash/blob pins. The 51953-byte literal and 52168-byte canonical argv encoding also match. The seven arguments remain `/usr/bin/python3`, `-I`, `-S`, `-B`, `-c`, the exact pinned literal, and `--anchors-stdin`; cwd is `/`, and the replacement environment is exactly LANG=C, LC_ALL=C and PATH=/usr/bin:/bin:/usr/sbin:/sbin. The nonempty input remains at most 4096 UTF-8 bytes and the retained reader result contract remains Partial/2. [P] (section 5) [S] (acceptedReader) [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json)

The native supervisor must remain the direct parent. No shell, PATH search, reconstructed literal, alternate interpreter flags or helper-parent substitution is allowed. Observe, Qualify and Call remain separate modes with no automatic transition. The exact creation mechanism, safe pre-exec behavior, descriptor handover, controller/worker synchronization and shutdown are G1 release inputs. A control-pipe EOF alone cannot establish successful exec/setup or justify private-input release. [C] (sections 1–3) [G] (G1)

The attempt clock is armed immediately before creation submission, and the potentially blocked creator is isolated from the responsive controller. The proposal explicitly refuses to equate a timeout decision with cancellation of a kernel operation. Late creation cannot clear the first-fault latch, restore input release or create retry eligibility. Uncertain creation does not authorize a guessed process target. Pending operations can remain unresolved; that state is not reported as completed cleanup. [C] (sections 3–4)

Actual exact-child wait status, distinct normal-exit and signal outcomes, and exactly one reap remain required. A valid-looking Partial/2 packet followed by signal termination fails. Ownership must persist through every possible signalling decision. In particular, reaping a leader while streams remain open and later signalling a recycled numeric PGID is prohibited. The current document specifies the invariant without claiming that a selected Darwin implementation already supplies the anchor. If a backend cannot satisfy this lifetime requirement, G1 must reject it. [C] (section 3 and counterexamples) [G] (G1/G4)

At the first invalidation time tau, TERM gets at most five seconds and the following KILL/reap/drain phase at most five. If KILL starts at kappa, its end is bounded by `min(kappa + 5, tau + 10)`. Later faults cannot reset this clock or borrow unused attempt time. Clock suspend/resume applicability and the distinction between a timely controller decision and actual process completion remain qualification obligations. No hard scheduling, kernel preemption, descendant-extinction or stalled-kernel reap guarantee is asserted. [C] (section 4)

## 6. Capture, persistence and durable no-retry

Input delivery must be once-only, bounded and correctly account for nonblocking short writes and EOF. Stdout and stderr are captured concurrently as separate binary streams. Total acquisition ceilings remain 32769 stdout bytes and 4097 stderr bytes, including one overflow-probe byte per stream. Any stderr invalidates. Cleanup cannot read and discard uncounted bytes, and incomplete prefixes cannot receive complete-stream digests. These are acceptance obligations; no actual capture implementation is qualified by this review. [C] (section 4) [G] (CQ rows)

Successful raw objects, receipt and manifest must persist inside the same `t0 + 300 seconds` budget. Invalid-attempt persistence shares the already running first-fault cleanup allowance and KILL cap. Potentially blocking persistence must not occupy the sole timer context; a final flush, close or worker join cannot introduce an unbounded successful tail. Uncertain or incomplete durability prevents acceptance. The concrete storage APIs, terminal-state protocol and worker shutdown remain source-release obligations. [C] (sections 4–5) [G] (G1/G4)

A particularly important later source case is a success-looking manifest prepared before the deadline whose write completes after timeout, or is found on restart. The permanent invalidity latch, timely complete-retention rule and durable consumption rule already prohibit accepting that stale result or restoring eligibility. G1 must show how every decision/record-reading path enforces those requirements; G4 must exercise persistence stalls. This is an explicit application of existing gates, not a newly imposed condition or a demonstrated implementation. [C] (sections 4–5) [REVIEW_CASES.json, C-15](REVIEW_CASES.json)

The six proposed private objects sum independently to **73730 payload bytes**:

| Object | Maximum bytes |
| --- | ---: |
| attempt.json | 4096 |
| stdout.bin | 32769 |
| stderr.bin | 4097 |
| events.bin | 16384 |
| caller_receipt.json | 8192 |
| manifest.json | 8192 |

Filesystem metadata/capacity overhead is additional. Exact parent/path identities, formats, record-count ceilings, setup and observation budgets remain NotBound. Deployment, observation and qualification effects need their own finite plans. The six-file arithmetic authorizes no present record creation. [C] (section 5) [S] (proposedFutureAttemptRetention)

The proposed directories/files must be disjoint from preserved objects, exclusive, owner-private, no-follow and checked by named/held identity with the stated single-link policy. A collision stops without suffixing, overwriting, cleaning or reusing an old partial attempt. A stable scope-specific consumption record must be durable before any creation submission. Failed creation, crashes, lost replies, late children, missing receipts and failed evidence commits never restore eligibility; corrupt, unreadable or ambiguously absent records stop. Regenerating the scope token cannot create another eligible attempt. The text correctly does not equate exclusive creation with unconditional exactly-once behavior under lost storage or hostile changes. [C] (section 5) [G] (G1/G4/G5)

## 7. Evidence groups, preserved facts and stopping boundary

All E-01 through E-08 remain present and unsatisfied: root decision; native source/build/dependency release; actual bootstrap/source-to-binary binding; independent PE-02; finite actual observation; actual-candidate qualification; old-session continuity/eligibility; and a distinct one-attempt decision. The ordered gates are coherent:

| Gate | Effect of this review |
| --- | --- |
| G0 Design review | This bounded design verdict only |
| G1 Native source and independent source review | Next separate Primary increment upon continuation; exact backend, state machine, observer, retention and consumption protocol required |
| G2 Concrete root/build/bootstrap/effects decision | Still requires a complete reviewable package and later root-adoption decision |
| G3 Actual binding and runtime admission | Still blocked, including independent PE-02 and applicable continuity |
| G4 Actual caller synthetic qualification | Still unperformed; later finite scope after the applicable runtime gate |
| G5 One R05 attempt decision | Still NotReady and separately authorized; no reader as the first trial |

G1 calls for an actual native supervisor source release, not another generic placeholder adapter or unrelated validator. Source-host models cannot establish actual API behavior, stalled-call preemption or current-Mac applicability. No repeated Stage 1 discovery, provider outreach or Local assignment follows from this verdict. [G] (sections 3–4)

The carried same-session facts and five mandatory private-anchor facts remain established **as previously reported by Local**, with no private values inspected or republished. Only the separate prior-index byte length remains nullable; admission and approval lengths retain their established status. A future continuity record adds an applicability obligation without replacing old provenance. The four accepted passes, all historical evidence and current false/NotAuthorized gates remain unchanged. [S] [INTEGRITY_CHECKS.json](INTEGRITY_CHECKS.json)

## 8. External references, review effects and publication

The two Apple archived manuals cited by the proposal were independently opened. A1 supports the limited description of explicit argv/envp and descriptor behavior; A2 supports exact-child selection and distinguishing exit from signal status. They do not establish current Darwin behavior, safe threaded pre-exec work, ownership lifetime, bounded reap, the intended installation or this candidate. [PUBLIC_REFERENCES.json](PUBLIC_REFERENCES.json) records both URLs and limits. No provider was contacted.

Review effects were read-only GitHub/public-document retrieval and source-host document-data checks, followed by the authorized additive GitHub documentation publication. Project suite runs, native builds, Mac observations/processes/diagnostics/fixtures, reader/literal executions, private-anchor reads, provider outreach, checkout synchronization, cleanup and Local publication were all zero. Existing test results remain retained historical evidence; they were not replayed or promoted to actual caller evidence.

The fresh independent directory was absent at H. The review publication contract adds only INDEPENDENT_REVIEW.md, INDEPENDENT_EVIDENCE.json, INTEGRITY_CHECKS.json, REVIEW_CASES.json and PUBLIC_REFERENCES.json as a single child of H. Existing entry points and all other files are preserved. The previous same-session Connector write proof was reused after a fresh reference readback; no new smoke mutation was performed. A leased fast-forward, exact five-added-path comparison, blob/content readback and four-repository head readback bind the published result. The containing commit identity is supplied by the external final readback, avoiding a self-referential commit hash inside these files. [INDEPENDENT_EVIDENCE.json](INDEPENDENT_EVIDENCE.json)

**Required corrections: none. Actual requirements closed: zero. Trust roots adopted: zero. Local authority granted: none.** Return to Primary Implementation with this design-only verdict and stop.

## Source references

All proposal links below are pinned to H. Integrity-check observations are retained in the sibling JSON files, not inferred from Primary's success assertions.

- [R] INDEPENDENT_REVIEW_REQUEST.md.
- [P] PROPOSAL.md.
- [C] CANDIDATE_DESIGN.md.
- [G] EVIDENCE_AND_GATES.md.
- [S] STATE.json.
- [RM] Accepted RUNTIME_ADMISSION_METHOD.md; unchanged input identity is recorded in INTEGRITY_CHECKS.json.
- [CM] Accepted CALLER_QUALIFICATION_METHOD.md; unchanged input identity is recorded in INTEGRITY_CHECKS.json.
- [PE] Retained PROVIDER_EVIDENCE_PROPOSAL.md; unchanged input identity is recorded in INTEGRITY_CHECKS.json.
- [A1](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/execve.2.html) and [A2](https://developer.apple.com/library/archive/documentation/System/Conceptual/ManPages_iPhoneOS/man2/waitpid.2.html), archived Apple mechanism references only.

[R]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/INDEPENDENT_REVIEW_REQUEST.md
[P]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/PROPOSAL.md
[C]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/CANDIDATE_DESIGN.md
[G]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/EVIDENCE_AND_GATES.md
[S]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/STATE.json

[RM]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/RUNTIME_ADMISSION_METHOD.md
[CM]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/CALLER_QUALIFICATION_METHOD.md
[PE]: https://github.com/night-outlook/hybridclr_demo/blob/e69f1970450ed1da80337c87d74cad063815587c/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_CANDIDATE_BINDING_DISPOSITION_R01_2026-12-08/PROVIDER_EVIDENCE_PROPOSAL.md
