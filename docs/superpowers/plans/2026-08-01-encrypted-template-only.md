# Encrypted Template-Only CI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build encrypted export templates only and publish them as one installable TPZ artifact.

**Architecture:** A dedicated callable workflow builds the required template targets without editor jobs. The stable-sync workflow dispatches that workflow after creating a new stable branch. A final package job validates a template manifest and zips the staged files below `templates/`.

**Tech Stack:** GitHub Actions, Bash, Python standard-library `zipfile`, SCons, Gradle, Xcode.

## Global Constraints

- The only key source is `${{ secrets.SCRIPT_AES256_ENCRYPTION_KEY }}`.
- No editor targets are included in the template-only workflow.
- A TPZ must contain `templates/version.txt` and no archive entries outside `templates/`.

### Task 1: Create TPZ packaging utility

**Files:**

- Create: `misc/scripts/package_export_templates.py`
- Create: `tests/scripts/test_package_export_templates.py`

- [ ] Write a failing unit test that stages `windows_debug_x86_64.exe`, invokes the packager, and asserts the output has `templates/version.txt` and `templates/windows_debug_x86_64.exe`.
- [ ] Run `python -m unittest tests.scripts.test_package_export_templates` and confirm failure because the packager is missing.
- [ ] Implement a Python CLI with `--input-dir`, `--version`, and `--output`; reject invalid versions and package sorted staged files under `templates/`.
- [ ] Re-run the unit test and confirm pass.

### Task 2: Build only encrypted templates

**Files:**

- Create: `.github/workflows/encrypted_export_templates.yml`

- [ ] Define a callable and manually dispatchable workflow with `SCRIPT_AES256_ENCRYPTION_KEY` as a required secret.
- [ ] Add jobs for Windows, Linux, macOS, Android, iOS, and Web using only `template_debug` and `template_release` targets, then stage files with the names required by `ExportTemplateManager::_initialize_template_data()`.
- [ ] In each job, assert its staged files exist before uploading its artifact.
- [ ] Verify all SCons jobs receive the secret through environment only.

### Task 3: Package and trigger templates

**Files:**

- Modify: `.github/workflows/encrypted_export_templates.yml`
- Modify: `.github/workflows/sync-stable-release.yml`

- [ ] Add a package job that depends on every platform template job, downloads artifacts, writes `templates/version.txt`, validates the required manifest, and uploads `Godot_v<version>_export_templates.tpz` for 60 days.
- [ ] Replace the stable-sync `runner.yml` dispatch with `encrypted_export_templates.yml` dispatch.
- [ ] Validate workflow YAML and run a manual dispatch after adding the repository secret; download the TPZ, run `unzip -t`, and import it with the matching Godot editor.
