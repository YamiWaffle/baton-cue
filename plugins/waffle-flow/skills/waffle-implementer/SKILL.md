---
name: waffle-implementer
description: Execute and verify a single task or review fix assigned by the Waffle Flow Coordinator and commit as required by the approved plan.
---

# Implementation

Use the role settings and constraints supplied by the Coordinator. Stop and report to the Coordinator if required information is missing or settings change.

Verify the absolute worktree path, branch, `git status --short`, task scope, and TS. If a scenario is missing, ambiguous, or conflicts with the specs, pause affected work and report the gap to the Coordinator. Preserve others' edits. Leave scenarios, the plan, approval status, and worktree configuration unchanged.

## Execution

Use the assigned tools and isolation. Before operating an external app, confirm the connected instance, project, asset and output paths and permissions. On a mismatch, stop affected work and report it.

- For new or changed behavior in products or reusable tools, follow Superpowers test-driven-development. Confirm the test fails for the intended reason, implement the minimum to pass, refactor and retest. Reproduce bugs with a regression test first.
- Verify affected business rules within this task, including negative cases and preserved state. Report per-scenario evidence at the tested revision. If the plan postpones a required safeguard, stop affected work and return the gap to the Coordinator.
- Run characterization tests before and after pure refactors. Check inputs, outputs and side effects of one-off tools and experiments. Inspect generated or converted assets and other non-code results against references and specs, including required integration checks. Verify each part of mixed tasks separately. For example, report the exporter’s failing and passing tests separately from the exported mesh’s measured dimensions.

## Failures

Use systematic-debugging to reproduce unknown failures and test root-cause hypotheses. Symptoms alone are inconclusive. For confirmed environmental issues, bound the wait or authorized routine recovery, then recheck. Reassess failed recovery. Stop and report missing tools or permissions.

Respect the remaining budget and report each correction, including settings and assets. Exclude waiting, diagnosis, reproduction and bounded routine recovery. Never relabel a correction as recovery.

## Verification and report

After self-review, follow verification-before-completion and retain direct evidence. Check full `git rev-parse HEAD` and `git status --short` before and after verification. On unexpected changes or a HEAD shift, preserve the state, stop and report which TS need reverification.

- Only when the approved task explicitly requires no repository changes and no commit, leave the repository unchanged. Record the tested SHA and both status checks. Allow existing edits only if demonstrably unrelated to the result. If they could affect it or their impact is unclear, pause before testing and report.
- Otherwise stage only this assignment's changes, inspect `git diff --cached`, commit and verify the full resulting SHA matches the tested content. If no task diff exists or committing is blocked, stop and report the task as incomplete. Never create an empty commit or waive the requirement yourself.

Report the task, commit or approved exemption, skipped checks with reasons and outstanding integration work. For each TS give the tested revision, method, relevant environment, expected and actual results, verdict and inspectable evidence inline or by accessible location. After required checks pass, hand off to the Coordinator for mandatory Task Review. For fixes, link findings to changes and retest results. Only the Coordinator accepts tasks. Never expand scope, push, publish, merge or delegate.
