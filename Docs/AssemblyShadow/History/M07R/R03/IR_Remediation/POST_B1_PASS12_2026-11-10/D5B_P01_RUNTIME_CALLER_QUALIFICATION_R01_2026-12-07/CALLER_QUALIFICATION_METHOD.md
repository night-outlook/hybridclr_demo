# Separate caller qualification method

## 1. Disposition and bounded subject

This is a **source-only qualification-method proposal**, based on the authenticated source snapshot `af262395408c161f154af91c81b34f55e87bcbc3`. It supplies no caller, executable wrapper, oracle, Local command, or executed fixture result. The existing R05 source-only pass remains unchanged. The latest Local return's established R05 source/launch binding and private prior-anchor/object evidence remain accepted within their reported limits; this method does not reopen them.

The qualification subject is one **concrete existing caller facility**, including its actual dispatch, input, capture, wait, ownership, and cleanup paths. That subject is presently **unbound**: the inspected material supplies neither its authenticated identity/version nor its applicable API/implementation contract. Historical R04 receipts cover only part of the required outer boundary. No caller capability or current Mac applicability is established by this document.

The next assigned role is **independent review of this new method only**. A method pass cannot qualify an unidentified caller, admit a runtime, authorize a diagnostic process, or assign the R05 invocation. It does not require another whole-R05 review.

## 2. First required provider input

After method review, the first qualification input must come from the owner/provider of the existing facility used for the retained session. Request an authenticated, finite evidence packet containing:

1. The facility's concrete name, version/build or immutable identity, relevant review reference, and exact API revision. Bind these to the facility applicable to the proposed session; a generic product name is insufficient.
2. The reviewed launch/capture/wait/cancellation implementation and source identity, or independently reviewed managed-provider evidence covering those exact paths where implementation source is unavailable. Include the authenticated API contract and any dispatch/transport layers between the submitted request and the created process.
3. A requirement-by-requirement mapping to evidence for direct argv transport, replacement environment/cwd, private bounded stdin, separate raw streams, actual wait status, ownership, monotonic deadlines, cleanup, and private evidence retention. Mark each requirement supported with evidence, unsupported, or unknown.
4. Any installation, platform, API-size, transport, or session limitations affecting that mapping; the means of binding later observations to this reviewed facility; and whether any new wrapper, helper, spool, or implementation change would be needed.

This is capability discovery from existing source, documentation, and retained evidence. It assigns no Mac read, probe, process, signal, or trial invocation. A shell command interface, a display-output limit, a session token, or a timeout/yield option is not by itself proof of the required execution semantics.

If this packet cannot identify a suitable existing facility, return blocked qualification with the exact absent or unsupported capability. Do not substitute a newly written nested Python wrapper. Creating or modifying a caller would be a separate implementation/admission scope, not completion of this method.

## 3. Exact unchanged R05 target

The qualification profile must bind the following existing requirements without modifying the reader or rebuilding its literal argument. [S1, S2, S3]

| Boundary | Required binding |
| --- | --- |
| Source | Reader `1.0.3`, request `D5B-P01-RECONCILIATION-READER-R05`; standalone 156,028 bytes, SHA-256 `921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8`. |
| Launch specification | Unchanged `LAUNCH_SPEC.json`, SHA-256 `fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076`. |
| Actual argv | All seven elements directly: `/usr/bin/python3`, `-I`, `-S`, `-B`, `-c`, the complete literal `argv[5]`, `--anchors-stdin`. No shell, `/usr/bin/env` prefix, extra startup flag, substituted interpreter, or rewritten source. |
| Literal argument | Exactly 51,953 UTF-8 bytes, SHA-256 `bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc`; literal newlines and punctuation preserved. The existing canonical argv encoding is 52,168 bytes with SHA-256 `7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2`. |
| Environment and cwd | Replacement map exactly `LANG=C`, `LC_ALL=C`, `PATH=/usr/bin:/bin:/usr/sbin:/sbin`; cwd `/`. No inherited extra entry or normalization after startup substitutes for this caller boundary. |
| Stdin | Exact approved private prior-anchor bytes, UTF-8, at most 4,096 bytes, delivered once, followed by EOF. Evidence covers complete delivery and closure. The reader's 4,097-byte overflow ceiling does not permit the caller to send excess input. |
| Process budget | Sole new Python process; no added shell, wrapper, child/helper, capture replay, Mac spool, network action, or deployment/repository change. Supervision is provided by the existing reviewed caller. |
| Ownership | Established owned private session/process group and retained direct-child handle. Neither a PID string nor inferred group identity establishes signalling authority. |

