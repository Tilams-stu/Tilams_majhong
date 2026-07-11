"""Project-native Mahjong Soul log download facade.

The protocol client is intentionally isolated here. The rest of the training
pipeline should only depend on local JSON files under data/raw/logs.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .paipu import PaipuRef


class MajsoulDownloadError(RuntimeError):
    """Raised when a Mahjong Soul log cannot be downloaded."""


class MajsoulProtocolNotReady(MajsoulDownloadError):
    """Raised until the native Mahjong Soul protocol client is implemented."""


@dataclass(frozen=True)
class LogTarget:
    paipu: PaipuRef
    output_path: Path
    exists: bool


def build_log_target(paipu: PaipuRef, output_dir: Path) -> LogTarget:
    output_path = output_dir / f"{paipu.paipu_id}.json"
    return LogTarget(paipu=paipu, output_path=output_path, exists=output_path.exists())


def download_log(target: LogTarget) -> Path:
    """Download one Mahjong Soul log.

    This is the handoff point for the future websocket/protobuf client. Keeping
    it narrow lets us swap in a real implementation without touching scripts
    that validate links or convert downloaded logs.
    """

    raise MajsoulProtocolNotReady(
        "native Mahjong Soul downloader is not connected yet. "
        "Next step: implement a login/clientgate/fetchGameRecord protocol client."
    )

