# Contributing to BatonCue

For a bug, include a minimal reproduction, expected behavior and the observed result. Remove credentials, private paths and session content before sharing logs.

## Before opening a pull request

1. Keep changes focused. Include a regression test for a behavior fix.
2. Update both [English](README.md) and [Traditional Chinese](README.zh-TW.md) documentation when usage changes. For skill changes, follow [AGENTS.md](AGENTS.md) and [translation and packaging](docs/en/maintenance.md).
3. Run these checks from the repository root with Git, Python 3.11+ and uv.

```sh
python3 -B tests/test_skill_sync.py
uv run --with tomlkit==0.13.3 python -B -m unittest discover -s tests
```

Describe the behavior, verification results and remaining limitations in your pull request. The [evaluation guide](evals/README.md) covers additional live runs that can consume model quota. Keep raw traces in the ignored `evals/results/` directory.
