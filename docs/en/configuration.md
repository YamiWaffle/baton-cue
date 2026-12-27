# Modes and project configuration

[Home](../../README.md) · [繁體中文](../zh-TW/configuration.md) · [Default configuration](../../plugins/batoncue/scripts/defaults.toml)

## Choosing work and delivering it

| Step | Assisted (default) | Autonomous | Full-auto |
| --- | --- | --- | --- |
| Start the next item when you haven't named one | Auto-select | Auto-select | Auto-select |
| Draft the plan and run required planning reviews | Automatic | Automatic | Automatic |
| Approve the plan and start implementation | **Wait for your approval** | Automatic | Automatic |
| Implement, test and review each task | Automatic | Automatic | Automatic |
| Obtain required human acceptance for a task or result | **Wait for sign-off** | **Wait for sign-off** | **Wait for sign-off** |
| Run final review, delivery checks and archiving | Automatic | Automatic | Automatic |
| Merge locally without a remote | **Wait for confirmation** | Automatic | Automatic |
| Push, open a PR/MR and merge with a remote | **Confirm each action** | Automatic if enabled | Automatic if enabled |
| Start another item after delivery | Stop | Stop | Automatic in a new chat |

Automatic steps proceed without further confirmation when requirements are clear, work is authorized and required checks pass. For planning-only requests, all modes stop after presenting the plan. Enable each remote action separately.

After approval, tasks run without individual confirmations until a gate is reached. All modes support “Start the next feature”. The coordinator selects an eligible item by priority from authorized roadmaps, backlogs, TODOs or OpenSpec changes, skipping completed, occupied and dependency-blocked items. It stops if none qualify.

Assisted and Autonomous stop after one feature. Full-auto continues only after confirmed integration and worktree cleanup with another candidate available. The host must open a new root chat with the project location, authorized list source and mode. The new chat rereads project files and checks occupancy. Missing host support or authorization stops the handoff.

Use native Git and platform tools for PRs, MRs and CI. Check required reviews, CI and acceptance on the latest commit. Route requested changes through fixes and review. Moving a draft to ready requires authorization. Keep the worktree during manual merge waits. After confirmed integration, sync the local base if configured and release only clean worktrees owned by this run.

## Managing .batoncue.toml

Commit a complete `.batoncue.toml` at the root of each target repository. The coordinator can preview the mode before selecting work. In the feature worktree it initializes and validates the file, reads settings once and passes only relevant values to each role. Revalidate edits and commit changes before final review. Delivery compares the file to HEAD again.

Run these commands in the target worktree with the installed plugin path.

```sh
config="/path/to/batoncue/scripts/config.py"
uv run --quiet "$config" preview --mode-only
uv run --quiet "$config" init
uv run --quiet "$config" check
uv run --quiet "$config" check --committed
```

- `preview` reads settings without writing. Omit `--mode-only` for all fields.
- `init` creates the file or fills missing fields from the template, preserving values and comments. It leaves staging and committing to the caller.
- `check` validates without writing. Missing fields fail. Add `--committed` to require identical settings in HEAD. Use this in project CI to cover commits outside the skills. The plugin installs no Git hooks.
- Plain `init` without `--base` and successful checks are silent. Errors go to stderr with a nonzero exit code. Invalid syntax, unknown fields, invalid types or values and symlinks stop processing without changing the file.

| Field | Values |
| --- | --- |
| `mode` | `assisted` (default), `autonomous`, `full-auto` |
| `remote.request` | `off` (default), `draft`, `ready` |
| `remote.push`, `remote.merge` | Boolean, default `false` |
| `remote.sync_base` | Boolean, default `true` |
| `roles.coordinator`, `roles.implementer`, `roles.reviewer` | Each needs nonempty `model` and `reasoning` strings. `inherit` uses the host settings. |

The host checks actual model and reasoning support at dispatch. A known mismatch or unavailable read-only review blocks work. Explicit owner instructions take precedence. Configuration cannot expand authorization.
