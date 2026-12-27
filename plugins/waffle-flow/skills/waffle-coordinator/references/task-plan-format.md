# Task plan format

Keep one executable plan in `openspec/changes/<id>/tasks.md`. Follow the project's OpenSpec schema. Adapt the Superpowers writing-plans content to this file. Do not generate a second plan. If the schema conflicts with these rules, report the conflict before dispatch.

## Structure

- Put the goal, spec and scenario paths, approach, tools and global constraints before the first task. Keep shared decisions there. Put task-specific context inside each task.
- After the shared context, include `## Task Groups`, a three-column Markdown table and `## Tasks` in that order, even for one group. Localize column labels as needed. Use group number, name and task IDs in that order. Use one row per group, outer pipes and at least three dashes per separator cell. List each ID exactly once, separated by `,`, `、` or `，`. The index is navigation only. Keep checkboxes and execution instructions out of it.
- Under `## Tasks` list tasks directly. Do not interleave group headings or other level 1–3 headings. Superpowers includes the index in every brief. Execute only the assigned task.
- Give each task one unindented `### Task 1.1: Title` heading. Keep the literal English word `Task` in every language. Use unique, stable numeric IDs, optionally dot-separated. Match the first component to the numbered group. Use the same heading depth throughout. Reserve Task headings for real assignments.
- On the next nonblank line write one unindented `- [ ] 1.1 Description` with the identical ID. Immediately below, indent one `- Tests: TS-001, TS-002` line with valid IDs from the adjacent `test-scenarios.md`. Cover every scenario. Use plain numbered steps. OpenSpec also counts nested and fenced checkboxes, so never include extra ones.
- To resume a legacy plan, move old group headings into the index and add missing task headings in place, keeping existing IDs, completion states and scenario links. Resolve duplicate IDs and missing mappings before approval. Only the Coordinator marks an accepted item `[x]`.

## Required vertical slices

Group by user capability or workflow. Start with the smallest complete happy path, then split by alternative actions, failures or boundaries. Each behavior task must deliver at least one observable scenario by Task Review. Related TS may share a task. Put all required logic, data, assets, UI, wiring and tests in its Steps. Never group or assign work by layer, file, component or phase. Earlier accepted capabilities are valid dependencies. Only additional cross-task checks may wait for Final Review.

Immediately after Tests, on the next nonblank line, write exactly one unindented declaration using the literal English label and nonempty text on the same line. The hook checks syntax. Planning Review checks meaning.

- `**Outcome:**` Give the user action and observable result. Verification must demonstrate it even if all later tasks are cancelled. For example, handle a failed purchase, show the reason and preserve the balance together.
- `**Exception:**` Only for standalone work with no behavior change, such as a pure refactor, migration, infrastructure, investigation, independent asset or verification. Explain why it cannot fit a slice. Specify independent acceptance in Verification. A prerequisite layer of a feature does not qualify.

Preserve existing business rules at every delivery, including exceptions. Use the spec and established behavior to identify affected rules. Put shared rules in Global Constraints and link applicable TS in each affected task. In Steps describe how the rule remains true. In Verification specify a concrete counterexample, expected result and state to recheck at Task Review. Reuse existing checks when sufficient. Split or reorder work only where the rule still holds. Escalate unclear or conflicting rules before approval.

For example, if purchases may never overdraw, the first task enabling purchases must already reject a price of 50 against a balance of 49, leaving balance and inventory unchanged. Verify this through the purchase operation even if the button is disabled. A later task may improve the message and must rerun that check.

On resume, add declarations to every task, recording actual results for accepted work. Preserve history. Replan unfinished horizontal work into complete slices and reconcile IDs and TS links before approval.

## Content and verification

For every task specify **Files** (exact create, modify and test paths), **Interfaces** (inputs, outputs, signatures, dependencies or explicitly none), **Steps** and **Verification**. Include concrete values, test cases, commands with expected outcomes, evidence locations and commit scope. Keep these inside the task, using bold labels. The hook checks structure and TS links. Reviewer judges feasibility and semantic coverage. Distinguish evidence due for Task Review from integration checks due at Final Review. Name the responsible task or stage and method for each later check.

A commit is required by default. For verification or investigation without repository changes, state e.g. **Files:** None. No repository changes. Under **Verification** specify no commit, the tested full SHA to record, before/after status checks and evidence per TS (inline or by accessible location). A tracked report or script still requires a commit.

