"""Project-native Mahjong Soul log download facade.

The protocol client is intentionally isolated here. The rest of the training
pipeline should only depend on local JSON files under data/raw/logs.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys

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
    """Download one Mahjong Soul log as tenhou.net/6 JSON.

    The implementation is a thin Python facade over the local Node/tensoul
    bridge. The rest of the project only needs the output JSON path.
    """

    script = Path("tools/majsoul/fetch_tenhou_log.js")
    if not script.exists():
        raise MajsoulProtocolNotReady(f"missing Node downloader script: {script}")

    cmd = [
        "node",
        str(script),
        "--id",
        target.paipu.paipu_id,
        "--out",
        str(target.output_path),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
    if proc.stdout:
        print(proc.stdout)
    if proc.stderr:
        print(proc.stderr, file=sys.stderr)
    if proc.returncode != 0:
        raise MajsoulDownloadError(
            f"Mahjong Soul downloader failed with exit code {proc.returncode}. "
            "Check Node dependencies and .env settings."
        )
    if not target.output_path.exists():
        raise MajsoulDownloadError(f"downloader reported success but did not create: {target.output_path}")
    return target.output_path


def ensure_node_dependencies() -> None:
    node_modules = Path("tools/majsoul/node_modules")
    if not node_modules.exists():
        raise MajsoulProtocolNotReady(
            "missing tools/majsoul/node_modules. Run: npm install --prefix tools/majsoul"
        )
