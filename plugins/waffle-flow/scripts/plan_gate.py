"""Bind a Codex session on init and validate its live plan before implementation."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def run(root, *args):
    result = subprocess.run(args, cwd=root, capture_output=True, text=True, timeout=20)
    require(not result.returncode, result.stderr.strip() or f"{args[0]} failed")
    return result.stdout.rstrip("\n")


def check_tree(state):
    root = Path(state["worktree"])
    require(root.is_absolute() and root.resolve() == root and
            Path(run(root, "git", "rev-parse", "--show-toplevel")).resolve() == root,
            "Worktree moved or missing")
    require(state["branch"] == run(root, "git", "symbolic-ref", "--short", "HEAD"),
            "Feature branch changed")
    require(re.fullmatch(r"[a-f0-9]{40,64}", state["base"]), "Invalid base")
    run(root, "git", "merge-base", "--is-ancestor", state["base"], "HEAD")
    return root


def changes(root, base):
    prefix = "openspec/changes"
    diff = ("git", "diff", "--no-renames", "--name-only", "-z")
    staged = run(root, *diff, "--cached", base, "--", prefix)
    unstaged = run(root, *diff, "--", prefix)
    new = run(root, "git", "ls-files", "-z", "--others", "--exclude-standard", "--", prefix)
    return {parts[2] for path in (staged + unstaged + new).split("\0")
            if len(parts := path.split("/")) >= 4 and parts[2] != "archive"}


def content(path):
    require(path.resolve() == path and path.is_file(), f"Missing or linked file: {path}")
    text = path.read_text(encoding="utf-8")
    require(text.strip(), f"Empty file: {path}")
    return text


def read_group_index(lines):
    require(lines.count("## Task Groups") == lines.count("## Tasks") == 1,
            "Expected one group index (## Task Groups) followed by ## Tasks")
    start = lines.index("## Task Groups")
    end = lines.index("## Tasks")
    table = lines[start + 1:end]
    require(len(table) >= 3, "Missing group table or rows")
    require(not any(re.match(r"^\s*##\s+[0-9]+\.", line) for line in lines),
            "Move numbered group headings into the group index")

    def cells(row):
        parts = row.split("|")
        require(len(parts) == 5 and not parts[0] and not parts[-1],
                "Expected group table row | Group | Name | Tasks |")
        return [part.strip() for part in parts[1:4]]

    require(all(cells(table[0])) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells(table[1])),
            "Invalid group table header")
    groups, indexed = set(), set()
    for row in table[2:]:
        group, name, numbers = cells(row)
        require(re.fullmatch(r"[0-9]+", group) and name and group not in groups,
                f"Invalid or duplicate group row: {row}")
        groups.add(group)
        for number in re.split(r"\s*[,、，]\s*", numbers):
            require(re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", number) and number.split(".")[0] == group,
                    f"Invalid task {number} in group {group}")
            require(number not in indexed, f"Duplicate Task {number} in group index")
            indexed.add(number)
    return indexed, end


def check_mapping(tasks, scenarios):
    # OpenSpec counts checkbox lines even in fenced examples. Superpowers
    # ignores fenced headings, so every tracked line must also be visible.
    checkbox = r"^\s*(?:[-*+]|[0-9]{1,9}[.)])\s*\[\s*[^\]\s]?\s*\](?![([])"
    fences = r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[ \t]*$|\Z)"
    visible = re.sub(fences, "", tasks)
    require(len(re.findall(checkbox, tasks, re.M)) == len(re.findall(checkbox, visible, re.M)),
            "Remove checkbox examples from fenced blocks")
    scenarios = re.sub(fences, "", scenarios)
    heading = r"### (TS-[0-9]{3,})[ \t]+\S[^\n]*"
    for line in scenarios.splitlines():
        if re.match(r"^\s*#+\s*TS-", line, re.I):
            require(re.fullmatch(heading, line), f"Invalid scenario heading: {line}")
    sections = re.split(r"(?m)^" + heading + "$", scenarios)
    ids = sections[1::2]
    require(ids and len(ids) == len(set(ids)), "Missing or duplicate TS headings")
    require(all(body.strip() for body in sections[2::2]), "Empty scenario")
    used = set()
    seen = set()
    content_lines = [line.rstrip() for line in visible.splitlines() if line.strip()]
    indexed, end = read_group_index(content_lines)
    lines = iter(content_lines[end + 1:])
    for line in content_lines[:end]:
        require(not re.match(checkbox, line) and not re.match(r"^\s*#+\s+Task\s+\S*\d|^\s*- Tests:", line),
                "Task headings, checkboxes and mappings must follow the group index and ## Tasks")
    for line in lines:
        if re.match(r"^ *#+\s+Task(?:\s|$)", line):
            heading = re.fullmatch(r"### Task ([0-9]+(?:\.[0-9]+)*):\s+\S.*", line)
            require(heading, "Expected heading ### Task N: Title")
            number = heading[1]
            require(number not in seen, f"Duplicate Task {number}")
            require(number in indexed, f"Task {number} missing from group index")
            seen.add(number)

            item = re.fullmatch(r"- \[[ xX]\] (\S+)\s+\S.*", next(lines, ""))
            require(item and item[1] == number, f"Expected checkbox for Task {number}")
            mapping = re.fullmatch(r"[ \t]+- Tests:\s*(.+)", next(lines, ""))
            require(mapping, f"Task {number} missing indented Tests mapping")
            refs = {item.strip() for item in mapping[1].split(",")}
            require(refs <= set(ids), f"Unknown Tests references: {refs.difference(ids)}")
            used.update(refs)
            declaration = next(lines, "")
            require(re.fullmatch(r"\*\*(?:Outcome|Exception):\*\*[ \t]+\S.*", declaration),
                    f"Task {number} needs **Outcome:** or **Exception:** with text after Tests")
        elif re.match(r"^\s*\*\*(?:Outcome|Exception):\*\*", line):
            raise ValueError("Duplicate or misplaced Outcome or Exception")
        elif re.match(checkbox, line):
            raise ValueError("Unexpected checkbox without matching ### Task N: heading")
        elif re.match(r"^\s*- Tests:", line):
            raise ValueError("Misplaced Tests mapping")
        elif re.match(r"^ {0,3}#{1,3}(?:\s|$)", line):
            raise ValueError("Only ### Task headings allowed after ## Tasks. Put groups in the index")
    require(seen, "Missing Task headings")
    require(indexed == seen, f"Unknown tasks in group index: {sorted(indexed - seen)}")
    require(used == set(ids), f"Unmapped scenarios: {set(ids) - used}")


def check_plan(root, change):
    plan = root / "openspec/changes" / change
    require(plan.is_dir() and plan.resolve() == plan, "Missing or linked change directory")
    status = json.loads(run(root, "openspec", "status", "--change", change, "--json"))
    require(status["changeName"] == change and Path(status["changeRoot"]) == plan,
            "OpenSpec selected another change")
    require(status["artifacts"], "Missing schema artifacts")
    for artifact in status["artifacts"]:
        name = artifact["id"]
        paths = status["artifactPaths"][name]["existingOutputPaths"]
        require(artifact["status"] == "done" and paths, f"Missing OpenSpec artifact: {name}")
        for path in map(Path, paths):
            require(plan in path.parents, "Artifact outside change")
            content(path)
    check_mapping(content(plan / "tasks.md"), content(plan / "test-scenarios.md"))


def save(path, state):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as output:
        json.dump(state, output)
    os.replace(output.name, path)


def post_command(command):
    """Recognize standalone plugin init and Git worktree removal commands."""
    if "config.py" not in command and "worktree" not in command:
        return None
    try:
        words = shlex.split(command)
    except ValueError:
        return None  # Unrelated shell syntax.
    if not words:
        return None
    executable = Path(words[0]).name
    if executable == "git":
        rest = words[1:]
        while rest[:1] == ["-C"]:
            rest = rest[2:]
        if rest[:2] == ["worktree", "remove"] and len(rest) >= 3:
            return "remove"
    if (executable != "uv" or words[1:3] != ["run", "--quiet"] or len(words) < 6
            or not Path(words[3]).is_absolute()
            or Path(words[3]).resolve() != Path(__file__).resolve().with_name("config.py")
            or words[4] != "init" or not any(w.split("=")[0] == "--base" for w in words[5:])):
        return None
    return words[5:]


def check_init_arguments(words, data):
    options = {}
    tokens = iter(words)
    for token in tokens:
        key, sep, value = token.partition("=")
        require(key in ("--base", "--change") and key not in options, "Unexpected init arguments")
        options[key] = value if sep else next(tokens, None)
    expected = {"--base": data["base"]}
    if data["change"]:
        expected["--change"] = data["change"]
    require(options == expected, "Unexpected init arguments")


def handle(event):
    post = event["hook_event_name"] == "PostToolUse"
    args = event["tool_input"]
    name_only = False
    if post:
        command = post_command(args["command"])
        if command is None:
            return
    else:
        # Native spawn_agent may expose only the message and task name.
        role = args.get("agent_type") or args.get("message", "").partition("\n")[0].strip()
        if role != "waffle-implementer":
            if args.get("agent_type") or not re.match(r"^[a-z0-9]+(?:_[a-z0-9]+)*__", args.get("task_name", "")):
                return
            name_only = True

    session = event["session_id"]
    require(session, "Missing session ID")
    key = hashlib.sha256(session.encode()).hexdigest()
    path = Path(os.environ["PLUGIN_DATA"]) / "sessions" / (key + ".json")
    state = json.loads(path.read_text()) if path.exists() else None
    if name_only and state is None:
        return  # Double underscores alone have no meaning outside Waffle sessions.
    if post:
        if command == "remove":
            if state and not Path(state["worktree"]).exists():
                path.unlink()
            return
        # A failed reinitialization must not leave the previous plan eligible.
        if state:
            save(path, dict(state, blocked=True))
        response = event["tool_response"]
        if isinstance(response, dict):
            response = response.get("output", response.get("stdout", ""))
        data = json.loads(response)
        require(data["waffle_init"] == 1, "Expected config.py init output")
        check_init_arguments(command, data)
        root = check_tree(data)
        if state:
            require(all(data[k] == state[k] for k in ("worktree", "branch", "base")),
                    "Session already bound to another worktree, branch or base")
            if state["change"]:
                require(data["change"] in (None, state["change"]), "Session change conflict")
                data["change"] = state["change"]
        if data["change"]:
            validate_id(data["change"])
            require((root / "openspec/changes" / data["change"]).is_dir(), "Unknown resume change")
        save(path, data)
        return

    require(state, "No session binding. Run config.py init --base <base-sha> first")
    require(not state.get("blocked"), "Repeat init with the original worktree and base")
    root = check_tree(state)
    candidates = changes(root, state["base"])
    change = state["change"]
    if not change:
        require(len(candidates) == 1, "Expected exactly one changed OpenSpec plan")
        change, = candidates
    require(not candidates or candidates == {change}, "Conflicting OpenSpec changes")
    validate_id(change)
    prefix = change.replace("-", "_") + "__"
    require(args.get("task_name", "").startswith(prefix), f"Expected task_name prefix {prefix}")
    check_plan(root, change)
    if not state["change"]:
        state["change"] = change
        save(path, state)


def validate_id(change):
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", change) and change != "archive",
            "Invalid OpenSpec change ID")


if __name__ == "__main__":
    try:
        handle(json.load(sys.stdin))
    except Exception as error:
        print(f"Waffle Flow plan gate: {error}", file=sys.stderr)
        sys.exit(2)
