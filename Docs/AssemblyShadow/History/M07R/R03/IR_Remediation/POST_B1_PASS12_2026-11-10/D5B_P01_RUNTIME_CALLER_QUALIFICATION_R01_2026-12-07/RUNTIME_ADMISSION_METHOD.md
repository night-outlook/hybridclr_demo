# R01 — separate installed-runtime admission method

## 1. Purpose and current disposition

This is a **source-only qualification method**, not a current Mac admission, an available facility declaration, or a Local command assignment. It proposes the smallest separate verification boundary for the unchanged P01 preserved-record reader: independently authenticate the existing installation and its complete relevant dependency inventory, then bind that inventory to the objects that the fixed launch would select.

The source basis is `hybridclr_demo@af262395408c161f154af91c81b34f55e87bcbc3`, specifically the five repository sources listed in section 10. The reader and `LAUNCH_SPEC.json` remain unchanged. The existing reader source-only pass is retained; the next bounded review concerns this new admission method and its eventual concrete provider profile.

The returned same-session object evidence and five prior anchors are existing private evidence. Their origin and availability do not authenticate the current interpreter, standard library, or native dependencies. This method does not rediscover those anchors, copy them into an installation inventory, or modify historical admission records.

| Item | Present disposition |
| --- | --- |
| Admission-method specification | Proposed here; separate bounded review required |
| Independent verification provider | **Unbound: identity, implementation, interface, and trust-root evidence are required inputs** |
| Actual installation profile and finite candidate read plan | Not supplied by this document |
| Current runtime/import/native-dependency admission | Not established |
| Local observation or reader launch assigned | None |
| Production | `CLOSED_NO_LOCAL_EXECUTION` |
| `D5BLocalExecution` / `D5LocalValidation` | `NotAuthorized` |
| Executable admission / approved envelope | `Pending` / `null` |
| `R03Accepted` / `H2Passed` / `ReadyForHumanReviewGate` | `false` |
| Native / Unity / Player; 18 real Player cells | `NotRun`; `NoCoverage` |

## 2. Chosen boundary and trust-root prerequisite

Use **one authenticated installation profile and one finite current-binding verification**, through a specifically identified provider whose trust does not depend on executing the candidate Python installation. The smallest acceptable implementation uses capabilities already present in the independently trusted session facility. The supplied historical procedures refer to such a facility but do not identify its implementation or establish all capabilities required here. That reference cannot be promoted into proof that an appropriate provider is available now.

Before a verification plan is usable, the provider contract must name its real identity/version/pin, its authenticated provenance, its exact interface, its bounded read/hash and authentication semantics, its private evidence channel, and its failure/cleanup behavior. The contract must identify the external authority or previously admitted platform/session trust root used to authenticate the provider and installation evidence. A verifier cannot establish that root by hashing itself, trusting its own name, or asking the candidate Python to report that it is trusted.

An established independent administrative or platform evidence source may supply the authenticated installation inventory and trust verdicts. Its actual authority, record identity, integrity protection, coverage, and current applicability must be reviewable. A vendor name, installer receipt identifier, path, version string, or unattested administrator assertion alone does not establish byte authenticity or present selection.

This method includes no invocation of the target or unadmitted launcher/interpreter, no import or `dlopen` of candidate code, and no reader execution during admission. The independently trusted existing facility may use any already admitted implementation, including its own Python implementation; its exact independent identity and review are required. The prohibited step is relying on the candidate installation's execution or self-report to establish that installation's initial trust.

The method does not silently introduce `codesign`, `pkgutil`, `otool`, `xcrun`, a shell, a compiled helper, or another verification process. If a proposed provider needs an additional executable or API service, that dependency and its effects must be identified and admitted in the provider's separate concrete scope before use. An unbound provider is a hard prerequisite failure, not an invitation to choose a convenient command.

## 3. Prepare the finite candidate profile before any observation