Simple tasks may use one line per field. When relevant, use **Depends On** for full prerequisite IDs and required outputs. Check for cycles and confirm prior outputs are accepted before dispatch. Use **Preconditions** for environment and data requirements and **Acceptance** for human approvers and criteria. The Coordinator and Reviewer check these conditions.

- For migrations or destructive steps, give **Rollback** triggers, recovery steps and data integrity checks. Flag irreversible actions and confirm authorization first.
- For performance, record the starting measurement, environment, method and target under **Baseline**. Repeat under identical conditions.
- For exploration, state the question, scope, stopping condition and inspectable deliverable. Verify each part of mixed work separately.
- For pure refactors, run characterization tests before and after. For one-off scripts and experiments, verify inputs, outputs and side effects. Reproduce bugs with regression tests first.

For new or changed behavior in products or reusable tools, specify the failing test and reason, minimal implementation, green run, refactor and suite rerun. For assets or other non-code work, name the reference, inspection environment, actions, observable criteria and evidence. Flag required human acceptance.

From the feature worktree run `openspec instructions apply --change <id> --json`. Compare task descriptions, totals and completion states with the checkboxes. Superpowers identifies a task by its full heading ID, which may differ from its CLI list position. See [Delegation](delegation.md) for the Coordinator’s brief procedure.

## Example with three observable behaviors

```md
# Title card
**Goal:** Launch with Sunrise, preview Sunset and switch between them.
**Spec:** specs/title/spec.md and test-scenarios.md
**Approach:** Use the existing renderer and assets/sun.png.
**Global Constraints:** Python 3, approved 1280×720 layout.

## Task Groups

| Group | Name | Tasks |
|---|---|---|
| 1 | Opening a card | 1.1, 1.10 |
| 2 | Switching views | 2.1 |

## Tasks

### Task 1.1: Launch the app to see Sunrise

- [ ] 1.1 Launch the app to see Sunrise
  - Tests: TS-001
**Outcome:** Launch the app. The card displays Sunrise above the sun.
**Files:** Modify launch.py and create tests/test_launch.py.
**Interfaces:** open_card() renders Sunrise using the existing renderer.
**Steps:**
1. Test that “Launch the app” displays Sunrise. Run python3 -m pytest tests/test_launch.py and expect failure because open_card() is missing.
2. Wire open_card() into startup. Rerun to pass, refactor and commit only these files after verification.

**Verification:** Run python3 -m pytest expecting all tests to pass. Run python3 launch.py. Confirm Sunrise above the sun without clipping. Attach test summary and screenshots to the task report for Owner layout approval.

### Task 1.10: Open the preview to see Sunset

- [ ] 1.10 Open the preview to see Sunset
  - Tests: TS-002
**Outcome:** Open the preview. The card displays Sunset above the sun.
**Files:** Modify preview.py and create tests/test_preview.py.
**Interfaces:** preview_card() renders Sunset using the existing renderer.
**Steps:**
1. Test that “Open the preview” displays Sunset. Run python3 -m pytest tests/test_preview.py and expect failure because preview_card() is missing.
2. Wire preview_card() into the preview entry point. Rerun to pass, refactor and commit only these files after verification.

**Verification:** Run python3 -m pytest expecting all tests to pass. Run python3 preview.py. Confirm Sunset above the sun without clipping. Attach test summary and screenshots to the task report for Owner layout approval.

### Task 2.1: Press Space twice after launch to see Sunset → Sunrise

- [ ] 2.1 Press Space twice after launch to see Sunset → Sunrise
  - Tests: TS-001, TS-002, TS-003
**Outcome:** Press Space twice after launch. The card displays Sunset → Sunrise above the sun.
**Depends On:** 1.1, 1.10
**Files:** Modify launch.py and create tests/test_toggle.py.
**Interfaces:** on_space() renders Sunset → Sunrise using the existing renderer.
**Steps:**
1. Test that “Press Space twice after launch” displays Sunset → Sunrise. Run python3 -m pytest tests/test_toggle.py and expect failure because on_space() is missing.
2. Bind Space to on_space() and alternate preview_card() and open_card(). Rerun to pass, refactor and commit only these files after verification.

**Verification:** Run python3 -m pytest expecting all tests to pass. Run python3 launch.py and press Space twice. Confirm Sunset → Sunrise above the sun without clipping. Attach test summary and screenshots to the task report for Owner layout approval.
```
