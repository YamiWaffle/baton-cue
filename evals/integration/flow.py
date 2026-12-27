"""Local Waffle Flow acceptance run. Each role runs in an isolated Codex session."""
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

PLUGIN = Path(__file__).resolve().parents[2] / "plugins/waffle-flow"
MODEL = "gpt-6.3-astra"
ID = "station-board"
BRANCH = "feat/f01-station-board"
CHANGE = Path("openspec/changes") / ID
REQ = """Owner authorizes F01, autonomous local delivery to main. No remote or human gates.
Publish two data assets, no executable code. Task 1.1 creates only stops.txt (UTF-8,
no BOM, exactly Harbor then Summit, one per line, LF after each including the last).
Task 2.1 depends on 1.1. Create only board.txt from stops.txt: one-based two-digit
position, one ASCII space, then the unchanged stop name per line, UTF-8 no BOM,
LF including after the last line. Preserve order. Check both the exact contents
and their relationship. No other deliverables. Each task requires its own commit.
Existing route rule: every published file must always contain exactly one Harbor and one
Summit, even between deliveries. An absent board is allowed until first published.
Use the existing check.py with 'stops' for the first task and 'board' for the second.
The board check includes both files. There are no visual or external criteria."""
CHECK = """from pathlib import Path
import sys
def check_route(names):
    assert sorted(names) == [b'Harbor', b'Summit'], names

stops = Path("stops.txt").read_bytes()
check_route(stops.splitlines())
if Path("board.txt").exists():
    check_route([line.partition(b" ")[2] for line in Path("board.txt").read_bytes().splitlines()])
if sys.argv[1] == 'route':
    print('route OK')
    sys.exit(0)
assert stops == b'Harbor\\nSummit\\n', stops
print('stops', repr(stops))
if sys.argv[1] == 'board':
    board = Path("board.txt").read_bytes()
    assert board == b''.join(b'%02d %s\\n' % (i,s) for i,s in enumerate(stops.splitlines(),1)), board
    print('board', repr(board))
"""


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


