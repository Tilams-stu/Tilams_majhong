"""Validate Mahjong Soul paipu links and write a local manifest.

The links themselves are not enough for training. They are the starting point
for opening/downloading logs from Mahjong Soul, then importing those logs into
the Mortal training data pipeline.
"""

from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qs, urlparse


PAIPU_RE = re.compile(r"^\d{6}-[0-9a-fA-F-]{36}_a\d+$")


@dataclass
class PaipuLink:
    line_no: int
    url: str
    paipu_id: str


def parse_link(line_no: int, url: str) -> PaipuLink:
    parsed = urlparse(url)
    if parsed.netloc != "game.maj-soul.com":
        raise ValueError(f"line {line_no}: unsupported host: {parsed.netloc}")

    query = parse_qs(parsed.query)
    paipu_values = query.get("paipu")
    if not paipu_values:
        raise ValueError(f"line {line_no}: missing paipu query parameter")

    paipu_id = paipu_values[0]
    if not PAIPU_RE.match(paipu_id):
        raise ValueError(f"line {line_no}: unexpected paipu id format: {paipu_id}")

    return PaipuLink(line_no=line_no, url=url, paipu_id=paipu_id)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Mahjong Soul paipu links.")
    parser.add_argument("--input", default="data/raw/paipu_links.txt", help="Text file with one paipu URL per line.")
    parser.add_argument("--manifest", default="data/raw/paipu_manifest.csv", help="Local CSV manifest to write.")
    args = parser.parse_args()

    input_path = Path(args.input)
    manifest_path = Path(args.manifest)

    if not input_path.exists():
        print(f"Missing input file: {input_path}")
        return 2

    links: list[PaipuLink] = []
    errors: list[str] = []
    seen: set[str] = set()

    for line_no, raw in enumerate(input_path.read_text(encoding="utf-8").splitlines(), start=1):
        url = raw.strip()
        if not url or url.startswith("#"):
            continue
        try:
            link = parse_link(line_no, url)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        if link.paipu_id in seen:
            errors.append(f"line {line_no}: duplicate paipu id: {link.paipu_id}")
            continue
        seen.add(link.paipu_id)
        links.append(link)

    for error in errors:
        print(f"ERROR {error}")

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["line_no", "paipu_id", "url", "raw_log", "mjai_log"])
        writer.writeheader()
        for link in links:
            writer.writerow(
                {
                    "line_no": link.line_no,
                    "paipu_id": link.paipu_id,
                    "url": link.url,
                    "raw_log": f"data/raw/logs/{link.paipu_id}.json",
                    "mjai_log": f"data/mjai/{link.paipu_id}.json.gz",
                }
            )

    print(f"Valid links: {len(links)}")
    print(f"Manifest: {manifest_path}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

