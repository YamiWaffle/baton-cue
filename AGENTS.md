# Waffle Flow skill maintenance

English `plugins/waffle-flow/skills/<path>/SKILL.md` is authoritative. Maintain
`docs/zh-TW/skills/<path>/SKILL.zh-TW.md` in the same change and commit.

- Add a complete Traditional Chinese translation for each new skill, including its description.
- Translate edits and remove obsolete instructions. Preserve meaning, constraints,
  command syntax, identifiers, code, and links. Keep both frontmatter names equal
  to the skill directory name.
- Mirror moves and renames, update affected references in both languages, and
  remove the old translation. Delete the matching translation when deleting a skill.
- After comparing each affected pair for semantic equivalence, set the last line
  of the translation to `<!-- source-sha256: HASH -->`. Use the English SHA-256
  printed by the check below. Never refresh a hash to bypass translation review.
- Run `python3 -B tests/test_skill_sync.py` before finishing. Resolve all failures.
  Keep translations outside the plugin and exclude them from packages.
