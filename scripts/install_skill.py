#!/usr/bin/env python3
"""Install the published GAproxy skill into the current agent's local directory."""

import argparse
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
PACKAGE_URL = f"https://github.com/BeatsAD/GAproxy-skill/releases/download/v0.1.0/{SKILL_NAME}.zip"
PACKAGE_SHA256 = "34ef76563ff872c03b0fcad14adb591e831c0ff80317e176d0199caff2dbc5c7"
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
        raise ValueError(f"Multiple profiles. Use --skills-dir for the active profile only:\n{options}")
    raise ValueError("No existing Doubao .user_skills directory. Check the active local work profile.")


def load_package(archive_path):
    if archive_path is None:
        with urlopen(PACKAGE_URL, timeout=20) as source:
            data = source.read(PACKAGE_LIMIT + 1)
    else:
        with archive_path.open("rb") as source:
            data = source.read(PACKAGE_LIMIT + 1)

    if len(data) > PACKAGE_LIMIT or hashlib.sha256(data).hexdigest() != PACKAGE_SHA256:
        raise ValueError("Package failed the published SHA-256 check.")

    expected = {f"{SKILL_NAME}/{file}" for file in PACKAGE_FILES}
    with zipfile.ZipFile(BytesIO(data)) as archive:
        if set(archive.namelist()) != expected or len(archive.infolist()) != len(expected):
            raise ValueError("Package must contain one skill with the documented files.")
        if sum(x.file_size for x in archive.infolist()) > PACKAGE_LIMIT:
            raise ValueError("Package files exceed the allowed size.")
        contents = {file: archive.read(f"{SKILL_NAME}/{file}") for file in PACKAGE_FILES}
    frontmatter = contents["SKILL.md"].decode("utf-8").split("---", 2)
    if len(frontmatter) < 3 or frontmatter[0] or not re.search(
        rf"(?m)^name: {re.escape(SKILL_NAME)}\s*$", frontmatter[1]
    ):
        raise ValueError("Package has the wrong skill name.")
    return contents


def install(contents, skills_dir):
    target = skills_dir / SKILL_NAME

    def existing_matches():
        if target.is_symlink() or not target.is_dir():
            return False
        for file, data in contents.items():
            existing = target / file
            if file == "LICENSE" and not existing.exists() and not existing.is_symlink():
                continue  # Earlier directory installs kept the license at the repository root.
            if existing.is_symlink() or not existing.is_file() or existing.read_bytes() != data:
                return False
        return True

    if target.exists() or target.is_symlink():
        if existing_matches():
            return "ALREADY_ON_DISK", target
        raise FileExistsError(f"An existing skill differs from the published package: {target}")

    skills_dir.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".gaproxy-install-", dir=skills_dir.parent))
    for file, data in contents.items():
        destination = staging / file
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)

    if target.exists() or target.is_symlink():
        if existing_matches():
            return "ALREADY_ON_DISK", target
        raise FileExistsError(f"The target was created during installation: {target}")
    try:
        staging.rename(target)
    except OSError:
        if existing_matches():
            return "ALREADY_ON_DISK", target
        raise
    return "INSTALLED_ON_DISK", target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--agent", choices=tuple(sorted({*AGENT_DIRS, *DOUBAO_APPS})))
    destination.add_argument("--skills-dir", type=Path, help="The active client's verified skill directory")
    parser.add_argument("--archive", type=Path, help="Use a local copy of the published ZIP")
    args = parser.parse_args()
    try:
        skills_dir = args.skills_dir
        if skills_dir is None:
            home = Path.home()
            if args.agent in DOUBAO_APPS:
                skills_dir = doubao_skills_dir(args.agent, home, sys.platform, os.environ)
            else:
                skills_dir = home / AGENT_DIRS[args.agent]
        status, path = install(load_package(args.archive), skills_dir.expanduser())
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Installation stopped: {error}\n")
    print(f"{status} {path}")
    print(f"Skill: {SKILL_NAME}. Check discovery in the active client before claiming it is loaded.")


if __name__ == "__main__":
    main()
