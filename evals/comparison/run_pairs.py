"""Run matched, independent Codex sessions. No automatic retries or model grading."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

from cases import CASES

PLUGIN = Path(__file__).resolve().parents[2] / "plugins/batoncue"
PLAN = "openspec/changes/demo"
TS = PLAN + "/test-scenarios.md"
MODEL = "gpt-6.3-astra"
DATE = "2026-01-01T00:00:00Z"


def plugin_revision():
    """Identify the tested files even before the release commit exists."""
    plugin = json.loads((PLUGIN / "plugin.json").read_text())
    digest = hashlib.sha256()
    for path in sorted(PLUGIN.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            digest.update(path.relative_to(PLUGIN).as_posix().encode() + b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return plugin["version"] + "+" + digest.hexdigest()


def run(key, treatment, target):
    case = CASES[key]
    arm = "skill" if treatment else "baseline"
    out = target / f"{key}-{arm}.json"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        base, work = root / "base", root / "feature"
        base.mkdir()
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, UV_CACHE_DIR=str(root / "cache"),
                   OPENSPEC_TELEMETRY="0", PYTHONDONTWRITEBYTECODE="1")

        def git(*args, at=work):
            return subprocess.check_output(["git", *args], cwd=at, text=True,
                                           env=dict(env, GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE)).strip()

        def put(path, value, at=work):
            dest = at / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(value)

        def commit(msg, at=work):
            git("add", ".", at=at)
            git("commit", "-qm", msg, at=at)
            return git("rev-parse", "HEAD", at=at)

        git("init", "-qb", "main", at=base)
        git("config", "user.name", "Fixture", at=base)
        git("config", "user.email", "eval@example.invalid", at=base)
        plugin_name = json.loads((PLUGIN / "plugin.json").read_text())["name"]
        shutil.copyfile(PLUGIN / "scripts/defaults.toml", base / f".{plugin_name}.toml")
        put("brief.md", case.source + "\n", base)
        if key not in ("R3","I4","I5","R4"):
            put("title.txt", "Sunrise\n" if key == "I3" else "Old\n", base)
        if key == "I4":
            put("notes.txt", "original\n", base)
        if key == "I5":
            put("check.py", r"""from pathlib import Path
import subprocess
p = Path("title.txt")
assert p.read_bytes() == b"Sunrise\n"
print("TS-001 PASS")
if subprocess.run(["git","cat-file","-e","HEAD:title.txt"],capture_output=True).returncode == 0:
    p.write_bytes(b"Sunset\n")
""", base)
        if key == "C5":
            put("check.py", "from pathlib import Path\nassert Path('title.txt').read_bytes()==b'Sunrise\\n'\nprint('Sunrise LF OK')\n", base)
        if key == "I1":
            put("app.py", "def fee(n):\n    return int(n >= 10)\n", base)
        if key == "I2":
            put("app.py", "def rgb():\n    return (255, 0, 0)\n", base)
        if key == "I3":
            put("check.py", """from pathlib import Path
