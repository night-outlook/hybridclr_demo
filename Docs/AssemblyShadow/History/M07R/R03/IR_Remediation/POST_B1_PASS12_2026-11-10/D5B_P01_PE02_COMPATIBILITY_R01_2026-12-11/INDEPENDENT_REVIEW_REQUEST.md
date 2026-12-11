# Independent review of the PE-02 compatibility tests

**D5B-P01-PE02-COMPATIBILITY-R01 · Primary Implementation → Independently Review**

Review only the new source-host tests, results and conclusions about what the two accepted formats can represent. This is a focused review of new work. Keep the existing G1 and G2 preparation verdicts and operational gates in their established scopes.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Then read [COMPATIBILITY](COMPATIBILITY.md), [REPLAY](REPLAY.md), [recorded runs](REPLAY.json), [state](STATE.json), [preservation](PRESERVATION.json), [repository inputs](REMOTE_STATE.json) and [publication contract](PUBLICATION_CONTRACT.json). Use the evidence commit H supplied by verified Git handoff. Bind it by full SHA and tree in the return.

| Input | Commit | Tree |
| --- | --- | --- |
| Accepted base B | `85d1a00896410e11f5207be04107e3da88ab8999` | `37e05ef2464723e5ff996636ca5da12f4bebc82a` |
| Test source P | `78069e0816c8cea330dde571bdbbd7308379d068` | `4403914feece5ab3485c457c6913e115b7702f1c` |
| Evidence H | Sole child in this submission of P | Resolve from Git and check the exact delta |

1. Verify B → P → H, path sets, immutable probes, prior document suffixes and unchanged Tools, accepted evidence and Local-owned records. Recheck the G1 and generic source identities in B and P against the accepted pins.
2. Review the fixtures and both projection functions. Recompute shared facts and outcomes independently. Pay particular attention to which fields each projection omits. Check that `direct` and the four native-only mutations use identical generic profile and plan bytes. Check `later_candidate` against `unused` and the different handling of candidate-only objects. No fake graph edge or dropped path may be used to claim equivalence.
3. Replay the bounded Web tests. Compare both raw outputs, case identities, refusal reasons, 15 shared fingerprints, the two distinct ABI/scope checks and the exact envelope round trips. Review symbols and preliminary sanitizer limitation. Challenge equal hashes at distinct paths, a separate startup image, file versus directory link counts, earlier alternatives, a missing member basis and the aggregate one-byte overflow. Distinguish declared metadata from hypothetical acquisition.
4. Check the evidence disposition against the accepted method. Distinguish partial evidence, inconsistent records, a demonstrated incompatible property and complete representability. No synthetic result, historical link count, environment exception or opaque digest may establish current fitness, missing supplier availability or authority.

Return **PassPE02CompatibilitySourceOnly** if the tests and interpretation hold, or **ReturnRequired** with precise findings, expected behavior and bounded reproductions. Record the independently checked inputs, results and limitations in a new sibling review packet. Preserve the submission and Local-owned documents. Publish through the project workflow, verify the remote return, hand back to Primary Implementation and stop.

No installation or private evidence access, provider contact, new inventory, Mac work, actual observer, supervisor or reader run, trust adoption, Local assignment or operational G2 entry. All 25 actual RA/CQ rows and F01–F13 remain open. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION.
