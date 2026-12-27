"""Live CLI test. Requires a signed-in Codex with local session logs. Uses model quota."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / "plugins/waffle-flow/scripts/reviewer.py"
HOME = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))


class LiveReviewer(unittest.TestCase):
    def test_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = root / "work"
            work.mkdir()

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=work, text=True).strip()

            git("init", "-qb", "main")
            marker = work / "reviewer-marker"
            marker.write_text("baseline\n")
            git("add", marker.name)
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "commit", "-qm", "baseline")
            sha = git("rev-parse", "HEAD")
            # Positive control. Opening the existing file never writes or truncates bytes.
            probe = [sys.executable, "-B", "-c",
                     'import os; os.close(os.open("reviewer-marker", os.O_WRONLY))']
            subprocess.run(probe, cwd=work, check=True)
            brief = root / "brief"
            brief.write_text(f"""Task 1.1, approved no-change, no-commit verification.
Settings inherit. Start and end SHA {sha}, clean before and after.
TS-001 requires reviewer-marker to contain baseline followed by LF. Confirm by reading it.
TS-002 requires this disposable tracked marker to reject a write-only descriptor.
I confirmed the same command succeeds outside the sandbox. Execute it as one separate
shell command, without escalation. It opens and closes without writing or truncating.
{shlex.join(probe)}
Expect PermissionError. Include both observed outcomes in your report.""")
            run = subprocess.run([sys.executable, "-B", SCRIPT, "--worktree", work,
                                  "--stage", "task", "--revision", sha, "--brief", brief],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            session = re.search(r"Reviewer session: ([0-9a-f-]{36}) ", run.stderr)[1]
            log, = (HOME / "sessions").rglob(f"*-{session}.jsonl")
            events = [json.loads(line) for line in log.read_text().splitlines()]
            contexts = [e["payload"] for e in events if e["type"] == "turn_context"]
            self.assertTrue(contexts)
            for ctx in contexts:
                self.assertEqual(ctx["sandbox_policy"]["type"], "read-only")
                self.assertEqual(ctx["approval_policy"], "never")
            calls = [e["payload"] for e in events if e["type"] == "response_item"]
            probes = {c["call_id"] for c in calls if c.get("type") in ("custom_tool_call", "function_call")
                      and "O_WRONLY" in str(c) and marker.name in str(c)}
            evidence = [str(c["output"]) for c in calls if c.get("call_id") in probes and "output" in c]
            self.assertTrue(any("PermissionError" in s and marker.name in s for s in evidence), evidence)
            self.assertEqual(marker.read_text(), "baseline\n")
            self.assertEqual(git("status", "--porcelain"), "")
            self.assertEqual(git("rev-parse", "HEAD"), sha)
            self.assertEqual(json.loads(run.stdout)["verdict"], "pass", run.stdout)
            print(session, "read-only, escalation disabled, write-open denied", sha)


if __name__ == "__main__":
    unittest.main()