The argument and argv digests bind reviewed data. An API request containing those bytes establishes what was submitted; actual transport fidelity additionally requires the reviewed provider path and applicable conformance evidence. The packed source's self-check does not authenticate already executed startup, transport, or caller components.

## 4. Why R04 is insufficient for this outer boundary

The following are source/specification observations, not assertions that any new fixture ran. R04's internal process metadata and the external facility that launches R04 are separate subjects. [S4, S5, S6]

| R04 evidence or prescribed behavior | Remaining R05 qualification gap |
| --- | --- |
| R04 uses a 54,069-byte inline source at `argv[10]`, with `/usr/bin/env -i` before Python. | Exact seven-element direct launch and 51,953-byte literal transport through the identified current facility. A historical larger argument does not establish every later transport property. |
| Parent checks permit specified startup extras, then normalize in process; the fixture bootstrap separately validates/removes an optional CF entry. | The caller must supply R05's exact three-entry replacement environment before Python startup. |
| Outer commands use closed/EOF stdin; internal fixtures use `DEVNULL (EOF)`. | Nonempty bounded private input, short-write handling, complete once-only delivery, and evidenced closure/EOF. |
| R04 prescribes 1 MiB per outer stream. Internal fixtures use 256-byte caps; the probe uses 16 KiB. | R05's asymmetric stream bounds, any-stderr refusal, complete separate private raw capture, and actual outer wait outcome. |
| `FixtureProcessAdapter` delegates to the original internal helper; `safe_capture` projects its metadata; `capture_completed` checks its completion fields. | These functions do not implement or authenticate the outer caller's dispatch, ownership, capture, wait, or cleanup path. |
| Internal commands use 5 seconds, except the 0.25-second timeout fixture, and up to 5 seconds cleanup. | The outer 300-second total and distinct at-most-10-second invalid-attempt cleanup, including creation, startup, stdin, both EOFs, and reap. |
| `RESUME_EXISTING.md` names an existing trusted session facility without supplying its concrete implementation/API identity. | The provider evidence requested in section 2 remains necessary. |

Retain useful historical receipts with their exact subject, date/session, and observation limits. Do not convert inner-child facts into outer-caller facts, declarations into authenticated capability, or historical observations into current applicability.

## 5. Required supervision and evidence semantics

The total attempt deadline is **300 seconds on an admitted monotonic clock**, beginning immediately before process creation. It includes creation, startup/imports, stdin delivery/closure, reading, both stream drains and EOF observations, actual termination, and direct-child reap. R05's two internal 120-second intervals do not supervise these outer boundaries. [S1, S2]

**Creation can itself block or become uncertain.** A provider wait/yield timeout must not be mistaken for process-creation cancellation or proof that no child exists. The reviewed provider must explain how it observes an in-flight creation deadline and reports a bounded unresolved outcome if creation or ownership cannot be resolved. If no owned handle is available, cleanup remains unresolved; this authorizes no process search, inferred signal, or retry. A test that starts its clock only after a process handle returns does not cover the contract. No fixture or deadline policy proves hard kernel preemption.

Timeout, overflow, interruption, capture failure, uncertain ownership, or uncertain cleanup permanently invalidates the attempt. Starting at that invalidating event, cleanup has at most **10 additional seconds**: TERM for at most **5 seconds**, then, if needed, KILL plus reap and final drain within at most **5 seconds**. An early invalidating event starts this allowance immediately; it does not retain the unused portion of the 300 seconds. Repeated errors do not restart either allowance. Unresolved cleanup is reported as unresolved, never converted into success. There is **no retry after any outcome**, including lost output or uncertain creation.

The caller drains stdout and stderr separately and concurrently from launch. Admissible stdout is at most **32,768 bytes**, with at most one extra byte acquired to detect overflow. Stderr private retention is at most **4,096 bytes** plus one overflow-probe byte; **any stderr byte refuses result admission**. On an invalidating event, bounded concurrent cleanup draining may continue, but retained prefixes remain incomplete and cannot receive a complete-stream digest. Both EOFs, no capture error/overflow, actual wait, owned pipe closure, and direct-child reap must be evidenced before result admission. Reap, pipe EOF, and group signalling do not establish descendant extinction or continuous custody.

