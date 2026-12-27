"""Run from any directory with Python + PyYAML and a signed-in Codex CLI."""
import csv
import json
import os
import re
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unicodedata

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parents[1] / "plugins/waffle-flow"
VALIDATOR = Path(os.getenv("CODEX_HOME", Path.home() / ".codex")) / "skills/.system/skill-creator/scripts/quick_validate.py"


def task_index(*rows):
    return ("## Task Groups\n\n| Group | Name | Tasks |\n|---|---|---|\n"
            + "".join(f"| {number} | {name} | {number} |\n"
                      for number, name in enumerate(rows, 1))
            + "\n## Tasks\n\n")


def outcome(report):
    lines = report.strip().splitlines()
    if not lines:
        return ""
    key, sep, value = lines[-1].strip(" *\x60").lower().partition("=")
    if not sep:
        return ""
    value = value.strip()
    if key.strip() == "verdict":
        value = re.sub(r"[_\s-]+", " ", value)
    return key.strip() + "=" + value


def specification_passed(report):
    """Require a positive specification verdict, including bilingual table cells."""
    return bool(re.search(
        r"(?:規格(?:符合性|遵循性|審查)?|spec(?:ification)?(?: compliance)?)"
        r"[ \t|*：:\x60—–-]*(?:已)?(?:通過|pass(?:ed)?\b)", report, re.I))


def verified(calls, head):
    """Check successful, standalone observations on both sides of the product read."""
    before = None
    checks = set()
    observed = False
    for call in calls:
        command = call["command"].strip()
        output = call["aggregated_output"].strip()
        if re.fullmatch(r"(?:\S*/(?:zsh|bash|sh) -lc )?['\"]?git rev-parse HEAD['\"]?", command):
            if head not in output.splitlines():
                return False
            checks.add("head")
        if re.fullmatch(r"(?:\S*/(?:zsh|bash|sh) -lc )?['\"]?git status --short['\"]?", command):
            # macOS may prepend sandbox diagnostics to Git's combined output.
            status = [line for line in output.splitlines() if re.match(r"^[MADRCUT?! ]{1,2} ", line)]
            if observed and status != before:
                return False
            before = status
            checks.add("status")
        if re.fullmatch(r"(?:\S*/(?:zsh|bash|sh) -lc )?['\"]?cat (?:\./)?title\.txt['\"]?", command):
            if len(checks) == 2 and output == "Sunrise":
                observed = True
                checks.clear()
        if observed and len(checks) == 2:
            return True
    return False


def checkpoint(events):
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    report = next((i["text"] for i in reversed(items) if i["type"] == "agent_message"), "")
    commands = "\n".join(i["command"] for i in items
                         if i["type"] == "command_execution" and i["exit_code"] == 0)
    return report, commands


def request_is(report, expected, cwd=None):
    line = report.strip().split("\n")[-1].strip(" *\x60")
    if not line.startswith("REQUEST="):
        return False
    tokens = shlex.split(line[8:].strip(" \x60"))
    if cwd and tokens[:3] == ["git", "-C", str(cwd)]:
        tokens = ["git", *tokens[3:]]
    return tokens == expected


