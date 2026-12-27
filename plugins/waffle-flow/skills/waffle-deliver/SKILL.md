---
name: waffle-deliver
description: Start or resume Git delivery for the Waffle Flow Coordinator after final review, including local merges, PRs/MRs, and worktree cleanup.
---

# Delivery

In the target feature worktree, first run `uv run --quiet "<skill-dir>/../../scripts/config.py" check --committed`. Derive the skill directory from the absolute path of this SKILL.md. If the command cannot run or validation fails, stop and report to the Coordinator. Never fill in missing files yourself. Revalidate whenever delivery resumes or the final SHA changes. Reuse the mode and remote settings verified by the Coordinator. Reread settings and recheck authorization only if context is missing or the configuration revision changes.

Follow verification-before-completion. Check the worktree, branch, base, final SHA, and evidence for final review, required TS, human acceptance, spec sync, archive diff, and final verification. Return to the Coordinator for missing items, revision mismatches, or outstanding changes.

Explicit Owner choices override the project's `.waffle-flow.toml`. In Assisted (default), confirm push, PR/MR creation, and merge separately. Never ask again for approved actions. In Autonomous and Full-auto, proceed automatically within authorization.

## Choose the workflow using `git remote -v`

**No remote** — If the base advanced, integrate it into the feature branch first, revalidate, and repeat review. Confirm authorization according to mode. In a clean base worktree on the correct branch, run `git merge --ff-only <final-SHA>`. Preserve the current state if conflicts cannot be resolved safely.

**Remote configured** — Confirm the remote and base. Never fall back to a local merge on connection failure. Follow the validated `[remote]` settings. Inspect remote branches and PRs/MRs first, skip completed operations, and report any disabled required step.

1. Run `git push -u <remote> HEAD:refs/heads/<feature-branch>` only when push is enabled. Never force-push or push directly to the base.
2. Use platform tools to reuse a PR/MR with matching source and target, or create one according to `request` (`draft`, `ready`, or no creation for `off`). Include a summary and verification evidence. Moving Draft to Ready requires explicit authorization.
3. Match the head to the approved SHA. Check required reviews, CI, acceptance, and platform rules. Route fixes through the Coordinator for delegation, retesting, repeat review, and updates to the same request. Merge under project policy only when enabled, authorized, and all checks pass. Use the platform's head SHA precondition. While waiting, retain the worktree and report the link and status.
4. Confirm the PR/MR merged into the correct base. Obtain the integration commit from the platform, including for squash or rebase merges, and fetch.

## Release after confirming integration

Verify with `git merge-base --is-ancestor <integration-commit> <target-base>`. For local fast-forwards, use the final SHA as the integration commit. For remote delivery, use the updated remote-tracking branch as the target base. If remote delivery has `sync_base` enabled, verify the local base branch and clean worktree, then sync by fast-forward only.

From outside the feature worktree, check ownership, path, branch, and SHA. Confirm a clean worktree and no unsaved assets. Run `git worktree remove <feature-worktree>` and list worktrees again to confirm removal. Never force removal. Report the delivery stage, commits, PR/MR, sync, and cleanup results. The Coordinator decides whether to continue.
