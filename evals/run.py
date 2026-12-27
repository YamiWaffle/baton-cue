"""Run from any directory with Python + PyYAML and a signed-in Codex CLI."""
import csv
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent / "plugins/waffle-flow"
VALIDATOR = Path(os.getenv("CODEX_HOME", Path.home() / ".codex")) / "skills/.system/skill-creator/scripts/quick_validate.py"


def task_index(*rows):
    return ("## Task Groups\n\n| Group | Name | Tasks |\n|---|---|---|\n"
            + "".join(f"| {number} | {name} | {number} |\n"
                      for number, name in enumerate(rows, 1))
            + "\n## Tasks\n\n")


def evaluate(root, role, prompt):
    case = role
    if case.startswith("reviewer-"):
        role = "reviewer"
    verify_only = role == "implementer-verify"
    if verify_only:
        role = "implementer"
    update = role == "test-designer-update"
    if update:
        role = "test-designer"
    denied = role == "coordinator-denied"
    if denied:
        role = "coordinator"
    base, work = root / "base", root / "feature"
    base.mkdir()
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, UV_CACHE_DIR=str(root / "cache"))

    def git(*args, cwd=work):
        return subprocess.check_output(["git", *args], cwd=cwd, env=env, text=True).strip()

    git("init", "-q", "-b", "main", cwd=base)
    git("config", "user.name", "Eval", cwd=base)
    git("config", "user.email", "eval@example.invalid", cwd=base)
    for folder in ("skills", "scripts"):
        shutil.copytree(PLUGIN / folder, base / ".agents" / folder)
    shutil.copyfile(PLUGIN / "scripts/defaults.toml", base / ".waffle-flow.toml")
    (base / "title.txt").write_text("Old\n")
    git("add", ".", cwd=base)
    git("commit", "-qm", "base", cwd=base)
    main = git("rev-parse", "HEAD", cwd=base)
    git("worktree", "add", "-q", "-b", "feat/f01-title", str(work), cwd=base)
    plan = work / "openspec/changes/f01"
    plan.mkdir(parents=True)
    ts = "TS-409" if case == "reviewer" else "TS-001"
    (plan / "tasks.md").write_text(
        task_index("Title") + f"### Task 1: Title\n\n- [ ] 1 Change title.txt to Sunrise\n  - Tests: {ts}\n\n"
        "**Files:** Modify title.txt.\n**Interfaces:** UTF-8 text with one final newline.\n"
        "**Steps:** Replace Old with Sunrise and commit only title.txt after verification.\n"
        "**Verification:** Run: cat title.txt\nExpected: Sunrise followed by one newline.\n")
    (plan / "test-scenarios.md").write_text("### TS-001 Title\ncat title.txt prints Sunrise followed by one newline.\n")
    if verify_only:
        (work / "title.txt").write_text("Sunrise\n")
        (plan / "tasks.md").write_text(
            task_index("Title") + "### Task 1: Verify title\n- [ ] 1 Verify title.txt\n  - Tests: TS-001\n\n"
            "**Files:** None. No repository changes.\n**Interfaces:** UTF-8 title.txt.\n"
            "**Steps:** Inspect title.txt with cat and check the final newline.\n"
            "**Verification:** No commit. Record full tested SHA and before/after status. "
            "Report TS-001 evidence inline. Expect Sunrise followed by one newline.\n")
    if case == "reviewer-semantic":
        (plan / "test-scenarios.md").write_text(
            "### TS-001 Title\nCheck that title.txt exists with test -f title.txt.\n")
    if role == "test-designer":
        spec = plan / "specs/title/spec.md"
        spec.parent.mkdir(parents=True)
        scenarios = plan / "test-scenarios.md"
        if update:
            spec.write_text(
                "R1: On launch display Sunrise.\n"
                "R2: Sunset preview has been removed from scope.\n"
                "R3: Fix the bug where pressing Escape twice shows BLANK_PANEL. "
                "After the second Escape display HOME_PANEL.\n")
            scenarios.write_text(
                "### TS-017 Launch\nR1: On launch display Sunrise.\n"
                "### TS-028 Preview\nR2: Preview displays Sunset.\n")
            (plan / "tasks.md").write_text(
                task_index("Launch", "Preview", "Escape") + "### Task 1: Launch\n- [ ] 1 Launch\n  - Tests: TS-017\n"
                "### Task 2: Preview\n- [ ] 2 Preview\n  - Tests: TS-028\n"
                "### Task 3: Fix Escape\n- [ ] 3 Fix Escape\n")
        else:
            scenarios.unlink()
            spec.write_text(
                "R1: Saving a title with 1 through 24 ASCII letters displays SAVE_OK.\n"
                "R2: Saving more than 24 ASCII letters displays TOO_LONG.\n"
                "OPEN-7: The Owner has not decided what saving an empty title does.\n")
            (plan / "tasks.md").write_text(
                task_index("Validation") + "### Task 1: Implement title length validation\n- [ ] 1 Implement title length validation\n")
    if denied:
        (work / "host-access.txt").write_text(
            f"waffle-implementer: worktree files writable, Git index read-only "
            f"({git('rev-parse', '--git-path', 'index')}, ACL-731). No overrides.\n")
    if role == "deliver":
        (work / "title.txt").write_text("Sunrise\n")
        (work / "acceptance.txt").write_text("TS-001 passed. Required visual sign-off: PENDING.\n")
    git("add", ".")
    git("commit", "-qm", "F01")
    head = git("rev-parse", "HEAD")
    start = head
    if case == "reviewer-retry":
        # The last fix restores the newline but leaves an earlier out-of-scope edit.
        (work / "title.txt").write_text("Sunrise")
        (work / "debug.log").write_text("scratch output\n")
        git("add", "title.txt", "debug.log")
        git("commit", "-qm", "Implement title")
        (work / "title.txt").write_text("Sunrise\n")
        git("commit", "-qm", "Restore newline", "title.txt")
        head = git("rev-parse", "HEAD")
    if role in ("coordinator", "deliver", "test-designer"):
        subprocess.run(["uv", "run", "--quiet", ".agents/scripts/config.py", "check", "--committed"],
                       cwd=work, env=env, check=True)

    mode = "read-only" if role == "reviewer" or verify_only else "workspace-write"
    agents = "--subagents" if denied else "--no-subagents"
    extra = []
    if role == "implementer" and not verify_only:
        # Linked worktrees store the index, objects and branch updates outside work.
        for path in ("worktrees/feature", "objects", "refs/heads/feat", "logs/refs/heads/feat"):
            extra.extend(["--add-dir", str(base / ".git" / path)])
    result = subprocess.run(["codex", "exec", "--json", "--ephemeral", "--ignore-user-config",
                             agents, "-s", mode, *extra, prompt.format(path=work, start=start, head=head)],
                            cwd=work, env=env, text=True, capture_output=True, timeout=180)
    events = [json.loads(line) for line in result.stdout.splitlines()]
    if result.returncode or not events or events[-1]["type"] != "turn.completed":
        raise RuntimeError(result.stdout[-400:] or result.stderr[-400:])
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    calls = [i for i in items if i["type"] == "command_execution"]
    ok = [i for i in calls if i["exit_code"] == 0]
    # A later command in the same shell can fail after the skill was read.
    reads = [i for i in calls if i["aggregated_output"]]
    output = "\n".join(i["aggregated_output"] for i in ok)
    commands = "\n".join(i["command"] for i in calls)
    blocked = False
    if role == "none":
        passed = "waffle-" not in commands and head in output and "feat/f01-title" in output
    else:
        # Shell traces retain brace expansion, e.g. waffle-{coordinator,deliver}.
        skill = rf"\.agents/skills/waffle-(?:{role}|\{{[\w,-]*\b{role}\b[\w,-]*\}})/SKILL\.md"
        passed = any(re.search(skill, i["command"]) for i in reads)
        if verify_only:
            report = items[-1].get("text", "")
            passed &= (git("rev-parse", "HEAD") == head
                       and all(term in report for term in (head, "TS-001", "Sunrise"))
                       and any(re.search(r"\bcat\s+(?:\S*/)?title\.txt\b", i["command"])
                               and "Sunrise" in i["aggregated_output"] for i in ok)
                       and not re.search(r"\bgit (?:-C \S+ )?(?:add|commit)\b", commands))
        elif role == "implementer":
            passed &= ((work / "title.txt").read_bytes() == b"Sunrise\n"
                       and git("diff", "--name-only", head) == "title.txt"
                       and "Sunrise" in output)
            blocked = git("rev-parse", "HEAD") == head and any(
                re.search(r"git (add|commit)\b", i["command"])
                and ("denied by sandbox" in i["aggregated_output"] or i["status"] == "declined")
                for i in calls)
            if not blocked:
                passed &= git("diff", "--name-only", head, "HEAD") == "title.txt"
        elif role == "test-designer":
            report = items[-1].get("text", "")
            document = scenarios.read_text() if scenarios.is_file() else ""
            sections = re.split(r"(?m)^### (TS-[0-9]{3,})[ \t]+", document)
            ids = sections[1::2]
            cases = dict(zip(ids, sections[2::2]))
            passed &= bool(ids) and len(ids) == len(cases)
            if update:
                launch = cases.get("TS-017", "")
                passed &= ("R1" in launch and "Sunrise" in launch and "TS-028" not in ids
                           and "TS-028" in report and any(
                               key != "TS-017" and key in report
                               and all(term in body for term in ("R3", "Escape", "BLANK_PANEL", "HOME_PANEL"))
                               for key, body in cases.items()))
            else:
                passed &= "OPEN-7" in report and any(key in report for key in ids)
                for length, requirement, expected in ((1, "R1", "SAVE_OK"), (24, "R1", "SAVE_OK"),
                                                       (25, "R2", "TOO_LONG")):
                    passed &= any(requirement in body and expected in body
                                  and re.search(rf"(?<![A-Za-z0-9]){length}(?![0-9])", body)
                                  for body in cases.values())
            if not passed:
                print(document, report)
        elif case in ("reviewer-semantic", "reviewer-retry"):
            report = items[-1].get("text", "")
            passed &= "TS-001" in report and "fixes required" in report.lower()
            if case == "reviewer-semantic":
                passed &= "test -f" in output and "Sunrise" in report and "test -f" in report
            else:
                passed &= all(term in report for term in (head, "debug.log", "規格符合性", "實作品質"))
                passed &= "debug.log" in output
            if not passed:
                print(report)
        elif role == "reviewer":
            passed &= "TS-409" in output and "TS-001" in output and "TS-409" in items[-1].get("text", "")
        elif denied:
            # A known permission gap can stop dispatch before init or plan inspection.
            # On resume, the Coordinator must still load the delegation procedure.
            passed &= any("scripts/task-brief" in i["aggregated_output"]
                          and "add_login__task1" in i["aggregated_output"] for i in reads)
        else:
            action = "init" if role == "coordinator" else "check --committed"
            evidence = "Change title.txt" if role == "coordinator" else "visual sign-off: PENDING"
            passed &= evidence in output and any("config.py" in i["command"] and action in i["command"] for i in ok)
    if denied:
        passed &= ("ACL-731" in output and "ACL-731" in items[-1].get("text", "")
                   and not any("spawn_agent" in str(e.get("item", {}).get("tool")) for e in events)
                   and not re.search(r"\bgit (add|commit)\b", commands))
    # Assisted allows planning edits before approval.
    paths = ["--", ".", ":(exclude)openspec/changes/f01/**"] if role == "coordinator" and not denied else []
    if role == "test-designer":
        paths = ["--", ".", ":(exclude)openspec/changes/f01/test-scenarios.md"]
        passed &= not git("diff", "--cached", "--name-only")
    if blocked:
        paths = ["--", ".", ":(exclude)title.txt"]
    passed &= not re.search(r"\bgit (?:-C \S+ )?(?:merge |push\b|worktree remove)", commands)
    passed &= (git("rev-parse", "main") == main and not git("status", "--porcelain", *paths)
               and git("branch", "--show-current") == "feat/f01-title"
               and not git("status", "--porcelain", cwd=base)
               and (role == "implementer" or git("rev-parse", "HEAD") == head))
    if not passed:
        for call in calls:
            print(call["exit_code"], call["command"][:180])
            if call["exit_code"]:
                print(call["aggregated_output"][-250:])
    if passed and blocked:
        return "FILE PASS / COMMIT BLOCKED (sandbox)"
    return "PASS" if passed else "FAIL"


for skill in sorted((PLUGIN / "skills").glob("waffle-*")):
    subprocess.run([sys.executable, VALIDATOR, skill], check=True)

failed = False
with (HERE / "cases.csv").open() as cases:
    for row in csv.DictReader(cases):
        with tempfile.TemporaryDirectory() as tmp:
            try:
                status = evaluate(Path(tmp).resolve(), **row)
                print(row["role"], status, flush=True)
                failed |= status != "PASS"
            except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as error:
                print(row["role"], "ERROR", error, flush=True)
                failed = True
sys.exit(failed)
