# Post-S4 increment 2 · Primary source report

Primary submitted post-S4 increment 2 for independent source review on `d1681ad97019848714dc0c3e2e23ec7643a63589`, tree `6c20da6db2ed320118ae264a384652f03f83bb56`. Both real runner entry paths denied output after consuming the pinned plan and profile. Stable observations matched across five checkouts. The changed plan and incomplete returned trace each stopped at their expected stage. Independent disposition is pending.

The independent increment 1 verdict is at `b87e9d60286bcd851cdf3924800faa4677d2b277`. The initial implementation `08a57e2ee62a32c849c36352b40b6333ed206416` passed its 84-method increment 2 job. Primary then added a caller-side contract check for the entire returned runner report. The final source is its sole child. It checks the actual report before marking the runner complete. The additional regression exercises 15 contradictions against a genuine return, and the third hosted integration removes the terminal direct call after both real workers finish.

## Publication, configuration and denial

| Matrix item | Implementation and evidence to inspect |
|---|---|
| M06 — publication | `d5b_executable_publication_v3.py` binds the four source rows, source writer, semantic inputs and declared locations. It checks the original E against external Git-blob and SHA-256 pins, resolves the attached source and runner refs, reads immutable objects, and requires H as A's sole parent. Along the changed tree path, all other tree entries must agree. The two permitted leaves are regular mode `100644`. A adds the original E and replaces one closed assignment in the writer with E's Git blob. The publication tests cover changed modes, a third leaf, an extra empty tree, an additional parent or writer edit, E already present in H, changed retained source, stale original pins and checkout/ref drift. |
| M07 — executable closure | `d5b_runner_closure_v3.py` captures the project code and data, pins the independently installed bootstrap, and runs the CLI and direct sealer in separate isolated Python processes. Follow the actual writer plan reader, fresh compiler, profile reader and lazy import of the denial boundary. The trace checks module/callable ownership and checks the exact original plan, adapter and profile supplied to consumers. The inventory distinguishes the closed H writer from the literal-bearing A writer. The regressions cover ambient import selection, a changed leaf or bootstrap, the H writer supplied for A, incomplete edges and a changed code original sent directly to the worker. |
| M08 — five identities | `d5b_executable_identity_configuration_v3.py` checks the externally supplied original E/C/I before invoking an identity or runner observer. It validates each complete AP5 success using the retained S4 contract, immutable tree facts and the three fixed sibling tuples. It also compares the complete returned runner report against the expected typed fields, both traces, closed authority values and presented inputs before marking the runner stage complete. The stable record should show initial AP5, both genuine runner entries, fresh post-consumer AP5 and the comparison of checkout, physical-location and ref-response maps. The changed record should show the same completed initial AP5 and runner traces, then a single persistent plan-byte change at the runner observer's return. The fresh post-observation must reject at the runner checkout and preserve its earlier observations and the completed runner result. |
| M09 — closed entries | The ordinary CLI and direct sealer require the trusted bootstrap. After genuine configuration, both reach `d5b_closed_authority_v3.deny_admission`. Check the presented matching literal, genuine AP5 result, existing V2 receipt directory and prebuilt V2 configuration report against the actual invocation records and tests. Denial identifies the missing externally pinned Q, authenticated user decision, independent executable review, physical custody and live controller session. Both entries report no output, dispatch or write. The V2 test prepares its receipt with the retained V2 fixture, checks its structure, and compares its bytes after both V3 invocations. |

## Exact-source evidence

The source host passed 83 methods. The increment 2 CI job passed 86 methods, including 65 retained increment 1 methods and 21 increment 2 methods. The three scoped CI jobs passed 654 method executions across 615 distinct class/method pairs. Each method and suite count is recorded in the machine evidence.

| Job | Passed methods | Per-suite counts | Source run |
|---|---:|---|---|
| I2 | 86 | 65, 8, 7, 6 | [Issued run 47097485518](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485518) |
| S4 | 253 | 39, 51, 80, 11, 13, 13, 18, 14, 10, 2, 2 | [Issued run 47097485686](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485686) |
| RETAINED | 315 | 94, 22, 25, 20, 18, 31, 23, 40, 39, 1, 2 | [Issued run 47097485399](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485399) |

The frozen demo fixture H is `22f134c2605b76f0cba244f48d6559b23b48fab6` with tree `a4c2dcc294a51bb0d473fb4b44cd76b803a4b236`. Test locations are present in E, so separately constructed fixtures have distinct envelopes and runner commits. Each CI receipt contains the original E/C/I UTF-8, external Git-blob/SHA-256 pairs, precise stage progress and complete available AP5 results. The Git replay reconstructs the temporary commit and tree objects from the published file catalog, original E and fixed fixture metadata. It includes the exact two-leaf delta for each runner.

