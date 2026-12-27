import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/waffle-flow/scripts/config.py"


class ConfigTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / ".waffle-flow.toml"
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True)

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        if args[0] != "preview" or not ok:
            self.assertEqual(result.stdout, "")
        if ok:
            self.assertEqual(result.stderr, "")
            return result.stdout
        self.assertTrue(result.stderr.strip())
        return result.stderr

    def test_defaults_and_idempotence(self):
        self.cli("check", ok=False)
        self.assertFalse(self.file.exists())
        self.cli("init")
        config = tomllib.loads(self.file.read_text())
        self.assertEqual(config["mode"], "assisted")
        self.assertEqual(config["remote"], dict(push=False, request="off", merge=False, sync_base=True))
        self.assertEqual(config["roles"], {role: dict(model="inherit", reasoning="inherit")
                         for role in ("coordinator", "implementer", "reviewer")})
        before = self.file.stat().st_mtime_ns
        self.cli("init")
        self.cli("check")
        self.assertEqual(before, self.file.stat().st_mtime_ns)

    def test_legacy_mode_only(self):
        self.file.write_text('mode = "autonomous"')
        self.cli("init")
        self.cli("check")
        self.assertEqual(tomllib.loads(self.file.read_text())["mode"], "autonomous")

    def test_mode_only(self):
        self.file.write_text('mode = "full-auto"')
        self.assertEqual(self.cli("preview", "--mode-only"), "full-auto\n")
        self.assertEqual(self.file.read_text(), 'mode = "full-auto"')
        self.file.write_text('remote.push = 1')
        self.assertIn("remote.push", self.cli("preview", "--mode-only", ok=False))

    def test_upgrade(self):
        for original in ['mode = "full-auto" # keep\n[remote]\npush = true\n[roles.reviewer]\nmodel = "custom"',
                         'mode = "full-auto" # keep\nremote = {push=true}\nroles.reviewer.model = "custom"']:
            self.file.write_text(original)
            self.assertIn("remote.merge", self.cli("check", ok=False))
            self.assertEqual(self.file.read_text(), original)
            self.cli("init")
            self.cli("check")
            self.assertIn("# keep", self.file.read_text())
            data = tomllib.loads(self.file.read_text())
            self.assertEqual(data["mode"], "full-auto")
            self.assertTrue(data["remote"]["push"])
            self.assertEqual(data["roles"]["reviewer"]["model"], "custom")

    def test_invalid_never_rewritten(self):
        for bad in ['mode =', 'mode="auto"', 'remote.push=1', 'remote.request="yes"',
                    'roles.reviewer.model=" "', 'roles.implementer=false', 'remote.puhs=true']:
            self.file.write_text(bad)
            self.cli("init", ok=False)
            self.assertEqual(self.file.read_text(), bad)

    def test_preview_and_worktree(self):
        self.assertEqual(self.cli("preview", "--mode-only"), "assisted\n")
        self.assertEqual(tomllib.loads(self.cli("preview"))["mode"], "assisted")
        self.assertFalse(self.file.exists())
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--allow-empty", "-qm", "base")
        base = self.root
        self.git("worktree", "add", "-q", "-b", "feature", "feature")
        self.root = base / "feature"
        self.cli("init")
        self.cli("check")
        self.assertTrue((self.root / self.file.name).is_file())
        self.assertFalse(self.file.exists())

    def test_failed_binding_does_not_write_settings(self):
        for base in ("", "invalid"):
            self.cli("init", "--base", base, ok=False)
            self.assertFalse(self.file.exists())
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--allow-empty", "-qm", "base")
        self.git("switch", "--detach", "-q")
        original = 'mode = "autonomous"'
        self.file.write_text(original)
        self.cli("init", "--base", "HEAD", ok=False)
        self.assertEqual(self.file.read_text(), original)

    def test_symlink(self):
        target = self.root / "settings"
        target.write_text("")
        self.file.symlink_to(target)
        self.cli("init", ok=False)
        self.assertEqual(target.read_text(), "")

    def test_delivery(self):
        self.cli("init")
        self.cli("check", "--committed", ok=False)
        self.git("add", self.file.name)
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "config")
        self.cli("check", "--committed")
        self.file.write_text(self.file.read_text().replace("assisted", "autonomous"))
        self.cli("check", "--committed", ok=False)
