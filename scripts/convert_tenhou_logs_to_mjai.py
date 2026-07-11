"""Convert local tenhou.net/6 JSON logs to Mortal training .json.gz files.

Mahjong Soul browser export tools used with mjai-reviewer commonly save logs in
tenhou.net/6 JSON format. This script calls mjai-reviewer with --no-review and
--mjai-out, then gzips the resulting JSON Lines for Mortal training.
"""

from __future__ import annotations

import argparse
import gzip
import json
import subprocess
import sys
from pathlib import Path


def validate_json_lines(path: Path) -> int:
    count = 0
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            json.loads(stripped)
            count += 1
    return count


def gzip_file(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rt", encoding="utf-8") as src, gzip.open(target, "wt", encoding="utf-8") as dst:
        for line in src:
            if line.strip():
                dst.write(line if line.endswith("\n") else line + "\n")


def convert_one(reviewer: Path, source: Path, tmp_mjai: Path) -> None:
    tmp_mjai.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(reviewer),
        "--no-review",
        "--no-open",
        "-i",
        str(source),
        "--mjai-out",
        str(tmp_mjai),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
    if proc.returncode != 0:
        if proc.stdout:
            print(proc.stdout)
        if proc.stderr:
            print(proc.stderr, file=sys.stderr)
        raise RuntimeError(f"mjai-reviewer failed for {source}")


def iter_sources(input_dir: Path) -> list[Path]:
    return sorted(path for path in input_dir.glob("*.json") if path.is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert local tenhou.net/6 JSON logs to .json.gz mjai logs.")
    parser.add_argument("--input-dir", default="data/raw/logs", help="Directory containing local .json logs.")
    parser.add_argument("--output-dir", default="data/mjai", help="Directory for .json.gz mjai logs.")
    parser.add_argument(
        "--reviewer",
        default="engine/vendor/mjai-reviewer/target/release/mjai-reviewer.exe",
        help="Path to built mjai-reviewer executable.",
    )
    parser.add_argument("--tmp-dir", default="data/raw/mjai_tmp", help="Local temp directory for plain mjai JSONL.")
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    reviewer = Path(args.reviewer)
    tmp_dir = Path(args.tmp_dir)

    if not input_dir.exists():
        print(f"Input directory does not exist yet: {input_dir}")
        print("Put downloaded Mahjong Soul/Tenhou-format JSON logs there first.")
        return 0

    if not reviewer.exists():
        print(f"Missing mjai-reviewer binary: {reviewer}")
        print("Build it first with: powershell -ExecutionPolicy Bypass -File scripts/build_mjai_reviewer.ps1")
        return 2

    sources = iter_sources(input_dir)
    if not sources:
        print(f"No .json logs found under: {input_dir}")
        return 0

    converted = 0
    for source in sources:
        tmp_mjai = tmp_dir / f"{source.stem}.mjai.json"
        target = output_dir / f"{source.stem}.json.gz"
        print(f"Converting {source} -> {target}")
        convert_one(reviewer, source, tmp_mjai)
        events = validate_json_lines(tmp_mjai)
        gzip_file(tmp_mjai, target)
        print(f"  events: {events}")
        converted += 1

    print(f"Converted logs: {converted}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

