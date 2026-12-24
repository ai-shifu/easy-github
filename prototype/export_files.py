"""Export one verified local version as an ordinary, standalone folder."""

from contextlib import contextmanager, ExitStack, suppress
import ctypes
import os
from pathlib import Path
import sys
import tempfile

from folder_files import scan
from newgit import PrototypeError


@contextmanager
def _parent(store, info, destination):
    """Open the target parent without following links or entering protected folders."""
    if not destination.is_absolute() or not destination.name or ".." in destination.parts:
        raise PrototypeError("invalid_destination", "Choose the full path of a new export folder.")
    if any(part.casefold() == ".git" or part.casefold().endswith(".handoff")
           for part in destination.parts):
        raise PrototypeError("invalid_destination", "Keep exports outside project history.")
    source = Path(info["source"])
    project = next((p for p in (source, *source.parents) if os.path.lexists(p / ".git")), source)
    scripts = Path(__file__).resolve().parent
    skill = scripts.parent if scripts.name == "scripts" else scripts.parent / "skills/easy-github"
    roots = (project, store.state, scripts, skill)
    error_message = "Keep exports outside the source, history and Skill."
    if any(destination.parent.is_relative_to(p) for p in roots):
        raise PrototypeError("invalid_destination", error_message)
    protected = [p.stat() for p in roots if p.exists()]

    # Compare filesystem identities too, e.g. aliases on case-insensitive volumes.
    flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
    with ExitStack() as stack:
        fd = None
        for part in destination.parent.parts:
            try:
                os.lstat(part, dir_fd=fd)
            except FileNotFoundError:
                with suppress(FileExistsError):
                    os.mkdir(part, mode=0o700, dir_fd=fd)
            try:
                fd = os.open(part, flags, dir_fd=fd)
            except OSError as error:
                raise PrototypeError("invalid_destination", "Choose a writable folder without links.") from error
            stack.callback(os.close, fd)
            current = os.fstat(fd)
            if any(os.path.samestat(current, item) for item in protected):
                raise PrototypeError("invalid_destination", error_message)
        yield fd


def _publish(fd, name, target):
    # Plain os.rename can silently replace an existing empty directory. Publish
    # only if the final name is still free, even with simultaneous exporters.
    function, exclusive = ("renameatx_np", 4) if sys.platform == "darwin" else ("renameat2", 1)
    rename = getattr(ctypes.CDLL(None, use_errno=True), function, None)
    if rename is None:
        raise PrototypeError("export_unavailable", "This system cannot safely publish an export.")
    if rename(fd, os.fsencode(name), fd, os.fsencode(target), exclusive):
        number = ctypes.get_errno()
        raise OSError(number, os.strerror(number), target)


def export_folder(store, info, work_id, version_id, destination, *,
                  fingerprint=None, attempt=None, handoff=False, language="en"):
    """Freeze the selected files under the task lock. Never switch the active draft."""
    default = destination is None
    if not default:
        destination = Path(destination).expanduser()
        # macOS aliases its standard temporary directories under /private.
        if sys.platform == "darwin" and destination.parts[:2] in (("/", "tmp"), ("/", "var")):
            destination = Path("/private") / destination.relative_to("/")

    with store._task(info, work_id, attempt) as (_, work, root):
        if default:
            # Keep a relocated bakery's exports out of a Git-managed home too.
            source = Path(info["source"])
            library = source.parent if work.get("sample") == "bakery" else Path.home().resolve() / "Easy GitHub"
            destination = library / "Exports" / source.name
        if version_id == "draft":
            store._require(handoff, "handoff_required", "Stop writing to the draft before exporting it.")
            store._require(attempt is not None and fingerprint, "draft_required",
                           "Check the current draft and its fingerprint before exporting.")
        else:
            version = next((v for v in work["versions"] if v["id"] == version_id), None)
            store._require(version, "invalid_version", "Choose a saved version of this task.")
            fingerprint = version["fingerprint"]

        with _parent(store, info, destination) as fd, tempfile.TemporaryDirectory(
                prefix=".easy-export-", dir=destination.parent) as staging:
            folder = Path(staging)
            if version_id == "draft":
                report = scan(root, folder)
                store._require(report["fingerprint"] == fingerprint, "draft_changed",
                               "The draft changed. Preview it again before exporting.")
                excluded = report["excluded"]
            else:
                store._extract(version, folder)
                excluded = []
            verified = scan(folder)
            store._require(not verified["excluded"] and verified["fingerprint"] == fingerprint,
                           "invalid_version", "The export did not match the selected files.")
            store._require(os.path.samestat(os.fstat(fd), destination.parent.stat()),
                           "invalid_destination", "The export location changed. Choose it again.")
            target = destination
            number = 1
            while True:
                try:
                    _publish(fd, folder.name, target.name)
                    break
                except FileExistsError:
                    if not default:
                        raise PrototypeError("destination_exists", "Choose a new name for the export.") from None
                    number += 1
                    target = destination.with_name(f"{destination.name} {number}")

        entry = str(target / "index.html") if "index.html" in verified["files"] else None
        return {**verified, "status": "exported", "destination": str(target), "version_id": version_id,
                "excluded": excluded, "entrypoint": entry}
