import hashlib
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EN = Path("plugins/waffle-flow/skills")
ZH = Path("docs/zh-TW/skills")


def source_stamp(text):
    # read_text normalizes checkout-specific line endings.
    return f"<!-- source-sha256: {hashlib.sha256(text.encode('utf-8')).hexdigest()} -->"


def sync_errors(root):
    sources = {p.parent.relative_to(root / EN): p for p in (root / EN).rglob("SKILL.md")}
    translations = {p.parent.relative_to(root / ZH): p for p in (root / ZH).rglob("SKILL.zh-TW.md")}
    if not sources:
        yield f"No English skills found under {EN}"
    for path in sorted(translations.keys() - sources.keys()):
        yield f"Orphan translation: {translations[path].relative_to(root)}"
    for path, source in sorted(sources.items()):
        english = source.read_text(encoding="utf-8")
        stamp = source_stamp(english)
        target = ZH / path / "SKILL.zh-TW.md"
        if path not in translations:
            yield f"Missing translation: {target}. After translating, append {stamp}"
            continue
        chinese = translations[path].read_text(encoding="utf-8")
        for file, text in [(source.relative_to(root), english), (target, chinese)]:
            header, sep, body = text.partition("\n---\n")
            if not sep or not header.startswith("---\n") or f"name: {path.name}" not in header.splitlines():
                yield f"{file}: expected frontmatter name: {path.name}"
            if file == target and not re.search(r"[\u3400-\u9fff]", body):
                yield f"{file}: missing Chinese body"
        if chinese.rstrip().split("\n")[-1] != stamp:
            yield f"Stale translation: {target}. After review, set the final line to {stamp}"
    for file in (root / EN.parent).rglob("*.zh-TW.md"):
        yield f"Translation inside plugin package: {file.relative_to(root)}"


class SkillSyncTests(unittest.TestCase):
    def test_repository(self):
        errors = list(sync_errors(ROOT))
        if errors:
            self.fail("\n" + "\n".join(errors))

    def test_skill_lifecycle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def write(path, text):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")

            def check(*expected):
                errors = list(sync_errors(root))
                self.assertEqual(len(errors), len(expected), errors)
                for message in expected:
                    self.assertTrue(any(message in error for error in errors), errors)

            def add(name):
                source = root / EN / name / "SKILL.md"
                write(source, f"---\nname: {name}\n---\nRead\n")
                return source

            def translate(source, body):
                target = root / ZH / source.parent.relative_to(root / EN) / "SKILL.zh-TW.md"
                stamp = source_stamp(source.read_text(encoding="utf-8"))
                write(target, f"---\nname: {source.parent.name}\n---\n{body}\n{stamp}\n")
                return target

            translate(add("baseline"), "讀取")
            source = add("example")
            check("Missing translation")
            target = translate(source, "讀取")
            check()
            write(source, source.read_text(encoding="utf-8").replace("Read", "Write"))
            check("Stale translation")
            translate(source, "寫入")
            check()
            source.unlink()
            renamed = add("renamed")
            check("Orphan translation", "Missing translation")
            target.unlink()
            translated = translate(renamed, "讀取")
            check()
            renamed.unlink()
            check("Orphan translation")
            translated.unlink()
            check()
            write(root / EN / "baseline/SKILL.zh-TW.md", "讀取")
            check("Translation inside plugin package")


if __name__ == "__main__":
    unittest.main()
