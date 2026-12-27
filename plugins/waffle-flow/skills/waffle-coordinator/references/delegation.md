# Delegation

## Every assignment

- Follow Superpowers subagent-driven-development using native host tools. Assign one task at a time with fresh context each time (`fork_turns="none"` where supported). Prohibit nested delegation. Stop and report if required isolation or permission controls are unavailable.
- Send only the role's effective settings and necessary constraints alongside its assignment. Omit the full TOML and do not ask subagents to reread or revalidate it. Apply settings as the host allows at launch. Check the visible role, model and reasoning effort. Report only discrepancies and halt the assignment on a confirmed mismatch.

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
4. Use `agent_type="waffle-implementer"` and a unique `task_name` starting with the OpenSpec change ID (replace hyphens with underscores) followed by `__`, e.g. `add_login__task1`. Supply the brief path, absolute worktree path, branch, approved scope, task, specs, TS, tools and verification commands. Include the commit requirement, relevant resource targets, isolation and remaining fix attempts.
5. On hook denial, resolve the reported plan or binding issue before retrying. Never bypass the hook by switching roles or reinitializing.

## Reviewer

Require host-enforced read-only access for every waffle-reviewer session. Stop and report if unavailable. Supply the original requirements, acceptance references and change path for both stages.

- **Plan review** — Identify the plan and any revisions for re-review.
- **Final review** — Include the base SHA, review SHA and per-TS evidence or accessible locations with tested revisions.
