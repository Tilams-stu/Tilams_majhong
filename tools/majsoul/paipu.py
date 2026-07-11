"""Parse and normalize Mahjong Soul paipu links."""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse


PAIPU_ID_RE = re.compile(r"\b\d{6}-[0-9a-fA-F-]{36}_a\d+\b")
SUPPORTED_HOSTS = {
    "game.maj-soul.com",
    "mahjongsoul.game.yo-star.com",
    "majsoul.union-game.com",
}


@dataclass(frozen=True)
class PaipuRef:
    """A normalized Mahjong Soul paipu reference."""

    paipu_id: str
    source: str

    @property
    def url(self) -> str:
        return f"https://game.maj-soul.com/1/?paipu={self.paipu_id}"

    @property
    def raw_log_path(self) -> str:
        return f"data/raw/logs/{self.paipu_id}.json"

    @property
    def mjai_log_path(self) -> str:
        return f"data/mjai/{self.paipu_id}.json.gz"


def extract_paipu_id(text: str) -> str:
    """Extract a paipu id from a URL, raw id, or copied text."""

    value = text.strip()
    if not value:
        raise ValueError("empty paipu value")

    parsed = urlparse(value)
    if parsed.scheme and parsed.netloc:
        host = parsed.netloc.lower()
        if host not in SUPPORTED_HOSTS:
            raise ValueError(f"unsupported Mahjong Soul host: {parsed.netloc}")

        query = parse_qs(parsed.query)
        if "paipu" in query and query["paipu"]:
            paipu_id = query["paipu"][0]
            if PAIPU_ID_RE.fullmatch(paipu_id):
                return paipu_id
            raise ValueError(f"unexpected paipu id format: {paipu_id}")

    match = PAIPU_ID_RE.search(value)
    if match:
        return match.group(0)

    raise ValueError("missing Mahjong Soul paipu id")


def parse_paipu_ref(text: str) -> PaipuRef:
    paipu_id = extract_paipu_id(text)
    return PaipuRef(paipu_id=paipu_id, source=text.strip())

