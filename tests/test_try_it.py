import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


class GitSelfTestTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="easy-github-first-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.scripts = self.root / "安装 scripts"
        self.scripts.mkdir()
        source = Path(__file__).resolve().parents[1] / "prototype"
        shutil.copy(source / "try_it.py", self.scripts)
        self.temp = self.root / "临时 目录"
        self.temp.mkdir()

    def invoke(self, **env):
        run = subprocess.run([sys.executable, str(self.scripts / "try_it.py")],
                             cwd=self.root, env={**os.environ, "TMPDIR": str(self.temp), **env},
                             capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(list(self.temp.iterdir()), [])
        self.assertFalse((self.scripts / "__pycache__").exists())
        self.assertEqual(run.stderr, "")
        return run.returncode, json.loads(run.stdout)

    def test_standalone_check_ignores_callers_repository_and_git_configuration(self):
        title = self.root / "title.txt"
        title.write_text("Personal notes", encoding="utf-8")
        config = self.root / "config"
        config.write_text("[commit]\n  gpgSign = true\n[gpg]\n  program = /missing\n",
                          encoding="utf-8")
        code, report = self.invoke(GIT_CONFIG_GLOBAL=str(config), GIT_DIR=str(self.root / ".git"),
                                   GIT_WORK_TREE=str(self.root), GIT_INDEX_FILE=str(self.root / "index"),
                                   GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="protocol.file.allow",
                                   GIT_CONFIG_VALUE_0="never")
        self.assertEqual(code, 0, report)
        self.assertEqual(report, {"status": "passed", "mode": "local_git"})
        self.assertEqual(title.read_text(encoding="utf-8"), "Personal notes")
        self.assertFalse((self.root / ".git").exists())
        self.assertFalse((self.root / "index").exists())

    def test_check_ignores_global_ignore_rules_and_attributes(self):
        config = self.root / "personal" / "git"
        config.mkdir(parents=True)
        (config / "ignore").write_text("*.txt\n")
        (config / "attributes").write_text("*.txt export-ignore\n")
        code, report = self.invoke(XDG_CONFIG_HOME=str(config.parent))
        self.assertEqual(code, 0, report)
        self.assertEqual(report["mode"], "local_git")

    def test_check_works_in_a_symlinked_temporary_directory(self):
        alias = self.root / "temp link"
        alias.symlink_to(self.temp, target_is_directory=True)
        code, report = self.invoke(TMPDIR=str(alias))
        self.assertEqual(code, 0, report)
        self.assertEqual(report["status"], "passed")
        self.assertTrue(alias.is_symlink())

    def check_incomplete_git_command(self, command, expected):
        # A successful exit alone is insufficient evidence of a working Git.
        fake = self.root / "git"
        real = shlex.quote(shutil.which("git"))
        fake.write_text(f'#!/bin/sh\n[ "$1" = "{command}" ] && exit 0\nexec {real} "$@"\n')
        fake.chmod(0o755)
        code, report = self.invoke(PATH=str(self.root))
        self.assertNotEqual(code, 0)
        self.assertEqual(report["error"]["code"], "example_failed")
        self.assertIn(expected, report["error"]["message"])

    def test_check_verifies_saved_content(self):
        self.check_incomplete_git_command("show", "save")

    def test_check_detects_missing_diff(self):
        self.check_incomplete_git_command("diff", "detect")

    def test_check_verifies_recovery(self):
        self.check_incomplete_git_command("restore", "restore")

    def test_missing_git_and_failed_git_do_not_report_success_or_leave_files(self):
        code, report = self.invoke(PATH=str(self.root))
        self.assertNotEqual(code, 0)
        self.assertEqual(report["error"]["code"], "missing_git")
        fake = self.root / "git"
        fake.write_text("#!/bin/sh\necho 'Example interrupted' >&2\nexit 1\n", encoding="utf-8")
        fake.chmod(0o755)
        code, report = self.invoke(PATH=str(self.root))
        self.assertNotEqual(code, 0)
        self.assertEqual(report["error"], {"code": "example_failed", "message": "Example interrupted"})


if __name__ == "__main__":
    unittest.main()