The independently obtained provider/package evidence must first support a concrete, version-specific profile for the existing selected installation. The profile is data for review; it is not executable source and contains no invented Mac identities. Its signature or authenticated evidence reference must be checked independently of the candidate Python.

| Profile component | Required content |
| --- | --- |
| Exact launch binding | Reviewed launch-spec digest, exact executable role `/usr/bin/python3`, `-I -S -B -c` transport, sole application argument `--anchors-stdin`, cwd `/`, and the three-entry replacement environment |
| Installation identity | Actual publisher/provider, authenticated installation/build identity, exact CPython version and architecture, applicable OS/build, and source/build/configuration evidence sufficient to explain the installed startup and import behavior |
| Launcher resolution | Every applicable dispatch or resolution step, its authenticated implementation, selection inputs, actual target, and expected current binding; no assumption that `/usr/bin/python3` is the final interpreter image |
| Import selection | Ordered standard-library/search locations, startup/import rules, provider-approved resolution forms, and the inventory covering every dependency needed for startup, transport, reader behavior, refusal paths, and relevant finalization |
| Native selection | Relevant native extensions, interpreter/framework images, their loader dependencies and selection rules, and authenticated containers or platform images that cover dependencies without separate ordinary files |
| Object roster | Exact finite permitted paths or authenticated container identifiers; object role, form, expected size/digest or authenticated seal binding, selection precedence, ancestor requirements, and required presence/absence observations |
| Capability evidence | Exact-build evidence for the capabilities in section 5, with its source, scope, and limitations |
| Observation plan | Named provider operations, complete finite roster, exact limits, failure codes, retained private evidence references, and the proposed observation-to-launch applicability rules |

A dependency-complete authenticated superset is acceptable when it is simpler to verify than proving a minimal transitive closure. For example, an authenticated finite runtime package inventory can cover several possible module implementations. It must still explain selection and rule out an unverified earlier search candidate. Neither a whole-disk scan nor an unrestricted recursive directory walk is part of this method.

The direct import seeds are `sys`, `base64`, `hashlib`, `json`, `zlib`, `math`, `os`, `re`, `stat`, `time`, `errno`, and `select`. This is **not** a complete dependency roster. Startup import machinery, codecs, transitive imports, conditional/fallback implementations, and native dependencies must be derived from authenticated evidence for the exact installed build. A trace produced by executing the candidate interpreter cannot supply its initial admission.

The plan must cover applicable source files, existing bytecode, archive-based modules, built-in/frozen code, and native extensions. For built-in/frozen code, bind the authenticated containing image; do not invent individual file paths or independent module hashes. For archive-based resolution, bind the container and its reviewed member-selection semantics. For bytecode, authenticate the selectable bytes or independently establish their provider-approved derivation and binding; the source file alone is insufficient. CPython documents these distinct import forms, and `-B` suppresses bytecode writes rather than authenticating or disabling all existing bytecode reads. [E3, E4]

The plan must contain concrete numeric values before a later observation scope can be decided: maximum roster/metadata count, each readable object's maximum bytes, aggregate acquired-byte ceiling, chunk ceiling, total externally supervised duration, cleanup allowance, and private result bound. The roster and authenticated lengths determine the proposed read budget. The plan must also enumerate required absence checks and exact ancestor/selection-state observations. No bound is silently inherited from the reader's separate 120-second internal deadlines.

Admission verification has one attempt and no automatic retry. It has no automatic path discovery outside the plan, inventory expansion, limit increase, installation change, or fallback to another tool. Unknown lengths, unresolved containers, unknown selection paths, or unavailable provider bounds prevent the plan from becoming concrete. A profile awaiting these inputs remains a source-only proposal; completing a field later does not itself authorize observations.

## 4. Staged independent verification

The following stages describe a future separately scoped procedure. They assign no operation in the current Local session.

### Stage A — authenticate the evidence and provider

Authenticate the provider and the exact profile/manifest under the independently established trust root. Verify the expected publisher or code requirement, scope of the authenticated inventory, build/version applicability, and any evidence expiry or supersession. Reject unverifiable references, mismatched installation identities, or evidence that omits selected resources.

