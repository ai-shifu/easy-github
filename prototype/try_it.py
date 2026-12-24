#!/usr/bin/env python3
"""Try a local handoff with a temporary text file and simulated edits."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def git(directory, *args):
    result = subprocess.run(["git", "-C", str(directory), *args],
                            capture_output=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Git could not run the example.")
    return result.stdout.rstrip("\n")


def example(root, manager):
    source = root / "original"
    source.mkdir()
    git(source, "init", "-b", "example")
    title = source / "title.txt"
    title.write_text("Hello\n", encoding="utf-8")
    git(source, "add", "title.txt")
    git(source, "-c", "user.name=Example", "-c", "user.email=example@example.invalid",
        "commit", "-m", "Example homepage title")

    project = manager.initialize(source, root / "handoff")
    task = project.start("example", "simulation", "Change the homepage title")
    draft = Path(task["workspace"]) / title.name
    draft.write_text("Welcome\n", encoding="utf-8")
    delivery = project.submit(task["id"], task["attempt"], "Change the title", handoff=True)
    draft.write_text("Draft\n", encoding="utf-8")

    result = {
        "original": title.read_text(encoding="utf-8").rstrip("\n"),
        "delivered": git(project.repo, "show", delivery["sha"] + ":title.txt"),
        "draft": draft.read_text(encoding="utf-8").rstrip("\n"),
    }
    if result != {"original": "Hello", "delivered": "Welcome", "draft": "Draft"}:
        raise ValueError("The original, delivery and draft did not match the expected titles.")
    return {"status": "passed", "mode": "local_example", **result}


def main():
    if sys.platform not in ("darwin", "linux") or sys.version_info < (3, 11):
        return fail("unsupported_runtime", "Use Python 3.11 or later on macOS or Linux.")
    if not shutil.which("git"):
        return fail("missing_git", "Git is required to run the local example.")

    # Keep this standalone process independent of the caller's Git repository,
    # custom configuration, hooks and signing setup. Only local fetches are needed.
    for key in list(os.environ):
        if key.startswith("GIT_"):
            del os.environ[key]
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_ATTR_NOSYSTEM="1",
                      GIT_TEMPLATE_DIR="", GIT_ALLOW_PROTOCOL="file")
    sys.dont_write_bytecode = True
    from newgit import Prototype, PrototypeError

    try:
        with tempfile.TemporaryDirectory(prefix="easy-github-example-") as directory:
            # Git reads per-user ignore and attributes files even when the
            # global config file is disabled. Give it a clean home as well.
            os.environ.update(HOME=directory, XDG_CONFIG_HOME=directory)
            result = example(Path(directory), Prototype)
    except (OSError, ValueError, PrototypeError) as error:
        return fail("example_failed", str(error))
    print(json.dumps(result))
    return 0


def fail(code, message):
    print(json.dumps({"error": {"code": code, "message": message}}))
    return 1


if __name__ == "__main__":
    sys.exit(main())
