# Independent review of attempt eligibility claims

**D5B-P01-ATTEMPT-ELIGIBILITY-R01** · Primary Implementation → Independently Review

Review the Web comparison of claims about one original R05 Call, part of F06 only. Return **PassAttemptEligibilitySourceOnly** or **ReturnRequired**. No finding here can establish eligibility or authorize a retry.

Read `Docs/AssemblyShadow/README.md` and `Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md` first. Follow [custody acceptance](CUSTODY_ACCEPTANCE.md), [scope and limitations](ELIGIBILITY.md), [state](STATE.json), [remote identities](REMOTE_STATE.json), [preservation](PRESERVATION.json), [contract](PUBLICATION_CONTRACT.json), [source evidence](SOURCE_HOST_EVIDENCE.json) and [replay](REPLAY.md).

| Role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| B · custody review | `c2f63200b000363ae52c4d4dae75c5ba014f3c00` | `33b738c714a5b910fd6f6174fc5b7cfb62255fd9` | `cd482d627e98137892f26063b58f830c7f0e8f14` |
| P · eligibility source | `82d9f51723461628d1595d58745e8358675ba2fe` | `55d49782f9cc424f410b15ed9e7f7f4a1402ca15` | B |
| H · eligibility evidence | Externally supplied publication | Verify by readback | P |

1. Verify the four branch heads, raw commit headers, trees, paths, blob modes, pins and entry-point suffixes. P adds three files under [checks](checks). Check that H preserves them, the G1 release, Local records and all previous packets. Confirm [the consumed verdict](CONSUMED_REVIEW_CHECKS.json), CUST-IR-01 closure and the historical return.
2. Review [the comparator](checks/eligibility.py) and [tests](checks/check_eligibility.py). Reproduce both outputs with and without optimization. Independently vary original facts, session links, current contexts, key reuse across purposes, stale references, lost prefixes or suffixes and concurrent or repeated claims. Check wrong shapes, strict counts, index nullability and combined discrepancies.
3. Challenge [the short histories](checks/history_cases.py) with independent counting. Recompute the store classifications from the original table. Distinguish partial creation and file sync from live consumption. Distinguish consumption from launch. Check that replacing every comparison reference can leave consistent yet unadjudicated claims. Identify any inference exceeding the evidence.
4. Publish a fresh sibling independent review packet including the exact identities, findings, commands, raw outputs or pinned reproductions, calculations, coverage limits and any required correction. Verify the pushed publication. Return to Primary Implementation and stop.

Only synthetic Web checks are in scope. Preserve the entry points and previous records. No Local assignment, synchronization, private access, Mac work, provider contact, Make invocation, target build, deployment, live observation, supervisor or reader execution. Operational G2 stays blocked. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No trust root adopted. All 25 actual RA/CQ rows and F01–F13 remain open. PE-02 remains independently required.
