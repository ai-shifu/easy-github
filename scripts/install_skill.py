#!/usr/bin/env python3
"""Install the bundled Easy GitHub skill without overwriting existing work."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time


NAME = "easy-github"
SOURCE = Path(__file__).resolve().parents[1] / "skills" / NAME
# SHA-256 of the complete manifest from each supported upgrade source.
# A locally regenerated manifest must never authorize replacing user files.
KNOWN_MANIFESTS = {
    "0.1.2": "3889d2bf115a7cc5d5a3d05f21335eb2413d7650c1c04a2beb331237df2dc906",  # 513742e
    "0.1.3": "51a7673f48a6f7b6cecb56b38ea9f6c316d3a581ee3f68e1ae55b32e06ab8efe",  # 9b3272a
    "0.1.4": "58c4bc9cfac308fdd82f4e3bcf2e8b31eb9ded30b61167485e74a029d262ec77",  # 6526e85
    "0.2.0": "4fa27ddbffb216e8e5b8b9b45b650243b5973ff6435d1f9f8a6046e87999e832",  # ff96577
}


class InstallError(ValueError):
    pass


def _payloads(source, *, known_only=False):
    source = Path(source)
    manifest_path = source / "manifest.json"
    if (source.is_symlink() or not source.is_dir() or manifest_path.is_symlink()
            or not manifest_path.is_file()):
        raise InstallError("The skill source and manifest must be regular files/directories, not symlinks.")
    try:
        manifest_bytes = manifest_path.read_bytes()
        manifest = json.loads(manifest_bytes)
    except (OSError, ValueError) as error:
        raise InstallError("Cannot read a valid skill manifest.") from error
    if not isinstance(manifest, dict) or manifest.get("name") != NAME:
        raise InstallError("The manifest must identify easy-github.")
    version = manifest.get("version")
    if not isinstance(version, str) or not re.fullmatch(
            r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?", version):
        raise InstallError("The manifest must contain a valid version.")
    if known_only and hashlib.sha256(manifest_bytes).hexdigest() != KNOWN_MANIFESTS.get(version):
        raise InstallError("Unrecognized installation.")
    hashes = manifest.get("files_sha256")
    if not isinstance(hashes, dict) or "SKILL.md" not in hashes:
        raise InstallError("The manifest must list SKILL.md and file hashes.")
    payloads = {"manifest.json": manifest_bytes}
    for name, expected in hashes.items():
        if not isinstance(name, str):
            raise InstallError("Invalid package path.")
        relative = PurePosixPath(name)
        if (not name or "\\" in name or ":" in name or relative.is_absolute() or ".." in relative.parts
                or name != relative.as_posix() or name == "manifest.json"):
            raise InstallError("Invalid package path: " + name)
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise InstallError("Invalid SHA-256 for: " + name)
        path = source
        for part in relative.parts:
            path /= part
            if path.is_symlink():
                raise InstallError("Package symlinks are not supported: " + name)
        if not path.is_file():
            raise InstallError("Package file is missing or not regular: " + name)
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise InstallError("Package hash mismatch: " + name)
        payloads[name] = data
    return version, payloads


def destination_for(target=None, dest=None):
    if target is not None and dest is not None:
        raise InstallError("Use either --target or --dest, not both.")
    if dest is not None:
        destination = Path(dest).expanduser()
        if not destination.is_absolute():
            raise InstallError("--dest must be an absolute path to the complete skill directory.")
        return destination
    if target in (None, "codex"):
        codex_root = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
        return codex_root.absolute() / "skills" / NAME
    if target == "claude":
        return Path.home() / ".claude" / "skills" / NAME
    raise InstallError("Unknown target: " + str(target))


def _matches(destination, payloads, identity=None):
    if destination.is_symlink() or not destination.is_dir():
        return False
    if identity is not None and not os.path.samestat(identity, destination.lstat()):
        return False
    expected_dirs = {str(parent) for name in payloads for parent in PurePosixPath(name).parents
                     if str(parent) != "."}
    found_files, found_dirs = set(), set()
    for path in destination.rglob("*"):
        name = path.relative_to(destination).as_posix()
        if path.is_symlink():
            return False
        if path.is_dir():
            found_dirs.add(name)
        elif path.is_file() and name in payloads and path.read_bytes() == payloads[name]:
            found_files.add(name)
        else:
            return False
    return found_files == set(payloads) and found_dirs == expected_dirs


def install(source=SOURCE, destination=None):
    version, payloads = _payloads(source)
    destination = Path(destination) if destination is not None else destination_for()
    destination = destination.expanduser().absolute()
    return _install_files(destination, version, payloads)


def _install_files(destination, version, payloads):
    result = {"name": NAME, "version": version, "path": str(destination)}
    if destination.exists() or destination.is_symlink():
        if _matches(destination, payloads):
            return {**result, "status": "unchanged"}
        raise InstallError(
            "Destination already exists and differs from this package: " + str(destination)
            + ". Move it to a backup location, inspect the backup, then rerun. No existing files were overwritten.")
    # Validate and read the whole package before creating anything. Exclusive
    # directory/file creation also refuses another installer winning a race.
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.mkdir(exist_ok=False)
    try:
        for name, data in payloads.items():
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
        if not _matches(destination, payloads):
            raise OSError("Installed files did not match the package")
    except OSError as error:
        raise InstallError(
            "Installation did not finish. Partial files were retained at " + str(destination)
            + "; inspect and move that directory to a backup before retrying.") from error
    return {**result, "status": "installed"}


def _swap(first, second):
    """Exchange two directories atomically. Never leave the Skill path vacant."""
    import ctypes

    libc = ctypes.CDLL(None, use_errno=True)
    name = "renameatx_np" if sys.platform == "darwin" else "renameat2"
    exchange = getattr(libc, name, None)
    if exchange is None:
        raise InstallError("This system does not support safe automatic upgrades.")
    # Both APIs use flag 2 for an exchange. Absolute paths ignore the dirfds.
    if exchange(-1, os.fsencode(first), -1, os.fsencode(second), 2):
        raise InstallError("Could not exchange Skill directories: " + os.strerror(ctypes.get_errno()))


def _upgrade(destination, version, payloads):
    refusal = f"Existing Skill at {destination} differs. Kept your files and skipped the upgrade."
    try:
        old_identity = destination.lstat()
        previous, original = _payloads(destination, known_only=True)
    except (OSError, InstallError) as error:
        raise InstallError(refusal) from error
    if (not re.fullmatch(r"\d+\.\d+\.\d+", version)
            or tuple(map(int, version.split("."))) <= tuple(map(int, previous.split(".")))
            or not _matches(destination, original)):
        raise InstallError(refusal)

    # Stage on the same volume, outside the host's skills search path.
    parent = destination.parent.resolve(strict=True)
    root = parent.parent if parent.name == "skills" else parent
    staged = Path(tempfile.mkdtemp(dir=root, prefix=".easy-github-upgrade-")) / NAME
    _install_files(staged, version, payloads)
    identity = staged.stat()
    if not _matches(destination, original, old_identity):
        raise InstallError(refusal)
    _swap(staged, destination)
    try:
        if not _matches(staged, original, old_identity) or not _matches(destination, payloads, identity):
            raise InstallError("The installation changed during the upgrade.")
        example = _run_example(destination)
        if not _matches(destination, payloads, identity):
            raise InstallError("The installation changed during verification.")
    except (OSError, InstallError) as error:
        try:
            if (not os.path.samestat(identity, destination.lstat())
                    or not os.path.samestat(old_identity, staged.lstat())):
                raise InstallError("An installation directory was replaced.")
            _swap(staged, destination)
        except (OSError, InstallError) as rollback:
            raise InstallError(f"Upgrade interrupted. Check both {destination} and {staged}.") from rollback
        raise InstallError(f"Upgrade failed. Restored the previous installation. "
                           f"Kept the unsuccessful copy at {staged}. {error}") from error
    result = {"name": NAME, "version": version, "path": str(destination), "status": "upgraded",
              "previous_version": previous, "example": example}
    # A writer may have continued working on the old directory during the
    # example. Keep it for inspection if its identity or contents changed.
    try:
        if _matches(staged, original, old_identity):
            shutil.rmtree(staged)
            staged.parent.rmdir()
            return result
    except OSError:
        pass
    return {**result, "previous_path": str(staged)}


def _install_for_example(target, dest):
    if sys.platform not in ("darwin", "linux") or sys.version_info < (3, 11):
        raise InstallError("Use Python 3.11 or later on macOS or Linux, then try again.")
    # The guided self-test exports a folder. Check for the same no-replace
    # operation as export_files before installing or swapping any files.
    operation = "renameatx_np" if sys.platform == "darwin" else "renameat2"
    try:
        import ctypes
        getattr(ctypes.CDLL(None), operation)
    except (AttributeError, ImportError, OSError) as error:
        raise InstallError(
            f"Safe export requires Python ctypes and system support for {operation}. "
            "Use a supported system. The installation was left unchanged.") from error
    try:
        git = subprocess.run(["git", "--version"], check=True, capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as error:
        raise InstallError("Git could not start. Install Git or fix its setup, then try again.") from error

    # Both project discovery and delivery require rev-parse --path-format.
    version = re.match(rb"git version (\d+)\.(\d+)(?=\.|\s|$)", git.stdout)
    if not version or tuple(map(int, version.groups())) < (2, 31):
        raise InstallError("Use Git 2.31 or later, then try again. No files were installed.")

    destination = destination_for(target, dest)
    shared = Path.home() / ".agents" / "skills" / NAME
    if dest is None and target in (None, "codex") and os.path.lexists(shared):
        # Both destinations end in NAME. Compare parents so a linked skills
        # directory counts once, but two separate leaf links still conflict.
        if os.path.lexists(destination) and not destination.parent.samefile(shared.parent):
            raise InstallError(f"Found Easy GitHub in both {shared} and {destination}. "
                               "Choose which copy to keep before trying again.")
        destination = shared
    version, payloads = _payloads(SOURCE)
    if destination.is_symlink():
        # Reuse an exact developer link but never upgrade through it.
        try:
            resolved = destination.resolve(strict=True)
        except (OSError, RuntimeError) as error:
            raise InstallError(f"Check the existing Easy GitHub link at {destination}.") from error
        if not _matches(resolved, payloads):
            raise InstallError(f"The linked Skill at {destination} differs from this package. "
                               "No files were changed.")
        return {"name": NAME, "version": version, "path": str(destination), "status": "unchanged"}, resolved
    if destination.exists() and not _matches(destination, payloads):
        return _upgrade(destination, version, payloads), destination
    return _install_files(destination, version, payloads), destination


def _run_example(directory):
    # Ignore Python environment and site customizations, but allow try_it.py
    # to import the sibling newgit.py from the verified installation.
    try:
        run = subprocess.run([sys.executable, "-E", "-S", "-B", str(directory / "scripts" / "try_it.py")],
                             capture_output=True, encoding="utf-8", timeout=60)
    except (subprocess.SubprocessError, UnicodeError) as error:
        raise InstallError("The example could not complete.") from error
    try:
        example = json.loads(run.stdout)
    except ValueError:
        raise InstallError(run.stderr.strip() or "The example returned no valid result.") from None
    if run.returncode or not isinstance(example, dict) or example.get("status") != "passed":
        detail = example.get("error") if isinstance(example, dict) else None
        raise InstallError(detail.get("message") if isinstance(detail, dict) else "The example did not pass.")
    return example


def _codex_replies(stream, timeout):
    """Read newline-delimited replies with one deadline, even for partial lines."""
    deadline = time.monotonic() + timeout
    pending = b""
    while (remaining := deadline - time.monotonic()) > 0:
        if not select.select([stream], [], [], remaining)[0]:
            break
        chunk = os.read(stream.fileno(), 65536)
        if not chunk or len(pending) > 4 * 1024 * 1024:
            break
        *lines, pending = (pending + chunk).split(b"\n")
        for line in lines:
            yield json.loads(line)


def _codex_discovered(directory, timeout=5):
    """Check the local CLI's skill list without starting a chat or loading the project."""
    try:
        cli = shutil.which("codex")
        if not cli:
            return False
        expected = (directory / "SKILL.md").resolve(strict=True)
        env = os.environ.copy()
        if env.get("CODEX_HOME"):
            env["CODEX_HOME"] = str(destination_for().parents[1])
        else:
            env.pop("CODEX_HOME", None)
        with tempfile.TemporaryDirectory(prefix="easy-github-check-") as temp:
            cwd = str(Path(temp).resolve())
            env["PWD"] = cwd
            with subprocess.Popen([cli, "app-server", "--listen", "stdio://"], cwd=cwd, env=env,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  bufsize=0, start_new_session=True) as server:
                replies = _codex_replies(server.stdout, timeout)

                def send(message):
                    server.stdin.write((json.dumps(message) + "\n").encode())
                    if "id" in message:
                        return next(r["result"] for r in replies if r.get("id") == message["id"])

                try:
                    send({"method": "initialize", "id": 1, "params": {
                        "clientInfo": {"name": "easy_github", "title": "Easy GitHub", "version": "1.0.0"}}})
                    send({"method": "initialized"})
                    result = send({"method": "skills/list", "id": 2,
                                   "params": {"forceReload": True, "cwds": [cwd]}})
                    return any(skill["name"] == NAME and skill["enabled"] is True
                               and Path(skill["path"]).is_absolute()
                               and Path(skill["path"]).resolve(strict=True) == expected
                               for row in result["data"] if row["cwd"] == cwd for skill in row["skills"])
                finally:
                    server.stdin.close()
                    try:
                        server.wait(timeout=0.3)
                    except subprocess.TimeoutExpired:
                        # The npm command may wrap a separate app-server process.
                        os.killpg(server.pid, signal.SIGKILL)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, AttributeError, StopIteration):
        # An unavailable CLI or a changed protocol does not invalidate the installation.
        return False


