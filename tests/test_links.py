"""Markdown relative-link integrity validator, schema validator, and CLI tests."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

# Ensure src/ is importable even if tests/test_links.py is imported directly.
_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from top100ai.cli import main as cli_main  # noqa: E402
from top100ai.cli import validate_markdown_links  # noqa: E402

__all__ = ["validate_markdown_links", "validate_data_schema"]

CANONICAL_CATEGORY_SLUGS = frozenset(
    {
        "agents-automation",
        "chat-assistants",
        "coding-devtools",
        "models-local-llm",
        "image-video-audio",
        "rag-productivity",
        "frameworks-mlops",
        "multimodal-vision",
    }
)

REQUIRED_TOP_LEVEL_KEYS = (
    "generated_at",
    "date",
    "repo_url",
    "site_url",
    "snapshot_count",
    "has_24h_delta",
    "has_7d_delta",
    "stats",
    "categories",
    "top_100",
    "trending",
    "everyday_ai",
    "github_models",
    "hf_models",
    "movers",
    "history_dates",
)

REQUIRED_STATS_KEYS = (
    "total_tracked",
    "top_count",
    "trending_count",
    "everyday_count",
    "models_count",
    "hf_models_count",
    "categories_count",
    "total_stars_top100",
)

REQUIRED_CATEGORY_KEYS = (
    "slug",
    "icon",
    "name_en",
    "name_pl",
    "desc_en",
    "desc_pl",
    "count",
)

REQUIRED_REPO_KEYS = (
    "rank",
    "full_name",
    "name",
    "owner",
    "url",
    "homepage",
    "description_en",
    "description_pl",
    "stars",
    "forks",
    "open_issues",
    "language",
    "license",
    "topics",
    "category",
    "secondary_categories",
    "everyday_useful",
    "is_model_related",
    "created_at",
    "pushed_at",
    "age_days",
    "stars_per_day",
    "delta_1d",
    "delta_7d",
    "growth_pct_7d",
    "rising_score",
    "growth_source",
    "related",
)

REQUIRED_HF_KEYS = (
    "id",
    "author",
    "name",
    "url",
    "pipeline_tag",
    "likes",
    "downloads",
    "trending_score",
    "tags",
)

VALID_GROWTH_SOURCES = frozenset({"snapshot_24h", "snapshot_7d", "velocity"})


def validate_data_schema(data: dict[str, Any]) -> list[str]:
    """Validate a latest.json / docs/data.json payload against the contract."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return [f"Top-level payload must be a dict, got {type(data).__name__}"]

    for key in REQUIRED_TOP_LEVEL_KEYS:
        if key not in data:
            errors.append(f"Missing top-level key: '{key}'")

    stats = data.get("stats")
    if isinstance(stats, dict):
        for key in REQUIRED_STATS_KEYS:
            if key not in stats:
                errors.append(f"Missing stats key: '{key}'")
    elif "stats" in data:
        errors.append("Field 'stats' must be a dict")

    categories = data.get("categories")
    if isinstance(categories, list):
        slugs = set()
        for idx, cat in enumerate(categories):
            if not isinstance(cat, dict):
                errors.append(f"categories[{idx}] must be a dict")
                continue
            for key in REQUIRED_CATEGORY_KEYS:
                if key not in cat:
                    errors.append(f"categories[{idx}] missing key '{key}'")
            if "slug" in cat:
                slugs.add(cat["slug"])
        if slugs != CANONICAL_CATEGORY_SLUGS:
            missing = sorted(CANONICAL_CATEGORY_SLUGS - slugs)
            extra = sorted(slugs - CANONICAL_CATEGORY_SLUGS)
            errors.append(
                f"Category slug mismatch (missing={missing}, extra={extra})"
            )
    elif "categories" in data:
        errors.append("Field 'categories' must be a list")

    for section in ("top_100", "trending", "everyday_ai", "github_models"):
        entries = data.get(section)
        if not isinstance(entries, list):
            if section in data:
                errors.append(f"Field '{section}' must be a list")
            continue
        for idx, entry in enumerate(entries):
            if not isinstance(entry, dict):
                errors.append(f"{section}[{idx}] must be a dict")
                continue
            for key in REQUIRED_REPO_KEYS:
                if key not in entry:
                    errors.append(f"{section}[{idx}] missing key '{key}'")
            cat_slug = entry.get("category")
            if cat_slug is not None and cat_slug not in CANONICAL_CATEGORY_SLUGS:
                errors.append(
                    f"{section}[{idx}] invalid category '{cat_slug}'"
                )
            gs = entry.get("growth_source")
            if gs is not None and gs not in VALID_GROWTH_SOURCES:
                errors.append(
                    f"{section}[{idx}] invalid growth_source '{gs}'"
                )

    hf_models = data.get("hf_models")
    if isinstance(hf_models, list):
        for idx, model in enumerate(hf_models):
            if not isinstance(model, dict):
                errors.append(f"hf_models[{idx}] must be a dict")
                continue
            for key in REQUIRED_HF_KEYS:
                if key not in model:
                    errors.append(f"hf_models[{idx}] missing key '{key}'")
    elif "hf_models" in data:
        errors.append("Field 'hf_models' must be a list")

    movers = data.get("movers")
    if isinstance(movers, dict):
        for key in ("new_entries", "biggest_gainers"):
            if key not in movers:
                errors.append(f"Missing movers key: '{key}'")
    elif "movers" in data:
        errors.append("Field 'movers' must be a dict")

    return errors


