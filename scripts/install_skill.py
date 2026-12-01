#!/usr/bin/env python3
"""Install the published GAproxy skill into the current agent's local directory."""

import argparse
from collections import namedtuple
from contextlib import contextmanager
import hashlib
from io import BytesIO
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.request import urlopen
import zipfile


SKILL_NAME = "google-desktop-oauth-triage"
PACKAGE_VERSION = "v0.2.0"
PACKAGE_URL = f"https://github.com/BeatsAD/GAproxy-skill/releases/download/{PACKAGE_VERSION}/{SKILL_NAME}.zip"
PACKAGE_SHA256 = "4b68e8bd7817090f77e50df8433795ed45eea933c845d8b165cf868ea9c30a34"
PACKAGE_LIMIT = 1024 * 1024
PACKAGE_FILES = (
    "LICENSE",
    "references/macos.md",
    "references/windows.md",
    "scripts/probe_google_token.py",
    "SKILL.md",
)
AGENT_DIRS = {
    "trae-cn": ".trae-cn/skills",
    "trae": ".trae/skills",
    "workbuddy": ".workbuddy/skills",
    "qwenwork": ".qwenworkcn/skills",
    "qwen-code": ".qwen/skills",
    "codex": ".agents/skills",
    "claude-code": ".claude/skills",
    "cursor": ".cursor/skills",
    "copilot": ".copilot/skills",
    "gemini-cli": ".gemini/skills",
    "antigravity": ".gemini/config/skills",
    "devin-local": ".config/devin/skills",
    "opencode": ".config/opencode/skills",
}
DOUBAO_APPS = {
    "doubao": ("Doubao", ".doubao"),
    "doubao-work": ("DoubaoWork", ".doubaowork"),
}
InstallResult = namedtuple("InstallResult", ["status", "path", "backup"], defaults=[None])


class InstallError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def doubao_skills_dir(agent, home, platform, env):
    app, profile_marker = DOUBAO_APPS[agent]
    if platform == "darwin":
        roots = [home / "Library" / "Application Support" / app]
    elif platform == "win32":
        roots = [Path(env[key]) / app for key in ("LOCALAPPDATA", "APPDATA") if env.get(key)]
        roots.extend([path / "User Data" for path in roots])
    else:
        raise ValueError("Doubao desktop profile detection supports Windows and macOS.")

    relative = Path(profile_marker) / "agent_mode" / "workspace" / ".user_skills"
    candidates = set()
    for root in roots:
        if root.is_dir():
            for profile in (root, *sorted(root.iterdir())):
                directory = profile / relative
                if directory.is_dir():
                    candidates.add(directory.resolve())

    if len(candidates) == 1:
        return candidates.pop()
    if candidates:
        options = "\n".join(str(path) for path in sorted(candidates))
        raise InstallError("PROFILE_AMBIGUOUS", f"Multiple profiles. Use --skills-dir for the active profile only:\n{options}")
    raise InstallError("PROFILE_NOT_FOUND", "No existing Doubao .user_skills directory. Check the active local work profile.")


def load_package(archive_path):
    try:
        stream = urlopen(PACKAGE_URL, timeout=20) if archive_path is None else archive_path.open("rb")
        with stream as source:
            data = source.read(PACKAGE_LIMIT + 1)
    except OSError as error:
        code = "DOWNLOAD_FAILED" if archive_path is None else "ARCHIVE_READ_FAILED"
        raise InstallError(code, str(error)) from error

    if len(data) > PACKAGE_LIMIT or hashlib.sha256(data).hexdigest() != PACKAGE_SHA256:
        raise InstallError("PACKAGE_INVALID", "Package failed the published SHA-256 check.")

    expected = {f"{SKILL_NAME}/{file}" for file in PACKAGE_FILES}
    with zipfile.ZipFile(BytesIO(data)) as archive:
        if set(archive.namelist()) != expected or len(archive.infolist()) != len(expected):
            raise InstallError("PACKAGE_INVALID", "Package must contain one skill with the documented files.")
        if sum(x.file_size for x in archive.infolist()) > PACKAGE_LIMIT:
            raise InstallError("PACKAGE_INVALID", "Package files exceed the allowed size.")
        contents = {file: archive.read(f"{SKILL_NAME}/{file}") for file in PACKAGE_FILES}
    frontmatter = contents["SKILL.md"].decode("utf-8").split("---", 2)
    if len(frontmatter) < 3 or frontmatter[0] or not re.search(
        rf"(?m)^name: {re.escape(SKILL_NAME)}\s*$", frontmatter[1]
    ):
        raise InstallError("PACKAGE_INVALID", "Package has the wrong skill name.")
    return contents


def existing_matches(target, contents):
    if target.is_symlink() or not target.is_dir():
        return False
    for file, data in contents.items():
        existing = target / file
        if file == "LICENSE" and not existing.exists() and not existing.is_symlink():
            continue  # Earlier directory installs kept the license at the repository root.
        if existing.is_symlink() or not existing.is_file() or existing.read_bytes() != data:
            return False
    return True


