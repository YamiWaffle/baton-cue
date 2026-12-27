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

Run all applicable common and role-specific checks on every assignment, including retries and delivery fixes.

- Prohibit nested delegation. Stop the affected step and report missing isolation or permission controls.
- Require host-enforced read-only access for every waffle-reviewer session.
- Verify waffle-implementer permissions before each dispatch. Require stage and commit access unless the approved task explicitly specifies no repository changes and no commit. Never bypass the hook.

## Worktree and planning

1. Run `git status --short --branch`, `git worktree list --porcelain`, and `git remote -v`. Record the base SHA. Run `git worktree add -b <type>/<id>-<short-name> <new-path> <base>`. Use the work type, stable feature ID, and a short name in lowercase with hyphens, e.g. `feat/fnd-01-bootstrap`. Check claims by ID. Never take over another worktree. If a claim conflicts before work starts, reselect for automatic selection in any mode. If the Owner named the item, report the conflict and stop. On resume, reuse only this chat's worktree. Limit implementation paths and preserve unrelated changes.
2. When resuming archived delivery in the original bound session, go directly to Delivery and continuation without running init. Otherwise, in the new or reused feature worktree, run `uv run --quiet "<script>" init --base <base-sha>` as a standalone command with the original base SHA to fill gaps, validate and bind the session through the trusted plugin hooks. When resuming an existing plan, append `--change <id>`. Stop if hooks are unavailable or binding fails. On success, read `.waffle-flow.toml` once and confirm the selection mode and authorization. Commit this run's configuration changes separately on the feature branch and record the revision. Exclude others' changes.
3. In every mode, plan directly with the OpenSpec CLI and schema instructions in the bound feature worktree. Do not invoke openspec-propose as a planning step. A separate Owner request for openspec-propose retains its planning-only boundary. Read and follow [Task plan format](references/task-plan-format.md) before creating, revising or resuming tasks.
   - Run `openspec list --json`. For a new change, run `openspec instructions create --json` and apply project context. Before writing, confirm `root.path` resolves to this worktree. Stop and report missing or incompatible roots, CLI errors, lifecycle errors or ID conflicts. Never initialize implicitly. For an existing change, read its files and status and skip creation.
   - For a new change, handle `lifecycle.before` once, run `openspec new change <id>` with the configured schema (add `--schema <name>` only if explicitly requested), then handle `lifecycle.completed` once before authoring artifacts. Follow `lifecycle.handling` when present. Respect pauses and authorization throughout. On failure, preserve progress and report.
   - Run `openspec status --change <id> --json` on creation or resume and after each artifact. Verify `changeRoot` matches the unlinked `openspec/changes/<id>` here. Follow `requires` in dependency order across all schema artifacts, including transitive dependencies even if `applyRequires` already appear complete.
   - Before writing each artifact, run `openspec instructions <artifact-id> --change <id> --json`. Reread dependencies from disk and inspect relevant project files. Follow `instruction` and `template` under the supplied `context` and `rules`. Write only to matching `resolvedOutputPath` destinations that resolve inside the change. Never create skipped artifacts. The dispatch hook requires every listed artifact to be `done` with nonempty files. Stop and report incompatible schema, path or authorization constraints.
   - Keep `openspec/changes/<id>/tasks.md` as the sole plan. Before mapping tasks, use [waffle-test-designer](../waffle-test-designer/SKILL.md) directly to create or revise the adjacent `test-scenarios.md`. For complex or high-risk changes, you may delegate scenario design.
4. Check OpenSpec progress against the task list. Check that IDs are unique within the change, references resolve, and tasks cover all mandatory requirements and scenarios. When requirements change or a scenario gap surfaces, repeat design and mapping for the affected scope. Resolve open product decisions with the Owner before approval.

## Delegation and acceptance

1. Send cross-system or high-risk plans to waffle-reviewer first and repeat review after revisions. Require a passing Planning Review before approving these plans. For planning-only requests, present the plan and stop in every mode. In Assisted, await explicit Owner approval to implement the plan. In Autonomous and Full-auto, when implementation is authorized, requirements are clear and no human gate remains, approve automatically and proceed to dispatch without a separate apply request. Recheck authorization if scope changes.
2. Dispatch one approved task at a time to waffle-implementer. Record the original starting SHA. Apply Task acceptance below before advancing. Every task requires Task Review in every mode, including simple tasks, investigations, verification-only work and fixes.
3. After all tasks are accepted, exercise cross-task scenarios and run openspec-verify-change. Confirm the configuration is committed and matches the version validated at startup. If changed, first run `uv run --quiet "<script>" check --committed` and reread it. Only after checks pass, dispatch waffle-reviewer for final review.
4. On test or CI failure or a **fixes required** verdict, correct planning gaps or delegate implementation fixes, then retest as applicable and repeat the affected review. Allow at most two automatic fixes per root cause across assignments. Track actual corrective attempts and pass the remaining count on retries. Exclude waiting, diagnosis, reproduction and authorized routine recovery with a stopping condition. Preserve the current state and report persistent failures, missing tools or permissions, pending human decisions, or unauthorized high-risk actions.

