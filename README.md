# ![BatonCue](docs/brand/banner.svg)

**A Codex plugin that takes a feature from an OpenSpec plan to a reviewed Git commit.**

[繁體中文](README.zh-TW.md) · [Getting started](docs/en/getting-started.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)

How do you know a feature works when every task is checked off? BatonCue connects each task to an acceptance scenario and asks a fresh, read-only reviewer to check the result against the requirement.

## How it works

One Codex conversation coordinates one feature in its own Git worktree. You can work on separate features in parallel while the coordinator handles tasks in order.

![Plan → Review plan → Implement and test → Review task. Return to implementation for fixes or the next task. When all tasks pass, verify the feature and deliver via Git.](docs/brand/workflow.svg)

- **Plan around observable behavior.** For a shop, the first purchase task must cover both a successful purchase and a rejected overdraft. You can test it even if later tasks are cancelled.
- **Catch gaps before implementation.** Codex hooks check the OpenSpec files and task-to-scenario links before dispatch. Reviewers assess whether the scenarios actually cover the requirements.
- **Review the version you deliver.** A separate reviewer checks each task and the complete feature. The coordinator compares the reviewed commit with the delivery candidate and rechecks affected work.

## Quick start

You need Codex with hooks and agent delegation, Superpowers, Git, OpenSpec CLI, `python3` and `uv`. See [setup and upgrades](docs/en/getting-started.md) for reviewer requirements and existing installations.

**1. Install from this repository.** Clone or download this repository, open its root directory in a terminal and run the following commands for a first install.

```sh
codex plugin marketplace add "$PWD"
codex plugin add batoncue@batoncue-local
codex plugin list -m batoncue-local --json
```

**2. Enable the checks.** Confirm `batoncue` is installed and enabled. Review and trust [both hooks](plugins/batoncue/hooks/hooks.json) in `/hooks` or **Settings → Hooks**. Stop if your host cannot load them.

**3. Open your project.** Start a new Codex chat in a Git project with an initial commit and OpenSpec initialized. Try this in a project with a shop.

> Use BatonCue in Assisted mode. Reject purchases when the balance is too low. Leave the balance and inventory unchanged. Show me the plan and acceptance scenarios and wait for approval.

Before approving, look for a task in `tasks.md` that references a scenario in `test-scenarios.md` covering both the balance and inventory. [Walk through a full example](docs/en/getting-started.md).

## Choose a mode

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

Remote pushes, PR/MR creation and merges are off by default. [Configure delivery and roles](docs/en/configuration.md).

## Evaluation · 0.6.2

BatonCue completed both [local end-to-end scenarios](evals/reports/0.6.2/end-to-end.md) on the first attempt. It created a station board from scratch and repaired an existing one. During repair, the coordinator paused when test evidence was withheld and resumed after it was restored.

| Rubric points | Without skills | With skills |
| --- | ---: | ---: |
| 23 standard cases | 80/92 | 91/92 |
| 8 shop and library cases | 26/32 | 27/32 |
| **31 cases overall** | **106/124 (85.5%)** | **118/124 (95.2%)** |

Each case ran once per group with four criteria. The skills scored higher in 13 cases, tied in 16 and scored lower in 2. Across the paired runs, using skills took 28% more cumulative time.

[Scores and analysis](evals/reports/0.6.2/comparison.md) · [Methods and past runs](evals/README.md) (reports in Traditional Chinese)

## Documentation

- [Roles, hooks and read-only review](docs/en/architecture.md)
- [Task format and acceptance scenarios](docs/en/acceptance.md)
- [Translation and packaging](docs/en/maintenance.md)
- [Contributing and running tests](CONTRIBUTING.md)
