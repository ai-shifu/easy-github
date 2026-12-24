import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from install_skill import (KNOWN_MANIFESTS, InstallError, _codex_discovered,
                           _install_for_example, destination_for, install)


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
        # Never run the developer's real Codex CLI in the unit tests.
        self.bin = self.home / "bin"
        self.bin.mkdir()
        (self.bin / "git").symlink_to(shutil.which("git"))
        (self.bin / "python3").symlink_to(sys.executable)

    def invoke(self, *args, success=True, **env):
        run = subprocess.run([sys.executable, str(self.installer), "--try-it", *args],
                             cwd=self.home, capture_output=True, encoding="utf-8", timeout=30,
                             env={**os.environ, "HOME": str(self.home), "CODEX_HOME": "",
                                  "PATH": str(self.bin), **env})
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
        return json.loads(run.stdout if success else run.stderr)

    def fake_codex(self):
        cli = self.bin / "codex"
        cli.write_text("""#!/usr/bin/env python3
import json, os, sys, time
from pathlib import Path

cwd = str(Path.cwd())
(Path.home() / "probe").write_text(json.dumps([cwd, os.getpid()]))
assert sys.argv[1:] == ["app-server", "--listen", "stdio://"]
assert Path.cwd() != Path.home() and os.environ["PWD"] == cwd
first = json.loads(input())
assert first["method"] == "initialize"
if os.environ.get("BAD_PROTOCOL"):
    print("unsupported protocol", flush=True)
    sys.exit(1)
if os.environ.get("STALL"):
    print("{", end="", flush=True)
    time.sleep(30)
print(json.dumps({"id": first["id"], "result": {}}), flush=True)
assert json.loads(input())["method"] == "initialized"
request = json.loads(input())
assert request["method"] == "skills/list"
assert request["params"] == {"cwds": [cwd], "forceReload": True}
skill = {"name": "easy-github", "enabled": not os.environ.get("DISABLED"),
         "path": os.environ["LISTED_PATH"]}
print(json.dumps({"method": "notification"}))
print(json.dumps({"id": request["id"], "result": {"data": [{"cwd": cwd, "skills": [skill]}]}}), flush=True)
""", encoding="utf-8")
        cli.chmod(0o755)

    def test_codex_probes_only_the_enabled_installed_skill_in_a_temporary_folder(self):
        self.fake_codex()
        expected = str(self.codex / "SKILL.md")
        result = self.invoke(LISTED_PATH=expected)
        self.assertEqual(result["host_discovery"], "codex_cli_verified")
        self.assertIn("new session", result["next_step"])
        cwd, _ = json.loads((self.home / "probe").read_text())
        self.assertFalse(Path(cwd).exists())
        other = self.home / "SKILL.md"
        other.write_text("Another skill")
        for env in ({"LISTED_PATH": str(other)}, {"LISTED_PATH": expected, "DISABLED": "1"},
                    {"BAD_PROTOCOL": "1"}):
            result = self.invoke("--target", "codex", **env)
            self.assertEqual(result["host_discovery"], "unverified")
            self.assertEqual(result["example"]["status"], "passed")

    def test_custom_destination_and_claude_never_start_codex(self):
        self.fake_codex()
        for args in (("--target", "claude"), ("--dest", self.codex)):
            self.assertEqual(self.invoke(*args)["host_discovery"], "unverified")
        self.assertFalse((self.home / "probe").exists())

    def test_partial_cli_response_times_out_and_closes_server(self):
        self.fake_codex()
        install(destination=self.codex)
        with patch.dict(os.environ, HOME=str(self.home), PATH=str(self.bin), STALL="1"):
            self.assertFalse(_codex_discovered(self.codex, timeout=0.5))
        cwd, pid = json.loads((self.home / "probe").read_text())
        self.assertFalse(Path(cwd).exists())
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    def test_installed_example_repeats_without_leaving_files_in_the_skill(self):
        for status in ("installed", "unchanged"):
            result = self.invoke("--target", "codex")
            self.assertEqual(result["status"], status)
            self.assertEqual(Path(result["path"]), self.codex)
            self.assertEqual(result["host_discovery"], "unverified")
            self.assertIn("new session", result["next_step"])
            self.assertTrue(result["prompt"].startswith("$easy-github Check Git status"))
            self.assertIn("project rules", result["prompt"])
            self.assertIn("PRs?", result["prompt"])
            self.assertIn("Leave everything unchanged", result["prompt"])
            self.assertFalse((self.home / "Easy GitHub").exists())
            self.assertEqual(result["example"], {"status": "passed", "mode": "local_git"})

    def test_codex_recognizes_shared_copy_and_link_and_refuses_ambiguous_installs(self):
        self.assertEqual(self.invoke("--dest", self.shared)["status"], "installed")
        self.assertEqual(self.invoke()["status"], "unchanged")
        developer = self.home / "developer"
        self.shared.rename(developer)
        self.shared.symlink_to(developer, target_is_directory=True)
        self.fake_codex()
        result = self.invoke("--target", "codex", LISTED_PATH=str(self.shared / "SKILL.md"))
        self.assertEqual(result["status"], "unchanged")
        self.assertEqual(result["host_discovery"], "codex_cli_verified")
        self.assertEqual(Path(result["path"]), self.shared)
        self.assertFalse(self.codex.exists())
        claude = self.invoke("--target", "claude", "--lang", "zh-CN")
        self.assertEqual(claude["status"], "installed")
        self.assertTrue(claude["prompt"].startswith("/easy-github 检查当前项目的 Git 状态"))
        self.assertIn("项目规则", claude["prompt"])
        self.assertIn("PR", claude["prompt"])
        self.assertIn("先别改动", claude["prompt"])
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

    def test_fresh_install_needs_no_atomic_directory_exchange(self):
        with patch.object(sys, "platform", "linux"), patch("ctypes.CDLL", return_value=object()):
            result, path = _install_for_example(None, self.codex)
            self.assertEqual(result["status"], "installed")
            self.assertEqual(path, self.codex)
            self.assertEqual(_install_for_example(None, self.codex)[0]["status"], "unchanged")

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


class AutomaticUpgradeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="easy-github-upgrade-")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.enterContext(patch.dict(os.environ, HOME=str(self.home), CODEX_HOME=""))
        self.destination = self.home / ".agents/skills/easy-github"
        self.destination.mkdir(parents=True)
        (self.destination / "SKILL.md").write_bytes(b"old release")
        # Offline fixture: pin this particular manifest only during the test.
        self.pin = self.write_manifest("0.0.1")
        self.enterContext(patch.dict(KNOWN_MANIFESTS, {"0.0.1": self.pin}))

    def write_manifest(self, version):
        digest = hashlib.sha256((self.destination / "SKILL.md").read_bytes()).hexdigest()
        data = json.dumps({"name": "easy-github", "version": version,
                           "files_sha256": {"SKILL.md": digest}}).encode()
        (self.destination / "manifest.json").write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    def test_upgrade_checks_exchange_support_before_staging(self):
        with patch.object(sys, "platform", "linux"), patch("ctypes.CDLL", return_value=object()):
            with self.assertRaisesRegex(InstallError, "renameat2"):
                _install_for_example(None, self.destination)
        self.assertFalse(list(self.home.rglob(".easy-github-upgrade-*")))
        self.assertEqual((self.destination / "SKILL.md").read_bytes(), b"old release")

    def test_upgrade_uses_existing_shared_install_and_removes_pristine_staging(self):
        with self.assertRaises(InstallError):
            install(destination=self.destination)  # Manual installs remain non-overwriting.
        result, path = _install_for_example("codex", None)
        self.assertEqual(path, self.destination)
        self.assertEqual(result["status"], "upgraded")
        self.assertEqual(result["previous_version"], "0.0.1")
        self.assertEqual(result["example"]["status"], "passed")
        self.assertFalse(destination_for().exists())
        self.assertFalse(list(self.home.rglob(".easy-github-upgrade-*")))
        self.assertEqual(_install_for_example("codex", None)[0]["status"], "unchanged")

    def test_edited_extra_rehashed_and_newer_packages_are_preserved(self):
        def refused():
            before = {p: p.read_bytes() for p in self.destination.iterdir()}
            with self.assertRaises(InstallError):
                _install_for_example(None, self.destination)
            self.assertEqual(before, {p: p.read_bytes() for p in self.destination.iterdir()})

        extra = self.destination / "notes.txt"
        extra.write_bytes(b"mine")
        refused()
        extra.unlink()
        (self.destination / "SKILL.md").write_bytes(b"my edits")
        refused()
        self.assertNotEqual(self.write_manifest("0.0.1"), self.pin)
        refused()
        with patch.dict(KNOWN_MANIFESTS, {"99.0.0": self.write_manifest("99.0.0")}):
            refused()

    def test_never_upgrades_through_a_developer_link(self):
        development = self.home / "development"
        self.destination.rename(development)
        self.destination.symlink_to(development, target_is_directory=True)
        with self.assertRaises(InstallError):
            _install_for_example("codex", None)
        self.assertTrue(self.destination.is_symlink())
        self.assertEqual((development / "SKILL.md").read_bytes(), b"old release")

    def test_failed_example_restores_verified_previous_release(self):
        with patch("install_skill._run_example", side_effect=InstallError("fixture failed")):
            with self.assertRaisesRegex(InstallError, "Restored"):
                _install_for_example(None, self.destination)
        self.assertEqual((self.destination / "SKILL.md").read_bytes(), b"old release")
        self.assertEqual(hashlib.sha256((self.destination / "manifest.json").read_bytes()).hexdigest(), self.pin)

    def test_preserves_changes_in_old_or_replaced_directory_during_verification(self):
        def change_old(path):
            previous = next(self.home.glob(".agents/.easy-github-upgrade-*/easy-github"))
            (previous / "notes.txt").write_bytes(b"mine")
            return {"status": "passed"}

        with patch("install_skill._run_example", side_effect=change_old):
            result, _ = _install_for_example(None, self.destination)
        previous = Path(result["previous_path"])
        self.assertEqual((previous / "notes.txt").read_bytes(), b"mine")
        self.assertEqual((previous / "SKILL.md").read_bytes(), b"old release")

    def test_failed_upgrade_never_replaces_another_installation_on_rollback(self):
        def replace(path):
            path.rename(self.home / "moved")
            path.mkdir()
            (path / "SKILL.md").write_bytes(b"new personal version")
            raise InstallError("fixture replacement")

        with patch("install_skill._run_example", side_effect=replace):
            with self.assertRaisesRegex(InstallError, "Check both"):
                _install_for_example(None, self.destination)
        self.assertEqual((self.destination / "SKILL.md").read_bytes(), b"new personal version")
        previous = next(self.home.glob(".agents/.easy-github-upgrade-*/easy-github"))
        self.assertEqual((previous / "SKILL.md").read_bytes(), b"old release")


if __name__ == "__main__":
    unittest.main()
