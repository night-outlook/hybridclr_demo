# Post-AP8 successor design and plan

Date: 2026-11-30 (America/Los_Angeles)  
State: Prepared for independent design review; no successor implementation performed  
Authority: CLOSED_NO_LOCAL_EXECUTION

This packet follows accepted AP8 source review at demo baseline 2c83dc916c5ef68a9f791b1fe612330a068f400f. The user approved a bounded design-and-plan cycle. The packet is documentation only and does not authorize S1 or Local execution.

## Decisions

- Preserve the accepted R5/AP8 and observer implementations.
- Introduce a separate V2 compiler/adapter, writer/entry and selected qualification policies.
- Distinguish eight allowed lifecycle filenames, five successful final files and four manifest members.
- Require actual normalized-policy consumption before output preparation.
- Preserve creation, publication, physical structure and command/response uncertainty as separate facts.
- Reuse AP5 only after an exact identity-only compatibility check.
- Build proposal source/envelope/runner/closure identities in dependency order; production Q and physical qualification remain later work.

## Read order

1. [Primary report](PRIMARY_REPORT.md) — authorization, bootstrap, results and scope.
2. [Source audit](SOURCE_AUDIT.md) — inspected implementation and evidence limits.
3. [Design](DESIGN.md) — selected contracts and publication model.
4. [Implementation plan](PLAN.md) — four bounded future stages and stops.
5. [Verification matrix](VERIFICATION_MATRIX.md) — 63 cases, all Planned_NotRun.
6. [Machine evidence](EVIDENCE.json) — exact baseline, smoke proof, source hashes and document checks.
7. [Independent review request](INDEPENDENT_REVIEW_REQUEST.md) — next actor and required disposition.

## Current result

Independent design review is Pending. AP8 remains PassPlanAuthorityContractSourceOnly at its original tested source. The production approval constants remain null; Local execution/validation remain NotAuthorized; Q remains unvalidated. Current D5 native/Unity/Player work is NotRun, all eighteen Player cells are NoCoverage, and R03Accepted/H2Passed/ReadyForHumanReviewGate remain false.

No project implementation, accepted tests, workflows or Local-owned records are changed by this publication. Canonical README, CURRENT_STATUS and WEB_TO_LOCAL receive additive current-state prefixes, preserving their entire prior bodies. The exact containing commit is resolved after publication and supplied in the final handoff; its required sole parent is the inspected baseline.
