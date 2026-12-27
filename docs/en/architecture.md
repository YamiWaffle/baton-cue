# Roles, review and delivery

[Home](../../README.md) · [繁體中文](../zh-TW/architecture.md)

## Three roles and five skills

| Skill | Responsibility |
| --- | --- |
| [Coordinator](../../plugins/batoncue/skills/baton-coordinator/SKILL.md) | Owns the feature chat, authorization, worktree, plan, dispatch and progress. |
| [Test designer](../../plugins/batoncue/skills/baton-test-designer/SKILL.md) | The coordinator designs scenarios and tracks coverage gaps. Complex or risky work can be delegated with the coordinator's settings. |
| [Implementer](../../plugins/batoncue/skills/baton-implementer/SKILL.md) | Implements one task in a fresh context, tests, self-reviews and commits within scope. Cannot push or merge. |
| [Reviewer](../../plugins/batoncue/skills/baton-reviewer/SKILL.md) | Checks a plan, task or entire feature in a fresh read-only context. Reports findings, evidence and outstanding checks. |
| [Deliver](../../plugins/batoncue/skills/baton-deliver/SKILL.md) | The coordinator checks readiness, performs authorized Git operations and confirms integration. |

Prefer native dispatch and Superpowers `subagent-driven-development`. Select tools by task and available capabilities. Serialize access to shared Blender or Unity instances, assets and caches whenever isolation is uncertain.

## Feature lifecycle

1. **Claim work.** Check authorization, changes, branches and worktrees. Create a dedicated worktree and a branch such as `feat/fnd-01-bootstrap`. Skip occupied items during automatic selection. For an explicitly requested occupied item, report the conflict and stop. Use Grill Me for ambiguity and ask the owner about product trade-offs.
2. **Plan.** Follow the [OpenSpec procedure](../../plugins/batoncue/skills/baton-coordinator/references/openspec.md) directly with the CLI in the bound worktree. Avoid `openspec-propose`. Link [scenarios and tasks](acceptance.md). In every mode, behavior changes including bug fixes, cross-system work and high-risk plans require planning review before approval or dispatch. Repeat review after material revisions or when the current plan lacks a passing record.
3. **Implement.** Supply the directory, task, specs, scenario IDs and verification method. Use Superpowers TDD for product and reusable tool behavior, regression tests for bugs, and before-and-after checks for refactors. Verify experiments, one-off scripts and non-code outputs according to purpose. Use systematic debugging for unexplained failures.
4. **Review each task.** A fresh reviewer checks specification compliance and implementation quality separately, including investigations and fixes. The coordinator checks the tested revision, results, evidence and required human acceptance before ticking the task. Only an approved task explicitly requiring no repository changes and no commit can skip staging and commit permission checks. Record full HEAD and worktree status before and after such tasks. Pause if existing changes could affect results.
5. **Verify the feature.** Run OpenSpec Verify and review the whole result against requirements, specs, tasks and scenarios. Return defects for fixes and retesting. A new reviewer rechecks the whole task and affected final checks. Missing evidence or human decisions block delivery.
6. **Deliver.** Record the reviewed SHA, commit planning and progress, and run initial delivery checks. Only then sync and archive specs in a separate commit. Rerun relevant checks and follow the [delivery procedure](../../plugins/batoncue/skills/baton-coordinator/references/delivery.md). Check whether external effects can safely be replayed before post-archive fixes or base integration.

Compare the full diff whenever the candidate SHA changes. Reuse review only with a recorded explanation that the outcome, criteria and evidence are unaffected. Otherwise reverify and review affected work, stopping on uncertainty. Recheck pending approvals for the new SHA. Local integration fast-forwards to the confirmed candidate. Remote merges use that SHA as a condition.

Apply verification-before-completion before reporting success, committing or delivering. Mark skipped checks unverified with reasons. Allow two automatic fixes per root cause across dispatches. Waiting, diagnosis, reproduction and authorized bounded recovery do not count. Preserve the worktree and report blockers when limits, permissions, capabilities or conflicts prevent safe progress.

## Dispatch hooks

[Two hooks](../../plugins/batoncue/hooks/hooks.json) run without a daemon. They need `python3`, Git and OpenSpec CLI on PATH with `changeRoot` and `artifactPaths` in `status --json`. Stop dispatch if hooks are unavailable.

- **PostToolUse** reads the successful JSON output of a standalone `uv run --quiet "<absolute config.py path>" init --base <full-original-base-SHA>` in the feature worktree. Append `--change <id>` to resume. The plugin stores the worktree, branch and base under `sessions/` by hashed session ID and clears the binding after worktree removal.
- **PreToolUse** compares committed, staged, unstaged and untracked changes against the base, excluding archives. Without an explicit change, exactly one candidate must exist. Replace hyphens with underscores and append `__` to form the dispatch prefix, for example `add-title` becomes `add_title__task1`. Resolve ambiguity by checking the plan and worktree. Preserve unrelated work.
- Each dispatch checks the branch, base, schema artifacts and [task structure](acceptance.md). The first successful check binds the change. Identification uses `agent_type`, falling back to `baton-implementer` on the first message line when missing. Bound sessions also check matching dispatch names with missing role metadata.

Hooks check structure. Scenario quality, approvals and review status depend on the workflow. Other roles can still write directly.

## Read-only review

Prefer native agents with verifiable read-only enforcement. Otherwise the coordinator runs [reviewer.py](../../plugins/batoncue/scripts/reviewer.py) synchronously following the [delegation procedure](../../plugins/batoncue/skills/baton-coordinator/references/delegation.md). Each fresh `codex exec` receives the installed reviewer skill with apps, plugins, MCP, nested dispatch and privilege escalation disabled. Supply isolated evidence for external checks.

The script checks CLI startup information (tested with Codex CLI 0.179.0), sandbox, worktree, branch, full HEAD and JSON fields. Incompatible output or uncertain permissions stop review. The default timeout is 900 seconds, adjustable with `--timeout`. Reports go to stdout and diagnostics to stderr. Exit code 0 can still mean `fixes required` or `pending acceptance`.

Running `python3 -B evals/regression/reviewer.py` uses a real model and local Codex sessions. It compares write access inside and outside the reviewer sandbox in a temporary repository without changing test file contents.
