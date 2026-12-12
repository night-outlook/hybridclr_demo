---
name: agent-collaboration
description: Select project-specific agent roles when coordinating repository work.
---

# Agent Collaboration

Follow the user, host, and live tool instructions for whether and how to delegate. When delegation is available and appropriate, select the project role by task:

| Task | Role |
|---|---|
| Code search, inspection, dependency tracing, or bounded read-only analysis | `code-explorer` |
| Scoped implementation or mixed technical work | `code-worker` |
| Difficult or cross-system debugging | `code-debugger` |
| Independent high-stakes, milestone, or final review | `code-reviewer` |

Model and reasoning settings are maintained in `.codex/agents/`, not duplicated here. If a role is unavailable or stale, use a compatible host-provided alternative when permitted; otherwise handle ordinary work directly. Give delegated work a clear scope and expected evidence. Assign disjoint write ownership for parallel edits and preserve concurrent changes.

Custom role instructions do not create a separate sandbox: subagents inherit the host's permissions. Require reviewers to make no changes. For an explicitly required independent review, provide the scope, acceptance criteria, diff or commit boundaries, and validation evidence; report `BLOCKED` if the review cannot be performed.