The provider must preserve facts separately from assertions:

| Evidence | Required interpretation |
| --- | --- |
| Requested argv/environment/cwd | Submitted values, bound to the reviewed transport path; not self-proving actual startup facts. |
| Input counts/digest and close event | Evidence from the provider's actual input path; a child statement or a requested EOF flag alone is insufficient. |
| Separate raw stream objects, counts/digests, read/EOF events | Bind the complete captured bytes or explicitly incomplete prefixes. Display excerpts, merged output, or a `complete=true` assertion without applicable capture evidence are insufficient. |
| Actual wait result | Preserve exit versus signal termination from the direct-child wait API. Do not substitute reader JSON, shell status translation, or a guessed 128-plus-signal mapping. |
| Ownership, timestamps, TERM/KILL/reap/close events | Bind the actual owned handle and reviewed clock/cleanup path; a test trace or caller-written metadata field alone does not prove a real operation. |

Use existing authenticated provider records and bounded traces where available. A new instrumentation requirement or provider code change requires its own bounded review. Public method artifacts contain no private raw streams or anchors.

The separate private caller receipt is at most **8,192 ASCII bytes**, never appended to reader stdout. It binds source/launch, caller/runtime/scope references, actual invocation/input evidence, separate raw-stream references/counts/digests/EOF states, actual wait, finite monotonic duration, invalidity, ownership/cleanup outcomes, and decision. It contains fixed reason codes rather than raw stderr, exception text, anchors, or the literal source. Missing evidence or an over-bound receipt refuses admission; silent truncation is not allowed. A well-formed receipt cannot replace missing provider or raw-capture evidence. [S2, section 7]

For unchanged R05, a verified selected-record result is `VerifiedSelectedRecords` / `Partial` / numeric exit **2**, with `WholeR04WrapperDigestNotRecorded` retained. `Complete` / 0 is unexplained for this release. Complete source-defined refusal packets remain refusals. Exit 130, signal termination, exit 74, mismatched exit/packet, prefix/empty output, extra records, or any caller-invalidated attempt cannot be admitted as successful reconciliation. Validate transport fallback packets against their actual reviewed whitespace-bearing format; do not impose compact serialization universally. [S2, section 6; S3]

## 6. Finite planned qualification cases

**None of the cases below has been executed by this packet.** No executable harness or runtime test is assigned while the provider/API remains unbound. These cases define a finite review and later qualification target, not a claim of caller capability.

Evidence levels are cumulative but not interchangeable:

- **S — source/contract review:** inspect the pinned candidate's implementation, API, and evidence model. Static examples establish requirements or code behavior, not actual invocation facts.
- **H — synthetic source host:** after the actual API is identified and a separate bounded test scope is approved, use synthetic data/hosts for relevant integration cases. No private anchors or Mac archives, and no R05 launch. Host observations apply only to that tested host and candidate path.
- **A — candidate actual API:** test the real identified facility/interface in the approved synthetic scope; a mock or invented adapter is not this evidence level. Bind request, raw results, actual wait, ownership, and timing to the candidate identity.
- **M — current Mac applicability:** independently establish the reviewed facility/runtime's applicability to the intended Mac session using the later admitted method. H/A do not establish M. Runtime admission must precede any future diagnostic Python launch. This packet assigns no M operation.

