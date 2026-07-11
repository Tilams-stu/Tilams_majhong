"""Run one Mortal inference call once the Mortal source and model are ready."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a single Mortal mjai inference process.")
    parser.add_argument("--actor", type=int, default=0, help="Actor/player index passed to Mortal.")
    parser.add_argument("--log", required=True, help="Path to mjai JSONL input.")
    parser.add_argument("--config", default="engine/configs/mortal-small.toml", help="Mortal config path.")
    parser.add_argument("--mortal", default="engine/vendor/Mortal/mortal", help="Path to Mortal python package directory.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    log_path = (root / args.log).resolve()
    config_path = (root / args.config).resolve()
    mortal_path = (root / args.mortal).resolve()
    entry = mortal_path / "mortal.py"

    if not log_path.exists():
        print(f"Missing log file: {log_path}", file=sys.stderr)
        return 2
    if not config_path.exists():
        print(f"Missing config file: {config_path}", file=sys.stderr)
        return 2
    if not entry.exists():
        print(f"Missing Mortal entry: {entry}", file=sys.stderr)
        return 2

    env = os.environ.copy()
    env["MORTAL_CFG"] = str(config_path)

    with log_path.open("rb") as handle:
        proc = subprocess.run(
            [sys.executable, str(entry), str(args.actor)],
            cwd=str(mortal_path),
            stdin=handle,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            check=False,
        )

    if proc.stdout:
        print(proc.stdout.decode("utf-8", errors="replace"))
    if proc.stderr:
        print(proc.stderr.decode("utf-8", errors="replace"), file=sys.stderr)

    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
