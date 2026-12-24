"""Exercise the local command line in separate processes with disposable projects."""

import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest


LOCAL = Path(__file__).resolve().parents[1] / "prototype/local.py"


class LocalVersionsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="easy-local-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "我的 项目"
        self.source.mkdir()
        self.state = self.root / (self.source.name + ".handoff")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.root), XDG_CONFIG_HOME=str(self.root), GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_TEMPLATE_DIR="")

    def local(self, *args, source=None, state=None, error=None):
        command = [sys.executable, str(LOCAL), "--source", str(source or self.source)]
        if state is not None:
            command.extend(["--state", str(state)])
        result = subprocess.run(command + list(args), cwd=self.root, env=self.env,
                                capture_output=True, encoding="utf-8", timeout=20)
        self.assertEqual(result.returncode, int(bool(error)), result.stdout + result.stderr)
        data = json.loads(result.stdout)
        if error:
            self.assertEqual(data["error"]["code"], error)
        return data

    def begin(self, info, **kwargs):
        return self.local("begin", "--fingerprint", info["fingerprint"], "--title", "修改标题",
                          "--tool", "fixture", **kwargs)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                        *args], cwd=self.source, env=self.env, check=True, capture_output=True, timeout=15)

    def test_before_edit_protects_each_round_without_a_manual_save(self):
        (self.source / "note").write_text("original")
        work = self.begin(self.local("inspect"))
        task = ["--work", work["id"]]
        draft = Path(work["workspace"])

        def protect(history):
            return self.local("before-edit", *task, "--attempt", str(history["attempt"]),
                              "--fingerprint", history["fingerprint"], "--handoff")

        first = protect(self.local("history", *task))
        self.assertEqual(first["status"], "protected")
        self.assertEqual(first["version"], work["original"])
        self.assertEqual(first["workspace"], str(draft))
        (draft / "note").write_text("first edit")
        (draft / ".env").write_text("private")
        edited = self.local("edited", *task, "--attempt", "1")
        self.assertEqual(edited["before_edit"], work["original"]["id"])

        second = protect(edited)
        checkpoint = second["version"]
        self.assertEqual(checkpoint["kind"], "checkpoint")
        self.assertEqual(checkpoint["fingerprint"], edited["fingerprint"])
        self.assertIn(".env", [item["path"] for item in second["excluded"]])
        self.assertEqual(protect(edited)["version"], checkpoint)
        (draft / "note").write_text("second edit")
        history = self.local("history", *task)
        self.assertEqual(history["before_edit"], checkpoint["id"])
        self.assertEqual([v["kind"] for v in history["versions"]], ["original", "checkpoint", "draft"])
        restored = self.local("restore", *task, "--attempt", "1", "--handoff",
                              "--version", history["before_edit"])
        active = Path(restored["workspace"])
        self.assertEqual((active / "note").read_text(), "first edit")
        self.assertFalse((active / ".env").exists())
        self.assertEqual(restored["backup"]["fingerprint"], history["fingerprint"])
        current = self.local("history", *task)
        self.assertIsNone(current.get("before_edit"))
        self.assertEqual(protect(current)["version"], checkpoint)
        self.assertEqual((self.source / "note").read_text(), "original")

    def test_before_edit_checks_the_current_draft_and_reuses_the_latest_named_save(self):
        (self.source / "note").write_text("first")
        work = self.begin(self.local("inspect"))
        task = ["--work", work["id"]]
        draft = Path(work["workspace"]) / "note"
        saved = self.local("save", *task, "--attempt", "1", "--handoff", "--label", "keep")["version"]
        args = ["before-edit", *task, "--fingerprint", saved["fingerprint"]]
        self.local(*args, "--attempt", "1", error="handoff_required")
        self.local(*args, "--attempt", "2", "--handoff", error="stale_attempt")
        draft.write_text("changed")
        self.local(*args, "--attempt", "1", "--handoff", error="draft_changed")
        self.assertEqual(draft.read_text(), "changed")
        self.assertIsNone(self.local("history", *task).get("before_edit"))
        draft.write_text("first")
        result = self.local(*args, "--attempt", "1", "--handoff")
        self.assertEqual(result["version"], saved)
        self.assertEqual(len(self.local("history", *task)["versions"]), 3)

    def test_preview_save_restore_and_recover_the_previous_draft(self):
        page = "index.html"
        image = "图片\r样本.bin"
        original = "<h1>项目主页</h1>\r\n".encode()
        binary = b"\xff\x00\x13\r\n"
        (self.source / page).write_bytes(original)
        (self.source / ".gitattributes").write_text("*.html text eol=lf\n")
        (self.source / image).write_bytes(binary)
        (self.source / image).chmod(0o755)
        (self.source / ".env").write_text("private fixture")
        info = self.local("inspect")
        self.assertEqual(info["files"], [".gitattributes", page, image])
        self.assertFalse(self.state.exists())
        work = self.begin(info)
        draft = Path(work["workspace"])
        self.assertTrue(draft.is_relative_to(self.state))
        self.assertEqual(work["original"]["fingerprint"], info["fingerprint"])
        self.assertEqual((draft / page).read_bytes(), original)
        self.assertEqual((draft / image).read_bytes(), binary)
        self.assertTrue((draft / image).stat().st_mode & stat.S_IXUSR)
        self.assertFalse((draft / ".env").exists())

        task = ["--work", work["id"]]
        saved_page = "<h1>项目介绍</h1>"
        (draft / page).write_text(saved_page, encoding="utf-8")
        saved = self.local("save", *task, "--attempt", "1", "--handoff", "--label", "介绍版",
                           source=draft)["version"]
        current_page = "<h1>最近更新</h1>"
        (draft / page).write_text(current_page, encoding="utf-8")
        (draft / image).unlink()
        (draft / "new.txt").write_text("new")
        (draft / ".env").write_text("draft only")
        history = self.local("history", *task)
        self.assertEqual([v["kind"] for v in history["versions"]], ["original", "saved", "draft"])
        self.assertEqual(history["versions"][1]["label"], "介绍版")
        self.assertEqual(history["draft_matches"], [])
        preview = self.local("preview", *task, "--lang", "zh-CN", "--version", saved["id"])
        markup = Path(preview["preview"]).read_text(encoding="utf-8")
        self.assertIn('<html lang="zh-CN">', markup)
        for title in ("项目主页", "项目介绍", "最近更新"):
            self.assertIn(title, markup)
        self.assertNotIn("draft only", markup)

        restored = self.local("restore", *task, "--attempt", "1", "--handoff", "--version", saved["id"])
        active = Path(restored["workspace"])
        self.assertEqual(restored["previous_workspace"], str(draft))
        self.assertNotEqual(active, draft)
        self.assertEqual(restored["backup"]["kind"], "backup")
        self.assertEqual(restored["backup"]["fingerprint"], history["versions"][-1]["fingerprint"])
        self.assertEqual((active / page).read_text(encoding="utf-8"), saved_page)
        self.assertEqual((active / image).read_bytes(), binary)
        self.assertTrue((active / image).stat().st_mode & stat.S_IXUSR)
        self.assertFalse((active / "new.txt").exists())
        self.assertEqual((draft / ".env").read_text(), "draft only")
        self.assertEqual((draft / page).read_text(encoding="utf-8"), current_page)
        self.local("inspect", source=draft, error="stale_attempt")
        self.local("save", *task, "--attempt", "1", "--handoff", "--label", "旧版", error="stale_attempt")

        recovered = self.local("restore", *task, "--attempt", "2", "--handoff", "--version",
                               restored["backup"]["id"], source=active)
        latest = Path(recovered["workspace"])
        self.assertEqual((latest / page).read_text(encoding="utf-8"), current_page)
        self.assertFalse((latest / image).exists())
        self.assertFalse((latest / ".env").exists())
        self.assertEqual((latest / "new.txt").read_text(), "new")
        self.assertEqual(self.local("history", *task)["draft_matches"], [restored["backup"]["id"]])
        self.assertEqual((self.source / page).read_bytes(), original)
        self.assertEqual((self.source / image).read_bytes(), binary)
        self.assertEqual((self.source / ".env").read_text(), "private fixture")
        self.assertFalse((self.source / ".git").exists())

    def test_empty_folder_detects_changes_and_keeps_tasks_separate(self):
        info = self.local("inspect")
        self.assertEqual(info["files"], [])
        added = self.source / "unexpected"
        added.write_text("late edit")
        self.begin(info, error="folder_changed")
        self.assertFalse(self.state.exists())
        self.assertEqual(added.read_text(), "late edit")
        added.unlink()
        first = self.begin(info)
        second = self.begin(self.local("inspect"))
        self.assertEqual(first["file_count"], 0)
        draft = Path(first["workspace"]) / "note.txt"
        draft.write_text("unsaved")
        task = ["--work", first["id"], "--attempt", "1"]
        self.local("before-edit", *task, "--handoff", "--fingerprint", info["fingerprint"],
                   source=Path(second["workspace"]), error="wrong_task")
        self.local("save", *task, "--label", "keep", error="handoff_required")
        self.local("restore", *task, "--version", first["original"]["id"], error="handoff_required")
        self.local("restore", *task, "--handoff", "--version", second["original"]["id"],
                   error="invalid_version")
        self.assertEqual(draft.read_text(), "unsaved")
        history = self.local("history", "--work", first["id"])
        self.assertEqual([v["kind"] for v in history["versions"]], ["original", "draft"])
        self.assertEqual(history["attempt"], 1)

    def test_existing_repository_uses_disk_and_does_not_touch_the_index(self):
        self.git("init", "-b", "test")
        page = self.source / "index.html"
        removed = self.source / "removed"
        page.write_text("committed")
        removed.write_text("old")
        self.git("add", ".")
        self.git("commit", "-m", "fixture")
        page.write_text("staged")
        self.git("add", "index.html")
        page.write_text("on disk")
        removed.unlink()
        (self.source / "new").write_text("untracked")
        metadata = [self.source / ".git" / p for p in ("index", "HEAD", "refs/heads/test")]
        before = [p.read_bytes() for p in metadata]
        work = self.begin(self.local("inspect"))
        draft = Path(work["workspace"])
        self.assertEqual((draft / page.name).read_text(), "on disk")
        self.assertEqual((draft / "new").read_text(), "untracked")
        self.assertFalse((draft / removed.name).exists())
        self.assertEqual([p.read_bytes() for p in metadata], before)
        self.assertEqual(page.read_text(), "on disk")
        self.assertFalse(removed.exists())

    def test_draft_subfolder_cannot_expose_or_change_its_siblings(self):
        (self.source / "selected").mkdir()
        (self.source / "selected" / "page").write_text("original")
        (self.source / "outside").write_text("sibling")
        work = self.begin(self.local("inspect"))
        root = Path(work["workspace"])
        (root / "outside").write_text("latest draft")
        selected = root / "selected"
        record = self.state / "state.json"
        before = record.read_bytes()
        task = ["--work", work["id"], "--attempt", "1", "--handoff"]
        for args in (["inspect"], ["save", *task, "--label", "partial"],
                     ["restore", *task, "--version", work["original"]["id"]]):
            with self.subTest(command=args[0]):
                self.local(*args, source=selected, error="draft_subfolder")
        self.assertEqual(record.read_bytes(), before)
        self.assertEqual((root / "outside").read_text(), "latest draft")
        self.assertEqual(self.local("inspect", source=root)["work_id"], work["id"])

    def test_unborn_repository_keeps_the_nested_selection_separate(self):
        self.git("init", "-b", "test")
        selected = self.source / "子项目"
        selected.mkdir()
        (selected / "index.html").write_text("selected")
        (self.source / "other.txt").write_text("outside")
        whole = self.begin(self.local("inspect"))
        self.assertEqual((Path(whole["workspace"]) / "other.txt").read_text(), "outside")
        self.local("inspect", source=selected, state=self.source / "history", error="invalid_state")
        self.local("inspect", source=selected, state=self.state, error="wrong_state")
        alias = self.root / "alias"
        alias.symlink_to(self.state, target_is_directory=True)
        self.local("inspect", state=alias, error="invalid_state")
        info = self.local("inspect", source=selected)
        self.assertEqual(info["source"], str(selected))
        self.assertEqual(info["files"], ["index.html"])
        self.assertEqual(Path(info["state"]).parent, self.root)
        self.assertNotEqual(info["state"], whole["state"])
        work = self.begin(info, source=selected)
        draft = Path(work["workspace"])
        self.assertEqual((draft / "index.html").read_text(), "selected")
        self.assertFalse((draft / "other.txt").exists())
        self.assertFalse((self.source / ".git/index").exists())
        self.assertFalse((self.source / ".git/refs/heads/test").exists())
        self.assertEqual(list(selected.iterdir()), [selected / "index.html"])
