"""Exports are verified, standalone copies and never modify an existing folder."""

import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prototype"))
import export_files
from local import LocalVersions, PrototypeError, find_folder, scan


class ExportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="easy-export-test-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.enterContext(patch.dict(os.environ, HOME=str(self.root), GIT_CONFIG_GLOBAL=os.devnull))
        self.source = self.root / "我的项目"
        self.source.mkdir()
        (self.source / "index.html").write_bytes(b"original\r\n")
        (self.source / "images").mkdir()
        logo = self.source / "images" / "logo"
        logo.write_bytes(b"\x80\x00\xff")
        logo.chmod(0o700)
        (self.source / ".gitignore").write_text("private/\n")
        info = find_folder(self.source)
        self.store = LocalVersions(Path(info["state"]))
        self.work = self.store.begin(info, scan(self.source)["fingerprint"], "Home", "fixture")
        self.info = find_folder(self.source)
        self.draft = Path(self.work["workspace"])
        self.original = self.work["original"]["id"]

    def export(self, version, target=None, **opts):
        return export_files.export_folder(self.store, self.info, self.work["id"], version, target, **opts)

    def check_error(self, code, *args, **kwargs):
        with self.assertRaises(PrototypeError) as error:
            self.export(*args, **kwargs)
        self.assertEqual(error.exception.code, code)

    def test_default_export_resolves_home_but_never_links_below_it(self):
        home = self.root / "real home"
        home.mkdir()
        alias = self.root / "home link"
        alias.symlink_to(home, target_is_directory=True)
        with patch.dict(os.environ, HOME=str(alias)):
            result = self.export(self.original)
            exports = home / "Easy GitHub" / "Exports"
            self.assertEqual(Path(result["destination"]), exports / self.source.name)
            self.assertEqual(Path(result["entrypoint"]).read_bytes(), b"original\r\n")
            exports.rename(home / "previous exports")
            other = self.root / "other"
            other.mkdir()
            exports.symlink_to(other, target_is_directory=True)
            self.check_error("invalid_destination", self.original)
            self.assertEqual(list(other.iterdir()), [])

    def test_original_save_and_backup_remain_distinct_after_restore(self):
        page = self.draft / "index.html"
        page.write_text("welcome")
        saved = self.store.save_or_restore(self.info, self.work["id"], 1, True, label="first")
        page.write_text("newer")
        restored = self.store.save_or_restore(self.info, self.work["id"], 1, True,
                                               version_id=saved["version"]["id"])
        active = Path(restored["workspace"])
        (active / "index.html").write_text("latest")
        state = self.store.state / "state.json"
        before = state.read_bytes()
        for number, (version, expected) in enumerate(((self.work["original"], b"original\r\n"),
                                                     (saved["version"], b"welcome"),
                                                     (restored["backup"], b"newer")), 1):
            result = self.export(version["id"], language="zh-CN")
            target = Path(result["destination"])
            name = self.source.name + (f" {number}" if number > 1 else "")
            self.assertEqual(target, self.root / "Easy GitHub" / "Exports" / name)
            self.assertEqual(result["status"], "exported")
            self.assertEqual(result["version_id"], version["id"])
            self.assertEqual(result["fingerprint"], version["fingerprint"])
            self.assertEqual(result["files"], [".gitignore", "images/logo", "index.html"])
            self.assertEqual(result["entrypoint"], str(target / "index.html"))
            self.assertEqual((target / "index.html").read_bytes(), expected)
            self.assertEqual((target / "images/logo").read_bytes(), b"\x80\x00\xff")
            self.assertTrue((target / "images/logo").stat().st_mode & stat.S_IXUSR)
            self.assertFalse((target / ".git").exists())
            (target / "index.html").write_text("edited independently")
        self.assertEqual(state.read_bytes(), before)
        self.assertEqual(page.read_text(), "newer")
        self.assertEqual((active / "index.html").read_text(), "latest")
        self.assertEqual((self.source / "index.html").read_bytes(), b"original\r\n")

    def test_draft_matches_inspection_excludes_secrets_and_requires_a_handoff(self):
        target = self.root / "完成" / "第二版"
        (self.draft / "index.html").unlink()
        (self.draft / "new.txt").write_text("draft")
        (self.draft / "private").mkdir()
        (self.draft / "private/key").write_text("do not copy")
        (self.draft / ".env").write_text("demo-only")
        (self.draft / "linked").symlink_to(self.source / "index.html")
        expected = scan(self.draft)
        opts = dict(handoff=True, attempt=1, fingerprint=expected["fingerprint"])
        for omit, code in (("handoff", "handoff_required"), ("attempt", "draft_required"),
                           ("fingerprint", "draft_required")):
            self.check_error(code, "draft", target, **{k: v for k, v in opts.items() if k != omit})
        self.check_error("stale_attempt", "draft", target, **{**opts, "attempt": 2})
        self.check_error("draft_changed", "draft", target, **{**opts, "fingerprint": "old"})
        self.assertFalse(target.exists())
        result = self.export("draft", target, **opts)
        self.assertIsNone(result["entrypoint"])
        for key in ("files", "bytes", "excluded", "fingerprint"):
            self.assertEqual(result[key], expected[key])
        self.assertEqual({p.name for p in target.iterdir()}, {"new.txt", "images", ".gitignore"})
        self.assertEqual((target / "new.txt").read_text(), "draft")
        (self.draft / "new.txt").write_text("changed")
        self.check_error("draft_changed", "draft", self.root / "third", **opts)
        self.assertEqual((target / "new.txt").read_text(), "draft")

    def test_target_protection_includes_empty_directories_and_broken_links(self):
        existing = self.root / "mine"
        existing.mkdir()
        prior = self.root / "mine.txt"
        prior.write_text("my text")
        link = self.root / "link"
        link.symlink_to(existing)
        broken = self.root / "broken"
        broken.symlink_to(self.root / "missing")
        for path in (prior, existing, broken, link):
            with self.subTest(path=path):
                self.check_error("destination_exists", self.original, path)
        for path in (Path("relative"), self.source / "new", self.store.state / "new",
                     self.draft / "new", ROOT / "skills/easy-github/new",
                     self.root / "other" / ".." / "new", link / "child" / "new",
                     self.root / ".git" / "new", broken / "new"):
            with self.subTest(path=path):
                self.check_error("invalid_destination", self.original, path)
        self.assertEqual(list(existing.iterdir()), [])
        self.assertEqual(prior.read_text(), "my text")
        self.assertTrue(broken.is_symlink())
        self.assertTrue(link.is_symlink())
        self.assertFalse((self.root / "other").exists())
        self.assertFalse(list(self.root.rglob(".easy-export-*")))

    def test_renaming_must_not_replace_a_target_created_during_export(self):
        target = self.root / "race"
        publish = export_files._publish
        records = []

        def concurrent_creation(*args):
            target.mkdir()
            records.append(target.stat())
            publish(*args)

        with patch.object(export_files, "_publish", side_effect=concurrent_creation):
            self.check_error("destination_exists", self.original, target)
        self.assertTrue(os.path.samestat(target.stat(), records[0]))
        self.assertEqual(list(target.iterdir()), [])

    def test_wrong_task_changed_content_and_failed_copy_leave_no_partial_results(self):
        other = self.store.begin(self.info, scan(self.source)["fingerprint"], "Next", "fixture")
        target = self.root / "copy"
        self.check_error("invalid_version", other["original"]["id"], target)

        def partial(version, staging):
            (staging / "incomplete").write_text("partial")
            raise OSError("disk full")

        def unexpected(version, staging):
            original(version, staging)
            (staging / ".env").write_text("extra, normally ignored")

        original = self.store._extract
        with patch.object(self.store, "_extract", side_effect=partial), self.assertRaises(OSError):
            self.export(self.original, target)
        with patch.object(self.store, "_extract", side_effect=unexpected):
            self.check_error("invalid_version", self.original, target)
        self.assertFalse(target.exists())
        self.assertFalse(list(self.root.glob(".easy-export-*")))
        self.assertEqual(self.export(self.original, target)["status"], "exported")
