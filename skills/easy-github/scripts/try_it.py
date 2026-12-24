#!/usr/bin/env python3
"""Verify local Git in a disposable repository without touching the user's project."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def check_git(root, executable):
    # Keep the caller's repository, index, hooks and identity out of the check.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(HOME=str(root), XDG_CONFIG_HOME=str(root), GIT_CONFIG_NOSYSTEM="1",
               GIT_ATTR_NOSYSTEM="1", GIT_TEMPLATE_DIR="", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_CEILING_DIRECTORIES=str(root.parent), GIT_ALLOW_PROTOCOL="")

    def git(*args):
        result = subprocess.run([executable, *args], cwd=root, env=env, capture_output=True, timeout=10)
        if result.returncode:
            raise ValueError(result.stderr.decode("utf-8", "replace").strip() or "Git command failed.")
        return result.stdout

    git("init", "-q", "-b", "check")
    if not (root / ".git").is_dir():
        raise ValueError("Git did not initialize the temporary repository.")
    file = root / "check.txt"
    file.write_bytes(b"saved\n")
    git("add", "--", file.name)
    git("-c", "user.name=Easy GitHub", "-c", "user.email=check@example.invalid",
        "commit", "-q", "-m", "test: verify local Git")
    if git("show", "HEAD:check.txt") != b"saved\n":
        raise ValueError("Git did not save the expected content.")
    file.write_bytes(b"changed\n")
    if git("diff", "--name-only", "--", file.name).splitlines() != [b"check.txt"]:
        raise ValueError("Git did not detect the change.")
    git("restore", "--source=HEAD", "--", file.name)
    if file.read_bytes() != b"saved\n" or git("status", "--porcelain"):
        raise ValueError("Git did not restore the saved file.")


def main():
    if sys.platform not in ("darwin", "linux") or sys.version_info < (3, 11):
        return fail("unsupported_runtime", "Use Python 3.11 or later on macOS or Linux.")
    git = shutil.which("git")
    if not git:
        return fail("missing_git", "Git is required to run the local self-test.")
    try:
        with tempfile.TemporaryDirectory(prefix="easy-github-check-") as directory:
            check_git(Path(directory).resolve(strict=True), os.path.abspath(git))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        return fail("example_failed", str(error))
    print(json.dumps({"status": "passed", "mode": "local_git"}))
    return 0


def fail(code, message):
    print(json.dumps({"error": {"code": code, "message": message}}))
    return 1


if __name__ == "__main__":
    sys.exit(main())
