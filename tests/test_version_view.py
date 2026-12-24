from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from prototype.version_view import render_preview


class VersionViewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="easy-preview-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.directory = self.root / "网页 预览"
        self.directory.mkdir()

    def version(self, kind="original", label=""):
        path = self.directory / kind
        path.mkdir()
        return {"id": kind, "kind": kind, "label": label, "created_at": "", "path": path}

    def read(self, output):
        markup = output.read_text(encoding="utf-8")
        payload = re.search(r'<script type="application/json" id="data">(.*?)</script>', markup)
        return markup, json.loads(payload[1])

    def test_all_versions_remain_visible_after_removing_temporary_exports(self):
        versions = [self.version(k) for k in ("original", "saved", "backup", "draft")]
        titles = ["小麦面包房", "欢迎光临", "今日面包已出炉", "欢迎光临"]
        for item, title in zip(versions, titles):
            (item["path"] / "abc.txt").write_text("notes", encoding="utf-8")
            (item["path"] / "index.html").write_text(f"<h1>{title}</h1>", encoding="utf-8")
        output = render_preview(self.directory, "面包店", versions, "saved", "zh-CN")
        for item in versions:
            shutil.rmtree(item["path"])
        markup, data = self.read(output)
        self.assertIn('<html lang="zh-CN">', markup)
        self.assertNotIn(str(self.directory), markup)
        self.assertEqual(data["selected"], "saved")
        for version, title in zip(data["versions"], titles, strict=True):
            self.assertEqual(version["files"], [
                {"name": "index.html", "html": f"<h1>{title}</h1>"},
                {"name": "abc.txt", "text": "notes"},
            ])

    def test_generated_time_is_fixed_and_messages_distinguish_saved_versions_from_drafts(self):
        versions = [self.version(k) for k in ("original", "saved", "backup", "draft")]
        for language in ("en", "zh-CN"):
            with self.subTest(language=language):
                start = datetime.now(timezone.utc).replace(microsecond=0)
                output = render_preview(self.directory, "Bakery", versions, "draft", language)
                end = datetime.now(timezone.utc)
                markup, data = self.read(output)
                generated = datetime.fromisoformat(data["generated_at"])
                self.assertLessEqual(start, generated)
                self.assertLessEqual(generated, end)
                self.assertEqual(generated.microsecond, 0)
                self.assertIn("new Date(generated_at).toLocaleString", markup)
                self.assertIn("timeStyle:'medium'", markup)
                self.assertIn("不会自动刷新", markup)
                self.assertIn("open the new link", markup)
                first, saved, backup, draft = [row["prompts"] for row in data["versions"]]
                self.assertIn("第 1 版" if language == "zh-CN" else "version 1", first[0])
                self.assertIn("第 2 版" if language == "zh-CN" else "version 2", saved[1])
                self.assertIn("第 3 版" if language == "zh-CN" else "version 3", backup[0])
                self.assertIn("留一版" if language == "zh-CN" else "Save", draft[0])
                self.assertIn("当前草稿" if language == "zh-CN" else "current draft", draft[1])
                self.assertNotIn("4", draft[1])
                for row in data["versions"]:
                    self.assertIn("新文件夹" if language == "zh-CN" else "new folder", row["prompts"][1])
                output.unlink()

    def test_project_content_is_inert_and_page_is_sandboxed(self):
        label = '</script><script>alert("no")</script>'
        item = self.version(label=label)
        (item["path"] / "index.html").write_text(
            '<meta http-equiv="refresh" content="0;url=https://example.invalid">'
            '<link rel="prefetch" href="//example.invalid"><script>secret()</script>'
            '<h1 onclick="secret()">Hello &amp; welcome</h1><iframe src="other"></iframe>'
            '<a href="file:///private">link</a>', encoding="utf-8")
        (item["path"] / "notes.txt").write_text(label, encoding="utf-8")
        markup, data = self.read(render_preview(self.directory, label, [item], "original"))
        self.assertIn('<html lang="en">', markup)
        self.assertNotIn(label, markup)
        self.assertNotIn("example.invalid", markup)
        self.assertNotIn("secret()", markup)
        self.assertIn('<iframe sandbox=""', markup)
        self.assertIn("default-src 'none'", markup)
        nonce = re.search(r'<script nonce="([^"]+)">', markup)[1]
        self.assertIn("script-src 'nonce-" + nonce + "'", markup)
        self.assertEqual(data["title"], label)
        self.assertEqual(data["versions"][0]["label"], label)
        files = data["versions"][0]["files"]
        self.assertEqual(files[0]["html"], "<h1>Hello &amp; welcome</h1><a>link</a>")
        self.assertEqual(files[1]["text"], label)

    def test_large_binary_and_linked_files_only_show_their_names(self):
        item = self.version()
        folder = item["path"]
        (folder / "large.txt").write_bytes(b"x" * 300000)
        (folder / "binary").write_bytes(b"hello\x00world")
        (folder / "link").symlink_to(self.root / "outside")
        (self.root / "outside").write_text("Keep this private.")
        (folder / ".git").write_text("gitdir: private")
        markup, data = self.read(render_preview(self.directory, "Title", [item], "original"))
        self.assertNotIn("private", markup)
        self.assertEqual(data["versions"][0]["files"],
                         [{"name": n} for n in ("binary", "large.txt", "link")])

    def test_wrong_version_or_export_is_refused_and_index_is_never_overwritten(self):
        item = self.version()
        with self.assertRaises(ValueError):
            render_preview(self.directory, "Title", [item], "unknown")
        with self.assertRaises(ValueError):
            render_preview(self.directory, "Title", [{**item, "path": self.root}], "original")
        page = self.directory / "index.html"
        page.write_text("existing")
        with self.assertRaises(FileExistsError):
            render_preview(self.directory, "Title", [item], "original")
        self.assertEqual(page.read_text(), "existing")
