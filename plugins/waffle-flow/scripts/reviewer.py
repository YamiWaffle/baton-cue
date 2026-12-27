"""Run one independent Waffle Flow review. Only the Coordinator accepts a verdict."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SKILL = Path(__file__).resolve().parents[1] / "skills/waffle-reviewer/SKILL.md"
VERDICTS = ["pass", "fixes required", "pending acceptance"]


def check_target(root, revision):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True, timeout=15).rstrip("\n")

    if Path(git("rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Expected the worktree root")
    if git("rev-parse", "--verify", "HEAD") != revision:
        raise ValueError("Worktree HEAD differs from the requested full SHA")
    return git("symbolic-ref", "HEAD")


def schema(stage, revision):
    verdict = {"type": "string", "enum": VERDICTS}
    fields = {"stage": {"type": "string", "enum": [stage]},
              "revision": {"type": "string", "enum": [revision]},
              "verdict": verdict, "report": {"type": "string"}}
    if stage == "task":
        fields.update(compliance=verdict, quality=verdict)
    return {"type": "object", "properties": fields, "required": list(fields),
            "additionalProperties": False}


def validate(result, contract):
    if not isinstance(result, dict) or set(result) != set(contract["required"]):
        raise ValueError("Incomplete or unexpected review fields")
    for key, field in contract["properties"].items():
        value = result[key]
        if not isinstance(value, str) or not value.strip() or value not in field.get("enum", [value]):
            raise ValueError(f"Invalid review field: {key}")
    if result["stage"] == "task":
        passed = result["compliance"] == result["quality"] == "pass"
        if passed != (result["verdict"] == "pass"):
            raise ValueError("Inconsistent Task Review verdicts")


def isolated_options(root):
    # Local sandbox permissions do not constrain external app or MCP writes.
    options = ["--disable", "apps", "--disable", "plugins"]
    listing = subprocess.check_output(["codex", *options, "mcp", "list", "--json"],
                                      cwd=root, text=True, timeout=30)
    for server in json.loads(listing):
        if server["enabled"]:
            name = server["name"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
                raise ValueError("Cannot safely address configured MCP server")
            options.extend(["-c", f"mcp_servers.{name}.enabled=false"])
    return [*options, "--sandbox", "read-only", "-c", 'approval_policy="never"',
            "--no-subagents", "--disable", "multi_agent_v2", "--disable", "request_permissions_tool"]


def check_launch(transcript, args):
    # Inspect only the CLI banner, never text from the prompt or reviewer.
    banner = transcript.partition("\n--------\n")[2].partition("\n--------\n")[0]
    fields = dict(line.split(": ", 1) for line in banner.splitlines() if ": " in line)
    expected = {"sandbox": "read-only", "approval": "never"}
    if args.model != "inherit":
        expected["model"] = args.model
    if args.reasoning != "inherit":
        expected["reasoning effort"] = args.reasoning
    for key, value in expected.items():
        if fields.get(key) != value:
            raise ValueError(f"Cannot confirm {key}={value}, observed {fields.get(key)!r}")
    print("Reviewer session:", fields.get("session id", "unknown"), fields.get("model"),
          fields.get("reasoning effort"), "read-only, approval never", file=sys.stderr)


def review(args):
    root = args.worktree.resolve(strict=True)
    branch = check_target(root, args.revision)
    brief = args.brief.read_text(encoding="utf-8")
    if not brief.strip():
        raise ValueError("Empty review brief")
    contract = schema(args.stage, args.revision)
    prompt = f"""Act as waffle-reviewer. Follow the installed skill below from {SKILL}.
Resolve its relative references against that file. Never delegate or request escalation.
{SKILL.read_text(encoding="utf-8")}

Review stage {args.stage}, worktree {root}, branch {branch}, HEAD {args.revision}.
Report scope, TS coverage, evidence, findings and blockers in report.
For tasks, compliance means specification compliance and quality means implementation quality.
Assignment follows.
{brief}"""
    command = ["codex", "exec", *isolated_options(root)]
    if args.model != "inherit":
        command.extend(["--model", args.model])
    if args.reasoning != "inherit":
        command.extend(["-c", "model_reasoning_effort=" + json.dumps(args.reasoning)])
    with tempfile.TemporaryDirectory(prefix="waffle-review-") as tmp:
        spec, output = Path(tmp) / "schema.json", Path(tmp) / "review.json"
        spec.write_text(json.dumps(contract), encoding="utf-8")
        command.extend(["--output-schema", str(spec), "--output-last-message", str(output), "-"])
        with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as log:
            run = subprocess.run(command, cwd=root, input=prompt, text=True, stderr=log,
                                 stdout=subprocess.DEVNULL, timeout=args.timeout)
            log.seek(0)
            if run.returncode:
                errors = [line.strip() for line in log if line.startswith(("error:", "ERROR:"))]
                raise ValueError(f"Codex exited {run.returncode}: {errors[-1:] or 'check CLI login and configuration'}")
            check_launch(log.read(8192), args)
        if check_target(root, args.revision) != branch:
            raise ValueError("Branch changed during review")
        result = json.loads(output.read_text(encoding="utf-8"))
        validate(result, contract)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worktree", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--stage", choices=["planning", "task", "final"], required=True)
    parser.add_argument("--brief", type=Path, required=True)
    parser.add_argument("--model", default="inherit")
    parser.add_argument("--reasoning", default="inherit")
    parser.add_argument("--timeout", type=int, default=900, help="review timeout in seconds")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("Expected a positive timeout")
    try:
        print(json.dumps(review(args), ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        sys.exit(f"Waffle Flow review failed: {error}")


if __name__ == "__main__":
    main()
