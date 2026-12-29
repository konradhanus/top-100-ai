#!/usr/bin/env python3
"""Zero-install entrypoint for running the daily top-100-ai pipeline.

Adds ``src/`` to ``sys.path`` automatically so GitHub Actions and local runs
work directly with pure Python 3.12 stdlib and no ``pip install`` required.

Usage:
    python scripts/run_daily.py --validate-links
    python scripts/run_daily.py --skip-collect --validate-links
    python scripts/run_daily.py --fixture tests/fixtures/sample.json --validate-links
    python scripts/run_daily.py --validate-links-only
"""

from __future__ import annotations

import sys
from pathlib import Path


def _bootstrap_src_path() -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    src_dir = repo_root / "src"
    src_str = str(src_dir)
    if src_str not in sys.path:
        sys.path.insert(0, src_str)
    return repo_root


def main() -> int:
    _bootstrap_src_path()
    from top100ai.cli import main as cli_main

    return cli_main()


if __name__ == "__main__":
    raise SystemExit(main())