When the actual provider uses Apple's static code-signing APIs, its reviewed contract must verify the relevant sealed components against an independently specified expected requirement and the relevant architecture. A generic signature-valid result is insufficient. Apple's `SecStaticCodeCheckValidity` documentation describes validation of sealed resources and optional requirements; it also states that the result depends on the code remaining unmodified. The API is a possible independently admitted provider mechanism, not an available operation claimed by this packet. [E2]

A signed interpreter does not automatically authenticate external pure-Python files, unsealed resources, or separately loaded libraries. Platform-image or shared-cache evidence may cover a native dependency when the provider establishes its actual membership, relevant architecture/OS applicability, selection rules, and current authenticated container binding. As with frozen/built-in modules, do not invent an ordinary per-module file or separate digest when the provider authenticates a containing image. Apple's signed system volume documentation describes protection of system content; it does not identify this Mac's present security state or prove that an Xcode/Command Line Tools installation is inside that protected content. [E7]

### Stage B — establish the selected launcher-to-runtime chain

Verify `/usr/bin/python3` and each selection or dispatch step against the authenticated profile, including the state that chooses the actual interpreter. Apple documents `/usr/bin` developer-tool shims and active developer-directory selection, so the pathname alone is not evidence of the final selected installation. This method makes no assertion that a particular shim, Xcode path, or Command Line Tools version exists on the user's Mac. [E1]

Retain distinct named roles even where hashes or device/inode identities coincide. The historical `LOCAL_DEPLOYMENT.md` allowance for a stable positive link count is restricted to its named system entrypoints; it does not create a general exception for arbitrary interpreter, module, evidence, or administrative objects. That document requires the distinct actual interpreter to satisfy its stricter ordinary-executable rule. Any storage-form or policy conflict must be returned for explicit review rather than repaired or silently excused. Runtime resolution evidence does not broaden the unchanged archive reader's no-follow, owner, mode, or single-link policy.

The unchanged reader launch contains neither `/usr/bin/env` nor `/usr/bin/git`. Their historical capture roles are not new executables to admit for this reader invocation, unless an actual separately reviewed provider dependency requires them. No Git command, Xcode selection change, first-launch action, or interpreter version probe is included.

### Stage C — verify the covered objects and selection rules

Perform only the plan's independent bounded observations. For ordinary files, use the provider's reviewed no-follow/canonical-path procedure, named and held-descriptor identity comparisons, bounded byte acquisition, expected digest/size checks, and final comparisons. Record applicable device/inode, kind, mode, owner, links, size, and time metadata. Explicit provider-approved resolution steps must be evidenced; they cannot be inferred merely by following an unexpected alias.

Compare the acquired bytes to independently authenticated expected bytes or authenticate their containing seal/image. Hash agreement with another current untrusted file is not installation provenance. Ensure that every location capable of taking precedence for the required imports is accounted for, including expected absent candidates. An approved source file at a later location cannot excuse an unverified earlier archive, bytecode file, extension, or package.

Verify the native dependency closure as data under the same profile. It includes relevant transitive dependencies and loader selection rules, not only the top-level extension filename. Apple's dynamic-library documentation explains that a library can have its own dependencies and that run-path selection is ordered. Its archived examples explain the mechanism; the exact current OS/build rules must come from the admitted installation profile. [E5, E6]

Do not load candidate libraries to discover them. If static authenticated evidence cannot close an applicable dynamic-selection branch, return that branch as unestablished. Do not convert a successful top-level signature check into an assertion about its entire external dependency closure.

### Stage D — bind the result to a later possible launch

Produce a private, bounded result that binds the exact profile/manifest, provider identity, evidence references, observed installation objects, selected resolution state, capability basis, launch-spec digest, observation interval, and remaining limitations. The result must distinguish verified comparisons from authenticated origin and from declarations whose authority has not been established. Missing or contradictory evidence yields blocked qualification with a fixed reason and retained completed observations.

