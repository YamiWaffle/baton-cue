---
name: waffle-test-designer
description: Create or revise test-scenarios.md for a Waffle Flow OpenSpec change during planning, requirement updates, or acceptance coverage fixes.
---

# Design acceptance scenarios

Read the Owner's requirements, acceptance references, change specs, existing scenarios, and any tasks in the target worktree. Edit only `openspec/changes/<id>/test-scenarios.md`. The Coordinator owns task references, approval, and commits.

## Choose cases

- Start with each mandatory requirement and identify what an observer could check. Include interactions across tasks when the outcome depends on them. For behavior changes, describe complete user actions and visible results, including failure paths. Suggest grouping related scenarios into independently usable tasks. Keep technical checks within the scenario they support.
- For each affected business rule, identify the earliest task that could violate it. Include a counterexample with expected rejection or preserved state, and flag later tasks that must rerun the check. Derive expectations from requirements and established behavior.
- Choose representative inputs from groups with the same expected behavior. For limits, check the boundary and adjacent values. For stateful behavior, trace transitions, interruptions, and recovery. Include error paths where relevant. Merge cases that exercise the same risk and outcome.
- For each bug fix, include a regression scenario with the original trigger, observed failure, and expected corrected behavior.
- Resolve uncertainties from project sources first. If a product decision is missing, report the question and affected coverage to the Coordinator or Owner. Keep it open until clarified. For example, if a reservation expires as payment succeeds, check the spec for event precedence. If unspecified, test each rule independently and leave the combined expectation open.

## Check the draft task split

If a behavior requires multiple draft tasks because they divide work by layer (e.g. rules first, UI later), proactively flag the affected task IDs to the Coordinator. Explain what cannot be accepted independently and propose replacement vertical slices by user action or outcome. Where outcomes are independently deliverable, propose a separate slice for each, including distinct success and rejection paths. Keep mandatory safeguards in the first slice even when a later slice adds user feedback. Combine outcomes only if separate delivery would violate a constraint, and explain why.

For each proposed slice, name the observable result, required layers and TS IDs. Distinguish checks due immediately from regression checks repeated later. Recommend changes in the handoff only. Leave `tasks.md` to the Coordinator.

## Write and reconcile

1. Use a unique heading such as `### TS-001 Title` per scenario and cite its requirement by existing ID or section. Describe preconditions, action, and observable pass criteria, using Given/When/Then as useful. For non-code work, specify references, quality criteria, and how to inspect the result. Flag missing criteria for Owner acceptance.
2. Keep IDs stable for unchanged behavior, even when reordering. Assign fresh IDs to new or replacement cases. Never reuse retired IDs. Report removed or replaced IDs and affected task references.
3. Check both directions. Every mandatory requirement needs a scenario and every scenario needs a source. Report gaps, open decisions, and suggested task mappings to the Coordinator for reconciliation in `tasks.md`. Do not create a separate plan or claim verification from scenario design alone.
