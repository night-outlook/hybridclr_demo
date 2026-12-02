# S3 source design · proposal publication, closure and private imports

The independent S2 review accepted the writer at `75d19e0496fed2b29e6d320f2354f49ee2909869`. The review publication `1f1aa331b0f2cf452ef2017d6811493d8e7dfb6f` and the user's continuation open S3 under section 5 of the accepted plan. S3 answers a specific question: which code and data can the proposed runner select, and which code actually initializes when its imports are observed? [Accepted plan](../D5B_SUCCESSOR_DESIGN_PLAN_2026-11-30/PLAN.md) · [S2 verdict](../D5B_SUCCESSOR_S2_R02_CORRECTION_2026-12-01/INDEPENDENT_REVIEW.md)

## Identities and order

The implementation uses the design's H → E → A → C order. In a disposable test repository, H is a source commit with the reviewed writer's approval literal set to `None`. E is the original proposal JSON byte sequence, which identifies the four source roles and reviewed contract and operation. A is a commit on a distinct local ref whose only parent is H. C is the external closure descriptor built after A exists. The verifier receives C's original bytes and a separate Git blob identity. Actual feature-branch code contains no committed E or production runner. The imported candidate in the fixture has E's hash in its writer literal. E's proposal kind is rejected by the executable envelope parser.

| Boundary | What is checked | What the successful observation records |
| --- | --- | --- |
| Publication | Read the two commit objects and refs, verify the complete tree delta and modes, compare the writer against reviewed bytes with one literal replaced, and validate proposal fields and byte binding. | H/A identities, sole parent, the two actual changed paths, closed proposal and preserved source identities. |
| Artifact closure | Recompute the descriptor from objects, observe the checkout, compare selected files against their blobs, recheck the checkout, refs and selected bytes. | Immutable snapshots of eight selected code/data artifacts and separately classified qualification helpers. Other inherited files stay outside the selected roster. |
| Private imports | Revalidate externally pinned C, compile captured module bytes, initialize the private import graph, and check each declared callable against its defining globals and compiled code object. | The module identities, observed import forms, actual callable owners, and original code-byte reads made by the S2 dynamic compiler bootstrap. |

The selected runtime artifacts are the V2 entry and writer, retained preflight module, S1 compiler, original legacy plan, semantic adapter, preflight profile, and E. C separately identifies the retained AP1 Git reader, retained AP2 checkout routines, and the three V2 verifiers with their dependency edges. The verifier sources are bound externally after fixture H and A exist. Implementation builds the V2 publication, closure and import verifier in dependency order.

## Binding S2's dynamic compiler

Reading the compiler file at qualification time alone would leave open which code S2 actually initializes. The private observer calls the accepted writer's own `_initialized_compiler`. Inside that private module it binds the two code-file reads to the already captured compiler and transformed writer bytes. It observes S2's request to compile and execute those compiler bytes, verifies the fresh module and function owner, and checks the writer's separate source-file observation. This binding is specific to the observed private invocation. The S2 public entry and shipped writer retain their accepted behavior.

The private import graph also verifies that the entry's `main` is the reviewed V2 writer's `main`, that the writer selects the retained preflight module, and that the intended compiler, adapter, plan and profile identities match. Reported paths are lexical provenance during import observation. The observer assumes a trusted Python interpreter and standard library. Its result does not establish physical custody, code signing or a production execution environment.

## Evidence and stage boundary

The publication, closure and import tests use local Git objects, real disposable checkout files, original captured bytes and the real bounded observers. Specific mismatches exercise each rejection boundary. The evidence distinguishes files inherited through Git, files selected and captured, module top-level code initialized, and functions actually called. The stage stops before an S4 call to `read_bound_plan`, compiler semantic evaluation or `checked_profile` for runner configuration. Test-only parser checks and previously accepted writer suites retain their own purposes.

Independent review owns the S3 source verdict. S4 still requires real configuration consumption, unchanged AP5 compatibility, identity composition, complete original C/I validation including P-N01, and comparison after consumption. Local admission, Unity, IL2CPP, native builds and Player execution require separate qualification and authorization.
