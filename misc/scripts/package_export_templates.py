#!/usr/bin/env python3
"""Create a Godot export-template TPZ archive from staged template files."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


VERSION_PATTERN = re.compile(r"^\d+\.\d+(?:\.\d+)?\.[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*$")


def package_templates(input_dir: Path, version: str, output: Path, required_files: list[str]) -> None:
    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError(f"Invalid Godot template version: {version}")
    if not input_dir.is_dir():
        raise ValueError(f"Template staging directory does not exist: {input_dir}")

    files = sorted(path for path in input_dir.rglob("*") if path.is_file())
    if not files:
        raise ValueError(f"Template staging directory is empty: {input_dir}")

    staged_names = {path.relative_to(input_dir).as_posix() for path in files}
    missing_files = sorted(set(required_files) - staged_names)
    if missing_files:
        raise ValueError("Missing required template files: " + ", ".join(missing_files))

    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("templates/version.txt", f"{version}\n")
        for file in files:
            archive.write(file, Path("templates") / file.relative_to(input_dir))


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--required-file", action="append", default=[])
    return parser.parse_args()


def main() -> int:
    arguments = parse_arguments()
    try:
        package_templates(arguments.input_dir, arguments.version, arguments.output, arguments.required_file)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