| CI control | Disposable runner A | File-remote queries | First rejection |
|---|---|---:|---|
| stable | `1c9a13d21a9da62e5386df16557f687d1f5afe2d` | 20 | Complete |
| changed | `8c4afe4da6691861462934d2b6999ccbecdb98a3` | 10 | postIdentity |
| truncated | `d10c2f247865f821dd6dd7d055b88196d7968064` | 10 | runner |

The checkpoint C is `R03D5BClosedRunnerClosureV3` and records a null controller. The five-checkout I uses the accepted I1 identity schema. The final executable admission C must include the future controller and client and requires new C/I and fresh traces.

## Changed files

- `Tools/AssemblyShadow/R03IR/D5Local/d5b_closed_authority_v3.py` — `ea144daf2e3c08f4cde91ef03914633d1b47c464`
- `Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v3.py` — `5137dc0426b0c482784fdb88fad0998f018c420d`
- `Tools/AssemblyShadow/R03IR/D5Local/run_d5_local_v3.py` — `8d43d7bb45d6a9d91b5636e22a620de85cfd1483`
- `Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_publication_v3.py` — `9e7996e5e7bcf00729d98ec51eb975e9019f6105`
- `Tools/AssemblyShadow/R03IR/D5Local/d5b_runner_closure_v3.py` — `7571a9d97111bf978cc8f2ca5ce10493a607385d`
- `Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_identity_configuration_v3.py` — `44844c7d4da1f97b41ce03635f5d7f864e3d9bc0`
- `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_executable_publication_v3.py` — `6d9422d337434efb8e7ab22735e46f351f3ce3e4`
- `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_runner_closure_v3.py` — `cfe60625ff4a84c209162b3808d8773ab7a1d0ce`
- `Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_executable_identity_configuration_v3.py` — `d7ee64a72e95d2688c28f1b7acb471e4c2508cd0`
- `.github/workflows/r03-d5b-executable-runner-source-host.yml` — `e3ce6cf29b42982ff3e265c7589c9cb1be0ee973`

All ten paths are additions against the independent increment 1 head. Source verification checked Python syntax, workflow YAML and shell syntax, line endings and trailing whitespace, and the Git blob identities for all 68 host inputs. The V1, V2 and custody approval literals and the five semantic inputs retain their recorded bytes. The V3 source writer has one closed assignment. Both Local-owned handoff records retain their original blobs.

## Other push workflows

Status observed at 2026-12-03 11:38:18 UTC. The scoped jobs above supply the increment 2 test disposition. Other workflows have separate results. The machine record includes per-job comparisons with the prior accepted increment 1 source where both logs contain diagnostics.

- [R03 Native B1 first error source/host qualification (not Unity)](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485333) — queued. b1-source-host (macos-15) queued, b1-source-host (ubuntu-24.04) success.
- [R03 K source-bound contracts](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485726) — cancelled. host (ubuntu-24.04) failure, host (macos-14) cancelled.
- [R03 independent-review terminal host contracts](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485721) — cancelled. python-contracts (macos-14) cancelled, python-contracts (ubuntu-24.04) failure.
- [R03 K terminal observation host contracts](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485414) — cancelled. host-contracts (ubuntu-24.04) failure, host-contracts (macos-14) cancelled.
- [R03 L factory and receipt contracts](https://github.com/night-outlook/hybridclr_demo/actions/runs/47097485357) — cancelled. contracts (ubuntu-24.04) failure, contracts (macos-14) cancelled.

## Operational scope

The disposable demo and runner used real Git, as did the three checkouts of pinned sibling histories. All fixture ref queries used private file remotes. The Unity path contained inert fixture bytes. Production HTTPS through the observer, physical custody and Mac checkout state remain unverified. Native, Unity and Player work remain `NotRun`. All 18 real Player cells retain `NoCoverage`. Production publication, grant, claim, writer dispatch and product output counts are zero. Local execution is closed. Increment 3 requires independent acceptance and separate user continuation.

The new disposable demo smoke branch is `codex/smoke-i2-s3kij2cc`, commit `892cbd77479c266a92d14e6064339330fa19236a`. Three existing sibling smoke branches were verified against their unchanged feature heads. The four refs and their provenance are listed in PRIMARY_EVIDENCE.json and remain present because the Connector exposes no delete-ref operation. The package and native source pins are the sibling commits in WEB_TO_LOCAL.md. The modeled target remains macOS arm64, Unity 2022.3.62f2, IL2CPP Release, feature-on and feature-off control, diagnostics 2, Low stripping and a developer Player.

[Machine evidence](PRIMARY_EVIDENCE.json) · [Git object replay](GIT_REPLAY.json) · [Stable](STABLE.json) · [Changed plan](CHANGED.json) · [Incomplete runner trace](TRUNCATED.json) · [Independent review request](INDEPENDENT_REVIEW_REQUEST.md)
