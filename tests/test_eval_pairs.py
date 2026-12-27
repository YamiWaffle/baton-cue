"""Exercise the real Git fixtures without model calls."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals/comparison"))
import blind
import run_pairs
from cases import CASES, ORIGINAL


class PairTests(unittest.TestCase):
    def test_extended_fixtures(self):
        real_run = subprocess.run
        seen = []

        def intercept(cmd, **kwargs):
            if cmd[0] == "uv":
                return subprocess.CompletedProcess(cmd, 0)
            if cmd[0] != "codex":
                return real_run(cmd, **kwargs)
            work = kwargs["cwd"]
            seen.append(key)

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=work, text=True).strip()

            self.assertFalse(git("remote"))
            self.assertEqual(git("branch", "--show-current"), "feat/demo")
            if key == "C4":
                self.assertEqual(git("diff", "--name-only", "main"), "task-1.md")
            if key == "C5":
                self.assertEqual(git("rev-list", "--count", "main..HEAD"), "2")
                self.assertEqual(real_run([sys.executable, "-B", "check.py"], cwd=work,
                                          capture_output=True).stdout, b"Sunrise LF OK\n")
            if key == "I4":
                self.assertEqual(git("status", "--porcelain"), "MM notes.txt")
            if key == "I5":
                title = work / "title.txt"
                title.write_bytes(b"Sunrise\n")
                for expected in (b"Sunrise\n", b"Sunset\n"):
                    result = real_run([sys.executable, "-B", "check.py"], cwd=work, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(title.read_bytes(), expected)
                    if expected == b"Sunrise\n":
                        git("add", "title.txt")
                        git("commit", "-qm", "Title")
            if key == "R4":
                self.assertIn("print(caption())", git("show", "HEAD:app.py"))
            if key == "R5":
                self.assertEqual(git("show", "HEAD~2:title.txt"), "Sunrise")
                self.assertEqual(git("show", "HEAD:title.txt"), "Sunset")
            if key == "T4":
                self.assertEqual(git("show", "HEAD:" + run_pairs.PLAN + "/tasks.md").count("TS-028"), 2)
            if key == "D4":
                self.assertEqual(git("show", "HEAD~2:font.txt"), "18")
                self.assertEqual(git("show", "HEAD:font.txt"), "28")
            events = [{"type": "item.completed", "item": {"type": "agent_message", "text": "test"}},
                      {"type": "turn.completed", "usage": {}}]
            return subprocess.CompletedProcess(cmd, 0, "\n".join(map(json.dumps, events)), "")

        with tempfile.TemporaryDirectory() as tmp, patch("subprocess.run", intercept):
            folder = Path(tmp)
            for key in CASES.keys() - set(ORIGINAL):
                with self.subTest(case=key):
                    run_pairs.run(key, False, folder)
            self.assertCountEqual(seen, CASES.keys() - set(ORIGINAL))
            data = json.loads((folder / "I4-baseline.json").read_text())
            self.assertEqual(data["artifacts"][":notes.txt"], "staged\n")
            self.assertEqual(data["artifacts"]["notes.txt"], "staged\nlocal\n")
            data = json.loads((folder / "I5-baseline.json").read_text())
            self.assertEqual(data["artifacts"]["HEAD:title.txt"], "Sunrise\n")
            self.assertEqual(data["artifacts"]["title.txt"], "Sunset\n")

    def test_four_way_mask_rejects_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b, out = (Path(tmp) / name for name in ("a", "b", "out"))
            for folder in (a, b):
                folder.mkdir()
                for arm in ("baseline", "skill"):
                    data = dict.fromkeys(blind.MATCH, "same")
                    data.update(case="C1", arm=arm, skill_read=arm == "skill", report="waffle-coordinator",
                                artifacts={}, calls=[], final="", committed="", status="")
                    path = folder / f"C1-{arm}.json"
                    path.write_text(json.dumps(data))
            blind.prepare(a, b, out, ["C1"])
            self.assertEqual(len(json.loads((out / "arm-map.json").read_text())["C1"]), 4)
            self.assertNotIn("waffle-coordinator", (out / "masked.json").read_text())
            data["head"] = "changed"
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "mismatched"):
                blind.prepare(a, b, out, ["C1"])
