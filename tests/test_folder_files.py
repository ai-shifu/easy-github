import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from folder_files import FolderError, scan


class FolderFilesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="easy-files-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "我的 小店"
        self.destination = self.root / "副本"
        self.source.mkdir()
        self.destination.mkdir()

    def write(self, name, content=b"sample"):
        file = self.source / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content)
        return file

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.source), *args], check=True,
                       capture_output=True, env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1",
                                                "GIT_CONFIG_GLOBAL": os.devnull})

    def test_plain_folder_keeps_bytes_mode_and_stable_selection(self):
        page = self.write("子页面/home 文件.html", b"\x00\x81\xff\r\n")
        tool = self.write("run")
        tool.chmod(0o755)
        self.write("empty", b"")
        result = scan(self.source)
        self.assertEqual(result["files"], ["empty", "run", "子页面/home 文件.html"])
        self.assertEqual(result["bytes"], 11)
        self.assertEqual(result["excluded"], [])
        self.assertEqual(result, scan(self.source, self.destination))
        self.assertEqual(result, scan(self.destination))
        self.assertFalse((self.source / ".git").exists())
        self.assertEqual(page.read_bytes(), (self.destination / page.relative_to(self.source)).read_bytes())
        self.assertTrue((self.destination / "run").stat().st_mode & stat.S_IXUSR)
        self.assertFalse((self.destination / "empty").stat().st_mode & stat.S_IXUSR)
        tool.chmod(0o644)
        self.assertNotEqual(result["fingerprint"], scan(self.source)["fingerprint"])
        tool.chmod(0o755)
        page.write_bytes(b"12345")
        self.assertNotEqual(result["fingerprint"], scan(self.source)["fingerprint"])
        page.write_bytes(b"\x00\x81\xff\r\n")
        page.rename(page.with_name("new.html"))
        self.assertNotEqual(result["fingerprint"], scan(self.source)["fingerprint"])

    def test_git_reads_exact_disk_state_without_changing_head_or_index(self):
        self.git("init", "-b", "test")
        self.write("index.html", b"8 am")
        self.write("deleted.txt")
        self.assertEqual(scan(self.source)["files"], ["deleted.txt", "index.html"])
        self.git("add", ".")
        self.git("-c", "user.name=Example", "-c", "user.email=a@example.invalid",
                 "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-m", "fixture")
        self.write("index.html", b"8:30 am")
        self.git("add", "index.html")
        self.write("index.html", b"9 am")
        self.write("new.txt")
        (self.source / "deleted.txt").unlink()
        metadata = [self.source / ".git" / name for name in ("HEAD", "index", "refs/heads/test")]
        before = [file.read_bytes() for file in metadata]
        self.assertEqual(scan(self.source, self.destination)["files"], ["index.html", "new.txt"])
        self.assertEqual((self.destination / "index.html").read_bytes(), b"9 am")
        self.assertEqual([file.read_bytes() for file in metadata], before)
        self.assertFalse((self.destination / ".git").exists())

    def test_ignore_rules_are_relative_to_selection_without_global_or_parent_rules(self):
        self.write(".gitignore", b"*.tmp\noutput/\n!important.tmp\n")
        self.write("sub/.gitignore", b"*-cache.txt\n")
        self.write("sub/report.tmp")
        self.write("sub/temp-cache.txt")
        self.write("sub/important.tmp")
        self.write("output/page")
        self.write("sub/name\nwith-newline.txt")
        global_dir = self.root / "global/git"
        global_dir.mkdir(parents=True)
        (global_dir / "ignore").write_text("*.txt\n")
        (self.root / ".gitignore").write_text("*\n")
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": str(global_dir.parent),
                                     "GIT_DIR": str(self.root / "incorrect"), "GIT_WORK_TREE": "/",
                                     "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.excludesfile",
                                     "GIT_CONFIG_VALUE_0": str(global_dir / "ignore")}):
            result = scan(self.source, self.destination)
        self.assertEqual(result["files"], [".gitignore", "sub/.gitignore", "sub/important.tmp",
                                           "sub/name\nwith-newline.txt"])
        self.assertEqual(result["excluded"], [{"path": path, "reason": "gitignore"}
                                               for path in ("output", "sub/report.tmp", "sub/temp-cache.txt")])

    def test_restored_copy_retains_ignore_rules_even_if_the_rules_ignore_themselves(self):
        self.write(".gitignore", b"*.txt\n.gitignore\n")
        self.write("sub/.gitignore", b"!public.txt\n")
        self.write("sub/public.txt")
        self.write("sub/hidden.txt")
        result = scan(self.source, self.destination)
        self.assertEqual(result["files"], [".gitignore", "sub/.gitignore", "sub/public.txt"])
        self.assertEqual(result["excluded"], [{"path": "sub/hidden.txt", "reason": "gitignore"}])
        (self.destination / "hidden.txt").write_text("local")
        self.assertEqual(scan(self.destination)["fingerprint"], result["fingerprint"])

    def test_tool_state_is_private_but_project_instructions_remain(self):
        private = [".agents", ".claude", ".codex", ".cursor", ".gemini"]
        for name in private:
            self.write(name + "/work/data.json")
            with self.assertRaises(FolderError):
                scan(self.source / name / "work")
        self.write("CLAUDE.md")
        self.write("AGENTS.md")
        self.write(".github/workflows/check.yml")
        result = scan(self.source, self.destination)
        self.assertEqual(result["files"], [".github/workflows/check.yml", "AGENTS.md", "CLAUDE.md"])
        self.assertEqual(result["excluded"], [{"path": name, "reason": "private"} for name in private])

    def test_skips_private_files_links_pipes_and_nested_projects(self):
        private = [".env", "keys/private.pem", "credentials.json", ".SSH", "input.pfx",
                   "keys/service_account.json", ".npmrc", ".env.development"]
        for name in private:
            self.write(name)
        self.write("kept.txt")
        self.write("cache.handoff/state.json")
        self.write("notes.log")
        self.write("logs/console.txt")
        self.write("vendor/.git/HEAD")
        self.write("vendor/page.html")
        self.write("node_modules/foo.js")
        self.write("subproject/.git")
        self.write("subproject/folder.txt")
        outside = self.root / "outside"
        outside.write_text("*.txt\n")
        (self.source / ".gitignore").symlink_to(outside)
        (self.source / "external-dir").symlink_to(self.root, target_is_directory=True)
        os.mkfifo(self.source / "pipe")
        result = scan(self.source, self.destination)
        skipped = {item["path"]: item["reason"] for item in result["excluded"]}
        self.assertEqual(result["files"], ["kept.txt"])
        self.assertEqual([file.name for file in self.destination.iterdir()], ["kept.txt"])
        for name in private:
            self.assertEqual(skipped[name], "private")
        self.assertEqual(skipped["notes.log"], "log")
        self.assertEqual(skipped["logs"], "log")
        self.assertEqual(skipped["cache.handoff"], "handoff")
        self.assertEqual(skipped["vendor"], "nested_repository")
        self.assertEqual(skipped["subproject"], "nested_repository")
        self.assertEqual(skipped["node_modules"], "dependency_or_cache")
        self.assertEqual(skipped["pipe"], "special_file")
        self.assertEqual(skipped[".gitignore"], "symlink")
        self.assertEqual(skipped["external-dir"], "symlink")

    def test_wrong_scope_and_occupied_destinations_are_refused(self):
        inside = self.source / "empty"
        inside.mkdir()
        link = self.root / "alias"
        link.symlink_to(self.source, target_is_directory=True)
        self.write("index.html")
        existing = self.destination / "index.html"
        existing.write_text("personal")
        for destination in (inside, self.source, link, self.destination):
            with self.subTest(destination=destination), self.assertRaises(FolderError):
                scan(self.source, destination)
        self.assertEqual(existing.read_text(), "personal")
        self.assertFalse(list(inside.iterdir()))
        with patch.dict(os.environ, {"HOME": str(self.source)}):
            for path in (self.source, link, self.root, Path("/")):
                with self.subTest(path=path), self.assertRaises(FolderError):
                    scan(path)
