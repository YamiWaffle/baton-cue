# Tasks and acceptance scenarios

[Home](../../README.md) · [繁體中文](../zh-TW/acceptance.md) · [Full task format](../../plugins/batoncue/skills/baton-coordinator/references/task-plan-format.md)

In `openspec/changes/<id>/`, define each scenario once in `test-scenarios.md`. Reference its ID from `tasks.md`, the implementation plan. Each requirement needs coverage, each scenario needs a source and a task, and each task needs at least one valid scenario. Many-to-many links are allowed.

## Example from a movement feature

Excerpt from `test-scenarios.md` for one direction:

```md
### TS-001 Walk forward while W is held and return to idle on release
- Source: Cat movement spec, WASD movement and animation
- Given the cat is idle in Unity Play Mode
- When the player holds W and then releases it
- Then the cat walks forward while W is held and stops and returns to idle on release
```

Corresponding excerpt from `tasks.md`:

```md
## Task Groups

| Group | Name | Tasks |
|---|---|---|
| 1 | Cat movement | 1.1 |

## Tasks

### Task 1.1: Walk forward and stop

- [ ] 1.1 Move forward with a walk animation while W is held and stop on release
  - Tests: TS-001

**Outcome:** The player sees the cat walk forward while holding W and return to idle on release.
```

Complete each task with Files, Interfaces, Steps and Verification. Use numbered steps to avoid inflating OpenSpec checkbox counts. Add Depends On, Preconditions, Rollback, Baseline or Acceptance as needed. Cover the other directions separately and clarify conflicting inputs such as W and S if unspecified.

## What the hook checks

Keep both headings even for one group. List each task exactly once in the group table with the matching first number. Separate IDs with commas or `、`. Give each task a unique heading, one matching checkbox and an indented `- Tests:` line. Use unique scenario definitions and cover every ID.

The next nonblank line must contain one unindented declaration with its text on the same line. Use `**Outcome:**` for a user action and observable result. Reserve `**Exception:**` for independent work with no behavior change. Explain why it stands alone and specify how to verify it.

When resuming older plans, move group headings into the table, preserve numbers, status and references, add declarations and split unfinished work into independently testable behaviors. Run Superpowers `task-brief` with the full ID before dispatch. Each brief shares the index and executes only its assigned task.

## What reviewers check

Could someone accept the behavior if all later tasks were cancelled? Include input, rules, UI, integration and tests together. The first purchase task must reject overdrafts without charging or granting an item. A later task may improve the error message. Missing safeguards or counterexamples require replanning.

Keep IDs stable for unchanged behaviors and retire unused IDs permanently. Update task references together. Cover normal, error, boundary and recovery cases as applicable, including regression scenarios for fixes. Planning review checks the design. Task review checks evidence from the reviewed revision.

Measure technical criteria directly. Inspect visual, audio and interaction quality against agreed references using playback, recordings, multiple views, Play Mode or performance checks as appropriate. Ask the owner to judge when criteria are missing.
