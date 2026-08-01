# Installable Export Template Package Design

## Goal

Produce a single encrypted `.tpz` artifact that Godot's Export Template Manager can install directly and that contains the complete standard platform template set for the source revision being built.

## Build coverage

The CI will build every template file declared by `editor/export/export_template_manager.cpp`:

- Windows: x86_32, x86_64, and arm64 debug and release executables, including console wrappers.
- Linux: x86_32, x86_64, arm32, and arm64 debug and release executables.
- macOS: the universal `macos.zip` export template.
- Web: threaded, non-threaded, and GDExtension variants in debug and release form.
- Android: `android_debug.apk`, `android_release.apk`, and `android_source.zip`.
- iOS: `ios.zip`.

All SCons invocations receive `SCRIPT_AES256_ENCRYPTION_KEY` only through the repository Actions secret.

## Workflow design

Platform workflows publish normalized, platform-specific artifacts after compiling their required debug and release variants. The top-level GHA workflow invokes a final package job only after all platform workflows succeed. That job downloads the normalized artifacts, validates that every required filename is present, creates a ZIP with a single `templates/` root directory, and uploads it using the `.tpz` extension.

The package name is derived from the built engine version, `Godot_v<version>_export_templates.tpz`. Godot treats TPZ files as ZIP archives and installs their `templates/` contents into the matching version directory.

## Failure handling

The package job fails on a missing artifact or required file. It does not publish partial packages, because a partial package can appear installed while failing later during export. Platform build logs and their individual artifacts remain available for diagnosing the missing component.

## Verification

CI verification consists of YAML validation, required-file manifest checks in the packaging job, ZIP listing verification that every entry is below `templates/`, and installing the resulting TPZ in a matching Godot editor as a manual acceptance check.