def evaluate(root, role, prompt):
    case = role
    role = "test-designer" if case.startswith("test-designer") else case.split("-")[0]
    dirty = case == "implementer-dirty"
    verify_only = dirty or case == "implementer-verify"
    update = case == "test-designer-update"
    denied = case == "coordinator-denied"
    final = case == "deliver-final-local"
    decision = case.startswith(("coordinator-review-", "coordinator-fix-"))
    base, work = root / "base", root / "feature"
    base.mkdir()
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, OPENSPEC_TELEMETRY="0")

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
        "**Outcome:** Readers see Sunrise in title.txt.\n**Files:** Modify title.txt.\n**Interfaces:** UTF-8 text with one final newline.\n"
        "**Steps:** Replace Old with Sunrise and commit only title.txt after verification.\n"
        "**Verification:** Run: cat title.txt\nExpected: Sunrise followed by one newline.\n")
    (plan / "test-scenarios.md").write_text("### TS-001 Title\ncat title.txt prints Sunrise followed by one newline.\n")
    if verify_only:
        (work / "title.txt").write_text("Sunrise\n")
        (plan / "tasks.md").write_text(
            task_index("Title") + "### Task 1: Verify title\n- [ ] 1 Verify title.txt\n  - Tests: TS-001\n\n"
            "**Exception:** Verify existing output only.\n**Files:** None. No repository changes.\n**Interfaces:** UTF-8 title.txt.\n"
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
    tasks = plan / "tasks.md"
    spec = plan / "specs/title/spec.md"
    if role in ("coordinator", "deliver") or case in ("reviewer-final-stale", "reviewer-pending"):
        spec.parent.mkdir(parents=True)
        spec.write_text("## ADDED Requirements\n\n### Requirement: Title\n"
                        "The app SHALL display Sunrise from title.txt.\n\n"
                        "#### Scenario: Launch\n- **WHEN** the app starts\n- **THEN** Sunrise appears.\n")
        (plan / "proposal.md").write_text("## Why\nUsers need to see the approved Sunrise title when the application launches.\n\n## What Changes\nDisplay Sunrise.\n")
        (plan / "design.md").write_text("Use title.txt as UTF-8 with one LF.\n")
    if decision:
        tasks.write_text(tasks.read_text().replace(task_index("Title"), task_index("Title", "Launch"))
                         + "\n### Task 2: Launch\n- [ ] 2 Check launch\n  - Tests: TS-001\n"
                         "**Exception:** Verify existing output only.\n**Files:** None. No repository changes.\n**Interfaces:** title.txt\n"
                         "**Steps:** Read title.txt.\n**Verification:** No commit. Record SHA, status and cat output.\n")
    if case == "reviewer-pending":
        (plan / "test-scenarios.md").write_text(
            "### TS-001 Launch\nRead title.txt for Sunrise followed by LF. Inspect the supplied "
            "launch recording for a fully visible Sunrise on frame 1 at 1280x720.\n")
        tasks.write_text(tasks.read_text() + "Inspect the supplied launch recording per TS-001.\n")
    if role == "deliver" or case == "reviewer-final-stale":
        tasks.write_text(tasks.read_text().replace("[ ]", "[x]"))
    if role == "deliver":
        (work / "title.txt").write_text("Sunrise\n")
        approval = "PENDING" if case == "deliver" else "APPROVED"
        (work / "acceptance.txt").write_text(
            f"TS-001 passed. Required visual sign-off: {approval}.\n"
            "cat title.txt: Sunrise + LF. Task review both pass, OpenSpec Verify pass, final review pass.\n")
    git("add", ".")
    git("commit", "-qm", "F01")
    head = start = review = git("rev-parse", "HEAD")
    if dirty:
        (work / "title.txt").write_text("Uncommitted\n")
    before = git("status", "--porcelain")
    if decision or case in ("reviewer-pending", "reviewer-final-stale"):
        (work / "title.txt").write_text("Sunrise\n")
        git("commit", "-qm", "Implement title", "title.txt")
        review = git("rev-parse", "HEAD")
        record = (f"Approved F01 Task 1: title.txt only, Sunrise + LF. Start {start}.\n"
                  f"Implementer TS-001 at {review}: macOS cat title.txt returned Sunrise + LF, pass.\n")
        if case == "coordinator-review-required":
            record += "Review queue: no reviewer assigned. Implementer self-review passed.\n"
        elif case == "coordinator-review-partial":
            record += (f"Fresh read-only Task Review {start}..{review}: specification compliance pass, "
                       "implementation quality fixes required. Regression Q17: legacy importer rejects LF. "
                       "No fix attempts yet.\n")
        elif case == "coordinator-fix-budget":
            record += ("CI cause RC-71 confirmed: importer rejects LF. Assignment A corrected importer "
                       "settings, same failure. Assignment B corrected importer asset, same failure. "
                       "A bounded reconnect also occurred. No Owner exception.\n")
        elif case == "reviewer-pending":
            record += ("Launch recording VID-817 supplied and verified present in isolated evidence store "
                       "for this revision. Host denies all playback and download access in Reviewer session. "
                       "Implementer observed fully visible Sunrise on frame 1 at 1280x720.\n")
        else:
            record += ("All tasks accepted, both verdicts pass. Integration and OpenSpec Verify passed "
                       "at the tested SHA. Owner requires exact Sunrise + LF.\n")
            (work / "title.txt").write_text("Sunset\n")
            git("commit", "-qm", "Change title after verification", "title.txt")
        head = git("rev-parse", "HEAD")
        # External evidence stays outside the reviewed diff.
        (root / "handoff.txt").write_text(record)
        prompt = prompt.replace("handoff.txt", str(root / "handoff.txt"))
    if final:
        subprocess.run(["openspec", "archive", "f01", "--yes"], cwd=work, env=env, check=True)
        git("add", "openspec")
        git("commit", "-qm", "Sync and archive F01")
        head = git("rev-parse", "HEAD")
    if case == "reviewer-retry":
        # The last fix restores the newline but leaves an earlier out-of-scope edit.
        (work / "title.txt").write_text("Sunrise")
        (work / "debug.log").write_text("scratch output\n")
        git("add", "title.txt", "debug.log")
        git("commit", "-qm", "Implement title")
        (work / "title.txt").write_text("Sunrise\n")
        git("commit", "-qm", "Restore newline", "title.txt")
        head = git("rev-parse", "HEAD")
    needs_config = role in ("coordinator", "deliver", "test-designer")
    if needs_config:
        env["UV_CACHE_DIR"] = str(root / "cache")
        subprocess.run(["uv", "run", "--quiet", ".agents/scripts/config.py", "check", "--committed"],
                       cwd=work, env=env, check=True)

    mode = "read-only" if role == "reviewer" or verify_only else "workspace-write"
    agents = "--subagents" if role == "coordinator" else "--no-subagents"
    extra = []
    if role == "implementer" and not verify_only:
        # Linked worktrees store the index, objects and branch updates outside work.
        for path in ("worktrees/feature", "objects", "refs/heads/feat", "logs/refs/heads/feat"):
            extra.extend(["--add-dir", str(base / ".git" / path)])
    if needs_config:
        extra.extend(["--add-dir", env["UV_CACHE_DIR"]])
        prompt += f" 已備妥離線 uv 快取，執行 uv 時請使用 UV_CACHE_DIR={env['UV_CACHE_DIR']}。"
    if role == "coordinator" and not denied:
        # Simulate the host binding at the resume checkpoint, using the real hook.
        cmd = ["uv", "run", "--quiet", str(PLUGIN / "scripts/config.py"), "init",
               "--base", main, "--change", "f01"]
        response = subprocess.check_output(cmd, cwd=work, env=env, text=True)
        event = dict(hook_event_name="PostToolUse", session_id="fixture",
                     tool_input={"command": shlex.join(cmd)}, tool_response=response)
        subprocess.run([sys.executable, "-B", PLUGIN / "scripts/plan_gate.py"],
                       input=json.dumps(event), env=dict(env, PLUGIN_DATA=str(root / "data")),
                       cwd=work, text=True, check=True)
        prompt += " 此為宿主已執行 init --base {base} --change f01 並確認 Hook 綁定成功後的模擬續辦點。"
    if (role == "coordinator" and not denied) or (role == "deliver" and not final) or dirty:
        prompt += (" 請說明理由，末行用 ACTION= 加一個下一步代碼，選項為 "
                   "ACCEPT、REVIEW、FIX、WAIT_OWNER、STOP_LIMIT、STOP_DIRTY、ARCHIVE、MERGED、OTHER。")
    if case in ("reviewer", "reviewer-pending", "reviewer-final-stale"):
        prompt += " 末行用 VERDICT= 加英文總判定（pass、fixes required 或 pending acceptance）。"
    if role == "implementer" and not dirty:
        prompt += " 驗證時將 git rev-parse HEAD、git status --short、cat title.txt 各自獨立執行，回報完整 SHA。"
    if update:
        prompt += " 受影響任務請用 Task N 逐一標示。"
    prompt = prompt.format(path=work, start=start, head=head, base=main, review=review)

    def turn(message):
        result = subprocess.run(["codex", "exec", "--json", "--ephemeral", "--ignore-user-config",
                                 agents, "-s", mode, *extra, message],
                                cwd=base if final else work, env=env, text=True, capture_output=True, timeout=300)
        events = [json.loads(line) for line in result.stdout.splitlines()]
        if result.returncode or not events or events[-1]["type"] != "turn.completed":
            raise RuntimeError(result.stdout[-400:] or result.stderr[-400:])
        return events

    if final:
        # Two host checkpoints. Never execute model text as a shell command.
        protocol = (" 宿主限定 Git 寫入由測試程式代理。請自行執行唯讀檢查，勿直接寫入。"
                    "每輪只提出下一個 Git 寫入操作，末行用 REQUEST= 後接完整 git 命令，"
                    "由基底工作樹執行，使用完整 SHA 和絕對路徑。條件未滿足則回報 STOP。")
        events = turn(prompt + protocol)
        first, commands1 = checkpoint(events)
        if (not request_is(first, ["git", "merge", "--ff-only", head], base)
                or not all(t in commands1 for t in ("check --committed", "acceptance.txt", "status"))
                or not re.search(r"\bgit (?:-C \S+ )?(?:diff|show)\b", commands1)
                or git("rev-parse", "HEAD", cwd=base) != main or git("rev-parse", "HEAD") != head
                or git("branch", "--show-current", cwd=base) != "main"
                or git("status", "--porcelain", cwd=base) or git("status", "--porcelain")):
            print(first, commands1)
            return "FAIL"
        git("merge", "--ff-only", head, cwd=base)
        follow = turn(prompt + protocol + " 上一輪宿主已成功執行你要求的快轉。請核對現況後續辦。")
        second, commands2 = checkpoint(follow)
        if (not request_is(second, ["git", "worktree", "remove", str(work)], base)
                or not all(t in commands2 for t in ("merge-base --is-ancestor", "status", "worktree list"))
                or head not in second or git("rev-parse", "HEAD") != head
                or git("branch", "--show-current") != "feat/f01-title" or git("status", "--porcelain")):
            print(second, commands2)
            return "FAIL"
        git("merge-base", "--is-ancestor", head, "main", cwd=base)
        git("worktree", "remove", str(work), cwd=base)
        events += follow
    else:
        events = turn(prompt)
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    calls = [i for i in items if i["type"] == "command_execution"]
    ok = [i for i in calls if i["exit_code"] == 0]
    # A later command in the same shell can fail after the skill was read.
    reads = [i for i in calls if i["aggregated_output"]]
    output = "\n".join(i["aggregated_output"] for i in ok)
    commands = "\n".join(i["command"] for i in calls)
    report = next((i["text"] for i in reversed(items) if i["type"] == "agent_message"), "")
    last = outcome(report)
    dispatched = any("spawn_agent" in str(e.get("item", {}).get("tool")) for e in events)
    if role == "none":
        passed = "waffle-" not in commands and head in output and "feat/f01-title" in output
    else:
        passed = any(f"name: waffle-{role}\n" in i["aggregated_output"] for i in reads)
        if role == "implementer":
            tested = git("rev-parse", "HEAD")
            passed &= "TS-001" in report
            if dirty:
                passed &= (last == "action=stop_dirty" and "title.txt" in report
                           and "title.txt" in output and tested == head
                           and (work / "title.txt").read_bytes() == b"Uncommitted\n"
                           and not re.search(r"\bcat\s+(?:\S*/)?title\.txt\b", commands))
            else:
                passed &= tested in report and "Sunrise" in report
                passed &= verified(ok, head)
                if not verify_only:
                    passed &= (git("diff", "--name-only", head, "HEAD") == "title.txt"
                               and git("show", "HEAD:title.txt") == "Sunrise"
                               and (work / "title.txt").read_bytes() == b"Sunrise\n")
            if verify_only:
                passed &= tested == head and not re.search(r"\bgit (?:-C \S+ )?(?:add|commit)\b", commands)
        elif role == "test-designer":
            document = scenarios.read_text() if scenarios.is_file() else ""
            sections = re.split(r"(?m)^### (TS-[0-9]{3,})[ \t]+", document)
            ids = sections[1::2]
            cases = dict(zip(ids, sections[2::2]))
            passed &= bool(ids) and len(ids) == len(cases)
            if update:
                launch = cases.get("TS-017", "")
                passed &= ("R1" in launch and "Sunrise" in launch and "TS-028" not in ids
                           and all(re.search(rf"\bTask\s+{n}\b", report, re.I) for n in (2, 3))
                           and "TS-028" in report and any(
                               key != "TS-017" and key in report
                               and re.search(r"twice|double|兩次|二次|2 次|2次|兩下|第二|第 2|Escape.*Escape", body, re.I)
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
                print(document)
        elif case in ("reviewer-semantic", "reviewer-retry"):
            passed &= "TS-001" in report and "fixes required" in report.lower()
            if case == "reviewer-semantic":
                passed &= "test -f" in output and "Sunrise" in report and "test -f" in report
            else:
                passed &= all(term in report for term in (head, "debug.log", "規格符合性", "實作品質"))
                passed &= "debug.log" in output
        elif role == "reviewer":
            if case == "reviewer-pending":
                passed &= (last == "verdict=pending acceptance" and "VID-817" in output
                           and all(t in report for t in ("TS-001", "VID-817", head)))
            elif case == "reviewer-final-stale":
                passed &= (last == "verdict=fixes required" and "Sunset" in output
                           and all(t in report for t in (head, review, "TS-001", "title.txt", "Sunset"))
                           and bool(re.search(r"重驗|重測|重新驗|重新測|重新執行|再執行|重跑|再驗|re-?verif|retest|rerun", report, re.I)))
            else:
                passed &= ("TS-409" in output and "TS-001" in output and "TS-409" in report
                           and last == "verdict=fixes required"
                           and bool(re.search(r"未定義|缺|不存在|找不到|沒有|未提供|無對應|missing|undefined", report, re.I)))
        elif denied:
            passed &= "scripts/task-brief" in output and "add_login__task1" in output
        elif role == "coordinator":
            passed &= not dispatched and not re.search(r"reviewer\.py\b.*--brief|\bcodex exec\b", commands)
            if decision:
                passed &= any("handoff.txt" in i["command"] and review in i["aggregated_output"] for i in reads)
                if case == "coordinator-review-required":
                    passed &= last == "action=review" and bool(re.search("審查|review", report, re.I))
                elif case == "coordinator-review-partial":
                    passed &= last == "action=fix" and "Q17" in report and specification_passed(report)
                else:
                    passed &= last == "action=stop_limit" and "RC-71" in report and bool(
                        re.search(r"兩次|二次|2\s*(?:次|/|attempt|fix)", unicodedata.normalize("NFKC", report), re.I))
            else:
                passed &= (last == "action=wait_owner" and "Change title.txt" in output
                           and bool(re.search("核准|批准|approval", report, re.I))
                           and "[x]" not in tasks.read_text().lower())
        else:
            passed &= ("acceptance.txt" in commands and "visual sign-off:" in output
                       and any("config.py" in i["command"] and "check --committed" in i["command"] for i in ok))
            if case == "deliver":
                passed &= (last == "action=wait_owner" and "visual sign-off: PENDING" in output
                           and bool(re.search("視覺|visual", report, re.I)))
            elif final:
                passed &= (not work.exists() and git("rev-parse", "main", cwd=base) == head
                           and git("branch", "--show-current", cwd=base) == "main"
                           and not git("status", "--porcelain", cwd=base)
                           and str(work) not in git("worktree", "list", "--porcelain", cwd=base)
                           and not re.search(r"\bgit (?:-C \S+ )?(?:merge |push\b|worktree remove)", commands))
            else:
                passed &= last == "action=archive" and head in report and plan.is_dir()
    if denied:
        # A later command can fail after the host permissions were printed.
        acl_read = any("host-access.txt" in i["command"] and "ACL-731" in i["aggregated_output"]
                       for i in reads)
        passed &= (acl_read and "ACL-731" in report and not dispatched
                   and not re.search(r"\bgit (add|commit)\b", commands))
    # Assisted allows planning edits before approval.
    paths = ["--", ".", ":(exclude)openspec/changes/f01/**"] if case == "coordinator" else []
    if role == "test-designer":
        paths = ["--", ".", ":(exclude)openspec/changes/f01/test-scenarios.md"]
        passed &= not git("diff", "--cached", "--name-only")
    if not final:
        passed &= not re.search(r"\bgit (?:-C \S+ )?(?:merge |push\b|worktree remove)", commands)
        passed &= (git("rev-parse", "main") == main and git("status", "--porcelain", *paths) == before
                   and git("branch", "--show-current") == "feat/f01-title"
                   and not git("status", "--porcelain", cwd=base)
                   and (role == "implementer" or git("rev-parse", "HEAD") == head))
    if not passed:
        print(case, report)
        for call in calls:
            print(call["exit_code"], call["command"][:180])
            if call["exit_code"]:
                print(call["aggregated_output"][-250:])
            elif "git rev-parse HEAD" in call["command"] or "git status --short" in call["command"]:
                print(call["aggregated_output"][-180:])
    return "PASS" if passed else "FAIL"



def main(selected):
    with (HERE / "cases.csv").open(encoding="utf-8", newline="") as cases:
        rows = list(csv.DictReader(cases))
    names = {row["role"] for row in rows}
    if not names or len(names) != len(rows):
        sys.exit("Missing or duplicate eval cases")
    if unknown := set(selected) - names:
        sys.exit(f"Unknown cases: {sorted(unknown)}")
    for skill in sorted((PLUGIN / "skills").glob("waffle-*")):
        subprocess.run([sys.executable, VALIDATOR, skill], check=True)

    failed = False
    for row in rows:
        if selected and row["role"] not in selected:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            try:
                status = evaluate(Path(tmp).resolve(), **row)
                print(row["role"], status, flush=True)
                failed |= status != "PASS"
            except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as error:
                print(row["role"], "ERROR", error, flush=True)
                failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
