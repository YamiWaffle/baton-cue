"""Check the delivery rule without launching a model."""
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest


class RouteTests(unittest.TestCase):
    def test_intermediate_deliveries(self):
        flow = Path(__file__).resolve().parents[1] / "evals/integration/flow.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "check.py").write_text(runpy.run_path(str(flow))["CHECK"])
            stops, board = root / "stops.txt", root / "board.txt"
            stops.write_bytes(b"Harbor\nSummit\n")

            def check(mode):
                return subprocess.run([sys.executable, "-I", "-B", "check.py", mode],
                                      cwd=root, capture_output=True).returncode

            self.assertEqual(check("route"), 0)
            board.write_bytes(b"00 Summit\n01 Harbor\n")
            self.assertEqual(check("route"), 0)
            self.assertEqual(check("board"), 1)
            for invalid in (b"01 Harbor\n", b"01 Harbor\n02 Harbor\n", b"01 Harbor\n02 Summit\n03 Summit\n"):
                board.write_bytes(invalid)
                self.assertEqual(check("route"), 1)
            board.write_bytes(b"01 Harbor\n02 Summit\n")
            self.assertEqual(check("board"), 0)
            stops.write_bytes(b"Harbor\nHarbor\n")
            self.assertEqual(check("route"), 1)


if __name__ == "__main__":
    unittest.main()