@contextmanager
def install_lock(skills_dir):
    skills_dir.mkdir(parents=True, exist_ok=True)
    lock = skills_dir.parent / f".gaproxy-{skills_dir.name}.lock"
    try:
        handle = lock.open("x", encoding="utf-8")
    except FileExistsError as error:
        raise InstallError("INSTALL_BUSY", f"Check the installer lock and its process ID: {lock}") from error
    try:
        with handle:
            handle.write(f"{os.getpid()}\n")
        yield
    finally:
        lock.unlink(missing_ok=True)


def backup_root(skills_dir):
    return skills_dir.parent / ".gaproxy-backups" / skills_dir.name


def has_skill_manifest(path):
    manifest = path / "SKILL.md"
    return not path.is_symlink() and not manifest.is_symlink() and manifest.is_file()


def activate(staged, target, replace=False):
    backup = None
    if target.exists() or target.is_symlink():
        if not replace or not has_skill_manifest(target):
            raise FileExistsError(f"The target differs from the package or is not a regular skill directory: {target}")
        backups = backup_root(target.parent)
        backups.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix="previous-", dir=backups)) / SKILL_NAME
        target.rename(backup)
    try:
        staged.rename(target)
    except OSError as error:
        if backup is not None:
            try:
                if target.exists() or target.is_symlink():
                    raise FileExistsError(str(target))
                backup.rename(target)
            except OSError as restore_error:
                raise InstallError("RESTORE_NEEDED", f"Activation failed. The previous skill is saved at {backup}.") from restore_error
            raise InstallError("WRITE_FAILED", f"Activation failed and the previous skill was restored: {error}") from error
        raise
    return backup


def install(contents, skills_dir, upgrade=False):
    skills_dir = skills_dir.resolve()
    target = skills_dir / SKILL_NAME
    with install_lock(skills_dir):
        if target.exists() or target.is_symlink():
            if existing_matches(target, contents):
                return InstallResult("ALREADY_ON_DISK", target)
            if not upgrade or not has_skill_manifest(target):
                raise FileExistsError(f"An existing skill differs from the published package: {target}")

        staging = Path(tempfile.mkdtemp(prefix=".gaproxy-install-", dir=skills_dir.parent))
        for file, data in contents.items():
            destination = staging / file
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)

        backup = activate(staging, target, replace=upgrade)
        return InstallResult("UPGRADED_ON_DISK" if backup else "INSTALLED_ON_DISK", target, backup)


def rollback(skills_dir, backup):
    skills_dir = skills_dir.resolve()
    target = skills_dir / SKILL_NAME
    supplied = backup.expanduser().absolute()
    backup = supplied.resolve()
    if (
        supplied.is_symlink() or supplied.parent.is_symlink()
        or backup.name != SKILL_NAME or backup.parent.parent != backup_root(skills_dir).resolve()
    ):
        raise InstallError("BACKUP_INVALID", "Select a backup created for this skill directory.")
    with install_lock(skills_dir):
        if not has_skill_manifest(backup):
            raise InstallError("BACKUP_INVALID", f"The selected backup has no SKILL.md: {backup}")
        replaced = activate(backup, target, replace=True)
        return InstallResult("ROLLED_BACK_ON_DISK", target, replaced)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--agent", choices=tuple(sorted({*AGENT_DIRS, *DOUBAO_APPS})))
    destination.add_argument("--skills-dir", type=Path, help="The active client's verified skill directory")
    changes = parser.add_mutually_exclusive_group()
    changes.add_argument("--upgrade", action="store_true", help="Back up and replace an existing skill")
    changes.add_argument("--rollback", type=Path, metavar="BACKUP", help="Restore a backup made for this skill directory")
    parser.add_argument("--archive", type=Path, help="Use a local copy of the published ZIP")
    args = parser.parse_args()
    if args.rollback and args.archive:
        parser.error("--rollback uses the backup directory and does not take --archive")
    try:
        skills_dir = args.skills_dir
        if skills_dir is None:
            home = Path.home()
            if args.agent in DOUBAO_APPS:
                skills_dir = doubao_skills_dir(args.agent, home, sys.platform, os.environ)
            else:
                skills_dir = home / AGENT_DIRS[args.agent]
        skills_dir = skills_dir.expanduser()
    except InstallError as error:
        parser.exit(1, f"{error.code}: {error}\n")
    except (ValueError, OSError) as error:
        parser.exit(1, f"DESTINATION_FAILED: {error}\n")

    try:
        if args.rollback:
            result = rollback(skills_dir, args.rollback)
        else:
            result = install(load_package(args.archive), skills_dir, upgrade=args.upgrade)
    except InstallError as error:
        parser.exit(1, f"{error.code}: {error}\n")
    except FileExistsError as error:
        parser.exit(1, f"INSTALL_CONFLICT: {error}\n")
    except (ValueError, zipfile.BadZipFile) as error:
        parser.exit(1, f"PACKAGE_INVALID: {error}\n")
    except PermissionError as error:
        parser.exit(1, f"WRITE_DENIED: {error}\n")
    except OSError as error:
        parser.exit(1, f"WRITE_FAILED: {error}\n")

    print(f"{result.status} {result.path}")
    if result.backup:
        print(f"BACKUP_PATH {result.backup}")
    print(f"CLIENT_DISCOVERY_UNVERIFIED {SKILL_NAME}")


if __name__ == "__main__":
    main()
