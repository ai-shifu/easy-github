"""Exercise the Git commands supplied to the agent in both Skill languages."""

import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/easy-github"


class SkillSyncTests(unittest.TestCase):
    def test_fast_forward_preserves_partial_staging_with_autostash_enabled(self):
        for guide in (SKILL / "SKILL.md", SKILL / "references/zh-CN/skill.md"):
            with self.subTest(guide=guide), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory)
                env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
                env.update(HOME=directory, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                           GIT_TEMPLATE_DIR="", GIT_ALLOW_PROTOCOL="")

                def git(*args):
                    return subprocess.run(
                        ["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", *args],
                        cwd=repo, env=env, capture_output=True, check=True, timeout=15,
                    ).stdout

                def instructions(operation, placeholder):
                    pattern = rf"`git {operation} ((?:--[a-z-]+ )+)<{placeholder}>`"
                    flags, = re.findall(pattern, guide.read_text(encoding="utf-8"))
                    return shlex.split(flags)

                git("init", "-b", "release")
                git("config", "merge.autoStash", "true")
                note = repo / "note"
                note.write_bytes(b"original")
                git("add", "note")
                git("commit", "-m", "test: create baseline")
                git("switch", "-c", "task")
                (repo / "page").write_bytes(b"selected")
                git("add", "page")
                git("commit", "-m", "test: add selected work")
                tip = git("rev-parse", "HEAD").decode().strip()
                note.write_bytes(b"staged")
                git("add", "note")
                note.write_bytes(b"also unstaged")

                for command in (
                    ("checkout", *instructions("checkout", "target"), "release"),
                    ("merge", *instructions("merge", "verified-tip"), tip),
                ):
                    git(*command)
                    self.assertEqual(git("show", ":note"), b"staged")
                    self.assertEqual(note.read_bytes(), b"also unstaged")
                    self.assertEqual(git("stash", "list"), b"")
                self.assertEqual(git("branch", "--show-current").strip(), b"release")
                self.assertEqual(git("rev-parse", "HEAD").decode().strip(), tip)
                self.assertEqual((repo / "page").read_bytes(), b"selected")
