"""Exercise the Git commands supplied to the agent in both Skill languages."""

import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/easy-github"
GUIDES = (SKILL / "SKILL.md", SKILL / "references/zh-CN/skill.md")


def git_in(repo):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(HOME=str(repo), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TEMPLATE_DIR="", GIT_ALLOW_PROTOCOL="", LC_ALL="C")

    def git(*args):
        return subprocess.run(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", *args],
            cwd=repo, env=env, capture_output=True, check=True, timeout=15,
        ).stdout

    return git


def instructions(guide, operation, placeholder):
    pattern = rf"`git {operation} ((?:--[a-z-]+ )+)<{placeholder}>`"
    flags, = re.findall(pattern, guide.read_text(encoding="utf-8"))
    return shlex.split(flags)


class SkillSyncTests(unittest.TestCase):
    def test_fast_forward_preserves_partial_staging_with_autostash_enabled(self):
        for guide in GUIDES:
            with self.subTest(guide=guide), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory)
                git = git_in(repo)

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
                    ("checkout", *instructions(guide, "checkout", "target"), "release"),
                    ("merge", *instructions(guide, "merge", "verified-tip"), tip),
                ):
                    git(*command)
                    self.assertEqual(git("show", ":note"), b"staged")
                    self.assertEqual(note.read_bytes(), b"also unstaged")
                    self.assertEqual(git("stash", "list"), b"")
                self.assertEqual(git("branch", "--show-current").strip(), b"release")
                self.assertEqual(git("rev-parse", "HEAD").decode().strip(), tip)
                self.assertEqual((repo / "page").read_bytes(), b"selected")

    def test_named_local_save_can_restore_both_layers_on_original_version(self):
        for guide in GUIDES:
            with self.subTest(guide=guide), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory)
                git = git_in(repo)
                git("init", "-b", "release")
                page = repo / "page"
                page.write_bytes(b"before")
                (repo / ".gitignore").write_bytes(b"settings\n")
                git("add", "page", ".gitignore")
                git("commit", "-m", "test: create baseline")
                original = git("rev-parse", "HEAD")
                git("switch", "-c", "incoming")
                page.write_bytes(b"selected")
                git("commit", "-am", "test: update the same file")
                tip = git("rev-parse", "HEAD").decode().strip()
                git("switch", "-c", "task", "release")
                page.write_bytes(b"prior edit")
                git("stash", "push", "-m", "prior")
                prior = git("rev-parse", "refs/stash")
                (repo / "settings").write_bytes(b"private")
                (repo / "notes").write_bytes(b"untracked")
                page.write_bytes(b"staged")
                git("add", "page")
                page.write_bytes(b"also unstaged")
                commands = re.findall(r"`git (stash (?:create|store)[^`]*)`", guide.read_text(encoding="utf-8"))
                create, store = commands
                saved = git(*shlex.split(create)).decode().strip()
                self.assertTrue(saved)
                git(*shlex.split(store.replace("<id>", saved).replace("<label>", "unfinished-page")))
                self.assertEqual(git("rev-parse", "refs/stash").decode().strip(), saved)
                self.assertEqual(git("rev-parse", saved + "^1"), original)
                self.assertEqual(git("show", saved + "^2:page"), git("show", ":page"))
                self.assertEqual(git("show", saved + ":page"), page.read_bytes())
                self.assertEqual(len(git("rev-list", "--parents", "-1", saved).split()), 3)
                self.assertEqual(git("ls-tree", "--name-only", saved), b".gitignore\npage\n")
                # Storing a save does not remove the original overlap.
                self.assertEqual(git("diff", "--name-only", "HEAD", tip), b"page\n")
                self.assertEqual(git("diff", "--name-only", "HEAD"), b"page\n")
                git("restore", "--source=HEAD", "--staged", "--worktree", "--", "page")
                self.assertEqual(page.read_bytes(), b"before")
                self.assertEqual(git("diff", "--name-only", "HEAD"), b"")
                self.assertEqual(git("diff", "--cached", "--name-only"), b"")
                git("checkout", *instructions(guide, "checkout", "target"), "release")
                git("merge", *instructions(guide, "merge", "verified-tip"), tip)
                self.assertEqual(page.read_bytes(), b"selected")
                self.assertEqual(git("rev-parse", "refs/stash").decode().strip(), saved)

                # Separately exercise recovery on the original version.
                git("switch", "task")
                git("stash", "apply", "--index", saved)
                self.assertEqual(git("show", ":page"), b"staged")
                self.assertEqual(page.read_bytes(), b"also unstaged")
                self.assertEqual(git("rev-parse", "stash@{1}"), prior)
                self.assertIn(b"unfinished-page", git("stash", "list"))
                self.assertEqual((repo / "settings").read_bytes(), b"private")
                self.assertEqual((repo / "notes").read_bytes(), b"untracked")

    def test_ignored_files_block_checkout_and_fast_forward(self):
        for guide in GUIDES:
            for operation in ("checkout", "merge"):
                with self.subTest(guide=guide, operation=operation), tempfile.TemporaryDirectory() as directory:
                    repo = Path(directory)
                    git = git_in(repo)
                    git("init", "-b", "release")
                    settings = repo / "本地设置"
                    (repo / ".gitignore").write_text(settings.name + "\n", encoding="utf-8")
                    git("add", ".gitignore")
                    git("commit", "-m", "test: ignore local settings")
                    original = git("rev-parse", "HEAD")
                    git("switch", "-c", "incoming")
                    settings.write_bytes(b"incoming")
                    git("add", "--force", settings.name)
                    git("commit", "-m", "test: track incoming settings")
                    tip = git("rev-parse", "HEAD").decode().strip()
                    git("switch", "release")
                    settings.write_bytes(b"private")
                    git("check-ignore", settings.name)

                    with self.assertRaises(subprocess.CalledProcessError) as failure:
                        if operation == "checkout":
                            git("checkout", *instructions(guide, "checkout", "target"), "incoming")
                        else:
                            git("merge", *instructions(guide, "merge", "verified-tip"), tip)
                    self.assertIn(b"overwritten", failure.exception.stderr)
                    self.assertEqual(git("branch", "--show-current").strip(), b"release")
                    self.assertEqual(git("rev-parse", "HEAD"), original)
                    self.assertEqual(git("status", "--porcelain"), b"")
                    self.assertEqual(settings.read_bytes(), b"private")

    def test_fast_forward_refuses_diverged_history(self):
        for guide in GUIDES:
            with self.subTest(guide=guide), tempfile.TemporaryDirectory() as directory:
                git = git_in(Path(directory))
                git("init", "-b", "release")
                git("commit", "--allow-empty", "-m", "test: create baseline")
                git("switch", "-c", "incoming")
                git("commit", "--allow-empty", "-m", "test: incoming commit")
                tip = git("rev-parse", "HEAD").decode().strip()
                git("switch", "release")
                git("commit", "--allow-empty", "-m", "test: local commit")
                original = git("rev-parse", "HEAD")

                with self.assertRaises(subprocess.CalledProcessError) as failure:
                    git("merge", *instructions(guide, "merge", "verified-tip"), tip)
                self.assertIn(b"fast-forward", failure.exception.stderr)
                self.assertEqual(git("rev-parse", "HEAD"), original)
                self.assertEqual(git("status", "--porcelain"), b"")
