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
        result = installer.install(contents, skills_dir)
        self.assertEqual(result.status, "INSTALLED_ON_DISK")
        self.assertEqual(result.path, skills_dir.resolve() / installer.SKILL_NAME)
        self.assertEqual({name: (result.path / name).read_bytes() for name in contents}, contents)
        repeated = installer.install(contents, skills_dir, upgrade=True)
        self.assertEqual(repeated.status, "ALREADY_ON_DISK")
        self.assertIsNone(repeated.backup)

    def test_earlier_folder_install_is_recognized_without_a_copy_of_the_license(self):
        contents = self.contents()
        skill_files = {name: data for name, data in contents.items() if name != "LICENSE"}
        installer.install(skill_files, self.root)
        self.assertEqual(installer.install(contents, self.root).status, "ALREADY_ON_DISK")

    def test_preserves_a_modified_install(self):
        contents = self.contents()
        target = self.root / installer.SKILL_NAME
        target.mkdir()
        manifest = target / "SKILL.md"
        manifest.write_bytes(b"custom skill")
        with self.assertRaises(FileExistsError):
            installer.install(contents, self.root)
        self.assertEqual(manifest.read_bytes(), b"custom skill")

    def test_upgrade_preserves_the_old_skill_and_rollback_preserves_the_new_one(self):
        skills_dir = self.root / "skills"
        current = self.contents()
        old = {**current, "SKILL.md": current["SKILL.md"] + b"\nPrevious version.\n"}
        original = installer.install(old, skills_dir)
        upgraded = installer.install(current, skills_dir, upgrade=True)
        self.assertEqual(upgraded.status, "UPGRADED_ON_DISK")
        self.assertEqual((upgraded.backup / "SKILL.md").read_bytes(), old["SKILL.md"])
        self.assertEqual((original.path / "SKILL.md").read_bytes(), current["SKILL.md"])
        with self.assertRaisesRegex(installer.InstallError, "backup created for this skill directory"):
            installer.rollback(self.root / "other-skills", upgraded.backup)
        rolled_back = installer.rollback(skills_dir, upgraded.backup)
        self.assertEqual(rolled_back.status, "ROLLED_BACK_ON_DISK")
        self.assertEqual((rolled_back.path / "SKILL.md").read_bytes(), old["SKILL.md"])
        self.assertEqual((rolled_back.backup / "SKILL.md").read_bytes(), current["SKILL.md"])

    def test_failed_activation_restores_the_old_skill(self):
        skills_dir = self.root / "skills"
        current = self.contents()
        old = {**current, "SKILL.md": current["SKILL.md"] + b"\nPrevious version.\n"}
        original = installer.install(old, skills_dir)
        original_rename = Path.rename

        def fail_staged_rename(path, target):
            if path.name.startswith(".gaproxy-install-"):
                raise OSError("fixture activation failure")
            return original_rename(path, target)

        with patch.object(Path, "rename", autospec=True, side_effect=fail_staged_rename):
            with self.assertRaises(installer.InstallError) as error:
                installer.install(current, skills_dir, upgrade=True)
        self.assertEqual(error.exception.code, "WRITE_FAILED")
        self.assertEqual((original.path / "SKILL.md").read_bytes(), old["SKILL.md"])
        self.assertFalse((self.root / ".gaproxy-skills.lock").exists())

    def test_existing_lock_prevents_concurrent_changes(self):
        skills_dir = self.root / "skills"
        lock = self.root / ".gaproxy-skills.lock"
        lock.write_text("1234\n", encoding="utf-8")
        with self.assertRaises(installer.InstallError) as error:
            installer.install(self.contents(), skills_dir)
        self.assertEqual(error.exception.code, "INSTALL_BUSY")
        self.assertEqual(lock.read_text(encoding="utf-8"), "1234\n")
        self.assertFalse((skills_dir / installer.SKILL_NAME).exists())

    def test_reports_download_and_local_archive_failures_separately(self):
        with patch.object(installer, "urlopen", side_effect=OSError("network unavailable")):
            with self.assertRaises(installer.InstallError) as network:
                installer.load_package(None)
        self.assertEqual(network.exception.code, "DOWNLOAD_FAILED")
        with self.assertRaises(installer.InstallError) as local:
            installer.load_package(self.root / "missing.zip")
        self.assertEqual(local.exception.code, "ARCHIVE_READ_FAILED")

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

    def test_native_install_fallback_uses_the_same_asset_and_checksum(self):
        guide = (REPO_DIR / "INSTALL.md").read_text(encoding="utf-8")
        self.assertIn(installer.PACKAGE_URL, guide)
        self.assertIn(installer.PACKAGE_SHA256, guide)


if __name__ == "__main__":
    unittest.main()
