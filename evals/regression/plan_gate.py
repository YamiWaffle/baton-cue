"""Exercise the packaged hooks with real Git worktrees, config.py and OpenSpec."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest

PLUGIN = Path(__file__).resolve().parents[2] / "plugins/waffle-flow"
# Load the same declared entry point as Codex. A loose hooks.json is insufficient.
MANIFEST = json.loads((PLUGIN / "plugin.json").read_text())
HOOKS = json.loads((PLUGIN / MANIFEST["extensions"]["com.openai"]["hooks"]).read_text())["hooks"]
INDEX = """## Task Groups

| Group | Name | Tasks |
|---|---|---|
| 1 | Title | 1.1 |

## Tasks

"""
DECLARATION = "**Outcome:** Readers see Sunrise in title.txt.\n"
ITEM = "### Task 1.1: Title\n\n- [ ] 1.1 Write title\n  - Tests: TS-001\n" + DECLARATION
TASK = INDEX + ITEM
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

    def test_native_dispatch(self):
        args = dict(task_name="add_title__first", message="waffle-implementer\nWrite title",
                    fork_turns="none")
        self.hook("PreToolUse", "spawn_agent", args, deny="No session binding")
        self.hook("PreToolUse", "spawn_agent", dict(args, message="opaque"))
        self.hook("PreToolUse", "spawn_agent", dict(task_name="review", message="Review waffle-implementer"))
        self.init()
        self.plan_files()
        self.hook("PreToolUse", "spawn_agent", dict(args, task_name="wrong"), deny="task_name")
        self.hook("PreToolUse", "spawn_agent", args)
        (self.plan / "test-scenarios.md").unlink()
        self.hook("PreToolUse", "spawn_agent", args, deny="test-scenarios.md")
        self.hook("PreToolUse", "spawn_agent", dict(args, message="opaque"), deny="test-scenarios.md")

    def test_index_only_conflict(self):
        other = self.work / "openspec/changes/other/tasks.md"
        other.parent.mkdir(parents=True)
        other.write_text("original")
        self.call("git", "add", ".")
        self.call("git", "commit", "-qm", "base with other plan")
        self.init(base="HEAD")
        self.plan_files()
        self.spawn()
        other.write_text("staged")
        self.call("git", "add", other)
        other.write_text("original")
        self.spawn("Conflicting")

    def test_command_variants(self):
        self.plan_files()
        base = self.call("git", "rev-parse", "HEAD")
        cmd = ["uv", "run", "--quiet", str(PLUGIN / "scripts/config.py"), "init",
               "--change=add-title", "--base=" + base]
        result = self.call(*cmd)
        self.hook("PostToolUse", "Bash", {"command": "echo " + shlex.join(cmd)}, result)
        self.spawn("No session binding")
        self.hook("PostToolUse", "Bash", {"command": shlex.join(cmd)}, result)
        self.spawn()
        self.call("git", "add", ".")
        self.call("git", "commit", "-qm", "plan")
        self.call("git", "worktree", "remove", self.work, cwd=self.base)
        self.hook("PostToolUse", "Bash", {"command": "echo 'git worktree remove feature'"})
        self.assertTrue(list((self.root / "data/sessions").glob("*.json")))
        self.hook("PostToolUse", "Bash", {"command": "git -C . worktree   remove 'feature tree'"})
        self.assertFalse(list((self.root / "data/sessions").glob("*.json")))

    def test_malformed_scenario_headings(self):
        self.init()
        self.plan_files()
        for heading in ["### TS-002", "### TS-001", "### TS-002　Title",
                        "### TS-01 Short", "### TS-002   ", "## TS-002 Title"]:
            with self.subTest(heading=heading):
                (self.plan / "test-scenarios.md").write_text(SCENARIO + heading + "\nBody\n")
                self.spawn("scenario heading")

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

    def test_delivery_archive_revert_and_rearchive(self):
        self.init()
        self.plan_files()
        tasks = self.plan / "tasks.md"
        completed = self.example_plan().replace("[ ]", "[x]")
        tasks.write_text(completed)
        self.call("git", "add", ".")
        self.call("git", "commit", "-qm", "accepted plan")
        accepted = self.call("git", "rev-parse", "HEAD^{tree}")
        self.spawn(task="add_title__initial")

        spec = self.work / "openspec/specs/title/spec.md"

        def archive(attempt):
            self.call("openspec", "archive", "add-title", "--yes")
            self.assertFalse(self.plan.exists())
            self.assertEqual(spec.read_text().count("### Requirement: Title card"), 1)
            self.call("git", "add", "openspec")
            self.call("git", "commit", "-qm", "sync and archive add-title")
            self.spawn("Missing or linked change directory", task="add_title__" + attempt)

        archive("archived")
        archive_sha = self.call("git", "rev-parse", "HEAD")
        self.call("git", "revert", "--no-edit", archive_sha)
        self.assertEqual(self.call("git", "rev-parse", "HEAD^{tree}"), accepted)
        self.assertFalse(spec.exists())
        self.assertEqual(tasks.read_text(), completed)

        # Reopen the original task without rebinding the session.
        tasks.write_text(completed.replace("[x]", "[ ]", 1))
        scenarios = self.plan / "test-scenarios.md"
        scenarios.unlink()
        self.spawn("test-scenarios.md", task="add_title__missing_ts")
        self.call("git", "restore", scenarios)
        self.spawn(task="add_title__fix")
        tasks.write_text(completed)
        (self.work / "title.txt").write_text("Sunrise\n")
        self.call("git", "add", "title.txt")
        self.call("git", "commit", "-qm", "fix title")
        archive("rearchived")
        self.assertEqual(self.call("git", "status", "--porcelain"), "")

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

    def test_task_structure(self):
        self.init()
        self.plan_files()
        for tasks, error in [
            (INDEX + ITEM.split("\n", 1)[1], "heading"),
            (TASK.replace("### Task", "## 任務"), "heading"),
            (TASK.replace("1.1 Write", "1.2 Write"), "checkbox"),
            (TASK + ITEM, "Duplicate"),
            (TASK + "## 2. Output\n", "group"),
            (TASK.replace(" | 1.1 |", " | 1.1, 1.2 |") + "### Task 1.2: Empty\n", "checkbox"),
            (TASK + "  - [ ] Step 1\n  - Tests: TS-001\n", "checkbox"),
            (TASK + "1. [~] Step\n", "checkbox"),
            (TASK + "```md\n" + TASK + "```\n", "checkbox"),
            (TASK.replace("  - Tests", "- Tests"), "mapping"),
            (TASK + "  - Tests: TS-001\n", "mapping"),
            (TASK + "## Task 2: Hidden boundary\n", "heading"),
        ]:
            with self.subTest(tasks=tasks):
                (self.plan / "tasks.md").write_text(tasks)
                self.spawn(error)

    def test_slice_declarations(self):
        self.init()
        self.plan_files()
        path = self.plan / "tasks.md"
        for declaration in ["", "**Outcome:**   ", "**Exception:**", DECLARATION * 2,
                            DECLARATION + "**Exception:** UI later"]:
            with self.subTest(declaration=declaration):
                path.write_text(TASK.replace(DECLARATION, declaration))
                self.spawn("Outcome")
        path.write_text(TASK.replace(DECLARATION, "**Exception:** Verify existing output only."))
        self.spawn()

    def test_group_index(self):
        self.init()
        self.plan_files()
        path = self.plan / "tasks.md"
        row = "| 1 | Title | 1.1 |"
        for plan in [
            ITEM, TASK + INDEX, TASK.replace("## Tasks", "## Work"),
            TASK.replace(row, ""), TASK.replace(row, row + "\n" + row),
            TASK.replace(row, "| 1 | | 1.1 |"),
            TASK.replace(row, "| 2 | Title | 1.1 |"),
            TASK.replace(row, "| 1 | Title | 1.1, 1.1 |"),
            TASK.replace(row, "| 1 | Title | 1.1、1.2 |"),
            TASK + ITEM.replace("1.1", "1.2"),
            TASK.replace("## Tasks", "## Tasks\n## 1. Title"),
            "```md\n" + INDEX + "```\n" + ITEM,
        ]:
            with self.subTest(plan=plan):
                path.write_text(plan)
                self.spawn("group")
        for separator in [", ", "、"]:
            path.write_text(TASK.replace(row, f"| 1 | 標題 | 1.1{separator}1.10 |")
                            + ITEM.replace("1.1", "1.10"))
            self.spawn()

    def example_plan(self):
        reference = PLUGIN / "skills/waffle-coordinator/references/task-plan-format.md"
        plan = reference.read_text().split("```md\n")[1].split("```")[0]
        (self.plan / "test-scenarios.md").write_text(
            "### TS-001 Launch\nLaunch displays Sunrise above the sun.\n"
            "### TS-002 Preview\nPreview displays Sunset above the sun.\n"
            "### TS-003 Switch\nToggle twice to see Sunset then Sunrise.\n")
        (self.plan / "specs/title/spec.md").write_text(
            "## ADDED Requirements\n\n### Requirement: Title card\n"
            "The app SHALL display Sunrise above the sun, preview Sunset and toggle between both.\n\n"
            "#### Scenario: Launch\n- **WHEN** the app starts\n"
            "- **THEN** Sunrise appears above the sun.\n")
        return plan

    def test_new_change_from_schema_instructions(self):
        self.init()
        (self.work / "openspec").mkdir()
        (self.work / "openspec/config.yaml").write_text("schema: spec-driven\n")
        for args in [("list",), ("instructions", "create")]:
            result = json.loads(self.call("openspec", *args, "--json"))
            self.assertEqual(Path(result["root"]["path"]), self.work)

        self.call("openspec", "new", "change", "add-title")
        outputs = {"proposal": "proposal.md", "design": "design.md",
                   "specs": "specs/title/spec.md", "tasks": "tasks.md"}
        complete = set()
        while True:
            status = json.loads(self.call("openspec", "status", "--change", "add-title", "--json"))
            self.assertEqual(Path(status["changeRoot"]), self.plan)
            artifacts = status["artifacts"]
            self.assertEqual({a["id"] for a in artifacts if a["status"] == "done"}, complete)
            if len(complete) == len(artifacts):
                break
            ready = [a for a in artifacts if a["status"] == "ready"]
            self.assertTrue(ready, status)
            artifact = ready[0]
            self.assertTrue(set(artifact["requires"]) <= complete)
            name = artifact["id"]
            info = json.loads(self.call("openspec", "instructions", name,
                                        "--change", "add-title", "--json"))
            self.assertTrue(info["instruction"] and info["template"])
            path = self.plan / outputs[name]
            self.assertTrue(path.match(info["resolvedOutputPath"]))
            path.parent.mkdir(parents=True, exist_ok=True)
            if name == "tasks":
                (self.plan / "test-scenarios.md").write_text(SCENARIO)
            path.write_text(TASK if name == "tasks" else "Display Sunrise.\n")
            complete.add(name)
        self.assertEqual(complete, set(outputs))
        self.spawn()

    def test_openspec_progress(self):
        self.init()
        self.plan_files()
        path = self.plan / "tasks.md"
        plan = self.example_plan()
        path.write_text(plan)
        self.call("openspec", "validate", "add-title", "--strict")
        for done in range(4):
            path.write_text(plan.replace("[ ]", "[x]", done))
            self.spawn()
            result = json.loads(self.call("openspec", "instructions", "apply",
                                          "--change", "add-title", "--json"))
            self.assertEqual(result["progress"], dict(total=3, complete=done, remaining=3 - done))
            self.assertEqual([t["done"] for t in result["tasks"]], [done >= 1, done >= 2, done == 3])
            self.assertEqual([t["description"].split()[0] for t in result["tasks"]], ["1.1", "1.10", "2.1"])

    @unittest.skipUnless(os.environ.get("SUPERPOWERS_TASK_BRIEF"), "set SUPERPOWERS_TASK_BRIEF")
    def test_superpowers_briefs(self):
        self.init()
        self.plan_files()
        path = self.plan / "tasks.md"
        path.write_text(self.example_plan())
        self.spawn()
        for number, refs in [("1.1", "TS-001"), ("1.10", "TS-002"), ("2.1", "TS-001, TS-002, TS-003")]:
            self.call("bash", os.environ["SUPERPOWERS_TASK_BRIEF"], path, number)
            brief = (self.work / f".superpowers/sdd/tasks/task-{number}-brief.md").read_text()
            self.assertIn("Global Constraints", brief)
            self.assertIn("## Task Groups", brief)
            self.assertIn("| 2 | Switching views | 2.1 |", brief)
            self.assertEqual(re.findall(r"(?m)^### Task ([^:]+):", brief), [number])
            self.assertEqual(re.findall(r"(?m)^  - Tests: (.+)$", brief), [refs])
            self.assertEqual(brief.count("**Verification:**"), 1)
            self.assertNotRegex(brief, r"(?m)^## [0-9]+\.")
            if number == "2.1":
                self.assertIn("**Depends On:** 1.1, 1.10", brief)

    def test_invalid_scenarios(self):
        self.init()
        self.plan_files()
        for tasks, scenarios, error in [
            (TASK, "  ", "Empty file"),
            (TASK, "```md\n" + SCENARIO + "```\n", "headings"),
            (TASK, SCENARIO * 2, "duplicate"),
            (TASK, SCENARIO.replace("001", "002"), "Unknown"),
            (TASK.split("  - Tests")[0], SCENARIO, "mapping"),
            (TASK, SCENARIO + SCENARIO.replace("001", "002"), "Unmapped"),
        ]:
            with self.subTest(error=error):
                (self.plan / "tasks.md").write_text(tasks)
                (self.plan / "test-scenarios.md").write_text(scenarios)
                self.spawn(error)


if __name__ == "__main__":
    unittest.main(verbosity=2)
