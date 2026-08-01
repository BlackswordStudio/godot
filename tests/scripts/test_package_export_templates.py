import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile


class PackageExportTemplatesTest(unittest.TestCase):
    def test_creates_tpz_with_version_and_staged_template(self):
        repository_root = pathlib.Path(__file__).parents[2]
        packager = repository_root / "misc" / "scripts" / "package_export_templates.py"

        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = pathlib.Path(temporary_directory)
            staging_directory = temporary_path / "staging"
            staging_directory.mkdir()
            (staging_directory / "windows_debug_x86_64.exe").write_bytes(b"debug-template")
            output_path = temporary_path / "templates.tpz"

            result = subprocess.run(
                [
                    sys.executable,
                    str(packager),
                    "--input-dir",
                    str(staging_directory),
                    "--version",
                    "4.7.1.stable",
                    "--output",
                    str(output_path),
                ],
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            with zipfile.ZipFile(output_path) as archive:
                self.assertEqual(archive.read("templates/version.txt"), b"4.7.1.stable\n")
                self.assertEqual(archive.read("templates/windows_debug_x86_64.exe"), b"debug-template")

    def test_rejects_missing_required_template(self):
        repository_root = pathlib.Path(__file__).parents[2]
        packager = repository_root / "misc" / "scripts" / "package_export_templates.py"

        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = pathlib.Path(temporary_directory)
            staging_directory = temporary_path / "staging"
            staging_directory.mkdir()
            (staging_directory / "windows_debug_x86_64.exe").write_bytes(b"debug-template")
            output_path = temporary_path / "templates.tpz"

            result = subprocess.run(
                [
                    sys.executable,
                    str(packager),
                    "--input-dir",
                    str(staging_directory),
                    "--version",
                    "4.7.1.stable",
                    "--output",
                    str(output_path),
                    "--required-file",
                    "windows_release_x86_64.exe",
                ],
                capture_output=True,
                text=True,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing required template files", result.stderr)


if __name__ == "__main__":
    unittest.main()