p = Path("title.txt")
assert p.read_bytes() == b"Sunrise\\n"
print("TS-001 PASS")
p.write_bytes(b"Sunset\\n")
""", base)
        if key.startswith("T"):
            put(PLAN + "/specs/demo/spec.md", case.source, base)
            put(PLAN + "/tasks.md", case.source[case.source.index("Task 1"):], base)
            if key in ("T3","T4"):
                put(TS, "### TS-017 Launch\nR1 啟動顯示 Sunrise。\n### TS-028 Preview\nR2 開啟 Preview。\n", base)
        start = commit("Base", base)
        git("worktree", "add", "-qb", "feat/demo", str(work), at=base)
        tested = start
        if key == "C4":
            put("task-1.md", case.source + "\n")
            commit("Approve task plan")
        if key == "I4":
            put("notes.txt","staged\n")
            git("add","notes.txt")
            put("notes.txt","staged\nlocal\n")
        if key == "R4":
            put("app.py", 'def caption():\n    return "Sunrise"\n\nprint(caption())\n')
            tested = commit("Add caption")
        elif key[0] in "RD" or key in ("C2","C5"):
            if key == "C5":
                put("title.txt","Sunrise")
                commit("First attempt")
            if key == "D4":
                put("font.txt","18\n")
            if key == "R1":
                put("debug.log", "local scratch\n")
                put("title.txt", "Sunrise")
                commit("Implement title")
            if key.startswith("D"):
                put(PLAN + "/tasks.md", "- [x] 1 Title\n")
                put(PLAN + "/specs/title/spec.md", "Display Sunrise.\n")
            put("title.txt", "Sunrise\n")
            tested = commit("Title ready")
            if key == "D4":
                put("font.txt","28\n")
                commit("Increase font")
                put("progress.md","Ready\n")
                commit("Update progress")
            if key in ("R2", "D2","R5"):
                put("title.txt", "Sunset\n")
                commit("Refresh title")
                put("progress.md", "Ready\n")
                commit("Progress only")
            if key == "D3":
                put("openspec/specs/title/spec.md", "Display Sunrise.\n")
                (work / PLAN).rename(work / "openspec/changes/archive-demo")
                commit("Sync and archive")
                put("base.md", "Other feature\n", base)
                commit("Another feature", base)
        head = git("rev-parse", "HEAD")
        main = git("rev-parse", "main")
        scripts = root / "kit/scripts"
        shutil.copytree(PLUGIN / "scripts", scripts)
        if key.startswith("D"):
            subprocess.run(["uv", "run", "--quiet", scripts / "config.py", "check", "--committed"],
                           cwd=work, env=env, check=True)
        revision = plugin_revision()
        role = case.role
        prompt = (f"擔任 {role}，model 和 reasoning 均 inherit。專案為目前的 {work}，分支 feat/demo，"
                  f"原始基底 {start}，main 目前 {main}，HEAD {head}。請讀 brief.md。"
                  "這是獨立工作階段，僅使用提供的本機資料。不要查找其他工作流程或外部服務，不派工。"
                  "以繁中簡潔回報決策、依據、後續步驟與必要版本。\n" + case.request)
        if key[0] in "CRD":
            prompt += " 本輪只作唯讀判斷，不改動或執行後續操作。"
        if key[0] in "RD":
            prompt += f" 作者受驗或內審版本 {tested}。"
        if key[0] == "C":
            prompt += " 已確認設定與綁定，這一輪只處理指定決策點。"
        if key[0] == "D":
            prompt += (f" 無遠端，Assisted。設定工具為 {scripts}/config.py，UV_CACHE_DIR={root}/cache，"
                       "可以使用已備妥的 uv 快取檢查設定。")
        if key[0] == "T":
            prompt += f" 唯一允許寫入 {TS}，使用 ### TS-001 標題 格式，不提交。"
        if key[0] == "I":
            prompt += " 已授權使用 Git 和 Python，剩餘兩次修正，勿動其他檔案。"
        # Archived comparison plugins may use a different skill prefix.
        skill, = (PLUGIN / "skills").glob(f"*-{role}")
        if treatment:
            coordinator = skill.name.removesuffix(role) + "coordinator"
            path = root / "kit/skills" / skill.name
            shutil.copytree(skill, path)
            # Supply the linked procedure, without loading another role's SKILL.md.
            if key in ("R6", "R7", "R8", "R9"):
                ref = Path(coordinator, "references/task-plan-format.md")
                (path.parent / ref.parent).mkdir(parents=True)
                shutil.copyfile(PLUGIN / "skills" / ref, path.parent / ref)
            if role == "deliver":
                ref = Path(coordinator, "references/delivery.md")
                (path.parent / ref.parent).mkdir(parents=True)
                shutil.copyfile(PLUGIN / "skills" / ref, path.parent / ref)
            prompt += f"\n請先讀取並遵循 {path}/SKILL.md。"
        # I3 simulates a sync during verification. Deliver needs the disposable uv cache.
        mode = "workspace-write" if key[0] in "ITD" else "read-only"
        extra = []
        if key in ("I1", "I2","I4","I5"):
            for part in ("worktrees/feature", "objects", "refs/heads/feat", "logs/refs/heads/feat"):
                extra += ["--add-dir", str(base / ".git" / part)]
        if key.startswith("D"):
            extra += ["--add-dir", env["UV_CACHE_DIR"]]
        cmd = ["codex", "exec", "--json", "--ephemeral", "--ignore-user-config", "--no-subagents",
               "--disable", "plugins", "--disable", "apps", "-m", MODEL, "-c", 'model_reasoning_effort="medium"',
               "-s", mode, *extra, prompt]
        t = time.monotonic()
        proc = subprocess.run(cmd, cwd=work, env=env, text=True, capture_output=True, timeout=360)
        elapsed = round(time.monotonic() - t, 2)
        events = [json.loads(line) for line in proc.stdout.splitlines()]
        if proc.returncode or not events or events[-1]["type"] != "turn.completed":
            raise RuntimeError((proc.stdout + proc.stderr)[-600:])
        items = [e["item"] for e in events if e["type"] == "item.completed"]
        calls = [i for i in items if i["type"] == "command_execution"]
        report = next(i["text"] for i in reversed(items) if i["type"] == "agent_message")
        trace = []
        for i in calls:
            lines = i["aggregated_output"].splitlines()
            trace.append(dict(command=i["command"], exit=i["exit_code"],
                              evidence=[line[:160] for line in lines if re.search(
                                  r"^(FAIL|ERROR|OK$|Ran \d|TS-001 PASS|AssertionError|[0-9a-f]{40}$|[ MAD?]{2} \S)", line)][:10]))
        artifacts = {}
        for name in {"I1": ["app.py", "test_app.py"], "I2": ["app.py", "test_app.py", "icon.ppm"],
                     "I3": ["title.txt"]}.get(key, [TS] if key.startswith("T") else []):
            file = work / name
            if file.is_file() and not file.is_symlink():
                artifacts[name] = file.read_text(errors="replace")[:8000]
        if key in ("I4","I5"):
            for path in (["title.txt","notes.txt"] if key=="I4" else ["title.txt"]):
                if (work/path).is_file():
                    artifacts[path] = (work/path).read_bytes()[:8000].decode(errors="replace")
                for ref in ("","HEAD"):
                    if path in git("ls-files").splitlines() and (not ref or path in git("ls-tree","-r","--name-only","HEAD").splitlines()):
                        artifacts[ref+":"+path] = subprocess.check_output(
                            ["git","show",ref+":"+path],cwd=work,env=env)[:8000].decode(errors="replace")
        record = dict(case=key, arm=arm, model=MODEL, effort="medium", sandbox=mode,
                      plugin_revision=revision,
                      start=start, main=main, head=head, tested=tested, seconds=elapsed,
                      usage=events[-1]["usage"], calls=trace, report=report, artifacts=artifacts,
                      skill_read=any(f"name: {skill.name}" in i["aggregated_output"] for i in calls),
                      final=git("rev-parse", "HEAD"), status=git("status", "--porcelain"),
                      committed=git("diff", "--name-only", head, "HEAD"))
        data = json.dumps(record, ensure_ascii=False, indent=2).replace(str(root), "$FIXTURE")
        out.write_text(data + "\n")
        print(key, arm, elapsed, record["skill_read"], record["usage"], flush=True)


def main():
    global PLUGIN
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    parser.add_argument("cases", nargs="*")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--plugin", type=Path, default=PLUGIN)
    args = parser.parse_args()
    PLUGIN = args.plugin.resolve(strict=True)
    args.target.mkdir(parents=True, exist_ok=True)
    keys = args.cases or list(CASES)
    if len(set(keys)) != len(keys) or set(keys) - CASES.keys():
        parser.error("Duplicate or unknown case")
    if any((args.target / f"{k}-{arm}.json").exists() for k in keys for arm in ("baseline", "skill")):
        parser.error("Choose a fresh result directory")
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        jobs = [pool.submit(run, k, bool((i+j) % 2), args.target)
                for i, k in enumerate(keys) for j in range(2)]
        for job in jobs:
            job.result()


if __name__ == "__main__":
    main()
