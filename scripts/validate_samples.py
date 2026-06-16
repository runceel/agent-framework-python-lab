"""Validate sample Python files for basic syntax and naming conventions."""

from __future__ import annotations

import argparse
import py_compile
import re
from pathlib import Path


TUTORIAL_FILE_PATTERN = re.compile(r"^\d{2}_[a-z0-9_]+\.py$")
SNAKE_CASE_FILE_PATTERN = re.compile(r"^[a-z][a-z0-9_]*\.py$")


def iter_sample_files(samples_dir: Path) -> list[Path]:
    return sorted(path for path in samples_dir.rglob("*.py") if path.name != "__init__.py")


def validate_name(path: Path, samples_dir: Path) -> str | None:
    relative = path.relative_to(samples_dir)
    if relative.parts[0] == "01-get-started":
        if not TUTORIAL_FILE_PATTERN.match(path.name):
            return "getting-started samples must use NN_name.py"
        return None

    if not SNAKE_CASE_FILE_PATTERN.match(path.name):
        return "concept samples must use snake_case.py"
    return None


def validate_samples(samples_dir: Path) -> int:
    sample_files = iter_sample_files(samples_dir)
    if not sample_files:
        print("No sample Python files found.")
        return 0

    failures: list[str] = []
    for path in sample_files:
        name_error = validate_name(path, samples_dir)
        if name_error:
            failures.append(f"{path}: {name_error}")

        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as error:
            failures.append(f"{path}: {error.msg}")

    if failures:
        for failure in failures:
            print(failure)
        return 1

    print(f"Validated {len(sample_files)} sample file(s).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate sample Python files.")
    parser.add_argument(
        "--samples-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "samples",
        help="Path to the samples directory.",
    )
    args = parser.parse_args()

    samples_dir = args.samples_dir
    if not samples_dir.is_dir():
        parser.error(f"samples directory does not exist: {samples_dir}")

    return validate_samples(samples_dir)


if __name__ == "__main__":
    raise SystemExit(main())
