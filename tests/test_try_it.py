import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class FirstExampleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="easy-github-first-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.scripts = self.root / "安装 scripts"
        self.scripts.mkdir()
        source = Path(__file__).resolve().parents[1] / "prototype"
        for script in ("try_it.py", "newgit.py"):
            shutil.copy(source / script, self.scripts)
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

    def test_standalone_example_ignores_callers_repository_and_git_configuration(self):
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
        self.assertEqual(report, {"status": "passed", "mode": "local_example",
                                  "original": "Hello", "delivered": "Welcome", "draft": "Draft"})
        self.assertEqual(title.read_text(encoding="utf-8"), "Personal notes")
        self.assertFalse((self.root / ".git").exists())
        self.assertFalse((self.root / "index").exists())

    def test_example_ignores_global_ignore_rules_and_attributes(self):
        config = self.root / "personal" / "git"
        config.mkdir(parents=True)
        (config / "ignore").write_text("*.txt\n")
        (config / "attributes").write_text("*.txt export-ignore\n")
        code, report = self.invoke(XDG_CONFIG_HOME=str(config.parent))
        self.assertEqual(code, 0, report)
        self.assertEqual(report["delivered"], "Welcome")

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
