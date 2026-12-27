# Delegation

## Every assignment

- Follow Superpowers subagent-driven-development using native host tools. Assign one task at a time with fresh context each time (`fork_turns="none"` where supported). Prohibit nested delegation. Stop and report if required isolation or permission controls are unavailable.
- Send only the role's effective settings and necessary constraints alongside its assignment. Omit the full TOML and do not ask subagents to reread or revalidate it. Apply the [Coordinator’s launch checks](../SKILL.md#configuration-and-selection) to each role.

## Test Designer

When delegating scenario design, use Coordinator settings. Give waffle-test-designer the worktree and change paths, requirements and acceptance references. Direct use of the skill by the Coordinator needs no dispatch.

## Implementer

1. Select skills, plugins, MCP and verification tools. Coordinate target apps, projects, assets, caches and isolation across tasks. Queue exclusive access when isolation is impossible.
2. Check worktree and Git read access, tool permissions and evidence storage. Also verify stage and commit access in the target worktree unless the approved task explicitly specifies no repository changes and no commit. Stop and report any required permission gap.
3. Generate a fresh Superpowers brief from the feature worktree. Substitute the change ID and the full task heading ID for the example below. Never use the CLI list position.

   ```sh
   bash "<absolute-path-to-subagent-driven-development>/scripts/task-brief" "openspec/changes/<id>/tasks.md" 1.1
   ```

   Inspect the extract before dispatch. It must contain only the intended task and shared context, including the group index. If extraction fails or selects the wrong content, fix the plan and regenerate. Discard stale briefs after edits and recheck the new extract.
4. Use `agent_type="waffle-implementer"` when supported. Otherwise put `waffle-implementer` alone on the first message line and instruct the agent to follow the [Implementer skill](../../waffle-implementer/SKILL.md). In both cases use a unique `task_name` prefixed with the change ID (hyphens as underscores) and `__`, e.g. `add_login__task1`. Supply the brief path, absolute worktree path, branch, approved scope, task, specs, TS, tools and verification commands. Include the commit requirement, relevant resource targets, isolation and remaining fix attempts.
5. On hook denial, resolve the reported plan or binding issue before retrying. Never bypass the hook by switching roles or reinitializing.

## Reviewer

Use a native subagent only if the host can enforce and confirm independent read-only access for the Reviewer. When subagents inherit write access, use the standalone [Codex CLI reviewer](../../../scripts/reviewer.py). Resolve the installed plugin path, write the assignment to a fresh temporary file outside the worktree and run the following command.

```sh
python3 -B "<plugin-root>/scripts/reviewer.py" --worktree "<worktree>" --revision <full-HEAD-SHA> --stage <planning|task|final> --brief "<brief-path>" --model <model> --reasoning <reasoning>
```

Pass effective Reviewer settings. For `inherit`, forward known host defaults or pass `inherit` to use CLI defaults when unknown. Wait for completion and check the session details and JSON report. Exit zero means a report is available. Apply the verdict and evidence checks before acceptance. On launch, permission or report failure or timeout, stop and report without spending a fix attempt. Never retry with a writable agent. The CLI disables apps, plugins and MCP. Supply isolated evidence for external tools and keep uninspectable results pending acceptance.

Dispatch one waffle-reviewer per review, including retries. A single Task Review replaces both Superpowers reviewer assignments. Require host-enforced read-only access or stop and report. Provide stage, worktree, change path, original requirements, specs, TS and acceptance references in scope. Allow independent read-only inspection beyond the brief. On re-review include prior findings, blockers, revisions and relevant evidence.

- **Planning Review** — Identify the whole plan and proposed checks.
- **Task Review** — Give the full task ID, approved scope, necessary dependency outputs, original starting and review SHAs, Implementer report and per-TS evidence with tested revisions inline or by accessible location. Include approved exemptions and before/after status for no-commit tasks. Request separate specification compliance and implementation quality verdicts from the same Reviewer.
- **Final Review** — Include base and review SHAs, all task acceptance records, per-TS evidence with tested revisions, integration results and OpenSpec Verify.
