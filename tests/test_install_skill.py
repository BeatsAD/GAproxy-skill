import hashlib
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


REPO_DIR = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("install_skill", REPO_DIR / "scripts" / "install_skill.py")
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)
SKILL = REPO_DIR / "skills" / installer.SKILL_NAME


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="gaproxy-test-", dir=os.environ.get("GAPROXY_TEST_TMP_DIR")))

    def contents(self):
        return {
            name: ((REPO_DIR if name == "LICENSE" else SKILL) / name).read_bytes()
            for name in installer.PACKAGE_FILES
        }

    def test_installs_and_recognizes_a_repeated_install(self):
        contents = self.contents()
        skills_dir = self.root / ".workbuddy" / "skills"
        status, destination = installer.install(contents, skills_dir)
        self.assertEqual(status, "INSTALLED_ON_DISK")
        self.assertEqual(destination, skills_dir / installer.SKILL_NAME)
        self.assertEqual({name: (destination / name).read_bytes() for name in contents}, contents)
        self.assertEqual(installer.install(contents, skills_dir), ("ALREADY_ON_DISK", destination))

    def test_earlier_folder_install_is_recognized_without_a_copy_of_the_license(self):
        contents = self.contents()
        skill_files = {name: data for name, data in contents.items() if name != "LICENSE"}
        _, destination = installer.install(skill_files, self.root)
        self.assertEqual(installer.install(contents, self.root), ("ALREADY_ON_DISK", destination))

    def test_preserves_a_modified_install(self):
        contents = self.contents()
        target = self.root / installer.SKILL_NAME
        target.mkdir()
        manifest = target / "SKILL.md"
        manifest.write_bytes(b"custom skill")
        with self.assertRaises(FileExistsError):
            installer.install(contents, self.root)
        self.assertEqual(manifest.read_bytes(), b"custom skill")

    def test_locates_the_active_doubao_profile_on_both_desktop_platforms(self):
        mac = self.root / "Library/Application Support/Doubao/Default/.doubao/agent_mode/workspace/.user_skills"
        windows = self.root / "Local/DoubaoWork/User Data/Default/.doubaowork/agent_mode/workspace/.user_skills"
        for path in (mac, windows):
            path.mkdir(parents=True)
        env = {"LOCALAPPDATA": str(self.root / "Local")}
        self.assertEqual(installer.doubao_skills_dir("doubao", self.root, "darwin", {}), mac.resolve())
        self.assertEqual(installer.doubao_skills_dir("doubao-work", self.root, "win32", env), windows.resolve())

    def test_multiple_doubao_profiles_require_an_explicit_path(self):
        base = self.root / "Library/Application Support/DoubaoWork"
        for profile in ("Default", "Profile 2"):
            (base / profile / ".doubaowork/agent_mode/workspace/.user_skills").mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "active profile only"):
            installer.doubao_skills_dir("doubao-work", self.root, "darwin", {})

    def test_archive_verifies_checksum_and_expected_files(self):
        contents = self.contents()
        file = self.root / "published.zip"
        with zipfile.ZipFile(file, "x") as archive:
            for name, data in contents.items():
                archive.writestr(f"{installer.SKILL_NAME}/{name}", data)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            installer.load_package(file)
        checksum = hashlib.sha256(file.read_bytes()).hexdigest()
        with patch.object(installer, "PACKAGE_SHA256", checksum):
            self.assertEqual(installer.load_package(file), contents)
        with zipfile.ZipFile(file, "a") as archive:
            archive.writestr("../extra", b"unexpected")
        checksum = hashlib.sha256(file.read_bytes()).hexdigest()
        with patch.object(installer, "PACKAGE_SHA256", checksum), self.assertRaisesRegex(ValueError, "documented files"):
            installer.load_package(file)


if __name__ == "__main__":
    unittest.main()
