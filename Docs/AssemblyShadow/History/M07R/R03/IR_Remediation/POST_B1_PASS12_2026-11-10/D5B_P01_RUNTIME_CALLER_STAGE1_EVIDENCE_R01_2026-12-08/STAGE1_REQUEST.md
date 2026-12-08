# Stage 1 — existing observer and caller evidence request

**Request: D5B-P01-RUNTIME-CALLER-STAGE1-EVIDENCE-R01**

**Next owner: Local Validation, coordinating existing evidence in the original session.**

**Return owner: Primary Implementation, to bind the actual candidate-specific plans.**

## Accepted basis and present objective

Independent review at **hybridclr_demo@b27158cc414092432cca149c06ea98c8178da33c** returned **PassRuntimeCallerQualificationDesignOnly**, with no material method correction. It reviewed the qualification publication **9ec18ac9503249047291d1e5248dc9d94769aaa7**. Read the [report](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_INDEPENDENT_REVIEW_2026-12-07/INDEPENDENT_REVIEW.md) and [evidence](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_INDEPENDENT_REVIEW_2026-12-07/INDEPENDENT_EVIDENCE.json). This request implements [STAGED_PLAN stage 1](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/STAGED_PLAN.md); it does not commission another review of the accepted method or whole R05 source.

Return the actual identities, builds, API contracts and independent provider/review evidence for the **existing runtime observer** and **existing outer caller** applicable to the retained session. Include existing installation/profile evidence needed to make their plans finite. The named subjects and API contracts have not yet been supplied. The request and binding procedure are ready; the actual candidate-specific plans remain **NotBound_AwaitingStage1Evidence**.

The R05 **PassPreservedRecordReaderSourceOnly** verdict at **b03c3bad8f87c864298b6593f036578da3ed36e7** stands: **INV-05 closed; OUT-01 preserved**. Actual runtime admission and caller qualification remain **NotEstablished**; the concrete one-attempt reader decision remains **NotReady**. Production remains **CLOSED_NO_LOCAL_EXECUTION**.

## 1. Allowed evidence channel and fixed scope

Read this published request through the existing source channel. Use only provider documentation, implementation/review references and retained records already available through an **existing admitted evidence channel** in the original session. A facility owner may supply already-existing evidence through that channel; this is not an instruction to contact a provider or third party automatically. Record the channel and its existing admission basis.

An existing file on the Mac is still a **new Mac read** if it must be opened now. If obtaining a requested fact requires a new Mac read, source scraping, provider probe, command, process, signal, fixture, synchronization, write or publication, mark the fact **Unknown** or **Unsupported** with the precise gap. Do not perform that action. A retained result is usable only within its recorded subject, time/session, provenance and coverage; no current observation is inferred from its age or existence.

This assignment authorizes **zero new Mac file reads, processes, signals, writes, diagnostics, fixture executions or reader attempts**, and **no Local publication**. It supplies no commands or UI operations. Do not open the preserved archive or deployment, reread runtime files, invoke Python or Xcode, run a selfcheck, query a machine/session, install anything, create an adapter/helper/spool, synchronize a checkout, or clean up an existing object. A generic exposed command tool is not presumed to be the retained session's actual caller.

Return **one private structured summary**, at most **32,768 ASCII bytes** (escape non-ASCII if necessary), with **two subject roles** and at most **16 references to existing evidence**. Reference larger existing manifests/reports without copying them into the summary. No new evidence bundle, Mac output directory or report file is requested. If the summary cannot preserve the required facts within this limit, return a bounded gap instead of truncating or expanding the scope. These are Stage 1 communication limits, separate from every future observation or caller limit.

## 2. Identify both actual subjects

For **each** of runtimeObserver and outerCaller return:

1. Actual facility and provider/owner identity; immutable implementation/build pin or exact managed-build identity; API revision; any transport/service layers that affect the claimed behavior.
2. Existing source/review or independently authenticated provider-contract references, their issuer and external trust basis, integrity protection, exact covered build/API/operations, date/expiry/supersession, limitations and applicability to the retained session. Source is preferred where available; a provider contract must state its actual coverage where source is unavailable.
3. Already-admitted evaluator/service/native dependencies, their independent evidence references, evidence retention/access semantics, and existing current-session binding or an explicit gap. A product name, path, permission flag, version display, historical success or assertion of trust cannot supply these facts.

