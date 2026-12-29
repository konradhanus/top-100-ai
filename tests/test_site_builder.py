"""Tests for top100ai.site_builder and static GitHub Pages portal assets."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from top100ai.site_builder import (  # noqa: E402
    CATEGORY_KEYS,
    HF_MODEL_KEYS,
    REPO_ENTRY_KEYS,
    build_site_data,
    build_site_data_from_file,
    normalize_site_payload,
)

TOP_LEVEL_KEYS = {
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
}

STATS_KEYS = {
    "total_tracked",
    "top_count",
    "trending_count",
    "everyday_count",
    "models_count",
    "hf_models_count",
    "categories_count",
    "total_stars_top100",
}


def _sample_dataset(*, has_delta: bool = True) -> dict[str, Any]:
    ollama = {
        "rank": 1,
        "full_name": "ollama/ollama",
        "name": "ollama",
        "owner": "ollama",
        "url": "https://github.com/ollama/ollama",
        "homepage": "https://ollama.com",
        "description_en": "Get up and running with open-weight language models locally.",
        "description_pl": "Uruchamiaj otwarte modele językowe lokalnie na własnym komputerze.",
        "stars": 145000,
        "forks": 11200,
        "open_issues": 420,
        "language": "Go",
        "license": "MIT",
        "topics": ["llm", "ollama", "local-ai"],
        "category": "models-local-llm",
        "secondary_categories": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
        "created_at": "2023-06-26T19:39:32Z",
        "pushed_at": "2026-12-29T05:10:00Z",
        "age_days": 1280,
        "stars_per_day": 113.28,
        "delta_1d": 245 if has_delta else None,
        "delta_7d": 1680 if has_delta else None,
        "growth_pct_7d": 1.17 if has_delta else None,
        "rising_score": 98.5,
        "growth_source": "snapshot_24h" if has_delta else "velocity",
        "related": ["open-webui/open-webui", "ggerganov/llama.cpp"],
    }
    open_webui = {
        "rank": 2,
        "full_name": "open-webui/open-webui",
        "name": "open-webui",
        "owner": "open-webui",
        "url": "https://github.com/open-webui/open-webui",
        "homepage": "https://openwebui.com",
        "description_en": "User-friendly self-hosted web interface for LLMs.",
        "description_pl": "Wygodny interfejs webowy do rozmów z lokalnymi i chmurowymi modelami AI.",
        "stars": 98000,
        "forks": 12500,
        "open_issues": 190,
        "language": "TypeScript",
        "license": "MIT",
        "topics": ["chat", "webui", "ollama"],
        "category": "chat-assistants",
        "secondary_categories": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
        "created_at": "2023-10-06T00:00:00Z",
        "pushed_at": "2026-12-28T20:00:00Z",
        "age_days": 1180,
        "stars_per_day": 83.05,
        "delta_1d": 180 if has_delta else None,
        "delta_7d": 1210 if has_delta else None,
        "growth_pct_7d": 1.25 if has_delta else None,
        "rising_score": 92.0,
        "growth_source": "snapshot_24h" if has_delta else "velocity",
        "related": ["ollama/ollama"],
    }
    categories = [
        {
            "slug": "agents-automation",
            "icon": "🤖",
            "name_en": "AI Agents & Automation",
            "name_pl": "Agenci AI i Automatyzacja",
            "desc_en": "Autonomous agents and workflow builders.",
            "desc_pl": "Autonomiczni agenci i automatyzacja procesów.",
            "count": 0,
        },
        {
            "slug": "chat-assistants",
            "icon": "💬",
            "name_en": "Chatbots, UI & Everyday Assistants",
            "name_pl": "Chatboty, Interfejsy i Asystenci",
            "desc_en": "Chat frontends and desktop assistants.",
            "desc_pl": "Interfejsy czatu i asystenci codzienni.",
            "count": 1,
        },
        {
            "slug": "coding-devtools",
            "icon": "💻",
            "name_en": "Coding & Developer Tools",
            "name_pl": "Programowanie i Narzędzia Dev",
            "desc_en": "AI coding assistants and IDE agents.",
            "desc_pl": "Asystenci kodowania i narzędzia programistyczne.",
            "count": 0,
        },
        {
            "slug": "models-local-llm",
            "icon": "🧠",
            "name_en": "Open Models & Local LLM Runners",
            "name_pl": "Otwarte Modele i Lokalne LLM",
            "desc_en": "Local inference engines and open-weight models.",
            "desc_pl": "Lokalne silniki wnioskowania i otwarte modele.",
            "count": 1,
        },
        {
            "slug": "image-video-audio",
            "icon": "🎨",
            "name_en": "Image, Video & Audio AI",
            "name_pl": "AI do Obrazu, Wideo i Dźwięku",
            "desc_en": "Speech, music, video, and image generation.",
            "desc_pl": "Generowanie obrazu, wideo i dźwięku.",
            "count": 0,
        },
        {
            "slug": "rag-productivity",
            "icon": "📚",
            "name_en": "RAG, Knowledge & Productivity",
            "name_pl": "RAG, Wiedza i Produktywność",
            "desc_en": "Document retrieval and personal knowledge bases.",
            "desc_pl": "Wyszukiwanie wiedzy i praca z dokumentami.",
            "count": 0,
        },
        {
            "slug": "frameworks-mlops",
            "icon": "⚙️",
            "name_en": "Frameworks, Fine-Tuning & MLOps",
            "name_pl": "Frameworki, Trenowanie i MLOps",
            "desc_en": "Training libraries, serving, and evaluation.",
            "desc_pl": "Biblioteki do trenowania i wdrażania modeli.",
            "count": 0,
        },
        {
            "slug": "multimodal-vision",
            "icon": "🔬",
            "name_en": "Multimodal, Vision & Robotics",
            "name_pl": "Multimodalność, Wizja i Robotyka",
            "desc_en": "Vision-language models and robotics.",
            "desc_pl": "Modele wizyjne, multimodalne i robotyka.",
            "count": 0,
        },
    ]
    return {
        "generated_at": "2026-12-29T06:00:00Z",
        "date": "2026-12-29",
        "repo_url": "https://github.com/konradhanus/top-100-ai",
        "site_url": "https://konradhanus.github.io/top-100-ai/",
        "snapshot_count": 2 if has_delta else 1,
        "has_24h_delta": has_delta,
        "has_7d_delta": has_delta,
        "stats": {
            "total_tracked": 2,
            "top_count": 2,
            "trending_count": 2,
            "everyday_count": 2,
            "models_count": 1,
            "hf_models_count": 1,
            "categories_count": 8,
            "total_stars_top100": 243000,
        },
        "categories": categories,
        "top_100": [ollama, open_webui],
        "trending": [ollama, open_webui],
        "everyday_ai": [ollama, open_webui],
        "github_models": [ollama],
        "hf_models": [
            {
                "id": "deepseek-ai/DeepSeek-R1",
                "author": "deepseek-ai",
                "name": "DeepSeek-R1",
                "url": "https://huggingface.co/deepseek-ai/DeepSeek-R1",
                "pipeline_tag": "text-generation",
                "likes": 12400,
                "downloads": 3850000,
                "trending_score": 942.5,
                "tags": ["transformers", "reasoning", "open-weights"],
            }
        ],
        "movers": {
            "new_entries": [{"full_name": "open-webui/open-webui", "rank": 2}],
            "biggest_gainers": [
                {
                    "full_name": "ollama/ollama",
                    "name": "ollama",
                    "delta_1d": 245 if has_delta else None,
                    "stars_per_day": 113.28,
                }
            ],
        },
        "history_dates": ["2026-12-28", "2026-12-29"],
    }


def test_build_site_data_writes_valid_compact_json_and_nojekyll(tmp_path: Path) -> None:
    docs_dir = tmp_path / "docs"
    dataset = _sample_dataset(has_delta=True)

    result_path = build_site_data(dataset, docs_dir)

    assert result_path == docs_dir / "data.json"
    assert result_path.exists()
    assert (docs_dir / ".nojekyll").exists()

    raw_text = result_path.read_text(encoding="utf-8")
    assert "Uruchamiaj otwarte modele językowe" in raw_text
    assert "\n" not in raw_text.strip()

    parsed = json.loads(raw_text)
    assert set(parsed.keys()) == TOP_LEVEL_KEYS
    assert set(parsed["stats"].keys()) == STATS_KEYS
    assert len(parsed["categories"]) == 8
    for cat in parsed["categories"]:
        assert set(cat.keys()) == set(CATEGORY_KEYS)
    for repo in parsed["top_100"]:
        assert set(repo.keys()) == set(REPO_ENTRY_KEYS)
    for hf in parsed["hf_models"]:
        assert set(hf.keys()) == set(HF_MODEL_KEYS)
    assert parsed["has_24h_delta"] is True
    assert parsed["top_100"][0]["delta_1d"] == 245


def test_build_site_data_day1_velocity_and_normalization_edge_cases(tmp_path: Path) -> None:
    dataset = _sample_dataset(has_delta=False)
    dataset["stats"] = {}
    dataset["top_100"][0]["homepage"] = "javascript:alert(1)"
    dataset["top_100"][1]["homepage"] = "openwebui.com"
    dataset["top_100"][1]["description_pl"] = ""

    out = build_site_data(dataset, tmp_path / "site")
    parsed = json.loads(out.read_text(encoding="utf-8"))

    assert parsed["has_24h_delta"] is False
    assert parsed["top_100"][0]["delta_1d"] is None
    assert parsed["top_100"][0]["homepage"] == ""
    assert parsed["top_100"][1]["homepage"] == "https://openwebui.com"
    assert parsed["top_100"][1]["description_pl"] == parsed["top_100"][1]["description_en"]
    assert parsed["stats"]["total_stars_top100"] == 243000
    assert parsed["stats"]["top_count"] == 2
    assert parsed["stats"]["hf_models_count"] == 1


def test_build_site_data_from_file_roundtrip(tmp_path: Path) -> None:
    latest_path = tmp_path / "latest.json"
    latest_path.write_text(
        json.dumps(_sample_dataset(has_delta=True), ensure_ascii=False),
        encoding="utf-8",
    )

    out = build_site_data_from_file(latest_path, tmp_path / "docs")
    assert out.exists()
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded["date"] == "2026-12-29"
    assert len(loaded["top_100"]) == 2


def test_normalize_rejects_non_dict() -> None:
    with pytest.raises(TypeError):
        normalize_site_payload(["not", "a", "dict"])  # type: ignore[arg-type]


def test_static_docs_portal_assets_exist_and_are_wired() -> None:
    docs_dir = REPO_ROOT / "docs"
    required_files = [
        docs_dir / "index.html",
        docs_dir / "styles.css",
        docs_dir / "app.js",
        docs_dir / "favicon.svg",
        docs_dir / ".nojekyll",
    ]
    for path in required_files:
        assert path.exists(), f"Missing required static portal file: {path}"

    html = (docs_dir / "index.html").read_text(encoding="utf-8")
    assert 'href="./styles.css"' in html
    assert 'src="./app.js"' in html
    assert 'href="./favicon.svg"' in html
    for tab_id in ("top_100", "trending", "everyday_ai", "models", "markdown"):
        assert f'data-tab="{tab_id}"' in html
    assert 'id="lang-switcher"' in html
    assert 'id="theme-toggle"' in html
    assert 'id="search-input"' in html
    assert 'id="sort-select"' in html
    assert 'id="lang-filter"' in html
    assert 'id="view-switcher"' in html

    css = (docs_dir / "styles.css").read_text(encoding="utf-8")
    assert css.lstrip().startswith("/* Hallmark")
    assert ":root" in css
    assert '[data-mode="dark"]' in css
    assert "prefers-reduced-motion" in css
    assert "linear-gradient" not in css


def test_app_js_passes_node_syntax_check() -> None:
    node_bin = shutil.which("node")
    assert node_bin is not None, "node is required to syntax-check docs/app.js"
    app_js = REPO_ROOT / "docs" / "app.js"
    proc = subprocess.run(
        [node_bin, "--check", str(app_js)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, f"node --check failed:\n{proc.stderr}"


def test_app_js_dom_ids_and_i18n_keys_match_index_html() -> None:
    html = (REPO_ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    js = (REPO_ROOT / "docs" / "app.js").read_text(encoding="utf-8")

    html_ids = set(re.findall(r'\bid="([^"]+)"', html))
    js_ids = set(re.findall(r'document\.getElementById\("([^"]+)"\)', js))
    missing_ids = js_ids - html_ids
    assert not missing_ids, f"app.js references missing HTML ids: {sorted(missing_ids)}"

    en_block_match = re.search(r"en:\s*\{(.*?)\n  \},\n  pl:\s*\{(.*?)\n  \},\n\};", js, re.S)
    assert en_block_match is not None, "Could not locate EN/PL I18N dictionaries in app.js"
    en_keys = set(re.findall(r"^\s{4}([A-Za-z0-9_]+):", en_block_match.group(1), re.M))
    pl_keys = set(re.findall(r"^\s{4}([A-Za-z0-9_]+):", en_block_match.group(2), re.M))
    assert en_keys == pl_keys, f"EN/PL translation key mismatch: {en_keys ^ pl_keys}"

    html_i18n_keys = set(re.findall(r'data-i18n(?:-placeholder)?="([^"]+)"', html))
    missing_i18n = html_i18n_keys - en_keys
    assert not missing_i18n, f"index.html references missing I18N keys: {sorted(missing_i18n)}"
