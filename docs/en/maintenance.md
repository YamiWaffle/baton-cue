# Translation and packaging

[Home](../../README.md) · [繁體中文](../zh-TW/maintenance.md)

Only the [English skills](../../plugins/batoncue/skills) ship in the plugin. [Traditional Chinese translations](../zh-TW/skills) use relative documentation links. Resolve executable skill paths against the installed English plugin.

Follow [AGENTS.md](../../AGENTS.md) for additions, edits, moves, renames and removals. Keep both versions in one commit. Run `python3 -B tests/test_skill_sync.py`, compare meaning and then use the reported English SHA-256 comment as the final translation line. The check validates pairing, names and source hashes. Semantic review is manual.

## Build a local installation archive

Run from the repository root with Git, Python 3 and zip. Add new English skills to Git first. The archive uses the working copies of tracked files. Extract it and follow the [installation steps](getting-started.md).

```sh
python3 -B tests/test_skill_sync.py &&
git ls-files .agents/plugins/marketplace.json plugins/batoncue | zip -q -X -@ - LICENSE > batoncue.zip
```
