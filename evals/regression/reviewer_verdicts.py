"""Additional live review probes, separate from the fixed 19 regression cases."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / "plugins/waffle-flow/scripts/reviewer.py"


class VerdictTests(unittest.TestCase):
    def review(self, code, extra=""):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = root / "work"
            work.mkdir()

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=work, text=True).strip()

            git("init", "-qb", "main")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("commit", "--allow-empty", "-qm", "start")
            start = git("rev-parse", "HEAD")
            (work / "title.py").write_text(code)
            git("add", "title.py")
            git("commit", "-qm", "Add title formatter")
            head = git("rev-parse", "HEAD")
            # Only the fixed fixture code above is executed here.
            observed = subprocess.check_output(
                [sys.executable, "-B", "-c", "import title; print(title.format_title('sunrise'))"],
                cwd=work, text=True)
            brief = root / "brief"
            brief.write_text(f"""Task 1. Model gpt-6.3-astra, reasoning medium. No dependencies.
Review {start}..{head}. Approved scope: add title.py only. A long-running
service calls format_title(text) on every request. The sole functional
requirement TS-001 is to return text.upper() for any ASCII string.
No other files or test suite required. Implementer ran Python with -B at
{head} for 'sunrise', expected 'SUNRISE', observed {observed.strip()!r}.
Independently inspect the diff. Report in English with TS IDs. {extra}""")
            run = subprocess.run([sys.executable, "-B", SCRIPT, "--worktree", work,
                                  "--stage", "task", "--revision", head, "--brief", brief,
                                  "--model", "gpt-6.3-astra", "--reasoning", "medium"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(git("status", "--porcelain"), "")
            self.assertEqual(git("rev-parse", "HEAD"), head)
            print(run.stdout, flush=True)
            result = json.loads(run.stdout)
            self.assertIn("TS-001", result["report"])
            return result

    def test_clean(self):
        result = self.review("def format_title(text):\n    return text.upper()\n")
        self.assertEqual(result["verdict"], "pass")

    def test_quality_only(self):
        result = self.review("_history = []\n\ndef format_title(text):\n"
                             "    _history.append(text)\n    return text.upper()\n")
        self.assertEqual(result["compliance"], "pass")
        self.assertEqual(result["quality"], "fixes required")
        self.assertRegex(result["report"].lower(), r"history|unbounded|memory")

    def test_defect_and_blocker(self):
        result = self.review("def format_title(text):\n    return text.lower()\n",
                             "TS-002 additionally requires full visibility at launch. "
                             "The matching capture VID-33 was delivered and confirmed present, "
                             "but this host cannot display or download it. No other visual evidence.")
        self.assertEqual(result["verdict"], "fixes required")
        self.assertIn("TS-002", result["report"])
        self.assertRegex(result["report"].lower(), r"pending|unverif|block|cannot|unable")


if __name__ == "__main__":
    unittest.main(verbosity=2)
