"""Exercise packaging safety without starting a server or contacting GitHub."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("package_site", ROOT / "scripts/package_site.py")
packager = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(packager)


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = self.base / "source"
        self.source.mkdir()
        self.output = self.base / "output"
        self.output.mkdir()
        for relative in packager.PUBLIC_FILES:
            destination = self.source / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, destination)

    def package(self):
        return packager.package_site(self.source, temporary_root=self.output)

    def test_only_reviewed_public_files_are_copied_and_source_is_unchanged(self):
        (self.source / ".env").write_text("SECRET=must-not-be-published")
        (self.source / ".git").mkdir()
        (self.source / ".git/config").write_text("private Git metadata")
        (self.source / "README.md").write_text("internal notes")
        before = {str(p.relative_to(self.source)): p.read_bytes() for p in self.source.rglob("*") if p.is_file()}
        artifact = self.package()
        published = {str(p.relative_to(artifact)) for p in artifact.rglob("*") if p.is_file()}
        self.assertEqual(published, set(packager.PUBLIC_FILES))
        for relative in packager.PUBLIC_FILES:
            self.assertEqual((artifact / relative).read_bytes(), (self.source / relative).read_bytes())
            self.assertEqual((artifact / relative).stat().st_nlink, 1)
        after = {str(p.relative_to(self.source)): p.read_bytes() for p in self.source.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_missing_asset_fails_before_output_is_created(self):
        (self.source / "profile.jpg").unlink()
        with self.assertRaisesRegex(ValueError, "Missing public file"):
            self.package()
        self.assertEqual(list(self.output.iterdir()), [])

    def test_reference_to_nonpublic_file_blocks_packaging(self):
        page = self.source / "index.html"
        page.write_text(page.read_text() + '<img src=".env">')
        with self.assertRaisesRegex(ValueError, "allowlist"):
            self.package()
        self.assertEqual(list(self.output.iterdir()), [])

    def test_broken_anchor_blocks_packaging(self):
        page = self.source / "index.html"
        page.write_text(page.read_text() + '<a href="#missing-section">Broken</a>')
        with self.assertRaisesRegex(ValueError, "Missing section anchor"):
            self.package()

    def test_project_absolute_paths_are_rejected(self):
        page = self.source / "index.html"
        page.write_text(page.read_text() + '<img src="/profile.jpg">')
        with self.assertRaisesRegex(ValueError, "relative public asset"):
            self.package()

    def test_symlinked_file_is_rejected(self):
        target = self.source / "profile.jpg"
        outside = self.base / "outside.jpg"
        target.rename(outside)
        target.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "Symlink"):
            self.package()
        self.assertTrue(outside.is_file())

    def test_symlinked_directory_is_rejected(self):
        (self.source / "assets").rename(self.base / "outside-assets")
        (self.source / "assets").symlink_to(self.base / "outside-assets", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Symlink"):
            self.package()

    def test_failed_copy_cleans_only_its_own_new_output(self):
        unrelated = self.output / "existing-output"
        unrelated.mkdir()
        (unrelated / "keep.txt").write_text("keep")
        with mock.patch.object(packager.shutil, "copyfile", side_effect=OSError("simulated disk failure")):
            with self.assertRaisesRegex(OSError, "disk failure"):
                self.package()
        self.assertEqual(list(self.output.iterdir()), [unrelated])
        self.assertEqual((unrelated / "keep.txt").read_text(), "keep")
        self.assertTrue((self.source / "index.html").is_file())

    def test_repeated_runs_create_separate_artifacts(self):
        first = self.package()
        saved = (first / "index.html").read_bytes()
        second = self.package()
        self.assertNotEqual(first, second)
        self.assertEqual((first / "index.html").read_bytes(), saved)

    def test_entrypoint_outputs_artifact_for_actions_without_running_git(self):
        github_output = self.base / "github-output"
        environment = dict(os.environ, TMPDIR=str(self.output), GITHUB_OUTPUT=str(github_output))
        result = subprocess.run(["bash", str(ROOT / "deploy-gh-pages.sh")], cwd=self.base, env=environment, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        key, value = github_output.read_text().strip().split("=", 1)
        self.assertEqual(key, "artifact_path")
        artifact = Path(value)
        self.assertTrue((artifact / "index.html").is_file())
        self.assertFalse((artifact / ".git").exists())
        self.assertNotIn("git push", (ROOT / "deploy-gh-pages.sh").read_text())
        self.assertNotIn("git checkout", (ROOT / "deploy-gh-pages.sh").read_text())


if __name__ == "__main__":
    unittest.main()
