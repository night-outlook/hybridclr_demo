# Post-S4 executable dry-admission design

**Independent design review pending.** Primary completed a separate design for the work deferred by the accepted four-stage plan. The design proposes how a future runner could establish authority for one dry receipt, including how two contenders are prevented from spending the same grant and what evidence a real Mac custodian must supply. The proposed first increment is pure immutable-record validation. All production approval literals remain closed.

| Read | Purpose |
|---|---|
| [Design](DESIGN.md) | Git publication order, authority and revocation, writer entry and physical boundary |
| [Implementation plan](PLAN.md) | Four source increments, their reviews and the later physical and user decisions |
| [Verification matrix](VERIFICATION_MATRIX.md) | Twenty planned cases and the ten inherited authority requirements |
| [Evidence inventory](EVIDENCE.json) | Pinned source evidence, four remote feature heads, Connector smoke results and scope |
| [Independent review request](INDEPENDENT_REVIEW_REQUEST.md) | Questions and allowed design dispositions |

The independent S4 verdict is `PassSuccessorS4ConfigurationIdentitySourceOnly`. Its 523 host methods and 529 distinct CI methods are evidence for the corrected S4 source. No new product test, CI dispatch or Local operation is part of this design publication. Native, Unity and Player validation remain NotRun, with 18 real Player cells at NoCoverage. [S4 verdict](../D5B_SUCCESSOR_S4_R01_R02_CORRECTION_2026-12-02/INDEPENDENT_REVIEW.md)
