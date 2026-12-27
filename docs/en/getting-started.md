# Your first feature with BatonCue

[Home](../../README.md) · [繁體中文](../zh-TW/getting-started.md)

This walkthrough uses BatonCue 0.6.2 in a game with an existing cat character. Use one chat per feature and keep approvals and corrections in that chat.

## 1. Install and verify the plugin

Check for an existing marketplace first.

```sh
codex plugin marketplace list
```

For a first install, run both commands from the root of the BatonCue checkout. If `batoncue-local` already points here and only the plugin is missing, run just the second command.

```sh
codex plugin marketplace add "$PWD"
codex plugin add batoncue@batoncue-local
```

When migrating, disable the old plugin to avoid duplicate hooks. Preserve its project settings by renaming the old configuration to `.batoncue.toml` or merging manually if that file already exists. If the marketplace points elsewhere, confirm the old source is unused before running `codex plugin marketplace remove batoncue-local` and installing from the new checkout.

Run `codex plugin list -m batoncue-local --json`. Look for `batoncue` in `installed` with version `0.6.2` and `enabled` set to `true`. After installation or updates, review and trust [both hooks](../../plugins/batoncue/hooks/hooks.json) in the CLI's `/hooks` or the desktop app's **Settings → Hooks**. Confirm they load before dispatch.

## 2. Prepare the target project

Switch to your game repository. Check the current commit, remotes and tools.

```sh
git rev-parse --verify HEAD
git remote -v
python3 --version
uv --version
openspec --version
```

Create an initial commit if HEAD is missing. An empty remote list means delivery uses local merging. If OpenSpec is missing from the project, run `openspec init --tools codex` and review and commit the generated project files. The hooks were tested with OpenSpec CLI 2.4.2.

Enable Superpowers and independent implementation agents. If your host cannot enforce and confirm read-only access for reviewers, sign in to Codex CLI and allow network access and session storage. The [fallback reviewer](architecture.md#read-only-review) uses model quota and may need host approval.

The coordinator initializes and validates [project settings](configuration.md) in the feature worktree and commits configuration changes separately. On first use, uv may download Python 3.11 or later and tomlkit.

## 3. Choose a mode and ask for a plan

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

Automatic steps proceed without further confirmation when requirements are clear, work is authorized and required checks pass. For planning-only requests, all modes stop after presenting the plan. Enable each remote action separately. Full-auto continues only after integration and worktree cleanup, with another eligible item and a host that can open a new chat and transfer authorization.

### Try Assisted

Open a fresh chat in the game project.

> Use BatonCue in Assisted mode. Move the cat with WASD and play the walking animation while a key is held. Stop and return to idle on release. Show me the plan and acceptance scenarios before implementation.

Read `openspec/changes/<id>/tasks.md` alongside `test-scenarios.md`. Check that one task covers input, movement, animation and tests for W. Its scenario should describe what happens on press and release. Ask what happens if W and S are held together if the spec is silent. See the [worked example](acceptance.md).

Request changes in the same chat. After planning review passes and the plan matches your intent, reply with “I approve this plan. Start implementation.”

## 4. Check the result

Inspect the evidence for each scenario. For movement, watch a Play Mode recording or try the controls. Check the direction and the return to idle. Resolve pending human acceptance before delivery.

After final review, the coordinator checks delivery readiness, syncs and archives the spec, then reruns affected checks. With no remote, confirm the intended local branch before approving a merge. With a remote, check [delivery settings](configuration.md) and platform access first.

## Troubleshooting

- **Missing skill** — Check the marketplace path and enabled version, then start a new chat in the target project.
- **Cannot commit** — Check write access to the worktree's Git index, objects and branch refs. Ask the coordinator to recheck permissions and resume in the same worktree.
- **Missing evidence** — Ask for outstanding scenario IDs, missing evidence and decisions.
- **uv cache lock denied** — On macOS or Linux with the default Codex directory, try a session-specific cache from the project directory.

```sh
export UV_CACHE_DIR="$(mktemp -d)"
uv run --quiet "$HOME/.codex/plugins/cache/batoncue-local/batoncue/0.6.2/scripts/config.py" preview --mode-only
codex
```

Check that preview succeeds before starting Codex. Preview leaves project files unchanged. Desktop hosts may need separate access to the cache.
