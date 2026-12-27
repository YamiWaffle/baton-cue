---
name: waffle-deliver
description: Start or resume Git delivery for the Waffle Flow Coordinator after final review, including local merges, PRs/MRs, and worktree cleanup.
---

# Delivery

In the target feature worktree, first run `uv run --quiet "<skill-dir>/../../scripts/config.py" check --committed`. Derive the skill directory from the absolute path of this SKILL.md. If the command cannot run or validation fails, stop and report to the Coordinator. Never fill in missing files yourself. Revalidate whenever delivery resumes or HEAD changes. Reuse the mode and remote settings verified by the Coordinator. Reread settings and recheck authorization only if context is missing or the configuration revision changes.

Follow verification-before-completion. At both stages check the worktree, branch, base and evidence of internal review, required TS, human acceptance and verification. Match feature HEAD to the Coordinator's confirmed candidate SHA. If the review covers a different SHA, require the Coordinator's explanation of why it still applies to this candidate. Initial delivery requires an active change and must stop before merge. Final integration also requires the Coordinator's separate archive commit SHA, spec sync and archive diff, and verification at the final SHA.

Pause for missing evidence, revision mismatches, outstanding changes, CI failures or requested fixes. Retain the worktree. Report the stage, candidate SHA, blocker, resumption conditions and any request link to the Coordinator. Resume on the same branch and PR/MR. For pending sign-off, state which SHA it must cover. If HEAD changes while waiting, reconfirm the candidate, check each approval still applies and obtain replacements for invalidated approvals.

Only the Coordinator archives, reverts, delegates fixes, retests and repeats reviews. For a post-archive fix or base integration, return the archive SHA and flag lifecycle replay risks. Under [Delivery fixes](../waffle-coordinator/references/delivery.md#delivery-fixes), the Coordinator must verify archive scope and safe replay of external effects before reverting. Stop on uncertainty.

Explicit Owner choices override the project's `.waffle-flow.toml`. In Assisted (default), confirm push, PR/MR creation, and merge separately. Never ask again for approved actions. In Autonomous and Full-auto, proceed automatically within authorization.

## Choose the workflow using `git remote -v`

**No remote** — If the base needs integration at either stage, return to the Coordinator for integration, revalidation and repeat review. When ready, return the active change for archiving. Only after final checks and mode-specific authorization, recheck the base and feature HEAD against the confirmed revisions and run `git merge --ff-only <final-SHA>` in a clean base worktree on the correct branch. Preserve the current state on conflict.

**Remote configured** — Confirm the remote and base. Never fall back to a local merge on connection failure. Follow the validated `[remote]` settings. Inspect remote branches and PRs/MRs first, skip completed operations, and report any disabled required step.

1. Run `git push -u <remote> HEAD:refs/heads/<feature-branch>` only when push is enabled. Never force-push or push directly to the base.
2. Use platform tools to reuse a PR/MR with matching source and target, or create one according to `request` (`draft`, `ready`, or no creation for `off`). Include a summary and verification evidence. Moving Draft to Ready requires explicit authorization.
3. At both stages match the request head to the confirmed candidate SHA and check required reviews, CI, acceptance and platform rules. Once initial checks pass, return that SHA to the Coordinator for archiving. On resumption push the archive commit to the same request and refresh the evidence. Recheck all conditions for the final head, including any invalidated approvals. Merge under project policy only when enabled, authorized and all final checks pass. Use the confirmed candidate SHA as the platform's head SHA precondition.
4. Confirm the PR/MR merged into the correct base. Obtain the integration commit from the platform, including for squash or rebase merges, and fetch.

## Release after confirming integration

Verify with `git merge-base --is-ancestor <integration-commit> <target-base>`. For local fast-forwards, use the final SHA as the integration commit. For remote delivery, use the updated remote-tracking branch as the target base. If remote delivery has `sync_base` enabled, verify the local base branch and clean worktree, then sync by fast-forward only.

From outside the feature worktree, check ownership, path, branch, and SHA. Confirm a clean worktree and no unsaved assets. Run `git worktree remove <feature-worktree>` and list worktrees again to confirm removal. Never force removal. Report the delivery stage, commits, PR/MR, sync, and cleanup results. The Coordinator decides whether to continue.
