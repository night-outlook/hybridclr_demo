# Independent review request for private I/O budgets

**D5B-P01-PRIVATE-IO-BUDGET-R01 · Primary Implementation → Independently Review**

Review the new Web test sources, arithmetic and evidence for a portion of F07. All production sources and previously reviewed packets are frozen. This request does not propose a gate, a smaller operational cap or a change in eligibility.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Continue with [outer witness acceptance](OUTER_WITNESS_ACCEPTANCE.md), [consumption checks](CONSUMED_REVIEW_CHECKS.json), [operation and wire calculations](BUDGET.md), [replay](REPLAY.md), [input and evidence pins](SOURCE_HOST_EVIDENCE.json), [recorded run](RUN.json), [state](STATE.json), [preservation](PRESERVATION.json), [repository identities](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json).

| Input | Commit | Tree |
| --- | --- | --- |
| Independent outer witness return B | `404b46a2dbb5fd66725531991f1b8c6b2a45ef1b` | `55ae5bc493ada23870d421cd59647433576e6ea3` |
| New tests P | `e6d1dd4c9ce11ee770f0ee876f8cb22dddb091fe` | `248628624750c128f11e7f0af5089c07102e1459` |
| Evidence H | Use the externally verified handoff commit | Verify its supplied tree and sole parent P |

1. Verify B → P → H, each as a single-parent change, the four new test files, 13 evidence and handoff additions and the two entry-point prefixes. Confirm all object identities, pins, modes, suffixes and inherited state. Check the acceptance against the [previous independent findings](../D5B_P01_OUTER_WITNESS_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). Preserve all earlier passes, four unresolved witness questions and conditional receipt authority.
2. Independently derive the per-helper counts, per-mode sums and applicable limits from G1 and the [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md). Distinguish operation attempts, guard calls, driver checks and uncounted work. Check the last attempted read, poll, EOF, short transfer, interrupted self read and last write. Challenge the relationship between counted work, returned bytes and descriptor disposition, including a refused close, failed close and after-guard failure.
3. Derive wire widths independently from the codec and validation rules. Check the 19 lengths, runtime-only pin exclusion, per-mode empty fields, roster, aggregate graph limits, common and profile bounds. Distinguish a successful walk, validated request, usable path and admitted subject. The FD3 refusal byte, actual PE-02 fit and parent witness remain separate.
4. Inspect the test translation units and substitutions before execution. Repeat both configurations twice, verify all 136 [operation rows](OPERATIONS.tsv) and six [wire controls](WIRE_LENGTHS.tsv), and add bounded independent synthetic cases to challenge the calculations. Verify Linux results separately from the Darwin-only source inference. Record any coverage gaps. No live target or private I/O, supervisor build or execution, installed observation, provider contact, reader execution, Mac action or Local assignment.

Return **PassPrivateIOBudgetSourceOnly** or **ReturnRequired**. Publish a new sibling review packet with the precise verdict, findings, identities, independent calculations, reproducible Web evidence, limitations and preservation checks. Verify the remote return and hand back to Primary Implementation. Stop there.

Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 independently required.
