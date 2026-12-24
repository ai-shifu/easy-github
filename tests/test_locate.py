import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "prototype"))

from demo_support import git, seed_project
from newgit import Prototype


class LocateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="easy-github-locate-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / "第一个 project"
        seed_project(self.root).rename(self.project)
        self.state = self.root / (self.project.name + ".handoff")

    def locate(self, directory, state=None, error=None, **env):
        cmd = [sys.executable, str(ROOT / "prototype/newgit.py")]
        if state:
            cmd.extend(["--state", str(state)])
        result = subprocess.run(cmd + ["locate"], cwd=directory, env={**os.environ, **env}, capture_output=True,
                                encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, int(bool(error)), result.stdout + result.stderr)
        data = json.loads(result.stdout)
        if error:
            self.assertEqual(data["error"]["code"], error)
        return data

    def test_checking_a_project_leaves_its_files_and_index_alone(self):
        folder = self.project / "pages"
        folder.mkdir()
        (folder / "page.txt").write_text("Draft")
        index = self.project / ".git/index"
        before = index.read_bytes()
        info = self.locate(folder)
        self.assertEqual(info["status"], "new")
        self.assertEqual(info["source"], str(self.project))
        self.assertEqual(info["state"], str(self.state))
        self.assertTrue(info["has_changes"])
        self.assertEqual(index.read_bytes(), before)
        self.assertFalse(self.state.exists())
        self.locate(self.root, error="project_unavailable")
        empty = self.root / "empty"
        empty.mkdir()
        git(empty, "init")
        self.locate(empty, error="project_unavailable")
        self.assertFalse((self.root / "empty.handoff").exists())

    def test_lookup_skips_the_configured_filesystem_monitor(self):
        monitor = self.root / "monitor"
        monitor.write_text("#!/bin/sh\ntouch monitor-was-run\n")
        monitor.chmod(0o755)
        git(self.project, "config", "core.fsmonitor", str(monitor))
        self.locate(self.project)
        self.assertFalse((self.project / "monitor-was-run").exists())

    def test_a_parent_process_cannot_redirect_discovery_to_another_project(self):
        other = seed_project(self.root)
        (self.project / "notes.txt").write_text("Draft")
        found = self.locate(self.project, GIT_DIR=str(other / ".git"), GIT_WORK_TREE=str(other),
                            GIT_COMMON_DIR=str(other / ".git"), GIT_INDEX_FILE=str(other / ".git/index"))
        self.assertEqual(found["root"], str(self.project))
        self.assertEqual(found["state"], str(self.state))
        self.assertTrue(found["has_changes"])

    def test_find_existing_tasks_without_creating_a_lock_or_accepting_anything(self):
        manager = Prototype.initialize(self.project, self.state)
        work = manager.start("local", "fixture", "修改标题")
        lock = self.state / "lock"
        lock.unlink()
        saved = (self.state / "state.json").read_bytes()
        initial = self.locate(self.project)
        self.assertEqual(initial["status"], "existing")
        self.assertFalse(initial["source_changed"])
        self.assertFalse(initial["has_changes"])
        self.assertEqual(initial["tasks"][0]["title"], "修改标题")
        self.assertEqual(initial["tasks"][0]["workspace"], work["workspace"])
        git(self.project, "commit", "--allow-empty", "-m", "Another change")
        self.assertTrue(self.locate(self.project)["source_changed"])
        self.assertFalse(lock.exists())
        self.assertEqual((self.state / "state.json").read_bytes(), saved)

    def test_unmanaged_bare_worktree_can_be_a_source_project(self):
        bare = self.root / "repo.git"
        checkout = self.root / "workspaces" / "feature"
        git(self.project, "clone", "--bare", str(self.project), str(bare))
        git(bare, "worktree", "add", "--detach", str(checkout), "HEAD")
        found = self.locate(checkout)
        self.assertEqual(found["status"], "new")
        self.assertEqual(found["source"], str(checkout))
        self.assertEqual(found["state"], str(checkout.with_name("feature.handoff")))
        self.assertFalse(Path(found["state"]).exists())

    def test_missing_task_metadata_does_not_suggest_a_nested_project(self):
        manager = Prototype.initialize(self.project, self.state)
        work = manager.start("local", "fixture", "title")
        (self.state / "state.json").unlink()
        self.locate(Path(work["workspace"]), error="invalid_state")

    def test_resume_from_custom_workspace_and_reject_stale_attempt(self):
        custom = self.root / "my state"
        manager = Prototype.initialize(self.project, custom)
        work = manager.start("local", "fixture", "title")
        workspace = Path(work["workspace"])
        (workspace / "README.md").write_text("New")
        self.assertEqual(self.locate(self.project, custom)["tasks"][0]["id"], work["id"])
        found = self.locate(workspace)
        self.assertEqual(found["state"], str(custom))
        self.assertEqual(found["source"], str(self.project))
        self.assertEqual(found["work_id"], work["id"])
        self.assertTrue(found["has_changes"])
        alias = self.root / "parent-link"
        alias.symlink_to(self.root, target_is_directory=True)
        self.assertEqual(self.locate(workspace, alias / custom.name)["work_id"], work["id"])
        self.locate(workspace, self.state, error="wrong_state")
        delivered = manager.submit(work["id"], 1, handoff=True)
        updated = manager.prepare_update(delivered["id"])
        self.locate(workspace, error="stale_attempt")
        resumed = self.locate(Path(updated["workspace"]))
        self.assertEqual(resumed["work_id"], work["id"])
        self.assertEqual(resumed["tasks"][0]["delivered_attempt"], 1)
        self.assertEqual(resumed["tasks"][0]["attempt"], 2)
        self.assertFalse(workspace.with_name(workspace.name + ".handoff").exists())

    def test_resume_a_valid_task_even_if_another_workspace_was_replaced(self):
        manager = Prototype.initialize(self.project, self.state)
        first = manager.start("local", "fixture", "first")
        second = manager.start("local", "fixture", "second")
        replaced = Path(first["workspace"])
        replaced.rename(self.root / "retained")
        replaced.symlink_to(self.project, target_is_directory=True)
        result = self.locate(Path(second["workspace"]), self.state)
        self.assertEqual(result["work_id"], second["id"])
        self.assertEqual([task["title"] for task in result["tasks"]], ["second"])
        self.locate(replaced, self.state, error="invalid_state")

    def test_link_loops_in_state_paths_report_structured_errors(self):
        loop = self.root / "loop"
        loop.symlink_to(loop, target_is_directory=True)
        self.locate(self.project, loop / "state", error="invalid_state")
        manager = Prototype.initialize(self.project, self.state)
        work = manager.start("local", "fixture", "title")
        workspace = Path(work["workspace"])
        workspace.rename(self.root / "retained")
        workspace.symlink_to(workspace, target_is_directory=True)
        self.locate(self.project, error="invalid_state")

    def test_relocated_state_and_replaced_workspaces_are_not_trusted(self):
        manager = Prototype.initialize(self.project, self.state)
        work = manager.start("local", "fixture", "title")
        moved = self.root / "moved"
        self.state.rename(moved)
        self.locate(self.project, moved, error="invalid_state")
        moved.rename(self.state)
        workspace = Path(work["workspace"])
        workspace.rename(self.root / "retained")
        workspace.symlink_to(self.project, target_is_directory=True)
        self.locate(self.project, error="invalid_state")
        workspace.unlink()
        git(self.project, "clone", str(self.project), str(workspace))
        self.locate(workspace, self.state, error="wrong_state")

    def test_existing_unrelated_or_unreadable_folders_are_left_alone(self):
        other = seed_project(self.root)
        Prototype.initialize(other, self.state)
        record = self.state / "state.json"
        before = record.read_bytes()
        self.locate(self.project, error="wrong_state")
        self.assertEqual(record.read_bytes(), before)
        record.write_text("invalid")
        self.locate(self.project, error="invalid_state")
        self.assertEqual(record.read_text(), "invalid")
        self.state.rename(self.root / "original")
        self.state.symlink_to(self.root / "missing")
        self.locate(self.project, error="invalid_state")
        self.assertTrue(self.state.is_symlink())
        self.assertFalse((self.root / "missing").exists())
        self.locate(self.project, self.project / "nested", error="invalid_state")