def _make_sample_dataset() -> dict[str, Any]:
    sample_repo = {
        "rank": 1,
        "full_name": "ollama/ollama",
        "name": "ollama",
        "owner": "ollama",
        "url": "https://github.com/ollama/ollama",
        "homepage": "https://ollama.com",
        "description_en": "Get up and running with open LLMs locally.",
        "description_pl": "Uruchamiaj otwarte modele LLM lokalnie jednym poleceniem.",
        "stars": 120000,
        "forks": 9800,
        "open_issues": 420,
        "language": "Go",
        "license": "MIT",
        "topics": ["llm", "ollama", "ai"],
        "category": "models-local-llm",
        "secondary_categories": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
        "created_at": "2023-06-26T19:39:32Z",
        "pushed_at": "2026-04-01T05:00:00Z",
        "age_days": 1010,
        "stars_per_day": 118.81,
        "delta_1d": None,
        "delta_7d": None,
        "growth_pct_7d": None,
        "rising_score": 92.5,
        "growth_source": "velocity",
        "related": ["ggerganov/llama.cpp"],
    }
    categories = [
        {
            "slug": slug,
            "icon": "🤖",
            "name_en": slug,
            "name_pl": slug,
            "desc_en": f"EN {slug}",
            "desc_pl": f"PL {slug}",
            "count": 1 if slug == "models-local-llm" else 0,
        }
        for slug in sorted(CANONICAL_CATEGORY_SLUGS)
    ]
    return {
        "generated_at": "2026-04-01T06:00:00Z",
        "date": "2026-04-01",
        "repo_url": "https://github.com/konradhanus/top-100-ai",
        "site_url": "https://konradhanus.github.io/top-100-ai/",
        "snapshot_count": 1,
        "has_24h_delta": False,
        "has_7d_delta": False,
        "stats": {
            "total_tracked": 1,
            "top_count": 1,
            "trending_count": 1,
            "everyday_count": 1,
            "models_count": 1,
            "hf_models_count": 1,
            "categories_count": 8,
            "total_stars_top100": 120000,
        },
        "categories": categories,
        "top_100": [sample_repo],
        "trending": [sample_repo],
        "everyday_ai": [sample_repo],
        "github_models": [sample_repo],
        "hf_models": [
            {
                "id": "Qwen/Qwen2.5-72B-Instruct",
                "author": "Qwen",
                "name": "Qwen2.5-72B-Instruct",
                "url": "https://huggingface.co/Qwen/Qwen2.5-72B-Instruct",
                "pipeline_tag": "text-generation",
                "likes": 2500,
                "downloads": 1500000,
                "trending_score": 88.4,
                "tags": ["transformers", "llm"],
            }
        ],
        "movers": {"new_entries": [], "biggest_gainers": [sample_repo]},
        "history_dates": ["2026-04-01"],
    }