A successful method result can support a **separate concrete launch decision**. It does not start the reader. The eventual caller must reference this exact admission and establish its continued applicability to the selected installation; unresolved session change, installation drift, selection change, or dependency substitution invalidates readiness. The current-binding procedure and its observation limits must be explicit. Discrete before/after checks do not prove continuous custody, and external deadlines do not promise preemption of blocked kernel operations.

No previous `LOCAL_ADMISSION.json`, approval record, deployment object, archive record, or reader stdout is rewritten. The installation evidence remains separate private evidence referenced by the eventual caller receipt. A whole installation manifest need not be copied into that bounded receipt.

## 5. Capabilities required by the unchanged source

These requirements are derived from source symbols, not a claim that the current Mac provides or has passed them. Provider/build evidence must establish their applicability before a candidate process can rely on its own preflight checks.

| Capability | Exact source dependency and scope |
| --- | --- |
| POSIX filesystem API | `fs_CAPABLE`: `os.name == "posix"`; `O_DIRECTORY`, `O_NOFOLLOW`, `O_NONBLOCK`; `os.open` and `os.stat` in `os.supports_dir_fd`; `os.stat` in `os.supports_follow_symlinks` |
| Descriptor-relative and no-follow observations | `FileSetReader._open`, `_named`, `_open_directory`, `_validate_node`: directory-relative opens and no-follow named metadata, `os.fstat`, canonical absolute root handling, and stable comparison of named/held objects |
| Read and close behavior | `FileSetReader.read`, `close`, `__exit__`: `os.read`, `os.close`, ordinary file/directory classification, bounded reads, retained descriptors, and reporting of close uncertainty; an exceptional close is not retried |
| Metadata and policy | `fs_fingerprint`, `_directory_policy`, `_file_policy`: device/inode, mode, UID/GID, link count, size, `st_mtime_ns`, `st_ctime_ns`; archive root 0700/current UID and selected ordinary files 0600/current UID/single-link |
| Optional descriptor flag | `_open_directory` and `read` use `getattr(os, "O_CLOEXEC", 0)`. `O_CLOEXEC` is optional in this implementation, not an additional `fs_CAPABLE` admission predicate |
| Monotonic time | `FileSetReader` and `rc_read_anchor_stdin`: finite monotonic time and bounded waiting; archive checks occur between operations and cannot preempt a blocked read |
| Stdin readiness and EOF | `rc_read_anchor_stdin`: `select.select([0], [], [], remaining)`, `os.read(0, ...)`, complete EOF delivery, a 4,096-byte acceptance bound and 4,097-byte overflow-detection ceiling |
| Identity and working directory | `rc_runtime_preflight`: positive matching real/effective UID through `os.getuid`/`os.geteuid`, `os.getcwd() == "/"`, and exact application arguments |
| Runtime configuration | `rc_runtime_preflight`: Darwin, CPython major/minor 3.9 through 3.14, isolated mode, no-site mode, and no bytecode writes. The historical deployment/continuation scope also states darwin arm64; the reader preflight itself contains no architecture check |
| Encoding, digests, and structured data | `pin_bytes`, `canonical_json`, `strict_json`, `fs_json_*`: SHA-256, Git-blob SHA-1, strict UTF-8 decoding, ASCII serialization, finite numeric behavior, duplicate-key refusal, and the existing bounded JSON rules |
| Transport and execution | `LAUNCH_SPEC.json` `argv[5]`: `sys` startup, base85 decoding, bounded zlib decompression, exact decoded length/SHA-256, complete single compressed-stream validation, then `compile`/`exec` of the admitted reader bytes |
| Output | `main` and transport fallback handlers: binary stdout writes/flushes and the fallback ASCII text write/flush path, with their single-attempt output latches and numeric terminal behavior |