def _open_bakery(directory, language, tool, library=None):
    """Use only the installed, verified package. Keep the editable sample after self-test."""
    command = [sys.executable, "-E", "-S", "-B", str(directory / "scripts/local.py"),
               "bakery", "--lang", language, "--tool", tool]
    if library is not None:
        command.extend(["--library", str(library)])
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8")
        report = json.loads(result.stdout)
    except (OSError, ValueError) as error:
        raise InstallError("Could not open the bakery project.") from error
    if result.returncode or not report.get("preview"):
        raise InstallError(report.get("error", {}).get("message", "Could not open the bakery preview."))
    return report


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument("--target", choices=["codex", "claude"],
                             help="Skill host (default: codex)")
    destination.add_argument("--dest", type=Path,
                             help="Absolute path to a custom skill directory")
    parser.add_argument("--try-it", action="store_true",
                        help="Install or upgrade a recognized, unchanged release and run the local example")
    parser.add_argument("--bakery", action="store_true",
                        help="Include --try-it, then create or reopen your editable bakery page")
    parser.add_argument("--library", type=Path, help="Practice folder outside any Git project (with --bakery)")
    parser.add_argument("--lang", choices=("en", "zh-CN"), default="en")
    args = parser.parse_args()
    if args.library is not None and not args.bakery:
        parser.error("--library requires --bakery")
    result = {}
    try:
        if args.try_it or args.bakery:
            result, directory = _install_for_example(args.target, args.dest)
            if "example" not in result:
                result["example"] = _run_example(directory)
            if args.dest is None and args.target in (None, "codex") and _codex_discovered(directory):
                result["host_discovery"] = "codex_cli_verified"
                result["next_step"] = ("Codex CLI found Easy GitHub. If it isn't listed in your current "
                                       "session, open a new session.")
            else:
                result["host_discovery"] = "unverified"
                result["next_step"] = "Refresh your skills or open a new session if Easy GitHub isn't listed."
            if not args.dest:
                command = "/easy-github" if args.target == "claude" else "$easy-github"
                result["prompt"] = command + " Show me the example."
            if args.bakery:
                tool = args.target or ("local" if args.dest else "codex")
                result["bakery"] = _open_bakery(directory, args.lang, tool, args.library)
                result["prompt"] = ("把面包房网页的大标题改成“欢迎光临”。" if args.lang == "zh-CN"
                                    else "Change the bakery page heading to “Welcome”.")
        else:
            result = install(destination=destination_for(args.target, args.dest))
    except (InstallError, OSError) as error:
        prefix = "The Skill is installed, but the local example failed. " if result else ""
        if result.get("example"):
            prefix = "Installation and self-test passed. The bakery could not open. "
        print(json.dumps({**result, "error": prefix + str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
