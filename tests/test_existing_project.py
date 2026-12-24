"""Use a pre-existing folder with the installed Skill. Edits are local fixtures."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prototype"))
from local import LocalVersions, find_folder, scan


class ExistingProjectTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "全新 用户"
        self.home.mkdir()
        self.source = self.home / "我的 项目"
        self.source.mkdir()
        self.original = "<h1>项目主页</h1><p>联系方式</p>"
        (self.source / "index.html").write_text(self.original)
        (self.source / ".env").write_text("private fixture")
        self.skill = self.home / ".codex/skills/easy-github"
        # Use the real installer without invoking the developer's Codex.
        binaries = self.home.parent / "bin"
        binaries.mkdir()
        (binaries / "git").symlink_to(shutil.which("git"))
        (binaries / "python3").symlink_to(sys.executable)
        self.env = {"HOME": str(self.home), "LANG": "en_US.UTF-8", "PATH": str(binaries)}

    def cli(self, script, *args, error=False):
        result = subprocess.run([sys.executable, str(script), *args], cwd=self.source, env=self.env,
                                capture_output=True, encoding="utf-8", timeout=45)
        self.assertEqual(result.returncode, int(error), result.stdout + result.stderr)
        return json.loads(result.stdout or result.stderr)

    def invoke(self, *args, **kwargs):
        return self.cli(self.skill / "scripts/local.py", *args, **kwargs)

    def begin(self):
        info = self.invoke("inspect")
        self.assertEqual(info["status"], "new")
        self.assertEqual(Path(info["source"]), self.source)
        self.assertEqual(info["files"], ["index.html"])
        self.assertFalse(Path(info["state"]).exists())
        first = self.invoke("begin", "--title", "修改标题", "--tool", "fixture",
                            "--fingerprint", info["fingerprint"])
        self.work = first["id"]
        return first

    def task(self, command, *args, **kwargs):
        return self.invoke(command, "--work", self.work, *args, **kwargs)

    def preview(self, result, heading):
        page = Path(result["preview"])
        text = page.read_text()
        self.assertIn('lang="zh-CN"', text)
        data = json.loads(re.search(r'id="data">(.*?)</script>', text)[1])
        self.assertEqual(data["selected"], "draft")
        self.assertIn("<h1>" + heading + "</h1>", data["versions"][-1]["files"][0]["html"])
        self.assertIn("联系方式", data["versions"][-1]["files"][0]["html"])
        self.assertIn("生成于", text)
        return page

    def test_install_edit_reopen_recover_and_take_a_copy(self):
        result = self.cli(ROOT / "scripts/install_skill.py", "--target", "codex", "--try-it")
        self.assertEqual(result["status"], "installed")
        self.assertEqual(result["example"]["status"], "passed")
        self.assertEqual(set(self.home.iterdir()), {self.source, self.home / ".codex"})
        first = self.begin()
        start = self.task("history")
        guard = self.task("before-edit", "--attempt", "1", "--fingerprint", start["fingerprint"], "--handoff")
        self.assertEqual(guard["status"], "protected")
        self.assertEqual(guard["version"], first["original"])
        page = Path(guard["workspace"]) / "index.html"
        self.assertEqual(page.read_text(), self.original)
        self.assertFalse((page.parent / ".env").exists())
        original_preview = self.preview(self.task("preview", "--lang", "zh-CN"), "项目主页")
        original_bytes = original_preview.read_bytes()

        page.write_text(self.original.replace("项目主页", "项目介绍"))
        changed = self.task("edited", "--attempt", "1", "--lang", "zh-CN")
        fresh = self.preview(changed, "项目介绍")
        saved = self.task("save", "--attempt", "1", "--label", "介绍版", "--handoff", "--lang", "zh-CN")
        named = self.preview(saved, "项目介绍")
        self.task("before-edit", "--attempt", "1", "--fingerprint", saved["fingerprint"], "--handoff")
        page.write_text(self.original.replace("项目主页", "最近更新"))
        late = self.task("edited", "--attempt", "1", "--lang", "zh-CN")
        self.assertEqual(late["before_edit"], saved["version"]["id"])
        later = self.preview(late, "最近更新")
        stale = self.task("export", "--version", "draft", "--attempt", "1", "--handoff",
                          "--fingerprint", changed["fingerprint"], error=True)
        self.assertEqual(stale["error"]["code"], "draft_changed")

        # Rediscover the draft from the open project, without prior task IDs.
        task, = self.invoke("inspect")["tasks"]
        self.assertEqual(task["title"], "修改标题")
        self.assertEqual(task["saved_versions"], 1)
        self.work = task["id"]
        resumed = self.task("preview", "--lang", "zh-CN")
        self.assertEqual(resumed["workspace"], first["workspace"])
        self.assertEqual(resumed["versions"][1]["label"], "介绍版")
        reopen = self.preview(resumed, "最近更新")
        keep = self.task("export", "--version", saved["version"]["id"])
        self.assertIn("<h1>项目介绍</h1>", Path(keep["entrypoint"]).read_text())
        self.assertIn("最近更新", page.read_text())

        restored = self.task("restore", "--version", saved["version"]["id"], "--attempt", "1",
                             "--handoff", "--lang", "zh-CN")
        final = self.preview(restored, "项目介绍")
        self.assertEqual(len({original_preview, fresh, named, later, reopen, final}), 6)
        self.assertEqual(original_preview.read_bytes(), original_bytes)
        self.assertEqual(restored["backup"]["fingerprint"], late["fingerprint"])
        self.assertEqual(self.task("edited", "--attempt", "1", error=True)["error"]["code"], "stale_attempt")
        taken = self.task("export", "--version", "draft", "--attempt", "2", "--handoff",
                          "--fingerprint", restored["fingerprint"])
        folder = Path(taken["destination"])
        self.assertNotEqual(folder, Path(keep["destination"]))
        self.assertEqual(list(folder.iterdir()), [folder / "index.html"])
        self.assertEqual({p.name: p.read_text() for p in self.source.iterdir()},
                         {"index.html": self.original, ".env": "private fixture"})
        self.assertEqual(taken["fingerprint"], saved["version"]["fingerprint"])
        # Move just the exported page away from the installation and all state.
        move = self.home / "成品"
        folder.rename(move)
        self.assertEqual((move / "index.html").read_bytes(), Path(keep["entrypoint"]).read_bytes())
        self.assertNotIn("Easy GitHub", (move / "index.html").read_text())

    def test_portable_archive_keeps_the_draft_when_switching_languages(self):
        with zipfile.ZipFile(ROOT / "dist/easy-github.skill") as archive:
            archive.extractall(self.skill.parent)
        info = self.begin()
        page = Path(info["workspace"]) / "index.html"
        english = self.task("preview")
        self.assertIn('lang="en"', Path(english["preview"]).read_text())
        page.write_text("Personal draft")
        reopened = self.task("preview", "--lang", "zh-CN")
        self.assertEqual(reopened["workspace"], info["workspace"])
        self.assertEqual(page.read_text(), "Personal draft")
        self.assertIn("Personal draft", Path(reopened["preview"]).read_text())
        self.assertFalse((self.skill / "scripts/__pycache__").exists())

    def test_git_managed_home_can_export_the_selected_project_elsewhere(self):
        subprocess.run(["git", "init", "-q", str(self.home)], check=True, env=self.env)
        self.skill = ROOT / "skills/easy-github"
        (self.home / "unrelated").write_text("other content")
        opening = self.begin()
        self.assertFalse(Path(opening["state"]).is_relative_to(self.home))
        destination = self.home.parent / "成品"
        result = self.task("export", "--version", opening["original"]["id"], "--dest", destination)
        self.assertEqual(Path(result["destination"]), destination)
        self.assertEqual(list(destination.iterdir()), [destination / "index.html"])
        self.assertEqual((destination / "index.html").read_text(), self.original)

    def test_missing_folder_and_links_are_not_created_or_replaced(self):
        self.skill = ROOT / "skills/easy-github"
        missing = self.home / "missing"
        link = self.home / "alias"
        link.symlink_to(self.source, target_is_directory=True)
        for path in (missing, link, self.home):
            with self.subTest(path=path):
                report = self.invoke("--source", path, "inspect", error=True)
                self.assertEqual(report["error"]["code"], "folder_error")
        self.assertTrue(link.is_symlink())
        self.assertEqual(set(self.home.iterdir()), {self.source, link})
        self.assertEqual((self.source / "index.html").read_text(), self.original)

    def test_preview_failure_does_not_undo_or_duplicate_a_recorded_save(self):
        source = find_folder(self.source)
        store = LocalVersions(Path(source["state"]))
        job = store.begin(source, scan(self.source)["fingerprint"], "Example", "test")
        source = find_folder(self.source)
        with patch("local.render_preview", side_effect=OSError("display unavailable")):
            result = store.save_or_restore(source, job["id"], 1, True, label="Keep")
        self.assertEqual(result["status"], "saved")
        self.assertIn("unavailable", result["preview_error"])
        self.assertNotIn("preview", result)
        retry = store.history(source, job["id"], preview=True)
        self.assertEqual(len(retry["versions"]), 3)
        self.assertEqual(retry["versions"][1]["id"], result["version"]["id"])
