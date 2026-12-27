"""Exercise the packaged hooks with real Git worktrees, config.py and OpenSpec."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/waffle-flow"
HOOKS = json.loads((PLUGIN / "hooks/hooks.json").read_text())["hooks"]
TASK = "- [ ] Write title\n  - Tests: TS-001\n"
SCENARIO = "### TS-001 Title\nRead title.txt and expect Sunrise.\n"


class Gate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, OPENSPEC_TELEMETRY="0",
                        PLUGIN_DATA=str(self.root / "data"), PLUGIN_ROOT=str(PLUGIN))
        self.base = self.root / "main"
        self.base.mkdir()
        self.work = self.root / "feature tree"
        self.call("git", "init", "-qb", "main", cwd=self.base)
        self.call("git", "config", "user.email", "test@example.invalid", cwd=self.base)
        self.call("git", "config", "user.name", "Test", cwd=self.base)
        self.call("git", "commit", "--allow-empty", "-qm", "base", cwd=self.base)
        self.call("git", "worktree", "add", "-qb", "feat/title", self.work, cwd=self.base)
        self.plan = self.work / "openspec/changes/add-title"
        self.session = "one"

    def call(self, *cmd, cwd=None):
        return subprocess.check_output(cmd, cwd=cwd or self.work, env=self.env, text=True).strip()

    def hook(self, name, tool, args, output="", deny=""):
        rule, = HOOKS[name]
        self.assertTrue(re.fullmatch(rule["matcher"], tool))
        event = dict(hook_event_name=name, session_id=self.session, cwd=str(self.base),
                     tool_name=tool, tool_input=args, tool_response=output)
        result = subprocess.run(rule["hooks"][0]["command"], shell=True, env=self.env,
                                cwd=self.base, input=json.dumps(event), text=True, capture_output=True)
        self.assertEqual(result.returncode, 2 if deny else 0, result.stderr)
        self.assertIn(deny, result.stderr)

    def init(self, *extra, base="main", deny=""):
        cmd = ["uv", "run", "--quiet", str(PLUGIN / "scripts/config.py"), "init", "--base",
               self.call("git", "rev-parse", base), *extra]
        self.hook("PostToolUse", "Bash", {"command": shlex.join(cmd)}, self.call(*cmd), deny)

    def spawn(self, deny="", role="waffle-implementer", task="add_title__task1", tool="collaborationspawn_agent"):
        self.hook("PreToolUse", tool, dict(agent_type=role, task_name=task, message="opaque"), deny=deny)

    def plan_files(self):
        self.call("openspec", "new", "change", "add-title")
        (self.plan / "specs/title").mkdir(parents=True)
        for name in ("proposal", "design", "specs/title/spec"):
            (self.plan / (name + ".md")).write_text("Display Sunrise.\n")
        (self.plan / "tasks.md").write_text(TASK)
        (self.plan / "test-scenarios.md").write_text(SCENARIO)

    def test_live_files_and_release(self):
        self.spawn(role="waffle-reviewer")
        self.spawn("No session binding")
        self.init()
        self.spawn("exactly one")
        self.plan_files()
        scenarios = self.plan / "test-scenarios.md"
        scenarios.unlink()
        self.spawn("test-scenarios.md")
        scenarios.write_text(SCENARIO)
        self.spawn(tool="spawn_agent")
        self.call("git", "add", ".")
        self.call("git", "commit", "-qm", "plan")
        self.spawn()
        (self.plan / "design.md").unlink()
        self.spawn("design")
        self.call("git", "restore", ".")
        self.call("git", "worktree", "remove", self.work, cwd=self.base)
        self.hook("PostToolUse", "Bash", {"command": "git worktree remove feature"})
        self.assertFalse(list((self.root / "data/sessions").glob("*.json")))

    def test_isolation_and_resume(self):
        self.plan_files()
        self.init()
        self.spawn("task_name", task="wrong__task1")
        self.spawn()
        self.session = "two"
        self.spawn("No session binding")
        self.call("git", "add", ".")
        self.call("git", "commit", "-qm", "existing")
        self.init("--change", "add-title", base="HEAD")
        self.spawn()
        self.session = "one"
        self.init(base="HEAD", deny="already bound")
        self.spawn("Repeat init")
        self.init()
        self.spawn()
        self.call("openspec", "new", "change", "other")
        self.spawn("Conflicting")
        self.call("git", "switch", "-qc", "other")
        self.spawn("branch changed")

    def test_invalid_scenarios(self):
        self.init()
        self.plan_files()
        for tasks, scenarios, error in [
            (TASK, "  ", "Empty file"),
            (TASK, "```md\n" + SCENARIO + "```\n", "headings"),
            (TASK, SCENARIO * 2, "duplicate"),
            (TASK, SCENARIO.replace("001", "002"), "Unknown"),
            (TASK + "- [ ] Next\n", SCENARIO, "mapping"),
            (TASK, SCENARIO + SCENARIO.replace("001", "002"), "Unmapped"),
        ]:
            with self.subTest(error=error):
                (self.plan / "tasks.md").write_text(tasks)
                (self.plan / "test-scenarios.md").write_text(scenarios)
                self.spawn(error)


if __name__ == "__main__":
    unittest.main(verbosity=2)
