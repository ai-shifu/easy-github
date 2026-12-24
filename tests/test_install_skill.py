import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from install_skill import InstallError, _install_for_example, destination_for, install


class SkillInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="easy-github-installer-")
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.destination = self.root / "installed" / "easy-github"
        self.source.mkdir()
        (self.source / "scripts").mkdir()
        self.contents = {"SKILL.md": b"Fixture skill\n", "scripts/runner.py": b"print('fixture')\n"}
        for name, data in self.contents.items():
            (self.source / name).write_bytes(data)
        self.manifest = {
            "name": "easy-github", "version": "0.1.2",
            "files_sha256": {name: hashlib.sha256(data).hexdigest()
                             for name, data in self.contents.items()},
        }
        self.save_manifest()

    def tearDown(self):
        self.temp.cleanup()

    def save_manifest(self):
        (self.source / "manifest.json").write_text(json.dumps(self.manifest))

    def test_install_and_repeat_only_copy_manifest_files(self):
        (self.source / "unlisted-local.env").write_text("fixture-private-setting")
        result = install(self.source, self.destination)
        self.assertEqual(result["status"], "installed")
        self.assertEqual(result["version"], "0.1.2")
        self.assertEqual(Path(result["path"]), self.destination)
        for name, data in self.contents.items():
            self.assertEqual((self.destination / name).read_bytes(), data)
        self.assertFalse((self.destination / "unlisted-local.env").exists())
        before = {p: p.stat().st_mtime_ns for p in self.destination.rglob("*")}
        self.assertEqual(install(self.source, self.destination)["status"], "unchanged")
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.destination.rglob("*")})

    def test_user_changes_are_not_overwritten(self):
        install(self.source, self.destination)
        (self.destination / "SKILL.md").write_text("User customization")
        with self.assertRaises(InstallError):
            install(self.source, self.destination)
        self.assertEqual((self.destination / "SKILL.md").read_text(), "User customization")

    def test_additional_destination_files_are_preserved_and_refused(self):
        install(self.source, self.destination)
        (self.destination / "notes.txt").write_text("User notes")
        with self.assertRaises(InstallError):
            install(self.source, self.destination)
        self.assertEqual((self.destination / "notes.txt").read_text(), "User notes")

    def test_hash_failure_prevents_destination_creation(self):
        (self.source / "scripts/runner.py").write_text("modified payload")
        with self.assertRaises(InstallError):
            install(self.source, self.destination)
        self.assertFalse(self.destination.exists())

    def test_bad_manifest_identity_or_version_is_refused(self):
        for key, value in [("name", "another-skill"), ("version", ""), ("version", None)]:
            with self.subTest(key=key, value=value):
                original = self.manifest[key]
                self.manifest[key] = value
                self.save_manifest()
                with self.assertRaises(InstallError):
                    install(self.source, self.destination)
                self.assertFalse(self.destination.exists())
                self.manifest[key] = original

    def test_malicious_paths_are_rejected_without_writes(self):
        for name in ["../outside", "/outside", "C:/outside", "scripts/../outside", "./SKILL.md", "x\\outside", "manifest.json"]:
            with self.subTest(name=name):
                self.manifest["files_sha256"][name] = "0" * 64
                self.save_manifest()
                with self.assertRaises(InstallError):
                    install(self.source, self.destination)
                self.assertFalse(self.destination.exists())
                del self.manifest["files_sha256"][name]

    def test_source_file_and_directory_symlinks_are_rejected(self):
        original = self.source / "scripts/runner.py"
        external = self.root / "external.py"
        external.write_bytes(original.read_bytes())
        original.unlink()
        original.symlink_to(external)
        with self.assertRaises(InstallError):
            install(self.source, self.destination)
        original.unlink()
        original.write_bytes(external.read_bytes())
        real_directory = self.root / "real-scripts"
        (self.source / "scripts").rename(real_directory)
        (self.source / "scripts").symlink_to(real_directory, target_is_directory=True)
        with self.assertRaises(InstallError):
            install(self.source, self.destination)
        self.assertFalse(self.destination.exists())

    def test_destination_symlink_is_not_followed(self):
        install(self.source, self.destination)
        alias = self.root / "alias"
        alias.symlink_to(self.destination, target_is_directory=True)
        with self.assertRaises(InstallError):
            install(self.source, alias)
        self.assertEqual((self.destination / "SKILL.md").read_bytes(), self.contents["SKILL.md"])

    def test_destination_selection_uses_codex_home_without_mutation(self):
        with patch.dict(os.environ, {"CODEX_HOME": str(self.root / "custom-codex")}):
            self.assertEqual(destination_for(), self.root / "custom-codex/skills/easy-github")
            self.assertEqual(destination_for("codex"), destination_for())
        self.assertEqual(destination_for("claude"), Path.home() / ".claude/skills/easy-github")
        self.assertEqual(destination_for(dest=self.destination), self.destination)
        with self.assertRaises(InstallError):
            destination_for(target="codex", dest=self.destination)
        with self.assertRaises(InstallError):
            destination_for(dest="relative-directory")
        self.assertFalse(self.destination.exists())


class TryItInstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="easy-github-try-install-")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "测试 home"
        self.home.mkdir()
        self.codex = self.home / ".codex/skills/easy-github"
        self.shared = self.home / ".agents/skills/easy-github"
        self.installer = Path(__file__).resolve().parents[1] / "scripts/install_skill.py"

    def invoke(self, *args, success=True, **env):
        run = subprocess.run([sys.executable, str(self.installer), "--try-it", *args],
                             cwd=self.home, capture_output=True, encoding="utf-8", timeout=30,
                             env={**os.environ, "HOME": str(self.home), "CODEX_HOME": "", **env})
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
        return json.loads(run.stdout if success else run.stderr)

    def test_installed_example_repeats_without_leaving_files_in_the_skill(self):
        for status in ("installed", "unchanged"):
            result = self.invoke("--target", "codex")
            self.assertEqual(result["status"], status)
            self.assertEqual(Path(result["path"]), self.codex)
            self.assertEqual(result["example"], {"status": "passed", "mode": "local_example",
                                                "original": "Hello", "delivered": "Welcome", "draft": "Draft"})

    def test_codex_recognizes_shared_copy_and_link_and_refuses_ambiguous_installs(self):
        self.assertEqual(self.invoke("--dest", self.shared)["status"], "installed")
        self.assertEqual(self.invoke()["status"], "unchanged")
        developer = self.home / "developer"
        self.shared.rename(developer)
        self.shared.symlink_to(developer, target_is_directory=True)
        result = self.invoke("--target", "codex")
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(Path(result["path"]), self.shared)
        self.assertFalse(self.codex.exists())
        self.assertEqual(self.invoke("--target", "claude")["status"], "installed")
        install(destination=self.codex)
        self.assertIn("both", self.invoke(success=False)["error"])
        self.assertTrue(self.shared.is_symlink())

    def test_shared_parent_alias_is_one_install_but_two_leaf_links_are_ambiguous(self):
        self.invoke("--dest", self.shared)
        self.codex.parent.parent.mkdir()
        self.codex.parent.symlink_to(self.shared.parent, target_is_directory=True)
        self.assertEqual(self.invoke()["status"], "unchanged")
        self.codex.parent.unlink()
        self.codex.parent.mkdir()
        self.codex.symlink_to(self.shared, target_is_directory=True)
        self.assertIn("both", self.invoke(success=False)["error"])

    def test_codex_never_runs_or_writes_through_a_broken_or_modified_shared_link(self):
        developer = self.home / "developer"
        self.shared.parent.mkdir(parents=True)
        self.shared.symlink_to(developer, target_is_directory=True)
        self.assertIn("link", self.invoke(success=False)["error"])
        self.assertFalse(developer.exists())
        install(destination=developer)
        script = developer / "scripts/try_it.py"
        changed = "from pathlib import Path; (Path.home() / 'ran').touch()"
        script.write_text(changed)
        self.assertIn("differs", self.invoke(success=False)["error"])
        self.assertFalse((self.home / "ran").exists())
        self.assertEqual(script.read_text(), changed)
        self.assertFalse(self.codex.exists())

    def test_unsupported_or_unknown_git_version_stops_before_installation(self):
        git = self.home / "git"
        for version in ("git version 2.30.9", "unknown"):
            git.write_text(f"#!/bin/sh\necho '{version}'\n")
            git.chmod(0o755)
            self.assertIn("2.31", self.invoke(success=False, PATH=str(self.home))["error"])
            self.assertFalse(self.codex.exists())

    def test_preflight_failure_creates_nothing_and_failed_example_reports_installation(self):
        with patch.dict(os.environ, {"HOME": str(self.home), "CODEX_HOME": ""}):
            for attr, value in (("platform", "win32"), ("version_info", (3, 10))):
                with patch.object(sys, attr, value), self.assertRaisesRegex(InstallError, "3.11"):
                    _install_for_example("codex", None)
        self.assertIn("Git", self.invoke(success=False, PATH=str(self.home))["error"])
        self.assertFalse(self.codex.exists())
        git = self.home / "git"
        git.write_text('#!/bin/sh\n[ "$1" = "--version" ] && { echo "git version 2.31.0 (Apple Git)"; exit 0; }\necho "failed fixture" >&2\nexit 1\n')
        git.chmod(0o755)
        result = self.invoke(success=False, PATH=str(self.home))
        self.assertEqual(result["status"], "installed")
        self.assertIn("failed fixture", result["error"])
        self.assertNotIn("example", result)
        self.assertTrue((self.codex / "scripts/try_it.py").is_file())


if __name__ == "__main__":
    unittest.main()