def _write_valid_markdown_tree(root: Path) -> None:
    (root / "rankings" / "en" / "categories").mkdir(parents=True, exist_ok=True)
    (root / "rankings" / "en" / "daily").mkdir(parents=True, exist_ok=True)
    (root / "rankings" / "pl" / "categories").mkdir(parents=True, exist_ok=True)

    (root / "README.md").write_text(
        "# Top 100 AI\n\n"
        "[![Web](https://img.shields.io/badge/web-live-blue)](https://konradhanus.github.io/top-100-ai/)\n"
        "[![Top 100](https://img.shields.io/badge/top-100-green)](rankings/en/top-100.md)\n\n"
        "[Polski](README.pl.md) | [Top 100](rankings/en/top-100.md#top-list) | "
        "[Agents](rankings/en/categories/agents-automation.md \"Agents\") | "
        "[Daily](<rankings/en/daily/2026-04-01.md>)\n"
        "[Email](mailto:test@example.com) | [Anchor](#overview)\n\n"
        "Inline code `[ignored](missing/file.md)` must be ignored.\n\n"
        "```markdown\n"
        "[fenced-ignored](definitely/not/here.md)\n"
        "```\n",
        encoding="utf-8",
    )
    (root / "README.pl.md").write_text(
        "# Top 100 AI (Polski)\n\n"
        "[English](README.md) | [Agenci](rankings/pl/categories/agents-automation.md)\n",
        encoding="utf-8",
    )
    (root / "rankings" / "en" / "top-100.md").write_text(
        "# Top 100\n\n[Home](../../README.md) | [Agents](categories/agents-automation.md)\n",
        encoding="utf-8",
    )
    (root / "rankings" / "en" / "categories" / "agents-automation.md").write_text(
        "# Agents\n\n[Home](../../../README.md) | [Top 100](../top-100.md) | "
        "[PL](../../pl/categories/agents-automation.md)\n",
        encoding="utf-8",
    )
    (root / "rankings" / "en" / "daily" / "2026-04-01.md").write_text(
        "# Daily Digest\n\n[Home](../../../README.md#summary)\n",
        encoding="utf-8",
    )
    (root / "rankings" / "pl" / "categories" / "agents-automation.md").write_text(
        "# Agenci AI i Automatyzacja\n\n[Strona główna](../../../README.pl.md) | "
        "[EN](../../en/categories/agents-automation.md)\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Link validator unit tests
# ---------------------------------------------------------------------------


def test_validate_markdown_links_valid_tree(tmp_path: Path) -> None:
    _write_valid_markdown_tree(tmp_path)
    errors = validate_markdown_links(tmp_path)
    assert errors == []


def test_validate_markdown_links_detects_broken_readme_link(tmp_path: Path) -> None:
    _write_valid_markdown_tree(tmp_path)
    readme = tmp_path / "README.md"
    readme.write_text(
        readme.read_text(encoding="utf-8") + "\n[Broken](rankings/en/does-not-exist.md)\n",
        encoding="utf-8",
    )

    errors = validate_markdown_links(tmp_path)
    assert len(errors) == 1
    assert "README.md" in errors[0]
    assert "rankings/en/does-not-exist.md" in errors[0]


def test_validate_markdown_links_detects_broken_nested_and_fragment_links(
    tmp_path: Path,
) -> None:
    _write_valid_markdown_tree(tmp_path)
    cat_file = tmp_path / "rankings" / "pl" / "categories" / "agents-automation.md"
    cat_file.write_text(
        "# Agenci\n\n"
        "[Wrong Depth](../../README.pl.md)\n"
        "[Escapes Root](../../../../outside.md)\n"
        "[![Badge](https://img.shields.io/badge/a-b-blue)](../missing-page.md#top)\n",
        encoding="utf-8",
    )

    errors = validate_markdown_links(tmp_path)
    assert len(errors) == 3
    joined = "\n".join(errors)
    assert "../../README.pl.md" in joined
    assert "outside repository root" in joined
    assert "../missing-page.md#top" in joined


def test_validate_markdown_links_ignores_external_and_anchors(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text(
        "[GitHub](https://github.com/konradhanus/top-100-ai)\n"
        "[HTTP](http://example.com/a_(b))\n"
        "[Mail](mailto:hi@example.com)\n"
        "[Section](#top-10)\n",
        encoding="utf-8",
    )
    assert validate_markdown_links(tmp_path) == []


# ---------------------------------------------------------------------------
# Schema validator unit tests
# ---------------------------------------------------------------------------


def test_validate_data_schema_accepts_valid_payload() -> None:
    payload = _make_sample_dataset()
    assert validate_data_schema(payload) == []


def test_validate_data_schema_reports_contract_violations() -> None:
    payload = _make_sample_dataset()
    del payload["stats"]["total_tracked"]
    payload["categories"].pop()
    payload["top_100"][0]["category"] = "unknown-slug"
    payload["top_100"][0]["growth_source"] = "magic"

    errors = validate_data_schema(payload)
    joined = "\n".join(errors)
    assert "total_tracked" in joined
    assert "Category slug mismatch" in joined
    assert "invalid category 'unknown-slug'" in joined
    assert "invalid growth_source 'magic'" in joined


# ---------------------------------------------------------------------------
# CLI & run_daily.py unit tests
# ---------------------------------------------------------------------------


def test_cli_validate_links_only_exit_codes(tmp_path: Path) -> None:
    _write_valid_markdown_tree(tmp_path)
    assert cli_main(["--root-dir", str(tmp_path), "--validate-links-only"]) == 0

    (tmp_path / "README.md").write_text("[Dead](rankings/en/nope.md)\n", encoding="utf-8")
    assert cli_main(["--root-dir", str(tmp_path), "--validate-links-only"]) == 1


def test_cli_skip_collect_missing_latest_json_fails(tmp_path: Path) -> None:
    rc = cli_main(["--root-dir", str(tmp_path), "--skip-collect"])
    assert rc == 1


def test_cli_skip_collect_and_fixture_conflict_returns_2(tmp_path: Path) -> None:
    rc = cli_main(
        ["--root-dir", str(tmp_path), "--skip-collect", "--fixture", "sample.json"]
    )
    assert rc == 2


def test_cli_skip_collect_runs_generators_and_validates(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    payload = _make_sample_dataset()
    (data_dir / "latest.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    def fake_generate_md(data: dict[str, Any], root_dir: Path) -> list[Path]:
        _write_valid_markdown_tree(root_dir)
        return [root_dir / "README.md", root_dir / "README.pl.md"]

    def fake_build_site(data: dict[str, Any], docs_dir: Path) -> Path:
        docs_dir.mkdir(parents=True, exist_ok=True)
        out = docs_dir / "data.json"
        out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return out

    with (
        patch.dict(
            sys.modules,
            {
                "top100ai.md_generator": type(
                    "M", (), {"generate_all_markdown": staticmethod(fake_generate_md)}
                )(),
                "top100ai.site_builder": type(
                    "S", (), {"build_site_data": staticmethod(fake_build_site)}
                )(),
            },
        ),
    ):
        rc = cli_main(["--root-dir", str(tmp_path), "--skip-collect", "--validate-links"])

    assert rc == 0
    assert (tmp_path / "docs" / "data.json").is_file()


def test_cli_collect_with_fixture_wires_all_arguments(tmp_path: Path) -> None:
    fixture_file = tmp_path / "fixture.json"
    fixture_file.write_text("{}", encoding="utf-8")
    payload = _make_sample_dataset()
    captured: dict[str, Any] = {}

    def fake_run_collection(
        data_dir: Path,
        repo_url: str,
        site_url: str,
        token: str | None = None,
        dry_run_fixture: Path | None = None,
    ) -> dict[str, Any]:
        captured.update(
            {
                "data_dir": data_dir,
                "repo_url": repo_url,
                "site_url": site_url,
                "token": token,
                "dry_run_fixture": dry_run_fixture,
            }
        )
        return payload

    def fake_generate_md(data: dict[str, Any], root_dir: Path) -> list[Path]:
        _write_valid_markdown_tree(root_dir)
        return [root_dir / "README.md"]

    def fake_build_site(data: dict[str, Any], docs_dir: Path) -> Path:
        docs_dir.mkdir(parents=True, exist_ok=True)
        out = docs_dir / "data.json"
        out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return out

    with patch.dict(
        sys.modules,
        {
            "top100ai.collector": type(
                "C", (), {"run_collection": staticmethod(fake_run_collection)}
            )(),
            "top100ai.md_generator": type(
                "M", (), {"generate_all_markdown": staticmethod(fake_generate_md)}
            )(),
            "top100ai.site_builder": type(
                "S", (), {"build_site_data": staticmethod(fake_build_site)}
            )(),
        },
    ):
        rc = cli_main(
            [
                "--root-dir",
                str(tmp_path),
                "--repo-url",
                "https://github.com/example/custom",
                "--site-url",
                "https://example.github.io/custom/",
                "--fixture",
                str(fixture_file),
                "--token",
                "ghp_test_token",
                "--validate-links",
            ]
        )

    assert rc == 0
    assert captured["data_dir"] == tmp_path.resolve() / "data"
    assert captured["repo_url"] == "https://github.com/example/custom"
    assert captured["site_url"] == "https://example.github.io/custom/"
    assert captured["token"] == "ghp_test_token"
    assert captured["dry_run_fixture"] == fixture_file.resolve()


def test_cli_validate_links_fails_on_broken_generated_markdown(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "latest.json").write_text(
        json.dumps(_make_sample_dataset(), ensure_ascii=False), encoding="utf-8"
    )

    def fake_generate_broken_md(data: dict[str, Any], root_dir: Path) -> list[Path]:
        readme = root_dir / "README.md"
        readme.write_text("[Broken](rankings/en/missing.md)\n", encoding="utf-8")
        return [readme]

    def fake_build_site(data: dict[str, Any], docs_dir: Path) -> Path:
        docs_dir.mkdir(parents=True, exist_ok=True)
        out = docs_dir / "data.json"
        out.write_text("{}", encoding="utf-8")
        return out

    with patch.dict(
        sys.modules,
        {
            "top100ai.md_generator": type(
                "M", (), {"generate_all_markdown": staticmethod(fake_generate_broken_md)}
            )(),
            "top100ai.site_builder": type(
                "S", (), {"build_site_data": staticmethod(fake_build_site)}
            )(),
        },
    ):
        rc = cli_main(["--root-dir", str(tmp_path), "--skip-collect", "--validate-links"])

    assert rc == 1


def test_run_daily_script_executes_without_pip_install(tmp_path: Path) -> None:
    _write_valid_markdown_tree(tmp_path)
    script = _REPO_ROOT / "scripts" / "run_daily.py"
    proc = subprocess.run(
        [sys.executable, str(script), "--root-dir", str(tmp_path), "--validate-links-only"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, proc.stderr


# ---------------------------------------------------------------------------
# Repository-level integration tests
# ---------------------------------------------------------------------------


def test_devops_and_workflow_files_exist() -> None:
    required = [
        _REPO_ROOT / "src" / "top100ai" / "cli.py",
        _REPO_ROOT / "scripts" / "run_daily.py",
        _REPO_ROOT / ".github" / "workflows" / "daily-update.yml",
        _REPO_ROOT / ".github" / "workflows" / "ci.yml",
        _REPO_ROOT / ".gitignore",
        _REPO_ROOT / "LICENSE",
        _REPO_ROOT / "pyproject.toml",
        _REPO_ROOT / "requirements-dev.txt",
        _REPO_ROOT / "CONTRIBUTING.md",
    ]
    for path in required:
        assert path.is_file(), f"Expected file missing: {path}"
        assert path.stat().st_size > 0, f"Expected file is empty: {path}"

    gitignore = (_REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for line in gitignore.splitlines():
        stripped = line.strip()
        assert stripped not in {"data/", "rankings/", "docs/data.json"}, (
            f"Generated output '{stripped}' must NOT be gitignored"
        )


def test_repo_markdown_links_valid() -> None:
    if not (_REPO_ROOT / "README.md").is_file():
        pytest.skip("README.md has not been generated in the repository yet.")
    errors = validate_markdown_links(_REPO_ROOT)
    assert errors == [], "Broken Markdown links found:\n" + "\n".join(errors)


def test_repo_json_schema_valid() -> None:
    json_targets = [
        p
        for p in (_REPO_ROOT / "data" / "latest.json", _REPO_ROOT / "docs" / "data.json")
        if p.is_file()
    ]
    if not json_targets:
        pytest.skip("data/latest.json and docs/data.json have not been generated yet.")

    for target in json_targets:
        payload = json.loads(target.read_text(encoding="utf-8"))
        errors = validate_data_schema(payload)
        assert errors == [], f"Schema errors in {target}:\n" + "\n".join(errors)
