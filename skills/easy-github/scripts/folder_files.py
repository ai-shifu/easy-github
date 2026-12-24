"""Read the selected folder as it is on disk, without using its Git index."""

from contextlib import contextmanager, ExitStack
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import tempfile


class FolderError(ValueError):
    pass


_CACHES = {
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".cache",
    ".tox", ".venv", "venv", "node_modules", ".next", ".nuxt", ".parcel-cache",
    ".ds_store", "thumbs.db",
}
_PRIVATE = {
    ".ssh", ".gnupg", ".aws", ".kube", ".docker", ".azure", ".netrc", ".npmrc",
    ".agents", ".claude", ".claude.json", ".codex", ".copilot", ".cursor", ".gemini", ".mcp.json",
    ".pypirc", ".git-credentials", ".htpasswd", ".env", ".secrets", "secrets",
    ".authinfo", ".token", "tokens.json", "token.json", "auth.json", "passwords.txt",
    "credentials", "id_rsa", "id_dsa", "id_ed25519", "id_ecdsa",
}


def _excluded(name, mode):
    name = name.casefold()
    if stat.S_ISLNK(mode):
        return "symlink"
    if not stat.S_ISREG(mode) and not stat.S_ISDIR(mode):
        return "special_file"
    if name in {".git", ".hg", ".svn"}:
        return "git_metadata"
    if name.endswith(".handoff"):
        return "handoff"
    if name.endswith(".log") or name == "logs":
        return "log"
    if name in _CACHES or name.endswith((".pyc", ".pyo")):
        return "dependency_or_cache"
    if (name in _PRIVATE or name.startswith((".env.", ".envrc", "secrets.", ".secrets.", "credentials."))
            or name.endswith((".env", ".key", ".pem", ".p12", ".pfx", ".jks", ".keystore"))
            or (name.endswith(".json") and any(s in name for s in (
                "service-account", "service_account", "client_secret", "credentials")))):
        return "private"


@contextmanager
def _directory(name, parent=None):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def _read(parent, name, path, *targets):
    """Hash the same bytes we copy. No component of the source can be a link."""
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise FolderError("File changed during the scan. Try again: " + path)
        executable = bool(info.st_mode & stat.S_IXUSR)
        digest = hashlib.sha256(bytes([executable]))
        with ExitStack() as stack:
            outputs = []
            for target in targets:
                if target is None:
                    continue
                target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                output = stack.enter_context(target.open("xb"))
                os.fchmod(output.fileno(), 0o700 if executable else 0o600)
                outputs.append(output)
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
                for output in outputs:
                    output.write(block)
        if info.st_ctime_ns != os.fstat(fd).st_ctime_ns:
            raise FolderError("File changed during the scan. Try again: " + path)
        return digest.digest(), info.st_size


def _ignored(rules, paths):
    # Evaluate only .gitignore files copied from within the selection. In
    # particular, never read an enclosing repo's config, hooks or index.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(HOME=str(rules), XDG_CONFIG_HOME=str(rules), GIT_CONFIG_NOSYSTEM="1")
    if not (rules / ".git").exists():
        init = subprocess.run(["git", "init", "--quiet", "--template="], cwd=rules, env=env,
                              capture_output=True)
        if init.returncode:
            raise FolderError("Git could not prepare the file selection.")
    result = subprocess.run(["git", "check-ignore", "--no-index", "--stdin", "-z"],
                            cwd=rules, env=env, input=b"".join(p.encode() + b"\0" for p in paths),
                            capture_output=True)
    if result.returncode not in (0, 1):
        raise FolderError("Git could not check .gitignore rules.")
    return {p.decode().rstrip("/") for p in result.stdout.split(b"\0") if p}


def scan(source: Path, destination: Path | None = None) -> dict:
    """List included files and omissions, optionally copying to an empty staging folder."""
    source = Path(source)
    if source.is_symlink() or not source.is_dir():
        raise FolderError("Choose a project folder, not a link or a single file.")
    source = source.resolve()
    if (Path.home().resolve().is_relative_to(source) or Path("/tmp").resolve().is_relative_to(source)
            or _excluded(source.name, stat.S_IFDIR)
            or any(p.name.casefold() in _PRIVATE | {".git"} for p in source.parents)):
        raise FolderError("Choose one project folder, not a home, system or private directory.")
    if destination is not None:
        destination = Path(destination)
        if (destination.is_symlink() or not destination.is_dir()
                or destination.resolve().is_relative_to(source) or any(destination.iterdir())):
            raise FolderError("Use an empty staging folder outside the source.")

    entries, excluded = {}, []

    def skip(path, reason):
        excluded.append({"path": path, "reason": reason})

    def walk(fd, prefix, check_rules):
        names = set(os.listdir(fd))
        nested = prefix and any(name.casefold() == ".git" for name in names)
        if nested or {"objects", "HEAD", "refs"} <= names or {"state.json", "repo.git"} <= names:
            if not prefix:
                raise FolderError("Choose the original project, not its internal history folder.")
            skip(prefix[:-1], "nested_repository")
            return
        candidates = {}
        for name in sorted(names):
            name.encode("utf-8")  # Reject undecodable entries before passing paths to JSON or Git.
            mode = os.stat(name, dir_fd=fd, follow_symlinks=False).st_mode
            path = prefix + name
            reason = _excluded(name, mode)
            if reason:
                skip(path, reason)
            else:
                candidates[name] = stat.S_ISDIR(mode)
        if candidates.get(".gitignore") is False:
            # Keep the exact rules used for selection, even when they ignore
            # themselves. Otherwise a restored draft can select different files.
            del candidates[".gitignore"]
            path = prefix + ".gitignore"
            entries[path] = _read(fd, ".gitignore", path, rules / path, destination / path if destination else None)
            check_rules = True
        ignored = set()
        if check_rules and candidates:
            paths = (prefix + name + ("/" if directory else "") for name, directory in candidates.items())
            ignored = _ignored(rules, paths)
        for name, directory in candidates.items():
            path = prefix + name
            if path in ignored:
                skip(path, "gitignore")
            elif directory:
                with _directory(name, fd) as child:
                    walk(child, path + "/", check_rules)
            else:
                entries[path] = _read(fd, name, path, destination / path if destination else None)

    try:
        with tempfile.TemporaryDirectory(prefix="easy-selection-", dir="/tmp") as scratch, _directory(source) as root:
            rules = Path(scratch)
            walk(root, "", False)
    except (OSError, UnicodeError) as error:
        raise FolderError("Cannot read or copy the selected files: " + str(error)) from error
    digest = hashlib.sha256()
    for path in sorted(entries):
        digest.update(path.encode() + b"\0" + entries[path][0])
    return {"files": sorted(entries), "excluded": sorted(excluded, key=lambda item: item["path"]),
            "fingerprint": digest.hexdigest(), "bytes": sum(size for _, size in entries.values())}