The direct-import dependencies in section 3 and their startup/native closure support these capabilities. Passing `fs_CAPABLE`, matching version strings, or successful calls made by an unadmitted interpreter cannot supply independent evidence for the interpreter that made them. In particular, `ReaderRequiresAdmittedMacRuntime` is the error name for a platform predicate; `rc_runtime_preflight` does not consult an independent runtime-admission record.

CPython's documented path initialization is version-sensitive. For example, the 3.14 documentation states that `pyvenv.cfg` affects prefix initialization before `site`, and that expected zip locations may enter the search path even when absent. That supports requiring the exact installed build's rules; it does not establish that this Mac uses 3.14 or those specific paths. [E4]

The reader's capability evidence remains distinct from physical filesystem qualification and from caller supervision. No new filesystem fixture, selfcheck, replay, or unrelated reader change is part of this method.

## 6. What Primary can implement now

Primary can prepare and review the manifest/profile schema, finite read-plan validator, fixed result vocabulary, coverage rules, and pure evidence-comparison logic without choosing an actual provider or fabricating installation facts. Source-host fixtures can cover missing provenance, omitted dependencies, unknown resolution forms, stale selection state, conflicting identities, wrong launch binding, excessive bounds, and incomplete provider outcomes. Such fixtures establish behavior of the new logic only; they do not qualify the Mac.

A provider adapter can be implemented concretely only against the real reviewed facility interface. Until that interface is supplied, an adapter contract with an explicit unavailable result is the honest implementation boundary. A mock provider, an assumed native API bridge, a source-only helper, or an executable built elsewhere is not an admitted Local facility.

| Primary-owned source work | Unavoidable independent inputs |
| --- | --- |
| Define and validate a finite candidate profile and read plan | Actual provider identity/interface/provenance and admitted platform/session trust root |
| Define dependency coverage and selection-completeness rules | Authenticated inventory for the exact installed build, including startup, import, and native loader behavior |
| Implement bounded pure comparisons and refusal states | Real installation paths, version/build/architecture, resolution state, objects, and applicable expected seals/digests |
| Review source-level integration contract and fixtures | Provider evidence for bounded operations, capabilities, private retention, current binding, and uncertainty reporting |
| Prepare a concrete scope from the completed profile | The later decision authorizing precisely those observations; a subsequent distinct reader-launch decision |

This separation avoids making the reviewed reader into its own verifier and avoids a second whole-reader review merely to address missing installation evidence.

## 7. Counterexamples the method must refuse

1. **Historical admission plus matching version.** The archived capture record and its admission agree, but no independent current runtime/import inventory is supplied. `id_runtime` and `id_project_identity` explicitly preserve unauthenticated installation provenance and declarations-only references; historical agreement cannot admit the new process.
2. **Matching launcher hash with unresolved dispatch.** `/usr/bin/python3` matches a trusted shim, but its selected developer installation is unknown or changed. The final interpreter remains unbound even if another system tool shares that inode/hash.
3. **Authenticated `.py` files with unchecked alternatives.** A source inventory omits selectable `.pyc`, zip, frozen, or native objects, or an earlier search location. `-I -S -B` does not make that inventory complete. [E3, E4]
4. **Signed interpreter with uncovered dependencies.** The executable's signature is valid, but an external module, library, or loader search branch is not covered by independently authenticated evidence. Static code validation covers the components it seals, not every external dependency by implication. [E2, E5]
5. **Python-generated admission evidence.** A new `python -c` probe prints `sys.path`, `sys.version`, module origins, or self-computed hashes. Startup and imports have already executed; the probe cannot bootstrap its own admission.
6. **Unbounded plan or unsupported provider.** A manifest requests recursive discovery, unknown byte totals, an unreviewed helper, or operations the provider cannot evidence. Readiness stops before observation rather than expanding scope.
7. **Stale current binding.** Earlier comparisons passed, but selection state changed, installation substitution is unresolved, or the later launch cannot be tied to the same profile. The old record remains evidence of its observations, not current permission to proceed.

## 8. Stopping point

Stop at the separate review of this source-only method and the identification of the real provider/profile inputs. No Mac operation, new process, source execution, probe, deployment change, archive read, file write, signal, repair, retry, or reader launch is assigned here.