If one facility supplies both roles, identify both capabilities and their common trust dependency. Do not silently treat two role labels as two independent trust roots. The observer's trust cannot depend on the target Python executing or reporting on itself. Do not introduce another evaluator to complete this return.

## 3. Return existing installation and observer evidence

Use the accepted [runtime method](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/RUNTIME_ADMISSION_METHOD.md), especially sections 2–5. Request existing references for the following finite groups; an unavailable inventory stays unavailable.

| Planned case | Evidence needed to bind the later runtime plan |
| --- | --- |
| RA-01 | Independent observer identity/build/API; admitted evaluator closure; bounded read/hash/authentication, no-follow and named/held identity semantics; failure, uncertain-close and private-retention behavior. |
| RA-02 | Authenticated provider/installation manifest; exact CPython version/build/architecture and applicable OS/build; issuer, authentication and completeness basis; expected pins/seals or authenticated containing images. |
| RA-03 | Launcher/dispatch-to-interpreter chain, selection inputs and precedence, actual selected installation binding, and required ancestry/presence/absence checks. |
| RA-04 | Startup/import machinery and transitive dependency coverage for normal, conditional, fallback, refusal and finalization paths. The twelve direct imports are seeds, not the complete closure. |
| RA-05 | Applicable source, selectable bytecode, archives, built-in/frozen and native representations, container/member rules and earlier candidates that can take precedence. |
| RA-06 | Native extensions, interpreter/framework/container images, transitive native dependencies and their applicable selection/loader rules. |
| RA-07 | Existing current-binding/change-control evidence and observation limits, including expiry or session drift. Discrete checks do not establish continuous custody. |
| RA-08 | Exact-build evidence for the source-required POSIX, descriptor-relative/no-follow, metadata, timing, stdin/EOF, encoding and runtime capabilities. O_CLOEXEC remains optional. |
| RA-09 | Existing finite manifest/object sizes and provider operation/budget/cleanup guarantees sufficient for Primary to derive an exact roster and numeric observation plan. No new recursive discovery or target-runtime probe. |

Do not calculate a new installed-file inventory by running the subject. A signed top-level interpreter, a list of imports or a self-computed digest does not establish complete installation/selection coverage. A dependency-complete authenticated finite superset is acceptable under the accepted method.

## 4. Map the actual caller to every reviewed boundary

Use the accepted [caller method](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/CALLER_QUALIFICATION_METHOD.md) and its sixteen case identifiers. The outer facility is the subject; R04's inline procedure and internal fixture adapter are not that facility.

| Planned cases | Required existing API/implementation evidence |
| --- | --- |
| CQ-01 | Exact outer caller/build/API, intervening dispatch layers, independent review and session applicability. |
| CQ-02 | Direct seven-element R05 argv, complete 51,953-byte literal, exact replacement environment and cwd /; actual transport limits/fidelity, not only submitted values. |
| CQ-03 | Nonempty private binary input of at most 4,096 bytes, once-only complete delivery through short writes, closure and EOF; no display or public anchor channel. |
| CQ-04–CQ-06 | Separate concurrent raw stdout/stderr capture, counts/completeness and both EOFs; stdout 32,768+1 overflow byte; private stderr 4,096+1; any stderr invalidates acceptance. Distinguish raw capture limits from console/display limits. |
| CQ-07–CQ-08 | Actual direct-child wait kind/status, exit versus signal, reap and stream/result binding. Normal R05 remains VerifiedSelectedRecords / Partial / exit 2 with WholeR04WrapperDigestNotRecorded; Complete/0, exit 74, signal or an invalidated attempt is not accepted. |
| CQ-09–CQ-10 | Admitted monotonic 300-second total starting immediately before creation, including pending/late creation, startup, input, both EOFs and reap; API yield is not cancellation or proof of no child. |
| CQ-11–CQ-13 | Permanent invalidation at the first fault; established owned handle/group only; cleanup begins then, at most 5 seconds TERM plus 5 seconds KILL/reap/drain, never restarted or extended by unused total time; unresolved outcomes remain unresolved. |
| CQ-14 | Separate private receipt of at most 8,192 ASCII bytes, underlying raw evidence and retention semantics; no raw anchors/stderr or receipt appended to reader stdout. |
| CQ-15 | Attempt consumed before creation, including failed/uncertain spawn; no automatic retry, wrapper, helper or new spool. |
| CQ-16 | Attribution of source/provider (S), synthetic source-host (H), actual candidate API (A) and current-Mac applicability (M) evidence. None substitutes for another. |

