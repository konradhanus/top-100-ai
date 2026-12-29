"""CLI entrypoint and Markdown link integrity validator for top-100-ai.

Runs with pure Python 3.12 stdlib (zero third-party runtime dependencies).
Can be invoked as:
    python -m top100ai.cli [options]
    python scripts/run_daily.py [options]
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Sequence
from urllib.parse import unquote

DEFAULT_REPO_URL = "https://github.com/konradhanus/top-100-ai"
DEFAULT_SITE_URL = "https://konradhanus.github.io/top-100-ai/"

_EXTERNAL_PREFIXES = (
    "http://",
    "https://",
    "mailto:",
    "tel:",
    "data:",
    "javascript:",
    "//",
)
_FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_REF_LINK_RE = re.compile(r"^\s*\[[^\]]+\]:\s*(\S+)")

logger = logging.getLogger("top100ai.cli")


def _configure_stdio_utf8() -> None:
    """Ensure UTF-8 stdout/stderr on Windows consoles for Polish & emoji logs."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _configure_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        force=True,
    )


def _default_root_dir() -> Path:
    """Resolve the repository root directory from src/top100ai/cli.py."""
    return Path(__file__).resolve().parents[2]


def _collect_markdown_files(root_dir: Path) -> list[Path]:
    """Return README.md, README.pl.md, and all rankings/**/*.md in sorted order."""
    files: list[Path] = []
    for name in ("README.md", "README.pl.md"):
        candidate = root_dir / name
        if candidate.is_file():
            files.append(candidate)

    rankings_dir = root_dir / "rankings"
    if rankings_dir.is_dir():
        files.extend(sorted(p for p in rankings_dir.rglob("*.md") if p.is_file()))

    return files


def _strip_inline_code(line: str) -> str:
    """Replace inline code spans with spaces to preserve positions without false links."""
    result: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if line[i] == "`":
            j = i
            while j < n and line[j] == "`":
                j += 1
            tick_len = j - i
            close = line.find("`" * tick_len, j)
            if close != -1:
                result.append(" " * (close + tick_len - i))
                i = close + tick_len
                continue
        result.append(line[i])
        i += 1
    return "".join(result)


def _parse_link_destination(text: str, start: int) -> tuple[str, int] | None:
    """Parse the destination inside '(...)' starting right after '('."""
    n = len(text)
    i = start
    while i < n and text[i].isspace():
        i += 1
    if i >= n:
        return None

    # Angle-bracketed destination: (<path with spaces.md> "optional title")
    if text[i] == "<":
        end_angle = text.find(">", i + 1)
        if end_angle == -1:
            return None
        dest = text[i + 1 : end_angle].strip()
        close_paren = text.find(")", end_angle + 1)
        if close_paren == -1:
            return None
        return dest, close_paren + 1

    # Standard destination up to matching ')', handling balanced nested parens
    depth = 1
    buf: list[str] = []
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            buf.append(text[i + 1])
            i += 2
            continue
        if ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth -= 1
            if depth == 0:
                raw = "".join(buf).strip()
                # Strip optional title after whitespace (e.g. path.md "Title")
                if raw:
                    dest = raw.split()[0]
                else:
                    dest = ""
                return dest, i + 1
            buf.append(ch)
        else:
            buf.append(ch)
        i += 1
    return None


