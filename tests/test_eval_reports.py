"""Published reports must be usable without local Codex traces."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"


class ReportTests(unittest.TestCase):
    def test_offline_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("comparison", "reports"):
                shutil.copytree(EVALS / name, root / name)
            result = subprocess.check_output(
                [sys.executable, "-B", root / "comparison/summarize.py"],
                cwd=root, text=True)
            self.assertRegex(result, r"total skill \d+ \d+ 23 ")
            self.assertRegex(result, r"total baseline \d+ \d+ 23 ")
            for name in ("0.6.0-matched", "0.6.0-forward", "0.6.0"):
                result = subprocess.check_output(
                    [sys.executable, "-B", root / "comparison/summarize.py", root / "reports" / name],
                    cwd=root, text=True)
                count = 23 if name == "0.6.0-matched" else 15
                self.assertRegex(result, rf"total skill \d+ \d+ {count} ")
            self.assertIn("total baseline 49 8 15 559049 508464 50585 8016 280.37 33", result)
            self.assertIn("total skill 60 15 15 822020 754040 67980 9786 369.89 51", result)
            result = subprocess.check_output(
                [sys.executable, "-B", root / "comparison/summarize.py", root / "reports/0.5.0"],
                cwd=root, text=True)
            self.assertIn("total baseline 51 8 15 585113 533357 51756 7729 280.36 35", result)
            self.assertIn("total skill 58 13 15 876422 806635 69787 9845 363.44 55", result)


if __name__ == "__main__":
    unittest.main()
