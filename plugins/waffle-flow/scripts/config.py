# /// script
# requires-python = ">=3.11"
# dependencies = ["tomlkit==0.13.3"]
# ///
"""Initialize or check the current Git worktree's Waffle Flow settings."""
import argparse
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
        raise ValueError(result.stderr.strip() or "Git 檢查失敗")
    return result.stdout


def complete(data, defaults, missing, prefix=""):
    """Validate existing values before changing the document on disk."""
    for key in data.keys() - defaults.keys():
        raise ValueError(f"未知設定 {prefix}{key}")
    for key, default in defaults.items():
        field = prefix + key
        if key not in data:
            missing.append(field)
            data[key] = default
            continue
        value = data[key]
        if type(value) is not type(default):
            raise ValueError(f"{field} 需要 {type(default).__name__}")
        if isinstance(default, dict):
            complete(value, default, missing, field + ".")
        elif field in OPTIONS and value not in OPTIONS[field]:
            raise ValueError(f"{field} 必須是 {' | '.join(OPTIONS[field])}")
        elif isinstance(value, str) and not value.strip():
            raise ValueError(f"{field} 不得空白")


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
                raise ValueError("設定已變更，請重試")
            pending.chmod(path.stat().st_mode & 0o777)
            pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "check", "preview"])
    parser.add_argument("--committed", action="store_true", help="require settings in HEAD")
    parser.add_argument("--mode-only", action="store_true", help="preview only the project mode")
    args = parser.parse_args()
    if args.mode_only and args.action != "preview":
        parser.error("--mode-only 僅適用於 preview")
    if args.committed and args.action != "check":
        parser.error("--committed 僅適用於 check")

    path = Path(git("rev-parse", "--show-toplevel").rstrip("\n")) / NAME
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("必須是一般檔案")
    original = path.read_bytes() if path.exists() else None
    if original is None and args.action == "check":
        raise ValueError(f"缺少 {path}，請先執行 init")

    template = TEMPLATE.read_bytes()
    expected = tomllib.loads((original or b"").decode())
    missing = []
    complete(expected, tomllib.loads(template.decode()), missing)
    if args.mode_only:
        print(expected["mode"])
        return
    if missing:
        if args.action == "check":
            raise ValueError(f"缺少 {', '.join(missing)}，請執行 init")
        content = template
        if original:
            document = tomlkit.parse(original.decode())
            fill(document, expected)
            content = tomlkit.dumps(document).encode()
        if tomllib.loads(content.decode()) != expected:
            raise ValueError("無法保留原設定，未寫入")
        if args.action == "preview":
            print(content.decode(), end="")
            return
        save(path, original, content)
    if args.action == "preview":
        print(original.decode(), end="")
        return
    if args.committed:
        if git("-C", str(path.parent), "show", f"HEAD:{NAME}") != original.decode().replace("\r\n", "\n"):
            raise ValueError("工作樹設定與 HEAD 不符")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TOMLKitError) as error:
        sys.exit(f"{NAME} 驗證失敗：{error}")
