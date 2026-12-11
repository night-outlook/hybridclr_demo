# Independent review request for the effects ledger

**D5B-P01-EFFECTS-LEDGER-R01 · Primary Implementation → Independently Review**

Assess the source-only composition of the fixed proposal, distinct scope costs and conditional identity counts. The proposal is incomplete. This review asks whether the calculator faithfully represents the reviewed source evidence and the remaining unknowns.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Then read [store acceptance](ATTEMPT_STORE_ACCEPTANCE.md), [consumption checks](CONSUMED_REVIEW_CHECKS.json), [derivations](LEDGER.md), [generated report](LEDGER.json), [reproduction](REPLAY.md), [checks](CHECKS.json), [matrix](MATRIX.tsv), [input and output pins](SOURCE_HOST_EVIDENCE.json), [state](STATE.json), [preservation](PRESERVATION.json), [repository identities](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json).

| Input | Commit | Tree |
| --- | --- | --- |
| Attempt store independent return B | `81b28726d311fdc26e3f292027f0ffa8016cce6b` | `d212e8f837e2398efdc84d77addd0b995c3c1730` |
| Calculator and test source P | `cadc4cb7efbcb3ea2a7db0624bd175e2d8a7c058` | `71073cee39c0a635c8196d131ba25dacb76dc14b` |
| Evidence H | Resolve externally from the verified handoff | Check supplied tree and sole parent P |

1. Verify the single-parent chain, two source additions, thirteen subsequent additions and two entry-point prefixes, modes, pins, original suffixes and preservation. Compare Primary's store acceptance with the [review findings](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). Preserve every previous pass.
2. Check the two Python sources and eight pinned inputs. Independently reconstruct the fixed inventory and 27 staged identities, temporary build effects, per-mode logical reservations, driver and reference encoding bounds and per-subsystem counters. Challenge the Observe worker lifetime, separate driver sleeps, probe bytes, nested counters and decision timing. Verify full reservation for uncertain prior effects.
3. Replay normal and optimized Python, including all 170 × 33 matrix fields, 76 expected refusals, 16 conditional roster cases and two high-count controls. Add bounded in-memory cases with independent calculations. Test count and arithmetic boundaries, altered or missing inputs, more than one Call, repeated Qualify scopes, and the distinction between a roster shortage and unresolved fit.
4. Confirm the report confers no authority. Reject any inference of actual space, authorization, complete F07 effects, campaign size, time guarantees, reduced reservations, admissible identities, receipt acceptance or retry rights. The [remaining inputs](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) stay open.

Return **PassEffectsLedgerSourceOnly** or **ReturnRequired** with findings, independently checked identities, calculations, evidence and limits. Publish a fresh sibling review packet, verify the remote return, hand back to Primary Implementation and stop.

Web source review only. No Local assignment, provider contact, private inspection, Mac action, operational build, live observation, supervisor or reader execution. Operational G2 remains blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 independently required.
