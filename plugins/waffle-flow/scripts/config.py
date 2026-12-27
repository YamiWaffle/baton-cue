# /// script
# requires-python = ">=3.11"
# dependencies = ["tomlkit==0.13.3"]
# ///
"""Initialize or check the current Git worktree's Waffle Flow settings."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib

import tomlkit
from tomlkit.exceptions import TOMLKitError

NAME = ".waffle-flow.toml"
TEMPLATE = Path(__file__).with_name("defaults.toml")
OPTIONS = {
    "mode": ("assisted", "autonomous", "full-auto"),
    "remote.request": ("off", "draft", "ready"),
}


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Git check failed")
    return result.stdout


def complete(data, defaults, missing, prefix=""):
    """Validate existing values before changing the document on disk."""
    for key in data.keys() - defaults.keys():
        raise ValueError(f"Unknown setting {prefix}{key}")
    for key, default in defaults.items():
        field = prefix + key
        if key not in data:
            missing.append(field)
            data[key] = default
            continue
        value = data[key]
        if type(value) is not type(default):
            raise ValueError(f"{field} must have type {type(default).__name__}")
        if isinstance(default, dict):
            complete(value, default, missing, field + ".")
        elif field in OPTIONS and value not in OPTIONS[field]:
            raise ValueError(f"{field} must be one of {' | '.join(OPTIONS[field])}")
        elif isinstance(value, str) and not value.strip():
            raise ValueError(f"{field} must not be blank")


def fill(document, expected):
    for key, value in expected.items():
        if key not in document:
            document[key] = value
        elif isinstance(value, dict):
            fill(document[key], value)


def save(path, original, content):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        pending = Path(tmp.name)
    try:
        pending.write_bytes(content)
        if original is None:
            os.link(pending, path)  # Never overwrite a concurrently created file.
        else:
            if path.is_symlink() or path.read_bytes() != original:
                raise ValueError("The configuration changed. Please try again.")
            pending.chmod(path.stat().st_mode & 0o777)
            pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "check", "preview"])
    parser.add_argument("--committed", action="store_true", help="require settings in HEAD")
    parser.add_argument("--mode-only", action="store_true", help="preview only the project mode")
    parser.add_argument("--base", help="emit worktree metadata for the planning hook at this base commit")
    parser.add_argument("--change", help="resume a specific existing change")
    args = parser.parse_args()
    if args.base == "" or args.change == "":
        raise ValueError("--base and --change cannot be empty")
    if args.change and not args.base:
        parser.error("--change requires --base")
    if args.base and args.action != "init":
        parser.error("--base requires init")
    if args.mode_only and args.action != "preview":
        parser.error("--mode-only can only be used with preview")
    if args.committed and args.action != "check":
        parser.error("--committed can only be used with check")

    path = Path(git("rev-parse", "--show-toplevel").rstrip("\n")) / NAME
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("The configuration must be a regular file.")
    original = path.read_bytes() if path.exists() else None
    if original is None and args.action == "check":
        raise ValueError(f"Missing file {path}. Run init first.")

    template = TEMPLATE.read_bytes()
    expected = tomllib.loads((original or b"").decode())
    missing = []
    complete(expected, tomllib.loads(template.decode()), missing)
    if args.mode_only:
        print(expected["mode"])
        return
    if args.base:
        base = git("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").strip()
        git("merge-base", "--is-ancestor", base, "HEAD")
        branch = git("symbolic-ref", "--short", "HEAD").strip()
    if missing:
        if args.action == "check":
            raise ValueError(f"Missing settings: {', '.join(missing)}. Run init.")
        content = template
        if original:
            document = tomlkit.parse(original.decode())
            fill(document, expected)
            content = tomlkit.dumps(document).encode()
        if tomllib.loads(content.decode()) != expected:
            raise ValueError("Could not preserve the original settings. No changes were written.")
        if args.action == "preview":
            print(content.decode(), end="")
            return
        save(path, original, content)
    if args.action == "preview":
        print(original.decode(), end="")
        return
    if args.base:
        print(json.dumps({"waffle_init": 1, "worktree": str(path.parent.resolve()),
                          "branch": branch,
                          "base": base, "change": args.change}))
    if args.committed:
        if git("-C", str(path.parent), "show", f"HEAD:{NAME}") != original.decode().replace("\r\n", "\n"):
            raise ValueError("The worktree settings differ from HEAD.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TOMLKitError) as error:
        sys.exit(f"{NAME} validation failed: {error}")
