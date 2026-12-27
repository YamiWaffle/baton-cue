# ![BatonCue](docs/brand/banner.svg)

**A Codex plugin that takes a feature from an OpenSpec plan to a reviewed Git commit.**

[繁體中文](README.zh-TW.md) · [Getting started](docs/en/getting-started.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)

How do you know a feature works when every task is checked off? BatonCue connects each task to an acceptance scenario and asks a fresh, read-only reviewer to check the result against the requirement.

## How it works

One Codex conversation coordinates one feature in its own Git worktree. You can work on separate features in parallel while the coordinator handles tasks in order.

```mermaid
flowchart LR
    A[Plan] --> B[Review plan]
    B --> C[Implement & test]
    C --> D[Review task]
    D -->|Fix| C
    D -->|Next task| C
    D -->|All passed| E[Verify feature]
    E --> F[Git delivery]
```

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

| Mode | Plan approval | After delivery |
| --- | --- | --- |
| Assisted (default) | You approve the plan and confirm each delivery action. | Stop. |
| Autonomous | Automatic for clear, authorized work with no human gates. | Stop. |
| Full-auto | Same as Autonomous. | Start the next eligible item in a new chat if the host supports it. |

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
