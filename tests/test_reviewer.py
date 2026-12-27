"""Run the public Reviewer command against real Git and a recording Codex stub."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/waffle-flow/scripts/reviewer.py"
STUB = r'''
import json, os, subprocess, sys, time
from pathlib import Path
args = sys.argv[1:]
mode = os.getenv("CASE")
if "mcp" in args:
    if mode == "mcp-error":
        sys.exit(1)
    print(json.dumps([{"name":"editor","enabled":True}]))
    sys.exit()
assert args[0] == "exec"
if mode != "missing-banner":
    print("OpenAI Codex v0.179.0", "--------", "model: example", "reasoning effort: high",
          "approval: never", "sandbox: " + ("workspace-write" if mode=="writable" else "read-only"),
          "session id: stub", "--------", sep="\n", file=sys.stderr)
Path(os.environ["TRACE"]).write_text(json.dumps([args, sys.stdin.read(),os.getcwd()]))
if mode == "timeout":
    time.sleep(10)
if mode == "error":
    sys.exit("login required")
if mode == "switch":
    subprocess.run(["git","switch","-qc","unexpected"],check=True)
if mode == "move":
    subprocess.run(["git","commit","--allow-empty","-qm","moved"],check=True)
schema=json.loads(Path(args[args.index("--output-schema")+1]).read_text())
assert set(schema["required"]) == set(schema["properties"])
result=json.loads(os.environ["REPORT"])
if mode == "invalid":
    Path(args[args.index("--output-last-message")+1]).write_text("PASS")
    sys.exit()
if mode == "empty":
    sys.exit()
Path(args[args.index("--output-last-message")+1]).write_text(json.dumps(result))
'''


class ReviewerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.work = self.root / "feature tree"
        self.work.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("commit", "--allow-empty", "-qm", "base")
        self.sha = self.git("rev-parse", "HEAD")
        self.trace = self.root / "trace"
        self.brief = self.root / "brief"
        self.brief.write_text("Review TS-001. 中文")
        self.codex = self.root / "codex"
        self.codex.write_text("#!/usr/bin/env python3\n" + STUB)
        self.codex.chmod(0o700)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.work, text=True).strip()

    def call(self, case="", stage="task", ok=True, extra=(), **changes):
        report = dict(stage=stage, revision=self.sha, verdict="pass", report="TS-001 matches output.")
        if stage == "task":
            report.update(compliance="pass", quality="pass")
        report.update(changes)
        env = dict(os.environ, PATH=str(self.root)+os.pathsep+os.environ["PATH"],
                   TRACE=str(self.trace), REPORT=json.dumps(report), CASE=case)
        p = subprocess.run([sys.executable, "-B", str(SCRIPT), "--worktree", str(self.work),
                            "--revision", self.sha, "--stage", stage, "--brief", str(self.brief),
                            *extra], cwd=self.root, text=True, env=env, capture_output=True)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(p.stdout), report)
        else:
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(p.stdout)
            self.assertTrue(p.stderr)
        return p.stderr

    def test_isolation_and_settings(self):
        self.call(extra=["--model","example","--reasoning","high"])
        args, prompt, cwd = json.loads(self.trace.read_text())
        self.assertEqual(cwd, str(self.work))
        self.assertEqual(args[args.index("--sandbox")+1], "read-only")
        self.assertIn("--no-subagents", args)
        self.assertIn('approval_policy="never"', args)
        for feature in ["apps", "plugins", "multi_agent_v2", "request_permissions_tool"]:
            self.assertIn(["--disable", feature], [args[i:i+2] for i in range(len(args))])
        self.assertIn("mcp_servers.editor.enabled=false", args)
        self.assertIn("example", args)
        self.assertIn('model_reasoning_effort="high"', args)
        self.assertEqual(args[-1], "-")
        self.assertIn(self.brief.read_text(), prompt)
        self.assertIn("waffle-reviewer", prompt)
        self.assertIn(self.sha, prompt)

    def test_all_stages_and_verdicts(self):
        self.call(stage="planning", verdict="fixes required")
        self.call(stage="final", verdict="pending acceptance")
        self.call(quality="fixes required", verdict="fixes required")
        self.assertNotIn("--model", json.loads(self.trace.read_text())[0])

    def test_invalid_result(self):
        for change in [dict(report=" "), dict(revision="0"*40), dict(verdict="yes"),
                       dict(quality="pending acceptance"), dict(compliance=None)]:
            with self.subTest(change=change):
                self.call(ok=False, **change)

    def test_unverified_host_settings(self):
        for case in ["missing-banner","writable"]:
            with self.subTest(case=case):
                self.call(case, ok=False)
        self.call(ok=False, extra=["--model","different"])
        self.call(ok=False, extra=["--reasoning","low"])

    def test_failures(self):
        for case in ["mcp-error","error","empty","invalid","switch","move"]:
            with self.subTest(case=case):
                self.call(case, ok=False)

    def test_missing_cli(self):
        self.codex.unlink()
        # Keep real Git available without falling back to any installed Codex.
        import shutil
        (self.root/"git").symlink_to(shutil.which("git"))
        old = os.environ.get("PATH", "")
        try:
            os.environ["PATH"] = str(self.root)
            self.assertIn("codex", self.call(ok=False))
        finally:
            os.environ["PATH"] = old

    def test_timeout(self):
        self.assertIn("timed out", self.call("timeout", ok=False, extra=["--timeout","1"]))

    def test_wrong_target(self):
        self.call(ok=False, extra=["--revision",self.sha[:8]])
        sub = self.work/"sub"
        sub.mkdir()
        self.call(ok=False, extra=["--worktree",str(sub)])
        self.brief.write_text(" ")
        self.call(ok=False)
        self.assertFalse(self.trace.exists())
