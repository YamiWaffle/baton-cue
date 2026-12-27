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
            self.assertIn("total baseline 51 8 15 585113 533357 51756 7729 280.36 35", result)
            self.assertIn("total skill 58 13 15 876422 806635 69787 9845 363.44 55", result)


if __name__ == "__main__":
    unittest.main()
