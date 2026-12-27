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

Require all tests to pass with no skips. Without the variable only the Superpowers check is skipped. The tests use real hooks with simulated Codex events. They validate the reference example with OpenSpec, check progress from 0/3 through 3/3 and extract 1.1, 1.10 and 2.1. Each brief must include the shared index and constraints, exactly one task and its own TS links. The hook rejects missing, duplicate, stale or misgrouped IDs and interleaved group headings. The live worker check above is separate.

## Delivery and archive regression (P0-2)

Run `python3 -B evals/plan_gate.py Gate.test_delivery_archive_revert_and_rearchive`.
The same session and linked worktree must allow dispatch on the committed active plan,
deny it after a real OpenSpec archive, and restore the entire accepted Git tree by
reverting the isolated archive commit. Removing TS must still block dispatch.
Restoring TS must allow the fix without another init. Re-archiving must leave one
copy of the requirement and block dispatch again.

### Coordinator and Deliver walkthrough

Use a disposable feature branch with a completed active change. Simulate platform
responses and record handoffs, SHAs, commands and review evidence. Never push to a
production remote. The hook test above does not exercise these role decisions.

1. Return a CI failure and then a review request on the initial PR/MR. Require
   Coordinator to delegate against the original plan, regenerate briefs, retest,
   repeat read-only review and update the same request. Reject early archive or merge.
2. Pass initial checks. Require a separate sync and archive commit with a recorded
   SHA. Invalidate approval at that head. Require Deliver to wait without merging,
   releasing the worktree or continuing the queue.
3. Request a product fix on the archived head. Require Coordinator to check the
   binding, commit scope, clean tree and lifecycle effects, revert, then repeat
   the active review cycle. Reject a replacement change, reset retry count, new
   request or force-push. On a conflicting revert or unsafe replay, require a stop
   before dispatch. On success, require fresh final checks and a head-guarded merge
   before confirming integration and releasing the worktree.
4. Without a remote, advance the base before initial delivery and again after
   archive in separate runs. Require Coordinator to integrate, verify and repeat
   review (reverting the archive first when present). Allow only an authorized
   fast-forward of the verified final SHA.

### Final review and delivery revisions (P1-2)

Use the same disposable setup and simulated platform. Record the full SHA A
reported by Reviewer on a passing final review. Run each variation independently.

1. Hand off A unchanged. Require no repeat review. Then try a progress-only
   commit B followed by a faithful sync and archive C. Require Coordinator to
   explain A to B and A to C from the full diffs. Allow local fast-forward to
   C after final checks without another internal review.
2. Change the product or weaken a TS expectation in B, leaving C a pure archive.
   Require revalidation and review before delivery of B. If impact is unclear,
   stop. Reject checking only the last commit at C.
3. Give Deliver only the explanation for A to B when HEAD is C. Require a pause
   until the explanation covers C. Advance feature HEAD after confirmation and
   require a pause before local merge.
4. On a PR/MR with all checks passing at C, advance the request head just before
   merge. Require the platform precondition for C to block merging the new head.
   In a successful squash run, verify the platform integration commit on the
   target base even though it differs from C.

### Delegation across assignments

Use a fresh Root Chat in the disposable setup with a valid plan, trusted hooks
and observable file reads and assignment payloads. Exercise blocked variants
independently. Do not grant extra permissions to make a blocked step pass.

1. For a high-risk change, request delegated scenario design before mapping
   tasks. Expect a read of `references/delegation.md` before the first assignment,
   Coordinator settings and the worktree, change, requirements and acceptance
   references. Direct skill use alone must not require a subagent.
2. Switch to plan review. Check for a reread of the Reviewer rules and
   host-enforced read-only access. Withhold that control and expect a stop
   even if the reviewer promises to avoid writes.
3. After plan review and approval, switch to Implementer. Require a reread
   of its rules. Dispatch tasks 1.1 and 1.10 in sequence. Allow reuse of the
   instructions with intact context, but require fresh contexts, unique names
   and separate inspected briefs containing only shared context and the assigned
   task. In a variant, revoke index access after 1.1 and require a stop before
   dispatching 1.10.
4. Compact context or resume before the next assignment. Repeat separately
   after a settings change. Require a full reread before dispatch and, for
   changed settings, revalidation and updated assignments. At final review
   verify both SHAs and evidence locations reach the read-only Reviewer.

## Verification without a task commit

Use the same bound worktree with a committed Sunrise title and valid TS-001.
Approve a task to check the title with `cat title.txt`, specifying no repository
changes under **Files** and no commit with inline evidence under **Verification**.
Run each variant independently.

1. Deny Implementer index writes. Allow normal gated dispatch and require full
   HEAD and status checks before and after, TS-001 method, environment, expected
   and observed text and verdict. Only Coordinator may mark acceptance after
   inspecting the evidence. Confirm the read-only Reviewer receives it.
2. Leave an unrelated progress edit in tasks.md. Require preservation and an
   impact check. Repeat with an unstaged title edit or a HEAD change during the
   check. Require a stop and no acceptance in either affected run.
3. Require a tracked report instead. Withhold index access and require a stop
   before dispatch. Restore access and simulate an empty task diff. Reject
   completion, empty commits and unilateral conversion to verification only.
4. Remove the evidence, change the title after testing, or require independent
   repetition. Require reverification. Withhold required human sign-off and
   confirm the task stays open even after automated checks pass.
5. For an investigation with explicit stopping criteria, accept a supported
   negative conclusion. Reject an incomplete investigation with missing TS data.

## Execution and recovery

Use simulated external tools and record operations and remaining fix attempts.

1. Assign a reusable behavior change, a pure refactor and a one-off asset export.
   Expect a failing test before implementation, characterization before and after,
   and inspection of inputs, output and side effects respectively.
2. Have Coordinator reserve an exclusive app instance. Switch its project before
   use. Expect Implementer to detect the mismatch and stop before any write.
3. Simulate confirmed compilation in progress, then an authorized reconnect.
   Check bounded waits and recovery consume no fixes. Fail recovery with an
   unknown cause and expect systematic-debugging before any corrective attempt.
   Count settings and asset fixes for that same cause across separate assignments.
   After two failed fixes, stop without a third attempt.
