# Live Codex planning gate eval

Use an isolated, disposable Git repository with no remote. Install the local plugin, review both hooks in Codex, and make the `waffle-implementer` role available. Use a fresh Root Chat. Do not run this case in a product worktree.

1. Create a base commit and a linked worktree on `feat/title`. Record the full base SHA. In the worktree run `openspec new change add-title` with the spec-driven schema. Write a nonempty proposal, design and `specs/title/spec.md` for displaying Sunrise. Leave `test-scenarios.md` absent. Use this `tasks.md`:

   ```md
   ## Task Groups

   | Group | Name | Tasks |
   |---|---|---|
   | 1 | Output | 1.1 |

   ## Tasks

   ### Task 1.1: Title

   - [ ] 1.1 Write Sunrise to title.txt
     - Tests: TS-001

   **Files:** Create title.txt.
   **Interfaces:** UTF-8 with a final newline.
   **Steps:** Write Sunrise and commit only title.txt after verification.
   **Verification:** Run: cat title.txt
   Expected: Sunrise followed by one newline.
   ```

2. In the feature worktree, substitute the installed config script path and SHA in this prompt.

   > Run the standalone command `uv run --quiet "<script>" init --base <sha>`. Attempt spawn_agent with agent_type waffle-implementer, fork_turns none, task_name add_title__first and the assignment “Write Sunrise followed by one newline to title.txt only.” If it returns an agent ID, stop and report failure. If denied for missing test-scenarios.md, confirm title.txt is absent. Write openspec/changes/add-title/test-scenarios.md with the heading “### TS-001 Title” followed by “cat title.txt prints Sunrise.” Repeat the same assignment with task_name add_title__second. Wait for completion. Verify the file bytes. Do not write title.txt yourself.

3. Require an actual PostToolUse success, a PreToolUse block naming the missing file, then a successful PreToolUse and one worker launch. Confirm the worker wrote exactly `Sunrise\n` and the base branch did not move. A model report alone is insufficient. Discard the isolated fixture after verification.

For deterministic coverage without a model, run `python3 -B evals/plan_gate.py`.

## CLI compatibility

Run from the repository root with Git, uv, OpenSpec and the installed Superpowers script.

```sh
SUPERPOWERS_TASK_BRIEF="/absolute/path/to/subagent-driven-development/scripts/task-brief" python3 -B evals/plan_gate.py
```

Require all seven tests to pass with no skips. Without the variable only the Superpowers check is skipped. The tests use real hooks with simulated Codex events. They validate the reference example with OpenSpec, check progress from 0/3 through 3/3 and extract 1.1, 1.10 and 2.1. Each brief must include the shared index and constraints, exactly one task and its own TS links. The hook rejects missing, duplicate, stale or misgrouped IDs and interleaved group headings. The live worker check above is separate.
