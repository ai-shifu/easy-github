"""Previewing history must not unpack every version or truncate real exports."""

import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from export_files import export_folder
from local import LocalVersions, find_folder, scan


class BoundedPreviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.enterContext(patch.dict(os.environ, HOME=str(self.root), GIT_CONFIG_GLOBAL=os.devnull))
        self.source = self.root / "面包房"
        self.source.mkdir()

    def start(self):
        info = find_folder(self.source)
        self.store = LocalVersions(Path(info["state"]))
        self.task = self.store.begin(info, scan(self.source)["fingerprint"], "Bakery", "fixture")
        self.info = find_folder(self.source)
        self.draft = Path(self.task["workspace"])

    def read_preview(self, result):
        self.assertNotIn("preview_error", result)
        markup = Path(result["preview"]).read_text(encoding="utf-8")
        payload = re.search(r'<script type="application/json" id="data">(.*?)</script>', markup)
        self.assertIsNotNone(payload)
        return markup, json.loads(payload[1])

    def test_history_and_save_skip_full_extraction_but_original_exports_intact(self):
        original = b'<h1>Original</h1><script>untrustedScript()</script>\r\n'
        binary = b"binary-marker\x00\xff" + bytes(2 * 1024 * 1024)
        oversized = b"oversized-marker".ljust(256 * 1024 + 1, b"x")
        contents = {"index.html": original, "recipe.txt": b"Original", "photo.bin": binary,
                    "notes.txt": oversized}
        for name, data in contents.items():
            (self.source / name).write_bytes(data)
        (self.source / ".env").write_text("private-fixture")
        self.start()
        (self.draft / ".env").write_text("draft-private-fixture")

        # Let the old implementation run so we can also verify the returned content.
        with patch.object(self.store, "_extract", wraps=self.store._extract) as extract:
            for heading in ("Welcome", "Fresh bread", "Open today"):
                (self.draft / "index.html").write_text(f"<h1>{heading}</h1>")
                (self.draft / "recipe.txt").write_text(heading)
                if heading != "Open today":
                    saved = self.store.save_or_restore(self.info, self.task["id"], self.task["attempt"],
                                                       handoff=True, label=heading)
                    _, view = self.read_preview(saved)
                    self.assertEqual(view["versions"][-2]["id"], saved["version"]["id"])
            original_id = self.task["original"]["id"]
            comparison = self.store.history(self.info, self.task["id"], preview=True, selected=original_id)
            markup, view = self.read_preview(comparison)
            self.assertEqual(view["selected"], original_id)
            for marker in ("binary-marker", "oversized-marker", "private-fixture", "untrustedScript",
                           str(self.root)):
                self.assertNotIn(marker, markup)
            for version, heading in zip(view["versions"], ("Original", "Welcome", "Fresh bread", "Open today"),
                                        strict=True):
                files = {item["name"]: item for item in version["files"]}
                self.assertEqual(set(files), set(contents))
                self.assertIn(f"<h1>{heading}</h1>", files["index.html"]["html"])
                self.assertEqual(files["recipe.txt"]["text"], heading)
                for name in ("photo.bin", "notes.txt"):
                    self.assertEqual(files[name], {"name": name})

        target = self.root / "Export"
        exported = export_folder(self.store, self.info, self.task["id"], original_id, target)
        self.assertEqual(exported["status"], "exported")
        self.assertEqual(set(p.name for p in target.iterdir()), set(contents))
        for name, data in contents.items():
            self.assertEqual((target / name).read_bytes(), data)
        extract.assert_not_called()

    def test_all_versions_share_the_content_budget(self):
        # Each text file fits on its own. Three complete copies exceed 4 MiB.
        (self.source / "index.html").write_text("<h1>Original</h1>")
        for i in range(8):
            (self.source / f"batch-{i}.txt").write_bytes(bytes([65 + i]) * (220 * 1024))
        self.start()
        (self.draft / "index.html").write_text("<h1>Welcome</h1>")
        result = self.store.save_or_restore(self.info, self.task["id"], self.task["attempt"],
                                            handoff=True, label="Welcome")
        _, view = self.read_preview(result)
        size = 0
        for version, heading in zip(view["versions"], ("Original", "Welcome", "Welcome"), strict=True):
            files = {item["name"]: item for item in version["files"]}
            self.assertEqual(len(files), 9)
            self.assertIn(f"<h1>{heading}</h1>", files["index.html"]["html"])
            for item in files.values():
                size += len(item.get("text", item.get("html", "")).encode("utf-8"))
        self.assertGreater(size, 220 * 1024)
        self.assertLessEqual(size, 4 * 1024 * 1024)
