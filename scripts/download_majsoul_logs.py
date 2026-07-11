"""Prepare project-native Mahjong Soul paipu downloads.

This command replaces the browser userscript workflow as the stable entry point
for the project. It parses paipu links, reports which raw logs are present, and
will call the native downloader once the protocol client is implemented.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.majsoul.downloader import (  # noqa: E402
    MajsoulDownloadError,
    MajsoulProtocolNotReady,
    build_log_target,
    download_log,
    ensure_node_dependencies,
)
from tools.majsoul.paipu import PaipuRef, parse_paipu_ref  # noqa: E402


def load_paipu_refs(input_path: Path) -> tuple[list[PaipuRef], list[str]]:
    refs: list[PaipuRef] = []
    errors: list[str] = []
    seen: set[str] = set()

    for line_no, raw in enumerate(input_path.read_text(encoding="utf-8").splitlines(), start=1):
        value = raw.strip()
        if not value or value.startswith("#"):
            continue
        try:
            ref = parse_paipu_ref(value)
        except ValueError as exc:
            errors.append(f"line {line_no}: {exc}")
            continue
        if ref.paipu_id in seen:
            errors.append(f"line {line_no}: duplicate paipu id: {ref.paipu_id}")
            continue
        seen.add(ref.paipu_id)
        refs.append(ref)

    return refs, errors


def write_manifest(path: Path, refs: list[PaipuRef], output_dir: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["paipu_id", "url", "raw_log", "mjai_log"])
        writer.writeheader()
        for ref in refs:
            writer.writerow(
                {
                    "paipu_id": ref.paipu_id,
                    "url": ref.url,
                    "raw_log": str(output_dir / f"{ref.paipu_id}.json").replace("\\", "/"),
                    "mjai_log": ref.mjai_log_path,
                }
            )


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare or download Mahjong Soul paipu logs.")
    parser.add_argument("--input", default="data/raw/paipu_links.txt", help="Text file with paipu URLs or ids.")
    parser.add_argument("--output-dir", default="data/raw/logs", help="Directory for raw Mahjong Soul JSON logs.")
    parser.add_argument("--manifest", default="data/raw/paipu_manifest.csv", help="CSV manifest to write.")
    parser.add_argument("--download", action="store_true", help="Attempt native downloads instead of only reporting.")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    manifest_path = Path(args.manifest)

    if not input_path.exists():
        print(f"Missing input file: {input_path}")
        return 2

    refs, errors = load_paipu_refs(input_path)
    for error in errors:
        print(f"ERROR {error}")

    output_dir.mkdir(parents=True, exist_ok=True)
    write_manifest(manifest_path, refs, output_dir)

    if args.download:
        try:
            ensure_node_dependencies()
        except MajsoulProtocolNotReady as exc:
            print(f"TODO    {exc}")
            return 3

    missing = 0
    for ref in refs:
        target = build_log_target(ref, output_dir)
        status = "exists" if target.exists else "missing"
        print(f"{status:7} {ref.paipu_id} -> {target.output_path}")
        if target.exists:
            continue
        missing += 1
        if args.download:
            try:
                download_log(target)
            except MajsoulProtocolNotReady as exc:
                print(f"TODO    {ref.paipu_id}: {exc}")
                return 3
            except MajsoulDownloadError as exc:
                print(f"ERROR   {ref.paipu_id}: {exc}")
                return 4

    print(f"Valid links: {len(refs)}")
    print(f"Missing raw logs: {missing}")
    print(f"Manifest: {manifest_path}")

    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
