# Critical design review of the proposed direct parent

**D5B-P01-PARENT-DECISION-R01 · Primary Implementation → Independently Review**

Should Primary pursue a separate project-owned native direct parent as a conditional alternative under an amended T-03 with a pre-existing independent journal custodian and expanded F07 effects? Return **PassParentDecisionDesignOnly** or **ReturnRequired**. A pass concerns the conditional design and its Web model only. It cannot select a route, approve an executable, establish a facility, adopt a root or permit an operation.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Follow [decision](DECISION.md), [protocol](PROTOCOL.md), [effects](PROPOSED_EFFECTS.json), [state](STATE.json), [source evidence](SOURCE_HOST_EVIDENCE.json) and [replay](REPLAY.md). Compare the [G2 proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md), [current bootstrap](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md), [original effects](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) and [v1 format](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/FORMAT.md).

| Role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| B · Primary baseline | `ddc45967f979e5e2e7b5014d8f0aeb67188d059f` | `f22f4b833bad5778082cfe8230046660509a1382` | `d5e360b24a7febc27a5e253e450092be66c69dca` |
| P · Web comparison | `c244edb68477973bba2ba07bfebb0750cc7f5591` | `db1cab9399179d0894da0242b7fb1df999bd8474` | B |
| H · proposal and evidence | Supplied externally | Verify by readback | P |

1. Check [repository identities](REMOTE_STATE.json), raw parent headers and trees, [contract](PUBLICATION_CONTRACT.json), actual path sets, modes, pins and [preservation](PRESERVATION.json). P adds two comparison sources. Verify H preserves these, all prior packets, native source, Local records and entry-point suffixes. The inherited reviewPractice details path is relative to the [prior packet](../D5B_P01_G2_PRIMARY_REVIEW_R01_2026-12-11/PRIMARY_REVIEW.md).
2. Decide whether the split leaves a genuinely smaller independent duty. Identify any missing assumption, circular proof or unaccounted principal. Challenge private activation, revocation, actual wait, file identity, the last durable boundary, clock responsiveness during journal stalls, quiescence and retirement. Distinguish a logically missing obligation from an explicitly unresolved facility. If an obligation cannot be met even conditionally, return it with a concrete counterexample.
3. Challenge stable entitlement across routes, ambiguous reservation, duplicate or lost END, concurrent claims, rollback, interruption and lost acknowledgement. Verify no path resets eligibility or substitutes the journal for G1 consumption. Recompute the proposed inventory, journal and elapsed limits. Identify physical costs still unbound.
4. Review [comparison](checks/closeout.py) and [tests](checks/check_closeout.py). Reproduce both outputs in both configurations. Independently challenge byte ordering, masks, digest linkage, timing equality and overflow, missing live evidence, substituted claims and inner versus outer status. Identify any inference that exceeds the model's scope.
5. Publish a fresh sibling Independent Review record in this demo history with exact B/P/H and tree identities, verdict, material findings and required corrections, commands, reproducible evidence and coverage limits. Verify the published record and return to Primary. Preserve this packet, both entry points and previous reviews.

Only Web source and synthetic evidence are in scope. No Local synchronization, validation, collection or publication, private reads, Mac work, provider contact, Make invocation, target build, deployment, live observation, supervisor or reader execution. Operational G2 stays blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 remains independently required.