The exact source/launch/argv pins and fixed future caller limits are in SCOPE.json and the unchanged QUALIFICATION_PROFILE.json. Return already-retained conformance evidence only with its candidate/build/API, source/input pins, results and limits. All 25 general qualification cases remain **planned and unexecuted by this request**. Do not run a case to fill a missing row.

## 5. Return format, gaps and preserved facts

Use **STAGE1_RETURN.template.json** as a private structured-return form, not a file to write on the Mac, an executable schema, an admission, a reader input or a public record. A concise equivalent return is acceptable if it preserves every field and bound. Complete the 25 requirement rows with one of **SupportedByExistingEvidence**, **Unsupported**, or **Unknown**, citing evidence IDs for a supported claim and a precise gap for every other claim. A completed form or empty gap list does not establish qualification.

For an actual return, set templateOnly to false, choose the actual returnDisposition, and set containsActualPrivateEvidence truthfully. Keep assessment fields false. Report actual operations honestly; the zero-operation entries express this scope's permitted boundary, not permission to conceal an accidental action. If any unassigned operation occurred, stop and report it without performing cleanup or continuation.

Each of at most 16 evidence references must include: unique ID; existing record/source locator and section; issuer; immutable identity/digest or authenticated record identity; independent authenticity/trust basis; covered subject/build/API/operations; evidence level S/H/A/M; original date/session and expiry/supersession if applicable; current-applicability basis or limitation; private retention/access reference. Unknown provenance stays unknown. Do not mint a digest by reading a new Mac file. Existing references can cover multiple rows.

Use one return disposition:

- **EvidenceReadyForPrimaryBinding**: actual subject identities and the plan-critical existing evidence are supplied for Primary assessment. This is a Local evidence-return label, not CandidateBound or qualification.
- **PartialExistingEvidence**: useful evidence exists but named requirements remain unknown or unsupported.
- **BlockedExistingEvidence**: the available admitted channel cannot identify the subjects or supply the needed existing evidence. State the precise missing artifact/capability and its existing owner/channel if known; do not obtain it through a new operation.

Carry forward the already-established same-session deployment/admission/approval/verification/archive accounting and all five mandatory prior anchors. **Do not re-request, recalculate, open or publish their values.** Only the separately retained prior index byte length is unavailable and may be null; admission/approval lengths remain established. Public redactions are not missing private evidence. The Local report remains the provenance for these facts; Primary has not independently inspected the private values.

## 6. Stop and return to Primary

Stop after the bounded existing-evidence return. Return it privately in the original session for relay to Primary; do not update LOCAL_VALIDATION.md or RETURN_TO_WEB.md, create a Mac report, or publish Local results under this scope. This task-specific no-publication boundary overrides generic handoff instructions to record validation in those files.

Primary applies **CANDIDATE_PLAN_BINDING.md** to the returned real subjects, maps existing evidence, prepares exact finite runtime and caller plans, and returns precise remaining gaps. A missing capability requires a separate implementation/replacement scope; no adapter is silently introduced. There is no automatic next stage. CandidateBound is still distinct from observation approval, actual runtime admission, caller qualification and the later one-attempt reader decision.

The accepted method and R05 verdicts stand throughout. D5BLocalExecution/D5LocalValidation remain NotAuthorized; independentlyReviewedExecutableAdmission Pending; approvedEnvelopeGitBlob null; R03Accepted/H2Passed/ReadyForHumanReviewGate false; native/Unity/Player NotRun and all 18 real Player cells NoCoverage.
