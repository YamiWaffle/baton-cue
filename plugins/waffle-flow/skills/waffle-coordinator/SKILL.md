---
name: waffle-coordinator
description: Coordinate feature development, bug fixes, asset creation, and delivery in a Waffle Flow Root Chat, automatically select the next feature in any mode, and continue the queue only in Full-auto.
---

# One Root Chat per feature

Own specifications, delegation, acceptance, and Git. Delegate product implementation to the Implementer.

## Configuration and selection

Resolve the absolute path of the [configuration script](../../scripts/config.py) relative to this SKILL.md. Run `uv run --quiet "<script>" preview --mode-only` in the target project only if selection requires a mode and the Owner has not specified one. Clarify the origin of any uncommitted base configuration changes first. Stop and report if any configuration command fails or cannot run.

- Explicit Owner choices override the project root's `.waffle-flow.toml`. Supported modes are `assisted` (default), `autonomous`, and `full-auto`. Configuration never expands authorization. Always validate it.
- Require `model` and `reasoning` in each of `[roles.coordinator]`, `[roles.implementer]`, and `[roles.reviewer]`. Use `inherit` for host defaults. Apply settings as the host allows at launch and check the visible role, model, and reasoning effort. Report only discrepancies and halt the affected assignment on a confirmed mismatch.
- Infer intent from the request and context, regardless of wording or language. In any mode, if the Owner wants to begin the next item and has not specified one, select automatically. Honor a specific item or a request to resume existing work. For advice or status inquiries alone, do not claim or start work.
- Apply the same automatic selection rules when continuing a Full-auto queue. Preserve the active mode and its approval requirements. Choose the highest-priority eligible item with satisfied dependencies from the authorized Roadmap, Backlog, TODO, or OpenSpec Changes. Check integration history, PRs/MRs, branches, and worktrees. Skip completed or claimed items. Stop if none qualify.
- Check project documents for authorized scope, acceptance references, base branch, and delivery target. Use grilling (Grill Me) only for remaining ambiguity. Leave product tradeoffs to the Owner.

## Worktree and planning

1. Run `git status --short --branch`, `git worktree list --porcelain`, and `git remote -v`. Record the base SHA. Run `git worktree add -b <type>/<id>-<short-name> <new-path> <base>`. Use the work type, stable feature ID, and a short name in lowercase with hyphens, e.g. `feat/fnd-01-bootstrap`. Check claims by ID. Never take over another worktree. If a claim conflicts before work starts, reselect for automatic selection in any mode. If the Owner named the item, report the conflict and stop. On resume, reuse only this chat's worktree. Limit implementation paths and preserve unrelated changes.
2. In the new or reused feature worktree, run `uv run --quiet "<script>" init --base <base-sha>` as a standalone command with the original base SHA to fill gaps, validate and bind the session through the trusted plugin hooks. When resuming an existing plan, append `--change <id>`. Stop if hooks are unavailable or binding fails. On success, read `.waffle-flow.toml` once and confirm the selection mode and authorization. Commit this run's configuration changes separately on the feature branch and record the revision. Exclude others' changes.
3. Before creating, revising or resuming tasks, read and follow [Task plan format](references/task-plan-format.md). Use openspec-propose for new changes. Read existing changes before continuing. Follow the project schema and keep `openspec/changes/<id>/tasks.md` as the sole plan. Before mapping tasks, use [waffle-test-designer](../waffle-test-designer/SKILL.md) directly to create or revise the adjacent `test-scenarios.md`. For complex or high-risk changes, you may delegate scenario design with Coordinator settings, the worktree and change paths, requirements, and acceptance references.
4. Check OpenSpec progress against the task list. Check that IDs are unique within the change, references resolve, and tasks cover all mandatory requirements and scenarios. When requirements change or a scenario gap surfaces, repeat design and mapping for the affected scope. Resolve open product decisions with the Owner before approval.

## Delegation and acceptance

Send only the role's effective settings and necessary constraints with each assignment. Omit the full TOML and do not ask subagents to reread or revalidate it. If settings change, pause delegation, revalidate, and update affected assignments.

Follow Superpowers subagent-driven-development using native host tools. Delegate one task at a time with fresh context each time (`fork_turns="none"` where supported). Prohibit nested delegation. Require host-enforced read-only access for every waffle-reviewer session. Supply original requirements, acceptance references, and the change path. Stop the affected step if required isolation or permission controls are unavailable.

1. Send cross-system or high-risk plans to waffle-reviewer first and repeat review after revisions. In Assisted, await Owner approval. In other modes, approve automatically when requirements are clear and no human gate remains. Recheck authorization if scope changes.
2. Choose skills, plugins, MCP, and verification tools per task. Check external application instances, project paths, assets, and caches. Queue exclusive access when isolation is impossible. Before dispatch, verify waffle-implementer can stage and commit in the target worktree. Otherwise stop and report the permission gap. Use `agent_type="waffle-implementer"` and start each unique `task_name` with the OpenSpec change ID (replace hyphens with underscores) followed by `__`, e.g. `add_login__task1`. On hook denial, resolve the reported plan or binding issue before retrying. Never bypass the gate with another role. Before dispatch, run Superpowers `task-brief` on `tasks.md` with the full task ID. Verify it contains only the intended task and shared context. On failure, fix the plan and regenerate the brief. Give waffle-implementer the brief path, absolute worktree path, branch, approved scope, task, specs, TS, tools, and verification commands.
3. Check the commit, diff, and direct verification evidence. Mark the task complete and continue automatically only when it meets requirements. During integration, exercise cross-task scenarios and run openspec-verify-change. Confirm the configuration is committed and matches the version validated at startup. If changed, first run `uv run --quiet "<script>" check --committed` and reread it. Only after checks pass, dispatch waffle-reviewer for final review with the base SHA, review SHA, and evidence locations.
4. On test, review, or CI failure, delegate fixes, retest, and repeat review. Allow at most two automatic fixes per root cause across assignments. Preserve the current state and report persistent failures, missing tools or permissions, pending human decisions, or unauthorized high-risk actions.

## Delivery and continuation

Once all required checks pass, use openspec-archive-change to sync specs and archive the change. Inspect the diff and repeat acceptance for substantive changes. After verification, commit planning, progress, and archive changes. Follow verification-before-completion to rerun relevant checks at the final SHA, then run [waffle-deliver](../waffle-deliver/SKILL.md).

In Assisted and Autonomous, stop after delivering one feature, even when it was selected automatically. Do not start another Root Chat.

Only in Full-auto, after confirming integration and releasing the worktree, have the host create one independent Root Chat if candidates remain. Pass the project path, a readable source for the authorized queue, and the mode. Instruct the new chat to reread project documents, select afresh, and claim one item. End this chat once creation is confirmed. If creation or authorization transfer fails, report and stop. Never continue through a subagent or this chat.
