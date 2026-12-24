"""First-use walkthrough with installed files only. Edits here are local fixtures."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prototype"))
from local import LocalVersions, find_folder, scan


class BakeryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "全新 用户"
        self.home.mkdir()
        self.library = self.home / "Easy GitHub"
        self.source = self.library / "Bakery"
        self.skill = self.home / ".codex/skills/easy-github"
        self.env = {"HOME": str(self.home), "LANG": "en_US.UTF-8", "PATH": os.environ["PATH"]}

    def cli(self, script, *args, error=False):
        result = subprocess.run([sys.executable, str(script), *args], cwd=self.home, env=self.env,
                                capture_output=True, encoding="utf-8", timeout=45)
        self.assertEqual(result.returncode, int(error), result.stdout + result.stderr)
        return json.loads(result.stdout or result.stderr)

    def invoke(self, *args, **kwargs):
        return self.cli(self.skill / "scripts/local.py", *args, **kwargs)

    def task(self, command, *args, **kwargs):
        return self.invoke("--source", self.source, command, "--work", self.work, *args, **kwargs)

    def preview(self, result, heading):
        page = Path(result["preview"])
        text = page.read_text()
        self.assertIn('lang="zh-CN"', text)
        data = json.loads(re.search(r'id="data">(.*?)</script>', text)[1])
        self.assertEqual(data["selected"], "draft")
        self.assertIn("<h1>" + heading + "</h1>", data["versions"][-1]["files"][0]["html"])
        self.assertIn("09:00", text)
        self.assertIn("生成于", text)
        return page

    def test_install_edit_reopen_recover_and_take_a_copy(self):
        result = self.cli(ROOT / "scripts/install_skill.py", "--target", "codex", "--bakery",
                          "--lang", "zh-CN")
        self.assertEqual(result["example"]["status"], "passed")
        first = result["bakery"]
        self.assertEqual(first["status"], "created")
        self.assertEqual(Path(first["source"]), self.source)
        self.work = first["work_id"]
        page = Path(first["workspace"]) / "index.html"
        self.assertEqual(list(self.source.iterdir()), [self.source / "index.html"])
        original = page.read_text()
        original_preview = self.preview(first, "小麦面包房")
        original_bytes = original_preview.read_bytes()

        page.write_text(original.replace("<h1>小麦面包房", "<h1>欢迎光临"))
        changed = self.task("edited", "--attempt", "1", "--lang", "zh-CN")
        fresh = self.preview(changed, "欢迎光临")
        saved = self.task("save", "--attempt", "1", "--label", "欢迎版", "--handoff", "--lang", "zh-CN")
        named = self.preview(saved, "欢迎光临")
        page.write_text(original.replace("<h1>小麦面包房", "<h1>今日面包已出炉"))
        late = self.task("edited", "--attempt", "1", "--lang", "zh-CN")
        later = self.preview(late, "今日面包已出炉")
        stale = self.task("export", "--version", "draft", "--attempt", "1", "--handoff",
                          "--fingerprint", changed["fingerprint"], error=True)
        self.assertEqual(stale["error"]["code"], "draft_changed")

        # Reopen without knowing any path or ID.
        resumed = self.invoke("bakery", "--lang", "zh-CN")
        self.assertEqual(resumed["status"], "resumed")
        self.assertEqual(resumed["work_id"], self.work)
        self.assertEqual(resumed["versions"][1]["label"], "欢迎版")
        reopen = self.preview(resumed, "今日面包已出炉")
        keep = self.task("export", "--version", saved["version"]["id"])
        self.assertIn("<h1>欢迎光临</h1>", Path(keep["entrypoint"]).read_text())
        self.assertIn("今日面包已出炉", page.read_text())

        restored = self.task("restore", "--version", saved["version"]["id"], "--attempt", "1",
                             "--handoff", "--lang", "zh-CN")
        final = self.preview(restored, "欢迎光临")
        self.assertEqual(len({original_preview, fresh, named, later, reopen, final}), 6)
        self.assertEqual(original_preview.read_bytes(), original_bytes)
        self.assertEqual(restored["backup"]["fingerprint"], late["fingerprint"])
        self.assertEqual(self.task("edited", "--attempt", "1", error=True)["error"]["code"], "stale_attempt")
        taken = self.task("export", "--version", "draft", "--attempt", "2", "--handoff",
                          "--fingerprint", restored["fingerprint"])
        folder = Path(taken["destination"])
        self.assertNotEqual(folder, Path(keep["destination"]))
        self.assertEqual(list(folder.iterdir()), [folder / "index.html"])
        self.assertEqual((self.source / "index.html").read_text(), original)
        self.assertEqual(taken["fingerprint"], saved["version"]["fingerprint"])
        # Move just the exported page away from the installation and all state.
        move = self.home / "成品"
        folder.rename(move)
        self.assertEqual((move / "index.html").read_bytes(), Path(keep["entrypoint"]).read_bytes())
        self.assertNotIn("Easy GitHub", (move / "index.html").read_text())

    def test_archive_is_portable_and_existing_sample_survives_reopening_in_another_language(self):
        with zipfile.ZipFile(ROOT / "dist/easy-github.skill") as archive:
            archive.extractall(self.skill.parent)
        info = self.invoke("bakery")
        page = Path(info["workspace"]) / "index.html"
        self.assertIn("<h1>Wheat Bakery</h1>", page.read_text())
        page.write_text("Personal draft")
        reopened = self.invoke("bakery", "--lang", "zh-CN")
        self.assertEqual(reopened["workspace"], info["workspace"])
        self.assertEqual(page.read_text(), "Personal draft")
        self.assertIn("Personal draft", Path(reopened["preview"]).read_text())
        self.assertFalse((self.skill / "scripts/__pycache__").exists())

    def test_git_managed_home_can_use_an_independent_practice_library(self):
        subprocess.run(["git", "init", "-q", str(self.home)], check=True, env=self.env)
        self.skill = ROOT / "skills/easy-github"
        self.assertEqual(self.invoke("bakery", error=True)["error"]["code"], "library_in_repository")
        self.assertFalse(self.library.exists())
        self.assertEqual(self.invoke("bakery", "--library", self.home / "nested",
                                     error=True)["error"]["code"], "library_in_repository")
        self.assertFalse((self.home / "nested").exists())
        self.skill = self.home / ".codex/skills/easy-github"
        library = self.home.parent / "My bakery lessons"
        opening = self.cli(ROOT / "scripts/install_skill.py", "--target", "codex", "--bakery",
                           "--library", library)["bakery"]
        self.assertEqual(opening["source"], str(library / "Bakery"))
        self.assertEqual(opening["state"], str(library / "Bakery.handoff"))
        self.assertEqual(self.invoke("bakery", "--library", library)["work_id"], opening["work_id"])
        self.work = opening["work_id"]
        self.source = Path(opening["source"])
        result = self.task("export", "--version", opening["versions"][0]["id"])
        self.assertEqual(Path(result["destination"]), library / "Exports/Bakery")
        self.assertFalse(self.library.exists())

    def test_unknown_folder_and_links_are_never_replaced(self):
        self.skill = ROOT / "skills/easy-github"
        self.source.mkdir(parents=True)
        file = self.source / "index.html"
        file.write_text("mine")
        result = self.invoke("bakery", error=True)
        self.assertEqual(result["error"]["code"], "sample_conflict")
        self.assertEqual(file.read_text(), "mine")
        self.assertFalse((self.library / "Bakery.handoff").exists())
        self.library.rename(self.home / "original")
        self.library.symlink_to(self.home / "original")
        self.assertEqual(self.invoke("bakery", error=True)["error"]["code"], "sample_conflict")
        self.assertEqual(file.read_text(), "mine")

    def test_preview_failure_does_not_undo_or_duplicate_a_recorded_save(self):
        self.source.mkdir(parents=True)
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