def _extract_links_from_segment(segment: str) -> list[str]:
    """Extract all Markdown link/image destinations from a single non-code line."""
    targets: list[str] = []
    n = len(segment)
    i = 0

    while i < n:
        if segment[i] == "\\" and i + 1 < n:
            i += 2
            continue
        if segment[i] == "[":
            # Find matching ']' supporting nested brackets (e.g. [![alt](img)](url))
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if segment[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if segment[j] == "[":
                    depth += 1
                elif segment[j] == "]":
                    depth -= 1
                j += 1

            if depth == 0:
                inner = segment[i + 1 : j - 1]
                # Recursively inspect nested link/image syntax inside [...]
                if "[" in inner and "](" in inner:
                    targets.extend(_extract_links_from_segment(inner))

                if j < n and segment[j] == "(":
                    parsed = _parse_link_destination(segment, j + 1)
                    if parsed is not None:
                        dest, next_pos = parsed
                        targets.append(dest)
                        i = next_pos
                        continue
            i += 1
            continue
        i += 1

    return targets


def _extract_markdown_links(content: str) -> list[tuple[int, str]]:
    """Return (1-based line number, target) for every Markdown link in content."""
    links: list[tuple[int, str]] = []
    fence_char: str | None = None
    fence_len = 0

    for line_no, raw_line in enumerate(content.splitlines(), start=1):
        fence_match = _FENCE_RE.match(raw_line)
        if fence_match:
            marker = fence_match.group(1)
            if fence_char is None:
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len:
                fence_char = None
                fence_len = 0
                continue

        if fence_char is not None:
            continue

        cleaned = _strip_inline_code(raw_line)

        # Reference-style link definition: [id]: relative/path.md
        ref_match = _REF_LINK_RE.match(cleaned)
        if ref_match:
            ref_target = ref_match.group(1).strip()
            if ref_target.startswith("<") and ref_target.endswith(">"):
                ref_target = ref_target[1:-1].strip()
            links.append((line_no, ref_target))
            continue

        for target in _extract_links_from_segment(cleaned):
            links.append((line_no, target))

    return links


def validate_markdown_links(root_dir: Path) -> list[str]:
    """Validate relative links in README.md, README.pl.md, and rankings/**/*.md.

    Ignores http://, https://, mailto:, tel:, data:, javascript:, and pure
    #anchor links. Strips #fragment and ?query components before resolving each
    relative path against the containing Markdown file's directory.

    Returns a list of human-readable error messages (empty list means valid).
    """
    root_resolved = Path(root_dir).resolve()
    md_files = _collect_markdown_files(root_resolved)
    errors: list[str] = []

    for md_file in md_files:
        rel_md = md_file.relative_to(root_resolved).as_posix()
        content = md_file.read_text(encoding="utf-8")

        for line_no, raw_target in _extract_markdown_links(content):
            target = raw_target.strip()
            if not target or target.startswith("#"):
                continue

            lowered = target.lower()
            if lowered.startswith(_EXTERNAL_PREFIXES):
                continue

            # Strip fragment (#...) and query (?...)
            path_part = target.split("#", 1)[0].split("?", 1)[0].strip()
            if not path_part:
                continue

            path_part = unquote(path_part)

            if path_part.startswith("/"):
                candidate = (root_resolved / path_part.lstrip("/")).resolve()
            else:
                candidate = (md_file.parent / path_part).resolve()

            if not candidate.is_relative_to(root_resolved):
                errors.append(
                    f"{rel_md}:{line_no}: link '{raw_target}' resolves outside repository root"
                )
                continue

            if not candidate.exists():
                missing_rel = candidate.relative_to(root_resolved).as_posix()
                errors.append(
                    f"{rel_md}:{line_no}: broken relative link '{raw_target}' "
                    f"(missing '{missing_rel}')"
                )

    return errors


def _load_latest_json(data_dir: Path) -> dict[str, Any]:
    latest_path = data_dir / "latest.json"
    if not latest_path.is_file():
        raise FileNotFoundError(
            f"Cannot use --skip-collect: '{latest_path}' does not exist."
        )
    raw = latest_path.read_text(encoding="utf-8")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in '{latest_path}', got {type(data).__name__}")
    return data


def _log_dataset_summary(data: dict[str, Any]) -> None:
    stats = data.get("stats") or {}
    logger.info(
        "Dataset ready | date=%s | tracked=%s | top_100=%s | trending=%s | "
        "everyday=%s | github_models=%s | hf_models=%s | snapshots=%s | "
        "24h_delta=%s | 7d_delta=%s",
        data.get("date", "unknown"),
        stats.get("total_tracked", len(data.get("top_100", []))),
        stats.get("top_count", len(data.get("top_100", []))),
        stats.get("trending_count", len(data.get("trending", []))),
        stats.get("everyday_count", len(data.get("everyday_ai", []))),
        stats.get("models_count", len(data.get("github_models", []))),
        stats.get("hf_models_count", len(data.get("hf_models", []))),
        data.get("snapshot_count", "?"),
        data.get("has_24h_delta", False),
        data.get("has_7d_delta", False),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="top100ai",
        description=(
            "Run the daily Top 100 AI GitHub & Hugging Face collection, "
            "bilingual Markdown generation, and static web portal update."
        ),
    )
    parser.add_argument(
        "--root-dir",
        type=Path,
        default=None,
        help="Repository root directory (defaults to auto-detected project root).",
    )
    parser.add_argument(
        "--repo-url",
        default=DEFAULT_REPO_URL,
        help=f"Public GitHub repository URL (default: {DEFAULT_REPO_URL}).",
    )
    parser.add_argument(
        "--site-url",
        default=DEFAULT_SITE_URL,
        help=f"Public GitHub Pages site URL (default: {DEFAULT_SITE_URL}).",
    )
    parser.add_argument(
        "--skip-collect",
        action="store_true",
        help="Skip API collection and regenerate Markdown + docs/data.json from data/latest.json.",
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=None,
        help="Path to a dry-run fixture file passed as dry_run_fixture to run_collection.",
    )
    parser.add_argument(
        "--validate-links",
        action="store_true",
        help="Validate all internal relative Markdown links after generation and fail if any are broken.",
    )
    parser.add_argument(
        "--validate-links-only",
        action="store_true",
        help="Only run internal relative Markdown link validation without collecting or generating files.",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="Optional GitHub API token (defaults to GITHUB_TOKEN / GH_TOKEN environment variables).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose debug logging.",
    )
    return parser


def run_pipeline(args: argparse.Namespace) -> int:
    """Execute the configured top-100-ai pipeline steps and return exit status."""
    started = time.perf_counter()
    root_dir = (args.root_dir or _default_root_dir()).resolve()
    data_dir = root_dir / "data"
    docs_dir = root_dir / "docs"

    if args.skip_collect and args.fixture is not None:
        logger.error("--skip-collect and --fixture cannot be used together.")
        return 2

    if args.validate_links_only:
        t0 = time.perf_counter()
        md_files = _collect_markdown_files(root_dir)
        errors = validate_markdown_links(root_dir)
        elapsed = time.perf_counter() - t0
        if errors:
            logger.error(
                "Link validation FAILED: %d broken link(s) across %d Markdown files (%.2fs)",
                len(errors),
                len(md_files),
                elapsed,
            )
            for err in errors:
                logger.error("  - %s", err)
            return 1
        logger.info(
            "Link validation PASSED: 0 broken links across %d Markdown files (%.2fs)",
            len(md_files),
            elapsed,
        )
        return 0

    logger.info(
        "Starting top-100-ai pipeline | root=%s | skip_collect=%s | fixture=%s | validate_links=%s",
        root_dir,
        args.skip_collect,
        args.fixture,
        args.validate_links,
    )

    # Step 1: Collect or load existing latest.json
    t_collect = time.perf_counter()
    if args.skip_collect:
        logger.info("Skipping collection; reading %s", data_dir / "latest.json")
        try:
            data = _load_latest_json(data_dir)
        except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
            logger.error("Failed to load existing dataset: %s", exc)
            return 1
    else:
        from top100ai.collector import run_collection

        token = args.token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        fixture_path = args.fixture.resolve() if args.fixture is not None else None
        if fixture_path is not None and not fixture_path.exists():
            logger.error("Fixture path does not exist: %s", fixture_path)
            return 1

        logger.info(
            "Running collection | data_dir=%s | repo_url=%s | site_url=%s | fixture=%s",
            data_dir,
            args.repo_url,
            args.site_url,
            fixture_path,
        )
        data = run_collection(
            data_dir=data_dir,
            repo_url=args.repo_url,
            site_url=args.site_url,
            token=token,
            dry_run_fixture=fixture_path,
        )
    logger.info("Step 1 (Data) completed in %.2fs", time.perf_counter() - t_collect)
    _log_dataset_summary(data)

    # Step 2: Generate bilingual Markdown reports
    t_md = time.perf_counter()
    from top100ai.md_generator import generate_all_markdown

    generated_md = generate_all_markdown(data, root_dir)
    logger.info(
        "Step 2 (Markdown) generated %d file(s) in %.2fs",
        len(generated_md),
        time.perf_counter() - t_md,
    )
    if args.verbose:
        for path in generated_md:
            try:
                rel = Path(path).resolve().relative_to(root_dir).as_posix()
            except ValueError:
                rel = str(path)
            logger.debug("  generated: %s", rel)

    # Step 3: Build static portal JSON data
    t_site = time.perf_counter()
    from top100ai.site_builder import build_site_data

    site_data_path = Path(build_site_data(data, docs_dir))
    size_kb = site_data_path.stat().st_size / 1024 if site_data_path.is_file() else 0.0
    logger.info(
        "Step 3 (Site) wrote %s (%.1f KB) in %.2fs",
        site_data_path,
        size_kb,
        time.perf_counter() - t_site,
    )

    # Step 4: Optional link validation
    if args.validate_links:
        t_val = time.perf_counter()
        md_files = _collect_markdown_files(root_dir)
        errors = validate_markdown_links(root_dir)
        val_elapsed = time.perf_counter() - t_val
        if errors:
            logger.error(
                "Step 4 (Link Validation) FAILED: %d broken link(s) across %d files (%.2fs)",
                len(errors),
                len(md_files),
                val_elapsed,
            )
            for err in errors:
                logger.error("  - %s", err)
            return 1
        logger.info(
            "Step 4 (Link Validation) PASSED: 0 broken links across %d files (%.2fs)",
            len(md_files),
            val_elapsed,
        )

    total_elapsed = time.perf_counter() - started
    logger.info(
        "Pipeline finished successfully in %.2fs | md_files=%d | site_data=%s",
        total_elapsed,
        len(generated_md),
        site_data_path.name,
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    _configure_stdio_utf8()
    parser = build_parser()
    args = parser.parse_args(argv)
    _configure_logging(verbose=args.verbose)
    return run_pipeline(args)


if __name__ == "__main__":
    raise SystemExit(main())
