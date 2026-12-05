# Internal Primary document review

This is internal preparation review, not formal independent acceptance or physical qualification. The accepted I4-R01 source verdict is unchanged.

## Scope and sequencing review

A delegated read-only reviewer inspected SCOPE_PROPOSAL.md, SCOPE_PROPOSAL.json, FUTURE_PUBLICATION.md, PRIMARY_REPORT.md and the new WEB_TO_LOCAL prefix against the accepted plan/operator procedure. No material scope or sequencing issue was found. The review confirms that source acceptance, proposed preliminary reads, the later publication decision and final executable admission remain distinct; future pins and physical values are not fabricated. It neither verifies the actual Mac nor supplies a new independent gate.

## Command and capture review

A separate delegated read-only reviewer inspected PRELIMINARY_INVENTORY.md and SCOPE_PROPOSAL.json against the accepted host/collector/observation source and relevant Git helper. The review found one inconsistency: a single new evidence directory was permitted, but a streams child directory was also described. Primary corrected the protocol to flat STREAM-nnnn-stdout.bin/stderr.bin files and the JSON explicitly permits no child directory.

Primary also clarified the exact single-key ioreg parse rule, how existing ancestor observations constrain proposed missing leaves, and that already available volume metadata permits no additional command or probe. The review confirms the host argv/environment, retained source limits versus proposed capture prerequisites, lack of a preliminary CLI, null future runner identities and closed authority distinctions. The command reviewer reopened the final protocol/register and confirmed that the directory issue and all three clarifications were resolved, with no remaining material issue in that narrow recheck. No project code was run or edited by either reviewer.

## Primary integrity checks

Primary checked all 22 Connector-fetched input originals by actual Git blob, then their published length/SHA-256/blob manifest; planning JSON and exact remote pins; candidate grammar, ref distinction and lexical path relationships; all new relative links and whitespace; complete old canonical suffixes; and omission of Local-owned files from the publication. These are static/documentation checks. The full Git-tree delta, source preservation and leased remote publication are checked before the final handoff. The real trusted capture facility remains a Local start prerequisite; this report does not claim to validate such a facility or executable discovery wrapper.
