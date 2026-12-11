# Independent review request for the outer witness reference

**D5B-P01-OUTER-WITNESS-R01 · Primary Implementation → Independently Review**

Review the pure Web reference codec, its proposed format and the bounded evidence for the external witness portion of F07. Review the interpretation of F03 limits. No adoption, controller selection or actual qualification is requested.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Then read [PE-02 acceptance](PE02_ACCEPTANCE.md), [format](FORMAT.md), [replay](REPLAY.md), [source-host evidence](SOURCE_HOST_EVIDENCE.json), [state](STATE.json), [preservation](PRESERVATION.json), [repository inputs](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json).

| Input | Commit | Tree |
| --- | --- | --- |
| PE-02 independent return B | `f4f1da3ca3334f80d6d19ee4d5b9ff616b00a19d` | `7c7de073b3da2a8802e341c8c41fbda55838a83a` |
| Test and reference source P | `baf256cb84de0afc8206cc67eedbbc0a678a05c8` | `34a676b9dff5a156455053787fbd18c91baf2c0a` |
| Evidence H | Resolve from the externally verified handoff | Confirm the supplied tree and sole parent P |

1. Check exact ancestry, deltas, prior packet pins and both entry-point suffixes. Confirm Primary's PE-02 acceptance matches the independent verdict with its five limits. Preserve all prior passes and authority boundaries.
2. Independently reconstruct the record layout, maximum byte counts and at least one Call and one non-Call record. Check the G2 [effects](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md), [bootstrap design](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md) and [G1 protocol](../D5B_P01_NATIVE_SUPERVISOR_G1_R01_2026-12-09/PROTOCOL.md). Distinguish outer and inner subjects, channel direction and the point of snapshot.
3. Replay both configurations. Test truncated and noncanonical input with fresh digests, external binding substitutions, mode separation, binary stream boundary and ordering, mismatched process and pipe identities, and absent, signalled or nonzero waits. Challenge early FD4, missing events, clock faults and observed expiry followed by regression. Check that uncertain and partial evidence survives where representable. No decoded record can grant a clean decision.
4. Assess the unimplemented obligations explicitly. A summary is insufficient for full operational evidence. No inferred authentication, final flush, own-close, internal acknowledgement, continuous timing, extra process, new storage, eligibility or retry authority. F03 and F07 must stay open.

Return **PassOuterWitnessSourceOnly** or **ReturnRequired** with specific findings, bounded reproductions, and independently verified identities and limits. Publish the review in a new sibling packet, verify the remote return and hand back to Primary Implementation. Stop there.

Review only in the Web source environment. No Local assignment, provider outreach, private inspection, Mac activity, native build, actual controller, supervisor, observation or reader execution. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. Operational G2 remains blocked. No trust root adopted. PE-02 independently required. F01–F13 and all 25 actual RA/CQ rows remain open.
