# Independent review request for storage roster coverage

**D5B-P01-ROSTER-COVERAGE-R01 · Primary Implementation → Independently Review**

Decide whether the synthetic model and C fixtures faithfully distinguish required identity coverage, G1 representation and the point at which a supplied identity stops output storage. This is a source-only question for part of F04. The real storage owner, inventory and actual fit remain unknown.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Then read [ledger acceptance](LEDGER_ACCEPTANCE.md), [consumption checks](CONSUMED_REVIEW_CHECKS.json), [analysis](COVERAGE.md), [examples](COVERAGE.json), [reproduction](REPLAY.md), [run](RUN.json), [storage](STORAGE.tsv), [wire](WIRE.tsv), [input and output pins](SOURCE_HOST_EVIDENCE.json), [state](STATE.json), [preservation](PRESERVATION.json), [remote identities](REMOTE_STATE.json) and [contract](PUBLICATION_CONTRACT.json).

| Object | Commit | Tree |
| --- | --- | --- |
| Ledger independent return B | `ef7e9ae548616a1d61511ca70153bf101ce73076` | `a46f7a48d0f3265ade17abfd65a6d7336d23cc3c` |
| Roster checks P | `094c4165055c2173d8ebc896ef9085e92449acbb` | `606b4277bd7e410cf931015c2558500245d5eca6` |
| Publication H | Resolve externally from verified handoff | Verify supplied tree and sole parent P |

1. Verify both parent edges and exact deltas, mode 100644, input and output pins, previous entry-point suffixes, protected objects and inherited state. Compare Primary's acceptance against the [ledger findings](../D5B_P01_EFFECTS_LEDGER_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). Preserve all earlier verdicts within their scopes.
2. Inspect all six new sources and the reused models. Reconstruct the 64-slot limit and ordered pair widths, count refusal, repeated references versus conflicting labels, omitted requirements, additional entries, distinctness and unknown overlap. Challenge both uint64 components, integer and tuple boundaries, shared ancestors, first matches and multiple simultaneous conflicts. Add bounded synthetic checks using independent expectations.
3. Replay only the isolated Web fixtures. Compare all 261 × 10 storage and 21 × 9 wire fields and coverage results. Confirm in-memory operation substitution, exact disjointness outcomes, which entries have been created, and payload and consumption at refusal. Check the separation of the output walk, Qualify self check, input observation and external evidence. Verify no promotion of simulated cancellation, empty payload, apparent disk state or unknown overlap to admissibility, retry, cleanup or custody.
4. Check the remaining F04 and F05 obligations and the blocked G2 disposition. No new limit or policy is proposed. Return **PassRosterCoverageSourceOnly** or **ReturnRequired** with independently checked identities, evidence, limitations and any corrections. Publish a fresh sibling review packet, verify its remote commit, return to Primary Implementation and stop.

Web source review only. No Local assignment or synchronization, Mac work, private data, provider contact, operational build, live observation, supervisor or reader execution. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 stay open. PE-02 independently required.