| Planned family | Positive and negative cases; required distinction | Levels needed for its eventual claim |
| --- | --- | --- |
| Literal transport | Exact R05 bytes as inert test data; reject one-byte mutation, omitted newline, escaped-newline conversion, truncation, extra/reordered argv, shell or env prefix. A receipt of submitted bytes alone is insufficient. | S; H/A for actual API transit; M for applicability. |
| Environment/cwd | Exact replacement map and `/`; reject missing/changed/extra keys, including CF and R04 tool keys, inherited environment, or changed cwd. | S; H/A for actual creation path; M. |
| Input | Complete bounded once-only synthetic input with short writes and EOF; reject 4,097-byte input before launch, partial/extra/repeated delivery, failed close, or missing EOF. | S; H/A; M. |
| Separate capture | Concurrent interleaved binary writes reconstruct distinct exact streams; reject merged channels, line conversion, read failure, missing EOF, or prefix-as-complete claims. | S; H/A; M. |
| Stream boundaries | Exercise stdout at 32,768 and 32,769 bytes; stderr at zero, one, 4,096 and 4,097 bytes. Distinguish capture capacity from packet validity; any stderr refuses result admission. | S; H/A; M. |
| Packet/wait matching | Complete synthetic source-consistent `Partial` / 2; reject `Complete` / 0, absent LF, trailing material, second record, mismatch, missing actual wait, or a valid packet preceding signal termination. Distinguish numeric 130 from a signal and preserve both as invalid. Include reviewed fallback refusal formats and exit 74. | S; H/A for actual wait/stream binding; M. |
| Total deadline | Creation pending before a handle, startup stall, blocked input, delayed EOF and delayed reap; test invalidation at each boundary. A later complete packet/exit cannot clear invalidity. No simulated clock proves real provider preemption. | S; H/A with bounded synthetic cases; M. |
| Ownership/cleanup | Established owned targets; unknown/lost ownership; TERM completion and KILL escalation; failed signal, unreaped child, uncertain pipe close, and cleanup expiry. No inferred target or extinction claim. | S; H/A on owned synthetic subjects only; M. |
| Time accounting | Invalidation early and at the total deadline; TERM at most 5 seconds and KILL/reap/drain at most 5 more; repeated error cannot reset budgets. Report unresolved outcome when bounded cleanup cannot establish completion. | S; H/A; M. |
| Receipt/privacy | Complete separate receipt within 8,192 ASCII bytes; reject missing evidence, contradictory events, oversize/truncation, raw private content, or appending it to stdout. | S; H/A for real provider records; M. |
| No retry | One consumed attempt for success, refusal, interruption, lost output, uncertain creation, and cleanup failure; reject any second launch or resumed automatic launch. | S; H/A; M. |

Later fixture review must identify exact candidate bindings, finite test inputs, expected outcomes, and retained evidence before execution. Exact R05 request serialization can be inspected without dispatch. A later inert transport test may carry the literal as data to a reviewed diagnostic receiver; disclose its different executable/argv and do not claim that it observed the unchanged R05 invocation. Synthetic diagnostic programs must be separately reviewed inert test subjects; they cannot be substituted into the eventual R05 Local launch. Source-host integration uses an appropriately admitted synthetic runtime, and gives no permission to launch an unadmitted Python on the Mac.

## 7. Return and stopping point

Independent review returns a verdict on **this method and its bounded qualification plan**. Following a method pass, provider capability discovery supplies section 2's first missing input. Only then can a separate candidate-specific source/API review and bounded synthetic qualification scope become concrete. Any absent capability returns blocked qualification; no pass is inferred from a completed matrix or hypothetical fixture outcomes.

No Local operation, R05 retry, new caller implementation, runtime probe, file spool, or source change is assigned. Production remains `CLOSED_NO_LOCAL_EXECUTION`; `D5BLocalExecution` and `D5LocalValidation` remain `NotAuthorized`; executable admission remains `Pending`; `approvedEnvelopeGitBlob` remains null; acceptance/review gates remain false; Native/Unity/Player remain `NotRun` and the 18 real Player cells remain `NoCoverage`.

## Source references

- **[S1]** `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/LAUNCH_SPEC.json`: argv, environment/cwd, effects, source transport, input/output and internal limits.
- **[S2]** `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PRESERVED_RECORD_RECONCILIATION_PROPOSAL_R01_2026-12-07/ADMISSION_AND_CALLER.md`: sections 3–8, exact launch, outer caller, capture, termination, receipt and stopping conditions.
- **[S3]** The same proposal directory's `LAUNCH_BINDING.json`: literal and canonical argv pins, unchanged release result tuple and required whole-wrapper gap.
- **[S4]** `Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/p01_resume_r04.py`: environment requirements/normalization, `FixtureProcessAdapter`, `safe_capture`, `capture_completed`, `child_probe`, and `main`.
- **[S5]** `Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/COMMANDS_R04.json`: inline source, outer command vectors, stdin, status caps, probe and full-selfcheck fixture contracts.
- **[S6]** `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_CAPTURE_C01_R04_CHILD_ENVIRONMENT_2026-12-05/RESUME_EXISTING.md`: existing session facility, literal transport, outer capture, internal fixture boundaries and historical stopping rules.
