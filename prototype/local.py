#!/usr/bin/env python3
"""Local versions of one selected folder, independent of GitHub and approvals."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from folder_files import FolderError, scan
from newgit import JsonArgumentParser, Prototype, PrototypeError, describe_location, locate, state_path
from version_view import render_preview


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def find_folder(folder, state=None):
    """Never silently broaden a selection to an enclosing Git project."""
    if folder.is_symlink() or not folder.is_dir():
        raise FolderError("Choose the project folder itself.")
    root = folder.resolve()
    if state is not None:
        if state.is_symlink():
            raise PrototypeError("invalid_state", "Choose the original history folder.")
        state = state_path(state)
    if not root.name or root == Path.home().resolve():
        raise FolderError("Choose one project folder.")
    boundary = None
    for parent in (root, *root.parents):
        if (parent.parent.name == "workspaces"
                and (parent.parent.parent / "repo.git").is_dir()):
            if root != parent:
                raise PrototypeError("draft_subfolder", "Versions cover the whole draft. Open the draft "
                                     "itself or choose a subfolder of the original project.")
            info = locate(root, state)
            if not info.get("work_id") or Path(info["root"]) != parent:
                raise PrototypeError("invalid_workspace", "Reopen the original folder.")
            return info
        if (parent.name.casefold().endswith(".handoff")
                or ((parent / "state.json").is_file() and (parent / "repo.git").is_dir())):
            raise FolderError("Open the original folder or the current draft.")
        if boundary is None and os.path.lexists(parent / ".git"):
            boundary = parent
    boundary = boundary or root
    if state is None:
        if boundary == root:
            state = root.with_name(root.name + ".handoff")
        else:
            suffix = hashlib.sha256(os.fsencode(root)).hexdigest()[:12]
            state = boundary.with_name(f"{boundary.name}-{suffix}.handoff")
    if state.is_relative_to(boundary) or root.is_relative_to(state):
        raise PrototypeError("invalid_state", "Keep history outside the project.")
    return describe_location(root, state, selection=root.name, enclosing_project=(
        str(boundary) if boundary != root else None))


class LocalVersions(Prototype):
    """Use the existing handoff lock and Git store. Local saves are never deliveries."""

    def _git(self, *args, **kwargs):
        return super()._git("-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                            *args, **kwargs)

    def _snapshot(self, folder, files):
        # The version must match disk bytes, even for CRLF or .gitattributes
        # filters. Stage raw blobs in a private index, never the user's index.
        with self._index() as env:
            self._git("read-tree", "--empty", env=env)
            for offset in range(0, len(files), 64):
                batch = files[offset:offset + 64]
                paths = [folder / name for name in batch]
                blobs = self._git("hash-object", "-w", "--no-filters", "--", *map(str, paths)).splitlines()
                records = []
                for name, path, blob in zip(batch, paths, blobs, strict=True):
                    mode = "100755" if path.stat().st_mode & 0o100 else "100644"
                    records.append(f"{mode} {blob}\t{name}\0")
                self._git("update-index", "-z", "--index-info", input="".join(records), env=env)
            return self._git("write-tree", env=env)

    def _version(self, work, folder, report, kind, label):
        tree = self._snapshot(folder, report["files"])
        sha = self._commit(tree, [], "Local version")
        version = {"id": self._id("v"), "kind": kind, "label": label, "created_at": _now(),
                   "sha": sha, "fingerprint": report["fingerprint"]}
        self._keep("refs/prototype/local/" + version["id"], sha)
        work["versions"].append(version)
        return version

    def _verified_commit(self, version):
        key = version["id"]
        self._require(re.fullmatch(r"v-[0-9a-f]{16}", key), "invalid_version", "Invalid version ID.")
        sha = self._git("rev-parse", "--verify", "refs/prototype/local/" + key + "^{commit}")
        self._require(sha == version["sha"], "invalid_version", "The saved version changed.")
        return sha

    def _blobs(self, version):
        """Verify a stored version before using its paths, sizes or object IDs."""
        sha = self._verified_commit(version)
        entries = self._git("ls-tree", "-rlz", sha, raw=True).decode().split("\0")[:-1]
        files = {}
        for entry in entries:
            header, name = entry.split("\t", 1)
            mode, kind, oid, size = header.split()
            self._require(mode in ("100644", "100755") and kind == "blob" and size.isdecimal()
                          and all(part.casefold() not in ("", ".", "..", ".git")
                                  for part in name.split("/")),
                          "invalid_version", "Unexpected file in saved version.")
            files[name] = (mode, oid, int(size))
        return files

    @contextmanager
    def _preview_files(self, version):
        """Read only blobs selected by the viewer, without checking out history."""
        files = self._blobs(version)
        with subprocess.Popen(["git", "--git-dir", str(self.repo), "cat-file", "--batch"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE) as reader:
            def read(name, room):
                _, oid, size = files[name]
                if size > room:
                    return None
                reader.stdin.write((oid + "\n").encode())
                reader.stdin.flush()
                header = reader.stdout.readline().split()
                self._require(header == [oid.encode(), b"blob", str(size).encode()],
                              "invalid_version", "Cannot preview a saved file.")
                data = reader.stdout.read(size)
                self._require(len(data) == size and reader.stdout.read(1) == b"\n",
                              "invalid_version", "Incomplete preview file.")
                return data

            yield list(files), read
            reader.stdin.close()
            self._require(reader.wait() == 0, "invalid_version", "Could not read the preview.")

    def _extract(self, version, target):
        """Copy only regular blobs from a registered, immutable local version."""
        blobs = self._blobs(version)
        if not blobs:
            return
        with tempfile.TemporaryFile(dir=self.state) as request:
            for _, oid, _ in blobs.values():
                request.write((oid + "\n").encode())
            request.seek(0)
            with subprocess.Popen(["git", "--git-dir", str(self.repo), "cat-file", "--batch"],
                                  stdin=request, stdout=subprocess.PIPE) as reader:
                for name, (mode, oid, _) in blobs.items():
                    path = target / name
                    header = reader.stdout.readline().split()
                    self._require(header[:2] == [oid.encode(), b"blob"] and len(header) == 3,
                                  "invalid_version", "Cannot read a saved file.")
                    remaining = int(header[2])
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as out:
                        while remaining:
                            block = reader.stdout.read(min(remaining, 1024 * 1024))
                            self._require(block, "invalid_version", "Incomplete saved file.")
                            out.write(block)
                            remaining -= len(block)
                    self._require(reader.stdout.read(1) == b"\n", "invalid_version", "Incomplete version.")
                    path.chmod(0o700 if mode == "100755" else 0o600)
                self._require(reader.wait() == 0, "invalid_version", "Could not read the full version.")

    def _extract_verified(self, version, directory):
        self._extract(version, directory)
        self._require(scan(directory)["fingerprint"] == version["fingerprint"],
                      "invalid_version", "Restored files did not match the saved version.")

    def _activate(self, work, version):
        # Preparing a fresh attempt leaves the previous workspace and its
        # excluded files in place. Preserving the base also preserves review rules.
        parent = self.state / "workspaces"
        self._require(not parent.is_symlink(), "invalid_state", "Unexpected workspace link.")
        base = work.get("base", version["sha"])
        result = self._new_attempt(work, base, work.get("onto_delivery_id"),
                                   populate=lambda directory: self._extract_verified(version, directory))
        work["active_version"] = version["id"]
        work.pop("before_edit", None)
        return result

    def begin(self, info, fingerprint, title, tool):
        self._require(not info.get("work_id"), "wrong_source", "Start from the original folder.")
        work = self._new_work("local", tool, title)
        work["versions"] = []
        with tempfile.TemporaryDirectory(prefix="easy-start-", dir=self.state.parent) as staging:
            folder = Path(staging)
            report = scan(Path(info["source"]), folder)
            self._require(report["fingerprint"] == fingerprint, "folder_changed",
                          "The folder changed. Check the file list again before starting.")
            first = info["status"] == "new"
            with self._opening(info, first) as data:
                original = self._version(work, folder, report, "original", "")
                if first:
                    self._keep(self.TEAM_REF, original["sha"])
                    data = {"version": 1, "source": info["source"], "source_head": original["sha"],
                            "works": {}, "deliveries": {}, "reviews": {}}
                result = self._activate(work, original)
                data["works"][work["id"]] = work
                self._save(data)
                return {**result, "state": str(self.state), "original": original,
                        "excluded": report["excluded"], "file_count": len(report["files"])}

    @contextmanager
    def _opening(self, info, first):
        if first:
            self.state.mkdir(mode=0o700, exist_ok=False)
        try:
            with self._locked(initializing=first, recover=False) as data:
                if first:
                    self._init_repo()
                else:
                    self._require(data["source"] == info["source"], "wrong_state", "Wrong project.")
                    self._require(not data.get("pending_accept"), "acceptance_conflict",
                                  "Finish the pending team operation first.")
                yield data
        except Exception:
            if first and not os.path.lexists(self.state / "state.json"):
                # Exclusive mkdir above. There was no prior history to remove.
                shutil.rmtree(self.state)
            raise

    @contextmanager
    def _task(self, info, work_id, attempt=None):
        self._require(info["status"] == "existing", "not_initialized", "Start a task in this folder first.")
        self._require(info.get("work_id", work_id) == work_id, "wrong_task", "Open the selected task.")
        with self._locked(recover=False) as data:
            self._require(data["source"] == info["source"], "wrong_state", "Wrong project.")
            work = self._get(data, "works", work_id)
            self._require(work.get("versions"), "not_local", "This task uses the team handoff workflow.")
            if attempt is not None:
                self._require(not data.get("pending_accept"), "acceptance_conflict",
                              "Finish the pending team operation first.")
                self._require(work["base"] == work["versions"][0]["sha"] and not work.get("preview_only"),
                              "team_update", "Continue this task in the team workflow.")
                self._require(attempt == work["attempt"], "stale_attempt", "Reopen the current draft.")
            root = Path(work["workspace"])
            found = locate(root, self.state)
            self._require(found.get("work_id") == work_id and str(root) == found["root"],
                          "invalid_workspace", "The selected folder no longer belongs to this task.")
            yield data, work, root

    def history(self, info, work_id, preview=False, selected=None, language="en", *, attempt=None):
        with self._task(info, work_id, attempt) as (_, work, root):
            return self._view(work, root, preview, selected, language)

    def before_edit(self, info, work_id, attempt, handoff, fingerprint):
        """Protect exactly the inspected draft before returning it to the coding tool."""
        self._require(handoff, "handoff_required", "Stop writing to this draft before starting another edit.")
        with self._task(info, work_id, attempt) as (data, work, root):
            version = next((v for v in reversed(work["versions"]) if v["fingerprint"] == fingerprint), None)
            with tempfile.TemporaryDirectory(dir=self.state) as scratch:
                folder = Path(scratch)
                if version:
                    # A valid commit ref alone does not guarantee the files can be restored.
                    self._extract_verified(version, folder)
                report = scan(root, None if version else folder)
                self._require(report["fingerprint"] == fingerprint, "draft_changed",
                              "The draft changed. Check it again before editing.")
                if not version:
                    version = self._version(work, folder, report, "checkpoint", "")
            # A later named save or a reused version can put this anywhere in history.
            if work.get("before_edit") != version["id"]:
                work["before_edit"] = version["id"]
                self._save(data)
            return {"status": "protected", "version": version, "workspace": str(root),
                    "attempt": attempt, "excluded": report["excluded"]}

    def _view(self, work, root, preview, selected, language):
        work_id = work["id"]
        with tempfile.TemporaryDirectory(dir=self.state) as scratch:
            draft = Path(scratch) / "draft"
            if preview:
                draft.mkdir()
            report = scan(root, draft if preview else None)
            versions = work["versions"]
            matches = [v["id"] for v in versions if v["fingerprint"] == report["fingerprint"]]
            rows = [dict(v) for v in versions] + [dict(id="draft", kind="draft",
                    label="", created_at="", fingerprint=report["fingerprint"])]
            result = {"title": work["title"], "work_id": work_id, "workspace": str(root),
                      "fingerprint": report["fingerprint"], "before_edit": work.get("before_edit"),
                      "attempt": work["attempt"], "versions": rows, "draft_matches": matches,
                      "excluded": report["excluded"]}
            if preview:
                pages = [*versions, dict(rows[-1], path=draft)]
                file = render_preview(Path(scratch), work["title"], pages, selected or "draft",
                                      language, saved_files=self._preview_files)
                destination = self.state / (self._id("preview") + ".html")
                file.chmod(0o600)
                file.rename(destination)
                result["preview"] = str(destination)
            return result

    def save_or_restore(self, info, work_id, attempt, handoff, *, label="", version_id=None,
                        language="en"):
        self._require(handoff, "handoff_required", "Stop writing to this draft before saving or restoring.")
        with self._task(info, work_id, attempt) as (data, work, root):
            target = None
            if version_id is not None:
                target = next((v for v in work["versions"] if v["id"] == version_id), None)
                self._require(target, "invalid_version", "Choose a saved version of this task.")
                self._verified_commit(target)
            with tempfile.TemporaryDirectory(dir=self.state) as scratch:
                folder = Path(scratch)
                report = scan(root, folder)
                saved = self._version(work, folder, report, "backup" if target else "saved", label)
                result = {"status": "saved", "version": saved, "workspace": str(root),
                          "attempt": attempt, "excluded": report["excluded"]}
                if target:
                    # Persist the rescue point before switching drafts.
                    self._save(data)
                    result = {**self._activate(work, target), "status": "restored",
                              "version": target, "backup": saved, "previous_workspace": str(root),
                              "excluded": report["excluded"]}
                self._save(data)
            # Render the exact draft that was just saved or restored while the lock is held.
            # A display failure must never cause an already recorded action to be repeated.
            try:
                shown = self._view(work, Path(work["workspace"]), True, None, language)
                self._require(shown["fingerprint"] == result["version"]["fingerprint"],
                              "draft_changed", "The draft changed while preparing the preview.")
                result.update(preview=shown["preview"], fingerprint=shown["fingerprint"])
            except (OSError, ValueError, PrototypeError) as error:
                result["preview_error"] = str(error)
            return result


def run(args):
    info = find_folder(args.source or Path("."), args.state)
    store = LocalVersions(Path(info["state"]))
    if args.command == "inspect":
        return {**info, **scan(Path(info["root"]))}
    if args.command == "begin":
        return store.begin(info, args.fingerprint, args.title, args.tool)
    if args.command == "before-edit":
        return store.before_edit(info, args.work, args.attempt, args.handoff, args.fingerprint)
    if args.command in ("history", "preview", "edited"):
        return store.history(info, args.work, args.command != "history", getattr(args, "version", None),
                             getattr(args, "lang", "en"), attempt=getattr(args, "attempt", None))
    if args.command == "export":
        from export_files import export_folder
        return export_folder(store, info, args.work, args.version, args.dest,
                             attempt=args.attempt, fingerprint=args.fingerprint,
                             handoff=args.handoff, language=args.lang)
    return store.save_or_restore(info, args.work, args.attempt, args.handoff, language=args.lang,
                                 label=getattr(args, "label", ""), version_id=getattr(args, "version", None))


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = JsonArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--state", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect")
    begin = commands.add_parser("begin")
    begin.add_argument("--fingerprint", required=True)
    begin.add_argument("--title", required=True)
    begin.add_argument("--tool", required=True)
    for name in ("history", "before-edit", "preview", "edited", "save", "restore", "export"):
        command = commands.add_parser(name)
        command.add_argument("--work", required=True)
        if name not in ("history", "before-edit"):
            command.add_argument("--lang", choices=["en", "zh-CN"], default="en")
        if name in ("preview", "restore", "export"):
            command.add_argument("--version", required=name != "preview")
        if name in ("before-edit", "edited", "save", "restore", "export"):
            command.add_argument("--attempt", type=int, required=name != "export")
        if name in ("before-edit", "save", "restore", "export"):
            command.add_argument("--handoff", action="store_true")
        if name == "save":
            command.add_argument("--label", required=True)
        if name == "export":
            command.add_argument("--dest", type=Path)
        if name in ("before-edit", "export"):
            command.add_argument("--fingerprint", required=name == "before-edit")
    try:
        args = parser.parse_args()
        result = run(args)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (PrototypeError, OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"error": {"code": getattr(error, "code", "folder_error"),
                                    "message": str(error)}}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    for key in list(os.environ):
        if key.startswith("GIT_"):
            del os.environ[key]
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TEMPLATE_DIR="",
                      GIT_ALLOW_PROTOCOL="file", GIT_NO_REPLACE_OBJECTS="1")
    sys.exit(main())
