# Resume Assembly Shadow development · 12 December 2026

Development paused at M07R / R03 for an environment move. No validation job is pending. Read the [dashboard](../Plan/PROGRESS.md), [evidence and limits](../Plan/stages/R03-H2-evidence.md) and [completion criteria](../Plan/stages/R03-remaining-completion.md). This checkpoint supersedes earlier session instructions for local startup. Both High findings are open. H2 requires human review and M08A remains closed.

## Restore the source set

Use the four night-outlook repositories as sibling directories in a dedicated workspace. Each uses `codex/assembly-shadow-mainline`. Keep full history available for Git-based fixture extraction. The demo commit containing this handoff adds documentation to the last reviewed source revision. Use its parent for the exact reviewed demo tree.

| Repository | Last reviewed source revision |
|---|---|
| hybridclr_demo | `9759c0599c7cf3c508b9a7b92bb019103d091a5d` |
| hybridclr | `c3c232023724cbad565b85e9b2c3beea8ce2789a` |
| hybridclr_unity | `948c0e3b4f8891481301770115e8ba4945eea6de` |
| il2cpp_plus | `e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44` |

Verify each branch, HEAD and clean tree. Recreate the machine-local workspace snapshot with the actual absolute paths and SHAs. Register fresh reviewer and validation sessions if using three-party coordination. Leave old locks, queue entries and process identities on the original host.

## Restore validation capability

The observed environment was macOS arm64 with Unity 2022.3.62f2, IL2CPP, Apple command line tools and Python 3.10+. Verify installed tools and SDK paths before launch. A fresh clone does not contain the external `.assembly-shadow-outputs` pool, original coordination receipts, Unity caches or signed apps. The pool is a sibling of the workspace root. Follow the [storage policy](../Plan/STORAGE_POLICY.md). Preserve the old host's evidence until custody has been checked. Pinned paths and process observations cannot be recreated by editing hashes. When historical inputs are unavailable, collect a new generation in a fresh root and report the differences.

## First engineering tasks

1. Close remaining gaps in the graph comparator and class inventory checks described in the [last independent review](../Plan/stages/R03-H2-evidence.md#second-boundary-package-and-migration-checkpoint).
2. Test an actual retained MethodInfo through reflection remapping, virtual dispatch and direct guarded invocation. Use a side-effecting target to distinguish bodies. No new handle probe was built at this checkpoint. Constructed generic/interface calls, stale delegates and stack identity still need coverage.
3. Reconcile build-to-process evidence by role and complete the remaining runtime controls before requesting independent stage review. Historical proof retirement, deferred layout expansion and observational timing remain in effect. This handoff grants no gate promotion.