If the provider trust root or authenticated dependency-complete inventory cannot be supplied, report that exact prerequisite as blocked. Do not install another runtime, replace the launch, weaken dependency coverage, or use candidate Python output to manufacture the missing evidence. The existing source-only reader pass and all closed production gates remain unchanged.

## 9. Official platform and CPython references

These references support the method's design constraints. They do not authenticate the user's installed objects or establish a tested 3.9–3.14 runtime matrix.

- **[E1] Apple, Technical Note TN2339, “Building from the Command Line with Xcode FAQ.”** Documents developer-tool shims in `/usr/bin` and active developer-directory selection. <https://developer.apple.com/library/archive/technotes/tn2339/_index.html>
- **[E2] Apple, `SecStaticCodeCheckValidity`.** Describes sealed-component validation, optional code requirements, architecture selection, and the limitation under concurrent modification. <https://developer.apple.com/documentation/security/secstaticcodecheckvalidity(_:_:_:)>
- **[E3] Python Software Foundation, Python 3.14 command-line documentation.** Describes `-I`, `-S`, `-B`, and bytecode-validation controls. <https://docs.python.org/3.14/using/cmdline.html>
- **[E4] Python Software Foundation, Python 3.14 import and path-initialization documentation.** Describes built-in/frozen/path import mechanisms, source/bytecode/native/zip forms, cached-bytecode semantics, and version-specific path initialization. <https://docs.python.org/3.14/reference/import.html> and <https://docs.python.org/3.14/library/sys_path_init.html>
- **[E5] Apple, “Dynamic Library Usage Guidelines.”** Explains dependent and dynamically loaded libraries, including transitive library dependencies. This is archived mechanism documentation, not a current installation manifest. <https://developer.apple.com/library/archive/documentation/DeveloperTools/Conceptual/DynamicLibraries/100-Articles/DynamicLibraryUsageGuidelines.html>
- **[E6] Apple, “Run-Path Dependent Libraries.”** Explains `@rpath` and ordered run-path selection. <https://developer.apple.com/library/archive/documentation/DeveloperTools/Conceptual/DynamicLibraries/100-Articles/RunpathDependentLibraries.html>
- **[E7] Apple Platform Security, “Signed system volume security.”** Describes the scope and integrity mechanism of signed system content. <https://support.apple.com/guide/security/signed-system-volume-security-secd698747c9/web>

## 10. Repository source references

All references below are to the authenticated source basis named in section 1; no Mac contents are inferred from them.

- `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/p01_reconcile_v1.py`: direct imports; `fs_CAPABLE`; `fs_fingerprint`; `FileSetReader`; `pin_bytes`; `strict_json`; `canonical_json`; `id_runtime`; `id_admission`; `id_project_identity`; `rc_read_anchor_stdin`; `rc_runtime_preflight`; `main`.
- `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/LAUNCH_SPEC.json`: exact `argv`, `argv[5]` source transport, `cwd`, `environment`, `source`, `sourceDelivery`, `stdin`, `effects`, `limits`, and source-only status.
- `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PRESERVED_RECORD_RECONCILIATION_PROPOSAL_R01_2026-12-07/ADMISSION_AND_CALLER.md`: sections 2, 3, and 8 require independent current runtime/stdlib/native admission, preserve the exact launch, and assign a separate bounded review for a new admission method.
- `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_CAPTURE_C01_R01_SYSTEM_ENTRYPOINTS_2026-12-04/LOCAL_DEPLOYMENT.md`: sections 1, 3, and 4 distinguish independent installation evidence from runtime observations and restrict the named system-entrypoint link-count exception.
- `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_CAPTURE_C01_R04_CHILD_ENVIRONMENT_2026-12-05/RESUME_EXISTING.md`: sections 1, 3, and 4 preserve fresh installation reconciliation and distinguish the procedural same-session gate from independent authentication and continuous custody.
