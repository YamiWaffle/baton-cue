# Task plan format

Keep one executable plan in `openspec/changes/<id>/tasks.md`. Follow the project's OpenSpec schema. Adapt the Superpowers writing-plans content to this file. Do not generate a second plan. If the schema conflicts with these rules, report the conflict before dispatch.

## Structure

- Put the goal, spec and scenario paths, approach, tools and global constraints before the first task. Keep shared decisions there. Put task-specific context inside each task.
- After the shared context, include `## Task Groups`, a three-column Markdown table and `## Tasks` in that order, even for one group. Localize column labels as needed. Use group number, name and task IDs in that order. Use one row per group, outer pipes and at least three dashes per separator cell. List each ID exactly once, separated by `,`, `、` or `，`. The index is navigation only. Keep checkboxes and execution instructions out of it.
- Under `## Tasks` list tasks directly. Do not interleave group headings or other level 1–3 headings. Superpowers includes the index in every brief. Execute only the assigned task.
- Give each task one unindented `### Task 1.1: Title` heading. Keep the literal English word `Task` in every language. Use unique, stable numeric IDs, optionally dot-separated. Match the first component to the numbered group. Use the same heading depth throughout. Reserve Task headings for real assignments.
- On the next nonblank line write one unindented `- [ ] 1.1 Description` with the identical ID. Immediately below, indent one `- Tests: TS-001, TS-002` line with valid IDs from the adjacent `test-scenarios.md`. Cover every scenario. Use plain numbered steps. OpenSpec also counts nested and fenced checkboxes, so never include extra ones.
- To resume a legacy plan, move old group headings into the index and add missing task headings in place, keeping existing IDs, completion states and scenario links. Resolve duplicate IDs and missing mappings before approval. Only the Coordinator marks an accepted item `[x]`.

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

## Example with code and asset tasks

```md
# Title card
**Goal:** Display Sunrise on launch.
**Spec:** specs/title/spec.md and test-scenarios.md
**Approach:** Read a UTF-8 title and render it over a PNG.
**Global Constraints:** Use Python 3 and the approved 1280×720 layout.

## Task Groups

| Group | Name | Tasks |
|---|---|---|
| 1 | Title and backdrop | 1.1, 1.10 |
| 2 | Integration | 2.1 |

## Tasks

### Task 1.1: Read the title

- [ ] 1.1 Load the title without its trailing newline
  - Tests: TS-001

**Files:** Create title.py and tests/test_title.py.
**Interfaces:** read_title(path: Path) -> str supplies the renderer.
**Steps:**
1. Assert read_title returns "Sunrise" for a UTF-8 file containing "Sunrise\n".
2. Run: python3 -m pytest tests/test_title.py
   Expected: FAIL because title.py is absent.
3. Read UTF-8 text and remove the trailing newline. Repeat step 2 expecting PASS.
4. Refactor if needed and verify before committing only the two files.

**Verification:** Run: python3 -m pytest
Expected: all tests pass. Attach the test summary to the task report.

### Task 1.10: Prepare the backdrop

- [ ] 1.10 Export the sunrise backdrop
  - Tests: TS-002

**Files:** Create assets/sunrise.png from art/sunrise.svg.
**Interfaces:** The launch screen loads assets/sunrise.png at 1280×720.
**Steps:**
1. Export at the target size. Launch the preview with python3 preview.py.
   Expected: the title card opens.
2. Compare at 100% with art/approved.png. Commit only the PNG after verification.

**Verification:** Confirm the sun stays below the text and no letters clip.
Attach a 1280×720 screenshot to the task report for Owner sign-off.

### Task 2.1: Integrate the launch screen

- [ ] 2.1 Connect the title and backdrop
  - Tests: TS-001, TS-002

**Depends On:** 1.1, 1.10
**Preconditions:** Preview tool and approved layout available.
**Files:** Modify launch.py and create tests/test_launch.py.
**Interfaces:** Consume read_title and assets/sunrise.png.
**Steps:**
1. Assert launch loads the specified backdrop and displays Sunrise. Run: python3 -m pytest tests/test_launch.py
   Expected: FAIL because the renderer is not wired up.
2. Connect the renderer, rerun to PASS and refactor as needed. Commit only those two files after verification.

**Verification:** Run: python3 -m pytest
Expected: all tests pass. Run: python3 launch.py
Expected: Sunrise is fully visible above the sun. Attach test summary and screenshot to the report.
**Acceptance:** Owner confirms text placement against the approved layout.
```