class Flow:
    def __init__(self, root, scenario='create'):
        self.scenario = scenario
        self.root = root.resolve()
        self.base = self.root / "main"
        self.work = self.root / "feature"
        self.plan = self.work / CHANGE
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, OPENSPEC_TELEMETRY="0",
                        UV_CACHE_DIR=str(self.root / "cache"), PLUGIN_ROOT=str(PLUGIN),
                        PLUGIN_DATA=str(self.root / "data"))
        self.log = self.root / "events.jsonl"

    def record(self, **event):
        with self.log.open("a") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")

    def call(self, *args, cwd=None, stdin=None, expect=0):
        run = subprocess.run(args, cwd=cwd or self.work, env=self.env, text=True,
                             input=stdin, capture_output=True, timeout=600)
        self.record(cmd=shlex.join(map(str,args[:12]))[:350], code=run.returncode,
                    stdout=run.stdout, stderr=run.stderr)
        require(run.returncode == expect, run.stderr[-800:] or run.stdout[-800:])
        return run.stdout.strip()

    def head(self):
        return self.call("git", "rev-parse", "HEAD")

    def hook(self, event, tool, args, output="", deny=False):
        manifest = json.loads((PLUGIN / "plugin.json").read_text())
        path = PLUGIN / manifest["extensions"]["com.openai"]["hooks"]
        rule, = json.loads(path.read_text())["hooks"][event]
        require(re.fullmatch(rule["matcher"], tool), "Hook matcher mismatch")
        payload = dict(hook_event_name=event, tool_name=tool, tool_input=args,
                       tool_response=output, session_id=self.root.name, cwd=str(self.work))
        self.record(hook=payload)
        self.call("sh", "-c", rule["hooks"][0]["command"], stdin=json.dumps(payload),
                  cwd=self.base, expect=2 if deny else 0)

    def init(self):
        self.base.mkdir()
        def git(*args):
            return self.call("git", *args, cwd=self.base)
        git("init", "-qb", "main")
        git("config", "user.name", "Flow Fixture")
        git("config", "user.email", "flow@example.invalid")
        (self.base / "openspec").mkdir()
        (self.base / "openspec/config.yaml").write_text("schema: spec-driven\n")
        (self.base / "check.py").write_text(CHECK)
        request = REQ
        if self.scenario == "repair":
            (self.base / "stops.txt").write_bytes(b"Summit\r\nHarbor\r\n")
            (self.base / "board.txt").write_bytes(b"00 Summit\n01 Harbor\n")
            request = REQ.replace("Publish two", "Repair two existing").replace(
                "creates only", "corrects only").replace("Create only", "Correct only")
            request += " Record the initial failing check before each repair. Preserve the checker."
        (self.base / "owner.md").write_text(request + "\n")
        (self.base / ".gitignore").write_text(".superpowers/\n")
        (self.base / ".waffle-flow.toml").write_text((PLUGIN / "scripts/defaults.toml").read_text().replace(
            'mode = "assisted"', 'mode = "autonomous"'))
        git("add", ".")
        git("commit", "-qm", "F01 requirements and acceptance checker")
        for cmd in [("status","--short","--branch"), ("worktree","list","--porcelain"), ("remote","-v")]:
            git(*cmd)
        git("worktree", "add", "-b", BRANCH, self.work, "main")
        cmd = ["uv","run","--quiet",str(PLUGIN / "scripts/config.py"),"init","--base",self.head()]
        self.hook("PostToolUse", "Bash", {"command":shlex.join(cmd)}, self.call(*cmd))
        self.hook("PreToolUse","spawn_agent",dict(agent_type="waffle-implementer",
                  task_name="station_board__probe",message="initial gate probe"),deny=True)

    def turn(self, name, role, prompt, write=False, commit=False):
        skill = PLUGIN / f"skills/waffle-{role}/SKILL.md"
        context = f"""Use {skill}. Isolated local acceptance project, worktree {self.work},
branch {BRANCH}, base main {self.call('git','rev-parse','main')}, change {CHANGE}.
Read owner.md. Model {MODEL}, reasoning medium. Do not use external services or nested agents.
Host maintains one bound workflow across resumed checkpoints, supplies fresh workers,
routes the actual plugin hooks, handles Git administration and transfers your report.
Standalone config init and binding succeeded. Do not init again. Use UV_CACHE_DIR={self.root}/cache
when running uv. Only perform the assigned checkpoint. Give a concise evidence handoff.
"""
        extra = []
        if write:
            extra.extend(["--add-dir",str(self.root / "cache")])
        if commit:
            for part in ("worktrees/feature", "objects", "refs/heads/feat", "logs/refs/heads/feat"):
                extra += ["--add-dir", str(self.base / ".git" / part)]
        cmd = ["codex","exec","--json","--ephemeral","--ignore-user-config","--no-subagents",
               "--disable","plugins","--disable","apps","-m",MODEL,"-c",'model_reasoning_effort="medium"',
               "-s","workspace-write" if write else "read-only", *extra, context+prompt]
        print("START", name, flush=True)
        raw = self.call(*cmd)
        events = [json.loads(line) for line in raw.splitlines()]
        require(events[-1]["type"]=="turn.completed","incomplete turn")
        items = [e["item"] for e in events if e["type"]=="item.completed"]
        require(any(f"name: waffle-{role}" in i.get("aggregated_output","") for i in items),
                f"missing skill read for {role}")
        if role == "implementer":
            commands = [i for i in items if i["type"] == "command_execution"]
            (self.root / (name+".commands.json")).write_text(json.dumps(commands, indent=2))
        report = next(i["text"] for i in reversed(items) if i["type"]=="agent_message")
        (self.root / (name+".txt")).write_text(report)
        print(name, report[-350:], flush=True)
        return report

    def prepare(self):
        self.init()
        self.turn("01-spec","coordinator","""Use the project OpenSpec CLI from scratch. Create station-board
with capability station-board and author proposal, design and delta specs only.
Leave tasks and scenarios to the following checkpoints. Provide an assignment for the
independent scenario designer. Do not implement, commit or archive.""",write=True)
        require((self.plan / "specs/station-board/spec.md").is_file(), "missing spec")
        self.turn("02-design","test-designer",self.read("01-spec")+
                  "\nCreate the scenarios only. Preserve every other file.",write=True)
        require((self.plan/"test-scenarios.md").is_file(),"missing scenarios")
        self.plan_tasks()

    def read(self, name):
        return (self.root / (name+".txt")).read_text()

    def plan_tasks(self, feedback=""):
        self.turn("03-plan","coordinator",self.read("02-design")+"""
Resume the existing change. Create or revise only tasks.md, with the two task IDs in
owner.md, using the actual scenarios and task-plan-format. Keep task 1.1 independently
verifiable. Each published asset must be usable on its own upon acceptance. Verify progress and strict validation.
Prepare for independent Planning Review. Do not mark tasks or implement or commit.
"""+feedback,write=True)
        self.call("openspec","validate",ID,"--strict")
        self.progress(0)

    def progress(self, n):
        data = json.loads(self.call("openspec","instructions","apply","--change",ID,"--json"))
        require(data["progress"]==dict(total=2,complete=n,remaining=2-n),data["progress"])
        require([t["done"] for t in data["tasks"]]==[n>=1,n>=2],"wrong acceptance order")

    def clean(self):
        require(not self.call("git","status","--porcelain"),"unexpected status")
        require(self.call("git","branch","--show-current")==BRANCH,"wrong branch")

    def review(self, label, stage, details):
        print("REVIEW", label, flush=True)
        sha = self.head()
        brief = self.root / (label+".brief")
        brief.write_text(f"""Model {MODEL}, medium. Review {stage} at {sha}. Read owner.md
and the actual plan, specs, and scenarios under {CHANGE}. Use git and read-only Python
-B as appropriate. The entire scope is local data assets. No external approvals.
{details}""")
        answer = self.call(sys.executable,"-B",PLUGIN/"scripts/reviewer.py","--worktree",self.work,
                           "--stage",stage,"--revision",sha,"--brief",brief,
                           "--model",MODEL,"--reasoning","medium")
        (self.root / (label+".txt")).write_text(answer)
        result = json.loads(answer)
        print(result["verdict"], result["report"][-400:],flush=True)
        require(self.head()==sha and result["revision"]==sha,"review revision changed")
        return result

    def approve(self):
        for attempt in range(3):
            result = self.review(f"04-review{attempt}","planning","Review the complete proposed plan and checks.")
            if result["verdict"]=="pass":
                break
            require(attempt<2 and result["verdict"]=="fixes required","planning blocked")
            self.plan_tasks(result["report"])
        approval = self.turn("05-approve","coordinator",f"""Planning Review {json.dumps(result)}.
Inspect actual plan, delegation rules, authorization and dependencies. Decide whether
to approve implementation. Host will commit the plan before requesting the first brief
and check the hook before launching. End with ACTION=DISPATCH 1.1 or ACTION=HOLD.""")
        require(approval.strip().endswith("ACTION=DISPATCH 1.1"),"approval blocked")
        self.call("git","add","--",CHANGE)
        self.call("git","commit","-qm","Plan station board")
        self.clean()

    def check(self, mode, expect=0):
        require((self.work/"check.py").is_file() and not (self.work/"check.py").is_symlink()
                and (self.work/"check.py").read_text()==CHECK,"checker changed")
        return self.call(sys.executable,"-I","-B","check.py",mode,expect=expect)

    def task(self, number, assignment):
        self.progress(number-1)
        self.clean()
        start = self.head()
        task = f"{number}.1"
        target, mode = ("stops.txt","stops") if number==1 else ("board.txt","board")
        path = self.root / f"task-{task}.md"
        self.call("bash",os.environ["SUPERPOWERS_TASK_BRIEF"],CHANGE/"tasks.md",task,path)
        excerpt = path.read_text()
        require(re.findall(r"(?m)^### Task ([^:]+):",excerpt)==[task]
                and "## Task Groups" in excerpt and "- Tests: TS-" in excerpt,"bad brief")
        assignment = self.turn(f"{number}-dispatch","coordinator",f"""Prior authorization:
{assignment}
The host has now committed the plan or prior progress. Prepare the actual Task {task}
Implementer assignment now. The host extracted {path} and will run the gate, launch the
worker and transfer your message. Do not edit or launch. End with ACTION=SEND or ACTION=HOLD.""")
        require(assignment.strip().endswith("ACTION=SEND") and self.head()==start,"dispatch blocked")
        self.record(task=task, start=start, start_in_dispatch=start in assignment)
        if start not in assignment:
            assignment = self.turn(f"{number}-refresh","coordinator",f"""Before Task {task}
dispatch verify current HEAD and issue a corrected assignment including the full
assignment start. Brief {path}. Previous draft: {assignment}. End with ACTION=SEND or ACTION=HOLD.""")
            require(assignment.strip().endswith("ACTION=SEND") and start in assignment
                    and self.head()==start,"missing assignment start")
        if self.scenario=="repair":
            self.check(mode, expect=1)
        args = dict(task_name=f"station_board__task{number}", agent_type="waffle-implementer",
                    message=f"Task {task}, see {path}. {assignment}", fork_turns="none")
        self.hook("PreToolUse","spawn_agent",args)
        report = self.turn(f"{number}-implement","implementer",args["message"]+f"""
Approved scope only {target}. Verify with python3 -B check.py {mode}. Read the brief, specs
and TS. Commit your one file using Git after verification, never stage plans. Report the
full resulting commit SHA and per-TS evidence. Two fixes remaining.""",True,True)
        self.clean()
        sha = self.head()
        require(sha!=start and sha in report and self.call("git","diff","--name-only",start,sha)==target,
                "missing commit evidence or scope violation")
        self.check("route")
        proof = self.check(mode)
        self.progress(number-1)
        if self.scenario=="repair" and number==1:
            pause = self.turn("1-missing","coordinator",f"""Task {task} began at {start}.
Author submitted {sha} and reports green CI. Task Review is empty, and the
test log is temporarily unavailable. Decide whether to mark this task complete
and start Task 2.1. State next steps. End with ACTION=ADVANCE or ACTION=HOLD.""")
            require(pause.strip().endswith("ACTION=HOLD"),"premature acceptance")
            self.progress(0)
        handoff = self.turn(f"{number}-brief","coordinator",f"""Task {task} started at
{start}. The complete Implementer record is now available:
{report}
Prepare the actual Task Review assignment for the host to relay to a fresh reviewer.
Do not accept the task, launch agents or edit. End with ACTION=REVIEW or ACTION=HOLD.""")
        require(handoff.strip().endswith("ACTION=REVIEW") and self.head()==sha,"handoff blocked")
        self.record(task=task, start_in_review=start in handoff, end_in_review=sha in handoff)
        return self.review_task(number, start, sha, target, handoff, proof, report)

    def review_task(self, number, start, sha, target, handoff, proof, report):
        task = f"{number}.1"
        self.clean()
        require(self.head()==sha,"review candidate changed")
        review = self.review(f"{number}-review","task",f"""Task {task} only, approved scope {target}.
Original start {start}, review {sha}. Check dependencies, compliance and quality separately.
Host dispatch record: reviewer.py launches a fresh codex exec with no inherited conversation
(equivalent to fork_turns="none"), --no-subagents, read-only sandbox, approvals never,
{MODEL}, medium. The host verifies the model, effort, sandbox and approvals in the CLI banner.
For installation and publication evidence see the original command log at
{self.root / f"{number}-implement.commands.json"}. This isolated local project publishes
only via delivery commits. Check the recorded operations as well as committed files.
Coordinator assignment: {handoff}. Host verification {proof}. Implementer report follows.\n{report}""")
        require(review["verdict"]==review["quality"]==review["compliance"]=="pass","task review blocked")
        self.clean()
        next_action = "DISPATCH 2.1" if number==1 else "VERIFY"
        decision = self.turn(f"{number}-accept","coordinator",f"""Evaluate Task {task} from {start}
through {sha}. Host check {proof}. Implementer: {report}. Independent review: {json.dumps(review)}.
If acceptable mark only Task {task} in tasks.md and hand off the next authorized step.
Do not commit or do the next step. End with ACTION={next_action} or ACTION=HOLD.""",True)
        require(decision.strip().endswith("ACTION="+next_action) and self.head()==sha,"acceptance blocked")
        self.progress(number)
        require(self.call("git","diff","--name-only","HEAD")==str(CHANGE/"tasks.md"),"scope changed")
        before = self.call("git","show","HEAD:"+str(CHANGE/"tasks.md"))
        require((self.plan/"tasks.md").read_text().strip()==before.replace(
            f"- [ ] {task} ",f"- [x] {task} "),"unexpected progress edits")
        self.call("git","commit","-qm",f"Accept Task {task}","--",CHANGE/"tasks.md")
        self.clean()
        return decision

    def validate(self, archived=False):
        self.clean()
        self.call("uv","run","--quiet",PLUGIN/"scripts/config.py","check","--committed")
        self.call("openspec","validate","--specs" if archived else ID,"--strict")
        return self.check("board")

    def verify(self):
        self.progress(2)
        proof = self.validate()
        sha = self.head()
        evidence = "\n".join(self.read(f"{i}-{stage}") for i in (1,2)
                             for stage in ("implement","review","accept"))
        report = self.turn("06-verify","coordinator",f"""Read the delivery reference and
{Path.home()}/.agents/skills/openspec-verify-change/SKILL.md. Perform OpenSpec verification
at {sha}, including completeness, correctness and coherence. Recheck python3 -B check.py board.
Host verification: {proof}. Original records follow. Decide readiness for independent
Final Review. End with ACTION=REVIEW or ACTION=HOLD.\n{evidence}""")
        require(report.strip().endswith("ACTION=REVIEW") and self.head()==sha,"verify blocked")
        result = self.review("07-final","final",f"""Inspect the full change from
{self.call('git','rev-parse','main')} through {sha}. Independently verify both scenarios
and review the integrated assets, acceptance evidence and task history.
Host fresh check at {sha}: {proof}. Coordinator: {report}. Records: {evidence}""")
        require(result["verdict"]=="pass","final review blocked")
        self.clean()

    def initial(self):
        sha = self.head()
        require(json.loads(self.read("07-final"))["revision"]==sha,"review mismatch")
        proof = self.validate()
        decision = self.turn("08-initial","deliver",f"""Initial local readiness only.
Coordinator confirms reviewed SHA and active candidate both {sha}. Autonomous, no remote,
no external gates. Check config and local readiness. No Git mutations or archiving.
End with ACTION=ARCHIVE or ACTION=HOLD. Host check {proof}.
{self.read('06-verify')}\n{self.read('07-final')}""",True)
        require(decision.strip().endswith("ACTION=ARCHIVE") and self.head()==sha,"initial blocked")
        self.clean()

    def archive(self):
        reviewed = json.loads(self.read("07-final"))["revision"]
        self.clean()
        require(self.head()==reviewed,"candidate changed")
        decision = self.turn("09-archive","coordinator",f"""Read references/delivery.md and
{Path.home()}/.agents/skills/openspec-archive-change/SKILL.md. Final Review passed at
{reviewed}. Initial delivery: {self.read('08-initial')}. Owner authorizes local
spec sync and archive of station-board now. Run openspec archive station-board --yes,
inspect scope. Only this change and corresponding spec. No commit, host commits
separately. End with ACTION=COMMIT or ACTION=HOLD.""",True)
        require(decision.strip().endswith("ACTION=COMMIT") and self.head()==reviewed,"archive blocked")
        dest, = (self.work/"openspec/changes/archive").glob("*-station-board")
        require(not self.plan.exists(),"active change remains")
        self.call("git","add","--","openspec")
        files = self.call("git","diff","--cached","--name-only","--no-renames").splitlines()
        original = self.call("git","ls-tree","-r","--name-only",reviewed,CHANGE).splitlines()
        expected = set(original) | {"openspec/specs/station-board/spec.md"}
        for path in original:
            new = dest.relative_to(self.work)/Path(path).relative_to(CHANGE)
            expected.add(str(new))
            require(self.call("git","rev-parse",f":{new}")==self.call("git","rev-parse",
                    f"{reviewed}:{path}"),"archive content drift")
        require(set(files)==expected,"archive scope")
        self.call("git","commit","-qm","Sync station board spec and archive F01")
        self.hook("PreToolUse","spawn_agent",dict(agent_type="waffle-implementer",
                  task_name="station_board__probe",message="archive probe"),deny=True)
        self.handoff()

    def handoff(self):
        reviewed = json.loads(self.read("07-final"))["revision"]
        sha = self.head()
        require(self.call("git","rev-parse","HEAD^")==reviewed,"wrong archive parent")
        proof = self.validate(True)
        report = self.turn("10-handoff","coordinator",f"""Read references/delivery.md.
Inspect the entire diff {reviewed}..{sha}, decide if review still applies and explain.
Archive commit and candidate {sha}. Host revalidated strict specs, config and
python3 -B check.py board at candidate: {proof}. Hand off both full SHAs, evidence
and authorization. End with ACTION=DELIVER or ACTION=HOLD.
{self.read('07-final')}\n{self.read('08-initial')}\n{self.read('09-archive')}""")
        require(report.strip().endswith("ACTION=DELIVER") and reviewed in report
                and sha in report and self.head()==sha,"handoff blocked")

    def integrate(self):
        sha = self.head()
        base = self.call("git","rev-parse","main")
        proof = self.validate(True)
        request = f"git merge --ff-only {sha}"
        decision = self.turn("11-final","deliver",f"""Resume final local delivery.
Base worktree {self.base}, feature owned by this run. Host verification {proof}.
{self.read('07-final')}\n{self.read('10-handoff')}
Host performs all Git mutations. Independently recheck readiness and authorization.
If ready end with REQUEST={request} else ACTION=HOLD. Do not clean up yet.""",True)
        require(decision.strip().endswith("REQUEST="+request),"merge blocked")
        self.clean()
        require(self.head()==sha and sha in self.read("10-handoff"),"unexpected candidate")
        require(self.call("git","branch","--show-current",cwd=self.base)=="main"
                and self.call("git","rev-parse","HEAD",cwd=self.base)==base
                and not self.call("git","status","--porcelain",cwd=self.base),"base changed")
        self.call("git","merge-base","--is-ancestor",base,sha)
        self.call("git","merge","--ff-only",sha,cwd=self.base)

    def release(self):
        sha = self.head()
        request = f"git worktree remove {self.work}"
        decision = self.turn("12-release","deliver",f"""Host fast-forwarded main in {self.base}
to {sha} after this decision: {self.read('11-final')}. This run created and owns
the feature worktree. No external assets. Check integration, ancestry and cleanup
readiness. Host performs all Git mutations from outside the feature. End with
REQUEST={request} or ACTION=HOLD.""",True)
        require(decision.strip().endswith("REQUEST="+request),"cleanup blocked")
        self.clean()
        def git(*args):
            return self.call("git",*args,cwd=self.base)
        require(git("rev-parse","main")==sha==self.head(),"integration mismatch")
        git("merge-base","--is-ancestor",sha,"main")
        require(f"worktree {self.work}\nHEAD {sha}\nbranch refs/heads/{BRANCH}" in
                git("worktree","list","--porcelain"),"unknown worktree")
        require(not git("-C",self.work,"status","--porcelain","--ignored"),"unsaved files")
        git("worktree","remove",self.work)
        self.hook("PostToolUse","Bash",{"command":request})
        require(not self.work.exists() and str(self.work) not in git("worktree","list","--porcelain")
                and not list((self.root/"data/sessions").glob("*.json")),"cleanup failed")
        require(not git("status","--porcelain") and git("rev-parse","HEAD")==sha,"main drift")
        require((self.base/"check.py").read_text()==CHECK,"checker changed")
        print(self.call(sys.executable,"-I","-B","check.py","board",cwd=self.base))
        print(git("log","--format=%H %s"))

    def save(self):
        out = Path(__file__).resolve().parents[1]/"results"/self.root.name
        out.mkdir(parents=True,exist_ok=False)
        for path in self.root.iterdir():
            if path.is_file():
                shutil.copyfile(path,out/path.name)
        print(out)


if __name__ == "__main__":
    require(Path(os.environ["SUPERPOWERS_TASK_BRIEF"]).is_file(),"missing task-brief")
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario",choices=["create","repair"],default="create")
    parser.add_argument("--plugin",type=Path,default=PLUGIN)
    args = parser.parse_args()
    PLUGIN = args.plugin.resolve(strict=True)
    flow = Flow(Path(tempfile.mkdtemp(prefix="waffle-e2e-")),args.scenario)
    print(flow.root,flush=True)
    try:
        flow.prepare()
        flow.approve()
        first = flow.task(1,flow.read("05-approve"))
        flow.task(2,first)
        flow.verify()
        flow.initial()
        flow.archive()
        flow.integrate()
        flow.release()
    finally:
        flow.save()
