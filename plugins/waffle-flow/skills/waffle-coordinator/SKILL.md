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

## Delegation rules

Read [Delegation](references/delegation.md) before the first assignment to any role. Reuse these instructions across assignments only while context is intact. Reread the relevant section when switching roles. Reread the full reference after context compaction, on resume, when relevant settings or rules change, or if unsure the instructions are complete. If settings change, pause delegation, revalidate and update affected assignments.

Apply all common and role-specific checks in Delegation on every assignment, including retries and delivery fixes. Never bypass the hook. Use the host-enforced read-only dispatch procedure there for reviews.

## Worktree and planning

1. Run `git status --short --branch`, `git worktree list --porcelain`, and `git remote -v`. Record the base SHA. Run `git worktree add -b <type>/<id>-<short-name> <new-path> <base>`. Use the work type, stable feature ID, and a short name in lowercase with hyphens, e.g. `feat/fnd-01-bootstrap`. Check claims by ID. Never take over another worktree. If a claim conflicts before work starts, reselect for automatic selection in any mode. If the Owner named the item, report the conflict and stop. On resume, reuse only this chat's worktree. Limit implementation paths and preserve unrelated changes.
2. When resuming archived delivery in the original bound session, go directly to Delivery and continuation without running init. Otherwise, in the new or reused feature worktree, run `uv run --quiet "<script>" init --base <base-sha>` as a standalone command with the original base SHA to fill gaps, validate and bind the session through the trusted plugin hooks. When resuming an existing plan, append `--change <id>`. Stop if hooks are unavailable or binding fails. On success, read `.waffle-flow.toml` once and confirm the selection mode and authorization. Commit this run's configuration changes separately on the feature branch and record the revision. Exclude others' changes.
3. In every mode, plan directly with the OpenSpec CLI and schema instructions in the bound feature worktree. Do not invoke openspec-propose as a planning step. A separate Owner request for openspec-propose retains its planning-only boundary. Read and follow [Task plan format](references/task-plan-format.md) before creating, revising or resuming tasks.
   - Before creating, revising or resuming a change, read and follow the [OpenSpec artifact workflow](references/openspec.md) for roots, lifecycle, dependency order and output paths.
   - Keep `openspec/changes/<id>/tasks.md` as the sole plan. Before mapping tasks, use [waffle-test-designer](../waffle-test-designer/SKILL.md) directly to create or revise the adjacent `test-scenarios.md`. For complex or high-risk changes, you may delegate scenario design. Group by user capability and turn scenarios into independently verifiable vertical slices. Keep rules, UI, wiring and tests for each outcome together in its Steps. Check every outcome or justified exception against the task plan format before approval.
   - Check each delivery against existing business rules, including previously accepted behavior. Map affected rules to scenarios and checks in that task. If a later task would be needed to keep a rule true, move the safeguard into the first affected task or combine the tasks.
4. Check OpenSpec progress against the task list. Check that IDs are unique within the change, references resolve, and tasks cover all mandatory requirements and scenarios. When requirements change or a scenario gap surfaces, repeat design and mapping for the affected scope. Resolve open product decisions with the Owner before approval.

## Delegation and acceptance

1. In every mode, send plans introducing or changing product or tool behavior (including fixes), cross-system plans and high-risk plans to waffle-reviewer for Planning Review. Determine scope from requirements even when exceptions are claimed. Repeat after substantive revisions or on resume without a pass for the current plan. Require a pass before approval or dispatch. For planning-only requests, present the plan and stop in every mode. In Assisted, await explicit Owner approval to implement the plan. In Autonomous and Full-auto, when implementation is authorized, requirements are clear and no human gate remains, approve automatically and proceed to dispatch without a separate apply request. Recheck authorization if scope changes.
2. Dispatch one approved task at a time to waffle-implementer. After any planning or progress commits, run `git rev-parse HEAD` in the feature worktree immediately before dispatch. Give the Implementer that full SHA as the assignment start. If HEAD moves, inspect the change and refresh the assignment before launch. Preserve the first dispatch SHA as the original task start across fixes. In every mode, require Task Review and acceptance before advancing, including for simple tasks, investigations, verification-only work and fixes.
3. After all tasks are accepted, exercise cross-task scenarios and run openspec-verify-change. Confirm the configuration is committed and matches the version validated at startup. If changed, first run `uv run --quiet "<script>" check --committed` and reread it. Only after checks pass, dispatch waffle-reviewer for final review.
4. On test or CI failure or a **fixes required** verdict, correct planning gaps or delegate implementation fixes, then retest as applicable and repeat the affected review. Allow at most two automatic fixes per root cause across assignments. Track actual corrective attempts and pass the remaining count on retries. Exclude waiting, diagnosis, reproduction and authorized routine recovery with a stopping condition. Preserve the current state and report persistent failures, missing tools or permissions, pending human decisions, or unauthorized high-risk actions.

### Task acceptance

- In every Task Review handoff, including re-reviews and next-step summaries, explicitly require a fresh, independent Reviewer with host-enforced read-only access. Request separate verdicts on specification compliance and implementation quality. Include the full original task start SHA → review HEAD, the Implementer report and, for each TS, the tested SHA, command or observation, result and inline evidence or accessible location. Identify missing evidence and obtain or regenerate it before acceptance. A green CI summary alone cannot establish this chain.
- Confirm the tested revision, approved scope, unexpected changes and a matching nonempty commit and diff. For approved no-commit tasks, confirm unchanged HEAD and status across verification and that existing edits cannot affect results.
- Accept only if one fresh Reviewer passes both specification compliance and implementation quality in a single Task Review of the correct revision. Resolve contradictions, omissions or doubtful evidence without routinely repeating the technical review. Keep per-TS evidence accessible, including inline reports. Reverify if insufficient, inconsistent, mismatched, potentially affected by changes or independent repetition is required.
- After a task fix, repeat the entire task review from the original starting SHA with a fresh Reviewer. Repeat any affected integration checks and final review. For pending acceptance at any stage, pause, restore inspection access or obtain the human decision and resume with a fresh Reviewer. Waiting alone never triggers a fix.
- Only mark complete and continue automatically when all requirements, checks and required human approvals are satisfied. A supported negative finding can satisfy an investigation that meets its question, stopping condition and evidence requirements. Leave product decisions to the Owner.

## Delivery and continuation

After final review passes or on delivery resume, read and follow the [delivery workflow](references/delivery.md). Check the full reviewed SHA against candidate HEAD at each handoff. Sync specs and commit the archive separately only after initial delivery passes. Integrate only after final verification. Before delivery fixes or base integration, follow Delivery fixes there, including the original binding, archive and lifecycle checks when archived.

### Continuation

In Assisted and Autonomous, stop after delivering one feature, even when it was selected automatically. Do not start another Root Chat.

Only in Full-auto, after confirming integration and releasing the worktree, have the host create one independent Root Chat if candidates remain. Pass the project path, a readable source for the authorized queue, and the mode. Instruct the new chat to reread project documents, select afresh, and claim one item. End this chat once creation is confirmed. If creation or authorization transfer fails, report and stop. Never continue through a subagent or this chat.
