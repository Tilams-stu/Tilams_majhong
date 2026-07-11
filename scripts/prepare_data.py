"""Prepare and validate local mjai training data.

This script intentionally starts small:
- scan JSON / JSONL / JSON.GZ files
- validate that every non-empty line is JSON
- optionally gzip plain JSONL files into data/mjai

It does not convert MajSoul logs yet. That will live under tools/majsoul once
the first training loop is ready.
"""

from __future__ import annotations

import argparse
import gzip
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SUPPORTED_SUFFIXES = {".json", ".jsonl", ".gz"}


@dataclass
class FileReport:
    path: Path
    ok: bool
    events: int
    error: str | None = None


def iter_files(root: Path) -> Iterable[Path]:
    if root.is_file():
        yield root
        return

    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
            yield path


def open_text(path: Path):
    if path.suffix.lower() == ".gz":
        return gzip.open(path, "rt", encoding="utf-8")
    return path.open("r", encoding="utf-8")


def validate_json_lines(path: Path) -> FileReport:
    events = 0
    try:
        with open_text(path) as handle:
            for line_no, line in enumerate(handle, start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                json.loads(stripped)
                events += 1
    except Exception as exc:  # noqa: BLE001 - report exact validation failure.
        return FileReport(path=path, ok=False, events=events, error=f"line {line_no}: {exc}")

    return FileReport(path=path, ok=True, events=events)


def gzip_copy(source: Path, input_root: Path, output_root: Path) -> Path:
    relative = source.relative_to(input_root) if source.is_relative_to(input_root) else source.name
    if isinstance(relative, str):
        relative_path = Path(relative)
    else:
        relative_path = relative

    if relative_path.suffix.lower() == ".gz":
        target = output_root / relative_path
    else:
        target = output_root / relative_path.with_suffix(relative_path.suffix + ".gz")

    target.parent.mkdir(parents=True, exist_ok=True)

    with open_text(source) as src, gzip.open(target, "wt", encoding="utf-8") as dst:
        for line in src:
            if line.strip():
                dst.write(line if line.endswith("\n") else line + "\n")

    return target


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and prepare mjai JSONL data.")
    parser.add_argument("--input", default="data/raw", help="Input file or directory.")
    parser.add_argument("--output", default="data/mjai", help="Output directory for .json.gz files.")
    parser.add_argument("--check-only", action="store_true", help="Only validate files, do not write gzip output.")
    args = parser.parse_args()

    input_root = Path(args.input).resolve()
    output_root = Path(args.output).resolve()

    if not input_root.exists():
        print(f"Input path does not exist: {input_root}")
        return 2

    files = list(iter_files(input_root))
    if not files:
        print(f"No JSON/JSONL/GZ files found under: {input_root}")
        return 0 if args.check_only else 1

    ok_count = 0
    event_count = 0
    for path in files:
        report = validate_json_lines(path)
        if report.ok:
            ok_count += 1
            event_count += report.events
            print(f"OK   {path} ({report.events} events)")
            if not args.check_only:
                target = gzip_copy(path, input_root, output_root)
                print(f" ->  {target}")
        else:
            print(f"FAIL {path}: {report.error}")

    print("")
    print(f"Files: {len(files)}, valid: {ok_count}, events: {event_count}")
    return 0 if ok_count == len(files) else 3


if __name__ == "__main__":
    raise SystemExit(main())
