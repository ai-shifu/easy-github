#!/usr/bin/env python3
"""Check saving, previewing, restoring and exporting with temporary files."""

import json
import os
from pathlib import Path
import shutil
import sys
import tempfile


def example(root):
    from local import LocalVersions, find_folder, scan
    from export_files import export_folder

    source = root / "original"
    source.mkdir()
    title = source / "title.txt"
    title.write_text("Hello\n", encoding="utf-8")

    info = find_folder(source, root / "original.handoff")
    project = LocalVersions(Path(info["state"]))
    task = project.begin(info, scan(source)["fingerprint"], "Local version check", "simulation")
    draft = Path(task["workspace"]) / title.name
    if draft.read_bytes() != title.read_bytes():
        raise ValueError("The working copy did not match the original.")
    draft.write_text("Welcome\n", encoding="utf-8")
    info = find_folder(source, project.state)
    saved = project.before_edit(info, task["id"], task["attempt"], handoff=True,
                                fingerprint=scan(draft.parent)["fingerprint"])
    draft.write_text("Draft\n", encoding="utf-8")

    preview = project.history(info, task["id"], preview=True)
    if preview["before_edit"] != saved["version"]["id"]:
        raise ValueError("Could not find the version from before the edit.")
    page = Path(preview["preview"]).read_text(encoding="utf-8")
    if not all(json.dumps(text + "\n") in page for text in ("Hello", "Welcome", "Draft")):
        raise ValueError("The preview did not include all three titles.")
    restored = project.save_or_restore(info, task["id"], task["attempt"], handoff=True,
                                       version_id=saved["version"]["id"])
    recovered = project.save_or_restore(info, task["id"], restored["attempt"], handoff=True,
                                        version_id=restored["backup"]["id"])
    if (Path(recovered["workspace"]) / title.name).read_bytes() != draft.read_bytes():
        raise ValueError("The backup did not match the previous draft.")
    exported = export_folder(project, info, task["id"], saved["version"]["id"], root / "result")
    folder = Path(exported["destination"])
    if list(folder.iterdir()) != [folder / title.name] or (folder / title.name).read_bytes() != b"Welcome\n":
        raise ValueError("The exported folder did not match the saved version.")

    result = {
        "original": title.read_text(encoding="utf-8").rstrip("\n"),
        # Keep the original output key for installers. This version stays local.
        "delivered": (Path(restored["workspace"]) / title.name).read_text(encoding="utf-8").rstrip("\n"),
        "draft": draft.read_text(encoding="utf-8").rstrip("\n"),
    }
    if result != {"original": "Hello", "delivered": "Welcome", "draft": "Draft"}:
        raise ValueError("The original, saved version and draft did not match the expected titles.")
    return {"status": "passed", "mode": "local_example", **result}


def main():
    if sys.platform not in ("darwin", "linux") or sys.version_info < (3, 11):
        return fail("unsupported_runtime", "Use Python 3.11 or later on macOS or Linux.")
    if not shutil.which("git"):
        return fail("missing_git", "Git is required to run the local self-test.")

    # Keep this standalone process independent of the caller's Git repository,
    # custom configuration, hooks and signing setup. Only local fetches are needed.
    for key in list(os.environ):
        if key.startswith("GIT_"):
            del os.environ[key]
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_ATTR_NOSYSTEM="1",
                      GIT_TEMPLATE_DIR="", GIT_ALLOW_PROTOCOL="file")
    sys.dont_write_bytecode = True
    from newgit import PrototypeError

    try:
        with tempfile.TemporaryDirectory(prefix="easy-github-example-") as directory:
            # Git reads per-user ignore and attributes files even when the
            # global config file is disabled. Give it a clean home as well.
            root = Path(directory).resolve(strict=True)
            os.environ.update(HOME=str(root), XDG_CONFIG_HOME=str(root))
            result = example(root)
    except (OSError, ValueError, PrototypeError) as error:
        return fail("example_failed", str(error))
    print(json.dumps(result))
    return 0


def fail(code, message):
    print(json.dumps({"error": {"code": code, "message": message}}))
    return 1


if __name__ == "__main__":
    sys.exit(main())