### Task acceptance

- Confirm the tested revision, approved scope, unexpected changes and a matching nonempty commit and diff. For approved no-commit tasks, confirm unchanged HEAD and status across verification and that existing edits cannot affect results.
- Dispatch one fresh waffle-reviewer to judge both specification compliance and implementation quality in a single Task Review. Require both to pass on the correct revision. Resolve contradictions, omissions or doubtful evidence without routinely repeating the technical review. Keep per-TS evidence accessible, including inline reports. Reverify if insufficient, inconsistent, mismatched, potentially affected by changes or independent repetition is required.
- After a task fix, repeat the entire task review from the original starting SHA with a fresh Reviewer. Repeat any affected integration checks and final review. Keep the same per-cause budget. For pending acceptance at any stage, pause, restore inspection access or obtain the human decision and resume with a fresh Reviewer. Waiting alone never triggers a fix or consumes an attempt.
- Only mark complete and continue automatically when all requirements, checks and required human approvals are satisfied. A supported negative finding can satisfy an investigation that meets its question, stopping condition and evidence requirements. Leave product decisions to the Owner.

## Delivery and continuation

Record the full SHA that passed final review. Before each handoff to Deliver, compare it with the candidate HEAD. If they differ, inspect the entire diff from the reviewed SHA to HEAD. Reuse the review only if the changes leave the deliverable, acceptance criteria and acceptance evidence unaffected. Otherwise reverify affected items and repeat review. Stop if the impact is unclear. Give Deliver the reviewed and candidate SHAs and, when reusing a review across revisions, explain why it still applies.

1. **Submit for review.** After acceptance and internal review, commit planning and progress with the change still active. Follow verification-before-completion at this SHA and run [waffle-deliver](../waffle-deliver/SKILL.md) for initial delivery. If the base needs integration, integrate it on the feature branch, revalidate and repeat review before resubmitting.
2. **Archive before merge.** Wait for Deliver to confirm initial CI, required reviews and acceptance on this SHA, or local readiness without a remote. Confirm HEAD still matches and the worktree is clean. Use openspec-archive-change to sync specs and archive. Inspect the diff and commit only this change's spec sync and archive together in a separate commit. Record its SHA. Rerun relevant checks at the final SHA, then resume Deliver for final integration on the same PR/MR or local branch.

### Delivery fixes

- Before any post-archive fix or base integration, confirm integration is still pending, the original session, worktree, branch, base SHA and change ID match, and the worktree is clean. Verify the recorded archive commit is on this branch and contains only the intended sync and archive. Check lifecycle effects before reverting or repeating actions. Git cannot undo external effects.
  Only after these checks pass, run `git revert <archive-commit-sha>` without rewriting history. Verify the main specs and original active change were restored. Recheck OpenSpec status, changeRoot, artifacts, tasks and TS before dispatch. On uncertainty, unsafe lifecycle replay, conflict or failed restoration, preserve progress, stop and report. Never reinitialize to bypass the hook.
- For both initial and post-revert fixes, retain the original requirements, acceptance references and TS IDs. Reopen affected tasks or add fix tasks to the same plan, add regression scenarios as needed and recheck mappings and scope authorization. Regenerate briefs and follow normal gated delegation, retesting, openspec-verify-change and read-only review. Keep the two-fix limit per root cause across delivery attempts. Restart initial delivery on the same branch and PR/MR before archiving again.

### Continuation

In Assisted and Autonomous, stop after delivering one feature, even when it was selected automatically. Do not start another Root Chat.

Only in Full-auto, after confirming integration and releasing the worktree, have the host create one independent Root Chat if candidates remain. Pass the project path, a readable source for the authorized queue, and the mode. Instruct the new chat to reread project documents, select afresh, and claim one item. End this chat once creation is confirmed. If creation or authorization transfer fails, report and stop. Never continue through a subagent or this chat.
