"""Comprehensive unit & integration tests for top100ai.md_generator."""

from __future__ import annotations

from pathlib import Path
import re

import pytest

from top100ai.md_generator import (
    CANONICAL_CATEGORIES,
    CANONICAL_SLUGS,
    generate_all_markdown,
)

# Match standard Markdown links `[text](target)` while ignoring image syntax `![alt](src)`
# and escaped brackets `\[text\]`.
_MD_LINK_RE = re.compile(r"(?<![!\\])\[(?:\\.|[^\]\\])*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_UNESCAPED_PIPE_RE = re.compile(r"(?<!\\)\|")


def _make_repo(
    rank: int,
    full_name: str,
    category: str,
    *,
    secondary: list[str] | None = None,
    stars: int = 10_000,
    stars_per_day: float = 25.4,
    age_days: int = 400,
    created_at: str = "2025-03-01T10:00:00Z",
    homepage: str | None = None,
    language: str | None = "Python",
    license_name: str | None = "MIT",
    description_en: str = "Practical open-source AI tool for developers and everyday users.",
    description_pl: str = "Praktyczne narzędzie AI open-source ułatwiające codzienną pracę z modelami.",
    everyday_useful: bool = False,
    is_model_related: bool = False,
    delta_1d: int | None = None,
    delta_7d: int | None = None,
    growth_pct_7d: float | None = None,
    rising_score: float = 50.0,
    growth_source: str = "velocity",
    related: list[str] | None = None,
) -> dict:
    owner, name = full_name.split("/", 1)
    return {
        "rank": rank,
        "full_name": full_name,
        "name": name,
        "owner": owner,
        "url": f"https://github.com/{full_name}",
        "homepage": homepage,
        "description_en": description_en,
        "description_pl": description_pl,
        "stars": stars,
        "forks": max(10, stars // 10),
        "open_issues": max(1, stars // 100),
        "language": language,
        "license": license_name,
        "topics": ["ai", "llm", category],
        "category": category,
        "secondary_categories": secondary or [],
        "everyday_useful": everyday_useful,
        "is_model_related": is_model_related,
        "created_at": created_at,
        "pushed_at": "2026-04-19T05:00:00Z",
        "age_days": age_days,
        "stars_per_day": stars_per_day,
        "delta_1d": delta_1d,
        "delta_7d": delta_7d,
        "growth_pct_7d": growth_pct_7d,
        "rising_score": rising_score,
        "growth_source": growth_source,
        "related": related or [],
    }


def _build_mock_dataset(
    *,
    date: str = "2026-04-19",
    snapshot_count: int = 1,
    has_24h_delta: bool = False,
    has_7d_delta: bool = False,
    include_hf: bool = True,
    movers_as_strings: bool = False,
) -> dict:
    """Build a realistic dataset covering all 8 categories, edge-case strings, and HF models."""
    growth_source = (
        "snapshot_7d" if has_7d_delta else ("snapshot_24h" if has_24h_delta else "velocity")
    )

    repos: list[dict] = [
        _make_repo(
            1,
            "ollama/ollama",
            "models-local-llm",
            secondary=["chat-assistants"],
            stars=142_500,
            stars_per_day=158.3,
            age_days=900,
            created_at="2023-10-01T00:00:00Z",
            homepage="ollama.com",  # bare domain — must normalize to https://ollama.com
            language="Go",
            description_en="Get up and running with Llama 3, DeepSeek-R1 | Gemma 3 & more locally.\nFast CLI + API!",
            description_pl="Uruchamiaj otwarte modele LLM lokalnie | Llama, DeepSeek i Gemma jednym poleceniem.\nPełna prywatność i szybkość!",
            everyday_useful=True,
            is_model_related=True,
            delta_1d=420 if has_24h_delta else None,
            delta_7d=2_850 if has_7d_delta else None,
            growth_pct_7d=2.04 if has_7d_delta else None,
            rising_score=98.5,
            growth_source=growth_source,
            related=["ggerganov/llama.cpp", "vllm-project/vllm", "open-webui/open-webui"],
        ),
        _make_repo(
            2,
            "open-webui/open-webui",
            "chat-assistants",
            secondary=["rag-productivity"],
            stars=95_400,
            stars_per_day=130.7,
            age_days=730,
            created_at="2024-04-15T00:00:00Z",
            homepage="https://openwebui.com/docs (v2)",  # spaces & parens — must be URL-escaped
            language="TypeScript",
            description_en="User-friendly AI web interface supporting Ollama & OpenAI-compatible APIs with [legacy](broken/missing.md) & <script>alert(1)</script> tags "
            + ("very long description words " * 8),
            description_pl="Przyjazny interfejs webowy AI dla Ollama i API OpenAI z obsługą dokumentów, głosu i [starych](nieistniejacy.md) linków oraz długim opisem "
            + ("bardzo długi opis narzędzia AI " * 6),
            everyday_useful=True,
            delta_1d=315 if has_24h_delta else None,
            delta_7d=1_940 if has_7d_delta else None,
            growth_pct_7d=2.08 if has_7d_delta else None,
            rising_score=92.0,
            growth_source=growth_source,
            related=["ollama/ollama", "langgenius/dify", "untracked-org/cool-ui"],
        ),
        _make_repo(
            3,
            "langgenius/dify",
            "agents-automation",
            secondary=["rag-productivity"],
            stars=89_200,
            stars_per_day=112.4,
            age_days=790,
            created_at="2024-02-20T00:00:00Z",
            homepage="https://dify.ai",
            language="TypeScript",
            description_en="Production-ready visual AI agent & LLM workflow platform.",
            description_pl="Wizualna platforma do budowania agentów AI i przepływów pracy LLM.",
            everyday_useful=True,
            delta_1d=260 if has_24h_delta else None,
            delta_7d=1_620 if has_7d_delta else None,
            growth_pct_7d=1.85 if has_7d_delta else None,
            rising_score=89.0,
            growth_source=growth_source,
            related=["n8n-io/n8n", "open-webui/open-webui"],
        ),
        _make_repo(
            4,
            "n8n-io/n8n",
            "agents-automation",
            stars=84_100,
            stars_per_day=75.2,
            age_days=1_100,
            created_at="2023-04-01T00:00:00Z",
            homepage="https://n8n.io",
            language="TypeScript",
            description_en="Fair-code workflow automation platform with native AI agent nodes.",
            description_pl="Platforma automatyzacji procesów z wbudowanymi węzłami agentów AI.",
            everyday_useful=True,
            delta_1d=195 if has_24h_delta else None,
            delta_7d=1_310 if has_7d_delta else None,
            growth_pct_7d=1.58 if has_7d_delta else None,
            rising_score=82.5,
            growth_source=growth_source,
            related=["langgenius/dify"],
        ),
        _make_repo(
            5,
            "cline/cline",
            "coding-devtools",
            secondary=["agents-automation"],
            stars=56_800,
            stars_per_day=185.0,
            age_days=120,  # <180 days — should appear in New & Surging!
            created_at="2025-12-20T00:00:00Z",
            homepage="N/A",  # invalid homepage — must be safely omitted
            language="TypeScript",
            description_en="Autonomous coding agent right inside VS Code with terminal & browser tools.",
            description_pl="Autonomiczny agent programistyczny w VS Code obsługujący terminal i przeglądarkę.",
            everyday_useful=True,
            delta_1d=510 if has_24h_delta else None,
            delta_7d=3_400 if has_7d_delta else None,
            growth_pct_7d=6.37 if has_7d_delta else None,
            rising_score=104.2,
            growth_source=growth_source,
            related=["Aider-AI/aider", "ollama/ollama"],
        ),
        _make_repo(
            6,
            "Aider-AI/aider",
            "coding-devtools",
            stars=38_400,
            stars_per_day=64.1,
            age_days=600,
            created_at="2024-08-25T00:00:00Z",
            homepage="https://aider.chat",
            language="Python",
            description_en="AI pair programming in your terminal connected to local or cloud LLMs.",
            description_pl="Programowanie w parze z AI bezpośrednio w terminalu z lokalnymi i chmurowymi LLM.",
            everyday_useful=True,
            delta_1d=120 if has_24h_delta else None,
            delta_7d=780 if has_7d_delta else None,
            growth_pct_7d=2.07 if has_7d_delta else None,
            rising_score=76.0,
            growth_source=growth_source,
            related=["cline/cline"],
        ),
        _make_repo(
            7,
            "ggerganov/llama.cpp",
            "models-local-llm",
            stars=81_300,
            stars_per_day=72.0,
            age_days=1_130,
            created_at="2023-03-10T00:00:00Z",
            homepage=None,
            language="C++",
            description_en="LLM inference in C/C++ with GGUF quantization for CPU and GPU.",
            description_pl="Szybka inferencja LLM w C/C++ z kwantyzacją GGUF dla CPU i GPU.",
            everyday_useful=False,
            is_model_related=True,
            delta_1d=140 if has_24h_delta else None,
            delta_7d=950 if has_7d_delta else None,
            growth_pct_7d=1.18 if has_7d_delta else None,
            rising_score=74.3,
            growth_source=growth_source,
            related=["ollama/ollama", "vllm-project/vllm"],
        ),
        _make_repo(
            8,
            "vllm-project/vllm",
            "models-local-llm",
            secondary=["frameworks-mlops"],
            stars=49_700,
            stars_per_day=68.5,
            age_days=725,
            created_at="2024-04-20T00:00:00Z",
            homepage="https://docs.vllm.ai",
            language="Python",
            description_en="High-throughput and memory-efficient inference and serving engine for LLMs.",
            description_pl="Wydajny silnik serwowania modeli LLM z zarządzaniem pamięcią PagedAttention.",
            everyday_useful=False,
            is_model_related=True,
            delta_1d=165 if has_24h_delta else None,
            delta_7d=1_050 if has_7d_delta else None,
            growth_pct_7d=2.16 if has_7d_delta else None,
            rising_score=78.4,
            growth_source=growth_source,
            related=["ollama/ollama", "ggerganov/llama.cpp"],
        ),
        _make_repo(
            9,
            "comfyanonymous/ComfyUI",
            "image-video-audio",
            stars=78_900,
            stars_per_day=91.3,
            age_days=860,
            created_at="2023-12-01T00:00:00Z",
            homepage="https://www.comfy.org",
            language="Python",
            description_en="Powerful modular node-based GUI for diffusion image and video pipelines.",
            description_pl="Modułowy graficzny edytor węzłowy do generowania obrazów i wideo AI.",
            everyday_useful=True,
            delta_1d=210 if has_24h_delta else None,
            delta_7d=1_400 if has_7d_delta else None,
            growth_pct_7d=1.81 if has_7d_delta else None,
            rising_score=85.0,
            growth_source=growth_source,
            related=["openai/whisper"],
        ),
        _make_repo(
            10,
            "openai/whisper",
            "image-video-audio",
            stars=82_400,
            stars_per_day=63.4,
            age_days=1_300,
            created_at="2022-09-21T00:00:00Z",
            homepage=None,
            language="Python",
            description_en="Robust multilingual speech recognition and transcription model.",
            description_pl="Niezawodny wielojęzyczny model rozpoznawania mowy i transkrypcji audio.",
            everyday_useful=True,
            is_model_related=True,
            delta_1d=95 if has_24h_delta else None,
            delta_7d=640 if has_7d_delta else None,
            growth_pct_7d=0.78 if has_7d_delta else None,
            rising_score=65.0,
            growth_source=growth_source,
            related=["comfyanonymous/ComfyUI"],
        ),
        _make_repo(
            11,
            "Mintplex-Labs/anything-llm",
            "rag-productivity",
            secondary=["chat-assistants"],
            stars=41_200,
            stars_per_day=59.2,
            age_days=695,
            created_at="2024-05-20T00:00:00Z",
            homepage="https://anythingllm.com",
            language="JavaScript",
            description_en="All-in-one desktop & Docker RAG workspace to chat with private documents.",
            description_pl="Kompletna aplikacja desktopowa RAG do rozmowy z własnymi dokumentami.",
            everyday_useful=True,
            delta_1d=130 if has_24h_delta else None,
            delta_7d=890 if has_7d_delta else None,
            growth_pct_7d=2.21 if has_7d_delta else None,
            rising_score=77.1,
            growth_source=growth_source,
            related=["open-webui/open-webui", "infiniflow/ragflow"],
        ),
        _make_repo(
            12,
            "infiniflow/ragflow",
            "rag-productivity",
            stars=52_100,
            stars_per_day=124.0,
            age_days=145,  # <180 days
            created_at="2025-11-25T00:00:00Z",
            homepage="https://ragflow.io",
            language="Python",
            description_en="Deep document understanding RAG engine for complex PDFs and tables.",
            description_pl="Zaawansowany silnik RAG z głębokim rozumieniem dokumentów PDF i tabel.",
            everyday_useful=True,
            delta_1d=275 if has_24h_delta else None,
            delta_7d=1_820 if has_7d_delta else None,
            growth_pct_7d=3.62 if has_7d_delta else None,
            rising_score=91.4,
            growth_source=growth_source,
            related=["Mintplex-Labs/anything-llm"],
        ),
        _make_repo(
            13,
            "huggingface/transformers",
            "frameworks-mlops",
            secondary=["models-local-llm"],
            stars=145_000,
            stars_per_day=61.0,
            age_days=2_370,
            created_at="2019-10-29T00:00:00Z",
            homepage="https://huggingface.co/transformers",
            language="Python",
            description_en="Model definition framework for state-of-the-art ML across text, vision & audio.",
            description_pl="Najważniejszy framework dla nowoczesnych modeli AI: tekst, wizja i dźwięk.",
            everyday_useful=False,
            is_model_related=True,
            delta_1d=110 if has_24h_delta else None,
            delta_7d=710 if has_7d_delta else None,
            growth_pct_7d=0.49 if has_7d_delta else None,
            rising_score=62.0,
            growth_source=growth_source,
            related=["pytorch/pytorch", "vllm-project/vllm"],
        ),
        _make_repo(
            14,
            "pytorch/pytorch",
            "frameworks-mlops",
            stars=89_500,
            stars_per_day=30.5,
            age_days=2_930,
            created_at="2018-04-01T00:00:00Z",
            homepage="https://pytorch.org",
            language="Python",
            description_en="Tensors and dynamic neural networks in Python with strong GPU acceleration.",
            description_pl="Dynamiczne sieci neuronowe i obliczenia tensorowe w Pythonie z akceleracją GPU.",
            everyday_useful=False,
            delta_1d=65 if has_24h_delta else None,
            delta_7d=420 if has_7d_delta else None,
            growth_pct_7d=0.47 if has_7d_delta else None,
            rising_score=48.0,
            growth_source=growth_source,
            related=["huggingface/transformers"],
        ),
        _make_repo(
            15,
            "ultralytics/ultralytics",
            "multimodal-vision",
            stars=40_900,
            stars_per_day=48.7,
            age_days=840,
            created_at="2023-12-30T00:00:00Z",
            homepage="https://ultralytics.com",
            language="Python",
            description_en="YOLO real-time object detection, segmentation, and vision pipelines.",
            description_pl="Modele YOLO do detekcji obiektów i wizji komputerowej w czasie rzeczywistym.",
            everyday_useful=False,
            delta_1d=88 if has_24h_delta else None,
            delta_7d=590 if has_7d_delta else None,
            growth_pct_7d=1.46 if has_7d_delta else None,
            rising_score=67.0,
            growth_source=growth_source,
            related=["deepseek-ai/DeepSeek-VL2"],
        ),
        _make_repo(
            16,
            "deepseek-ai/DeepSeek-VL2",
            "multimodal-vision",
            secondary=["models-local-llm"],
            stars=18_600,
            stars_per_day=195.8,
            age_days=95,  # <180 days!
            created_at="2026-01-14T00:00:00Z",
            homepage=None,
            language="Python",
            description_en="Mixture-of-Experts vision-language models for OCR, charts, and visual QA.",
            description_pl="Multimodalne modele Mixture-of-Experts do OCR, wykresów i analizy obrazu.",
            everyday_useful=False,
            is_model_related=True,
            delta_1d=380 if has_24h_delta else None,
            delta_7d=2_410 if has_7d_delta else None,
            growth_pct_7d=14.89 if has_7d_delta else None,
            rising_score=101.5,
            growth_source=growth_source,
            related=["ultralytics/ultralytics", "ollama/ollama"],
        ),
    ]

    # Sort top_100 by stars descending and assign canonical ranks 1..N.
    top_100 = sorted(repos, key=lambda r: -r["stars"])
    for idx, entry in enumerate(top_100, start=1):
        entry["rank"] = idx

    trending = sorted(repos, key=lambda r: -r["rising_score"])
    everyday_ai = [r for r in top_100 if r["everyday_useful"]]
    github_models = [r for r in top_100 if r["is_model_related"]]

    hf_models = (
        [
            {
                "id": "deepseek-ai/DeepSeek-R1",
                "author": "deepseek-ai",
                "name": "DeepSeek-R1",
                "url": "https://huggingface.co/deepseek-ai/DeepSeek-R1",
                "pipeline_tag": "text-generation",
                "likes": 12_450,
                "downloads": 3_420_000,
                "trending_score": 98.4,
                "tags": ["transformers", "safetensors", "reasoning"],
            },
            {
                "id": "Qwen/Qwen2.5-Coder-32B-Instruct",
                "author": "Qwen",
                "name": "Qwen2.5-Coder-32B-Instruct",
                "url": "https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct",
                "pipeline_tag": "text-generation",
                "likes": 4_120,
                "downloads": 1_850_000,
                "trending_score": 84.2,
                "tags": ["qwen2", "code", "instruct"],
            },
            {
                "id": "black-forest-labs/FLUX.1-dev",
                "author": "black-forest-labs",
                "name": "FLUX.1-dev",
                "url": "https://huggingface.co/black-forest-labs/FLUX.1-dev",
                "pipeline_tag": "text-to-image",
                "likes": 9_310,
                "downloads": 2_190_000,
                "trending_score": 81.0,
                "tags": ["diffusers", "flux", "pipe|tag"],
            },
        ]
        if include_hf
        else []
    )

    counts_by_cat: dict[str, int] = {slug: 0 for slug in CANONICAL_SLUGS}
    for r in repos:
        counts_by_cat[r["category"]] += 1

    categories = [
        {**cat, "count": counts_by_cat[cat["slug"]]} for cat in CANONICAL_CATEGORIES
    ]

    if has_24h_delta:
        new_entries = ["deepseek-ai/DeepSeek-VL2"] if movers_as_strings else [
            next(r for r in repos if r["full_name"] == "deepseek-ai/DeepSeek-VL2")
        ]
        biggest_gainers = (
            ["cline/cline", "ollama/ollama"]
            if movers_as_strings
            else sorted(repos, key=lambda r: -(r["delta_1d"] or 0))[:5]
        )
    else:
        new_entries = []
        biggest_gainers = (
            ["deepseek-ai/DeepSeek-VL2", "cline/cline"]
            if movers_as_strings
            else trending[:5]
        )

    return {
        "generated_at": f"{date}T06:00:00Z",
        "date": date,
        "repo_url": "https://github.com/konradhanus/top-100-ai",
        "site_url": "https://konradhanus.github.io/top-100-ai/",
        "snapshot_count": snapshot_count,
        "has_24h_delta": has_24h_delta,
        "has_7d_delta": has_7d_delta,
        "stats": {
            "total_tracked": len(repos),
            "top_count": len(top_100),
            "trending_count": len(trending),
            "everyday_count": len(everyday_ai),
            "models_count": len(github_models),
            "hf_models_count": len(hf_models),
            "categories_count": len(categories),
            "total_stars_top100": sum(r["stars"] for r in top_100),
        },
        "categories": categories,
        "top_100": top_100,
        "trending": trending,
        "everyday_ai": everyday_ai,
        "github_models": github_models,
        "hf_models": hf_models,
        "movers": {
            "new_entries": new_entries,
            "biggest_gainers": biggest_gainers,
        },
        "history_dates": [date],
    }


def _collect_broken_relative_links(root_dir: Path) -> list[str]:
    """Scan all generated Markdown files under root_dir and return broken relative link reports."""
    md_files: list[Path] = []
    for name in ("README.md", "README.pl.md"):
        p = root_dir / name
        if p.exists():
            md_files.append(p)
    rankings_dir = root_dir / "rankings"
    if rankings_dir.exists():
        md_files.extend(sorted(rankings_dir.rglob("*.md")))

    broken: list[str] = []
    for md_file in md_files:
        text = md_file.read_text(encoding="utf-8")
        for match in _MD_LINK_RE.finditer(text):
            raw_target = match.group(1).strip()
            if not raw_target or raw_target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            path_part = raw_target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md_file.parent / path_part).resolve()
            if not resolved.exists():
                rel_src = md_file.relative_to(root_dir).as_posix()
                broken.append(f"{rel_src} -> {raw_target}")
    return broken


def _assert_all_tables_valid(md_path: Path) -> None:
    """Assert that every GFM Markdown table in ``md_path`` has consistent unescaped column counts."""
    lines = md_path.read_text(encoding="utf-8").splitlines()
    table_lines: list[tuple[int, str]] = []

    def flush(block: list[tuple[int, str]]) -> None:
        if not block:
            return
        assert len(block) >= 2, f"Malformed single-line table in {md_path} at line {block[0][0]}"
        expected_pipes = len(_UNESCAPED_PIPE_RE.findall(block[0][1]))
        assert expected_pipes >= 3, f"Unexpected table header pipes in {md_path}:{block[0][0]}"
        for line_no, row_text in block[1:]:
            actual_pipes = len(_UNESCAPED_PIPE_RE.findall(row_text))
            assert actual_pipes == expected_pipes, (
                f"Broken table row in {md_path}:{line_no} "
                f"(expected {expected_pipes} unescaped pipes, got {actual_pipes}): {row_text}"
            )

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            table_lines.append((idx, stripped))
        else:
            flush(table_lines)
            table_lines = []
    flush(table_lines)


def test_generates_all_expected_bilingual_files_and_valid_links(tmp_path: Path) -> None:
    data = _build_mock_dataset(date="2026-04-19", snapshot_count=1, has_24h_delta=False)
    generated = generate_all_markdown(data, tmp_path)

    expected_rel_paths = {
        "README.md",
        "README.pl.md",
        "rankings/en/top-100.md",
        "rankings/pl/top-100.md",
        "rankings/en/trending.md",
        "rankings/pl/trending.md",
        "rankings/en/everyday-ai.md",
        "rankings/pl/everyday-ai.md",
        "rankings/en/models.md",
        "rankings/pl/models.md",
        "rankings/en/archive.md",
        "rankings/pl/archive.md",
        "rankings/en/daily/2026-04-19.md",
        "rankings/pl/daily/2026-04-19.md",
    }
    for lang in ("en", "pl"):
        for slug in CANONICAL_SLUGS:
            expected_rel_paths.add(f"rankings/{lang}/categories/{slug}.md")

    generated_rel_paths = {p.relative_to(tmp_path).as_posix() for p in generated}
    assert generated_rel_paths == expected_rel_paths
    assert len(generated) == 30
    for path in generated:
        assert path.is_file()
        assert path.stat().st_size > 100

    # Zero broken relative Markdown links across all 30 files.
    broken = _collect_broken_relative_links(tmp_path)
    assert broken == [], f"Broken relative links found: {broken}"

    # Every single GFM table in every generated file must have intact columns (no unescaped pipes).
    for path in generated:
        _assert_all_tables_valid(path)


def test_day1_velocity_mode_rendering(tmp_path: Path) -> None:
    data = _build_mock_dataset(date="2026-04-19", snapshot_count=1, has_24h_delta=False)
    generate_all_markdown(data, tmp_path)

    readme_en = (tmp_path / "README.md").read_text(encoding="utf-8")
    readme_pl = (tmp_path / "README.pl.md").read_text(encoding="utf-8")
    trending_en = (tmp_path / "rankings/en/trending.md").read_text(encoding="utf-8")
    trending_pl = (tmp_path / "rankings/pl/trending.md").read_text(encoding="utf-8")
    daily_en = (tmp_path / "rankings/en/daily/2026-04-19.md").read_text(encoding="utf-8")
    daily_pl = (tmp_path / "rankings/pl/daily/2026-04-19.md").read_text(encoding="utf-8")

    # Day 1 uses velocity (⭐/day and ⭐/dz.) cleanly and avoids None deltas.
    assert "⭐/day" in readme_en
    assert "⭐/dz." in readme_pl
    assert "Growth Mode (Velocity)" in trending_en
    assert "Tryb wzrostu (Tempo)" in trending_pl
    assert "New & Surging (<180 Days Old)" in trending_en
    assert "Nowe i błyskawicznie rosnące (<180 dni)" in trending_pl
    assert "cline/cline" in trending_en
    assert "deepseek-ai/DeepSeek-VL2" in trending_en
    assert "Baseline snapshot `#1`" in daily_en
    assert "Pierwszy snapshot bazowy `#1`" in daily_pl
    assert "+None" not in trending_en
    assert "+None" not in trending_pl

    # Shields.io badge escapes date hyphens properly (`2026--04--19`).
    assert "2026--04--19" in readme_en
    assert "2026--04--19" in readme_pl


def test_day2_and_day8_delta_mode_rendering(tmp_path: Path) -> None:
    data = _build_mock_dataset(
        date="2026-04-26",
        snapshot_count=8,
        has_24h_delta=True,
        has_7d_delta=True,
    )
    generate_all_markdown(data, tmp_path)

    readme_en = (tmp_path / "README.md").read_text(encoding="utf-8")
    readme_pl = (tmp_path / "README.pl.md").read_text(encoding="utf-8")
    top100_en = (tmp_path / "rankings/en/top-100.md").read_text(encoding="utf-8")
    trending_en = (tmp_path / "rankings/en/trending.md").read_text(encoding="utf-8")
    trending_pl = (tmp_path / "rankings/pl/trending.md").read_text(encoding="utf-8")
    daily_en = (tmp_path / "rankings/en/daily/2026-04-26.md").read_text(encoding="utf-8")

    assert "24h Δ" in readme_en
    assert "Zmiana 24h" in readme_pl
    assert "+420" in readme_en
    assert "+420" in top100_en
    assert "7d Δ" in trending_en
    assert "Zmiana 7d" in trending_pl
    assert "+6.4%" in trending_en or "+14.9%" in trending_en
    assert "DeepSeek-VL2" in daily_en  # New entry rendered in daily digest!
    assert _collect_broken_relative_links(tmp_path) == []


def test_sanitization_escaping_truncation_and_url_normalization(tmp_path: Path) -> None:
    data = _build_mock_dataset(date="2026-04-19")
    generate_all_markdown(data, tmp_path)

    top100_en = (tmp_path / "rankings/en/top-100.md").read_text(encoding="utf-8")
    top100_pl = (tmp_path / "rankings/pl/top-100.md").read_text(encoding="utf-8")

    # Pipe in ollama description was escaped.
    assert r"DeepSeek-R1 \| Gemma 3" in top100_en
    assert r"lokalnie \| Llama" in top100_pl

    # Bare domain `ollama.com` normalized to `https://ollama.com`.
    assert "[🌐](https://ollama.com)" in top100_en

    # URL with spaces and parentheses properly percent-encoded.
    assert "[🌐](https://openwebui.com/docs%20%28v2%29)" in top100_en

    # Invalid homepage ("N/A") omitted cleanly.
    assert "(N/A)" not in top100_en

    # Raw HTML tags and fake markdown links inside descriptions are escaped/neutralized.
    assert "<script>" not in top100_en
    assert "&lt;script&gt;" in top100_en
    assert "broken/missing.md" not in _collect_broken_relative_links(tmp_path)
    assert "…" in top100_en  # Long description truncated cleanly with ellipsis.

    # Untracked related repo still produces a valid GitHub link.
    assert "[cool-ui](https://github.com/untracked-org/cool-ui)" in top100_en


def test_polish_utf8_and_idiomatic_copy(tmp_path: Path) -> None:
    data = _build_mock_dataset(date="2026-04-19")
    generate_all_markdown(data, tmp_path)

    readme_pl = (tmp_path / "README.pl.md").read_text(encoding="utf-8")
    everyday_pl = (tmp_path / "rankings/pl/everyday-ai.md").read_text(encoding="utf-8")
    models_pl = (tmp_path / "rankings/pl/models.md").read_text(encoding="utf-8")
    top100_pl = (tmp_path / "rankings/pl/top-100.md").read_text(encoding="utf-8")

    assert "Top 100 Projektów AI na GitHubie" in readme_pl
    assert "Najszybciej rosnące" in readme_pl
    assert "Narzędzia AI ułatwiające codzienność" in readme_pl
    assert "Otwarte modele" in readme_pl
    assert "Aktualizacja" in readme_pl
    assert "Powiązane projekty" in top100_pl
    assert "Narzędzia AI na co dzień" in everyday_pl
    assert "Uruchamiaj otwarte modele LLM lokalnie" in top100_pl
    assert "Otwarte Modele AI i Lokalne Silniki LLM" in models_pl
    assert "[🇬🇧 English](README.md)" in readme_pl


def test_category_pages_primary_secondary_and_cross_navigation(tmp_path: Path) -> None:
    data = _build_mock_dataset(date="2026-04-19")
    generate_all_markdown(data, tmp_path)

    # ollama/ollama is primary in models-local-llm and secondary in chat-assistants.
    models_cat_en = (tmp_path / "rankings/en/categories/models-local-llm.md").read_text(encoding="utf-8")
    chat_cat_en = (tmp_path / "rankings/en/categories/chat-assistants.md").read_text(encoding="utf-8")
    chat_cat_pl = (tmp_path / "rankings/pl/categories/chat-assistants.md").read_text(encoding="utf-8")

    assert "★ Primary" in models_cat_en
    assert "ollama/ollama" in models_cat_en
    # Cross-listed in chat-assistants with link back to primary category `models-local-llm.md`.
    assert "ollama/ollama" in chat_cat_en
    assert "(models-local-llm.md)" in chat_cat_en
    assert "★ Główna" in chat_cat_pl

    # Every category page must link to ALL OTHER 7 categories + Home + Language switch.
    for lang, other_lang, home_file in (("en", "pl", "README.md"), ("pl", "en", "README.pl.md")):
        for slug in CANONICAL_SLUGS:
            content = (tmp_path / f"rankings/{lang}/categories/{slug}.md").read_text(encoding="utf-8")
            assert f"../../../{home_file}" in content
            assert f"../../{other_lang}/categories/{slug}.md" in content
            for other_slug in CANONICAL_SLUGS:
                if other_slug != slug:
                    assert f"({other_slug}.md)" in content


def test_archive_preserves_historical_digests_across_runs(tmp_path: Path) -> None:
    day1 = _build_mock_dataset(date="2026-04-18", snapshot_count=1, has_24h_delta=False)
    generate_all_markdown(day1, tmp_path)

    day2 = _build_mock_dataset(date="2026-04-19", snapshot_count=2, has_24h_delta=True)
    generate_all_markdown(day2, tmp_path)

    archive_en = (tmp_path / "rankings/en/archive.md").read_text(encoding="utf-8")
    archive_pl = (tmp_path / "rankings/pl/archive.md").read_text(encoding="utf-8")

    assert "(daily/2026-04-19.md)" in archive_en
    assert "(daily/2026-04-18.md)" in archive_en
    assert archive_en.index("2026-04-19") < archive_en.index("2026-04-18")
    assert "*(Latest)*" in archive_en

    assert "(daily/2026-04-19.md)" in archive_pl
    assert "(daily/2026-04-18.md)" in archive_pl
    assert "*(Najnowszy)*" in archive_pl

    assert _collect_broken_relative_links(tmp_path) == []


def test_graceful_empty_hf_models_string_movers_and_local_contributing_links(tmp_path: Path) -> None:
    # Simulate real repository where LICENSE and CONTRIBUTING.md exist at root.
    (tmp_path / "LICENSE").write_text("MIT License\n", encoding="utf-8")
    (tmp_path / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")

    data = _build_mock_dataset(
        date="2026-04-19",
        snapshot_count=2,
        has_24h_delta=True,
        include_hf=False,
        movers_as_strings=True,
    )
    generated = generate_all_markdown(data, tmp_path)

    models_en = (tmp_path / "rankings/en/models.md").read_text(encoding="utf-8")
    models_pl = (tmp_path / "rankings/pl/models.md").read_text(encoding="utf-8")
    readme_en = (tmp_path / "README.md").read_text(encoding="utf-8")
    daily_en = (tmp_path / "rankings/en/daily/2026-04-19.md").read_text(encoding="utf-8")

    assert "unavailable" in models_en.lower()
    assert "niedostępne" in models_pl.lower()
    assert "(CONTRIBUTING.md)" in readme_en
    assert "(LICENSE)" in readme_en
    assert "DeepSeek-VL2" in daily_en
    assert "cline/cline" in daily_en

    assert _collect_broken_relative_links(tmp_path) == []
    for path in generated:
        _assert_all_tables_valid(path)


def test_full_scale_100_repos_50_trending_and_cli_validator(tmp_path: Path) -> None:
    """Verify full production-sized rankings (100 top, 50 trending, 25 HF) & CLI link validator."""
    from top100ai.cli import validate_markdown_links

    repos: list[dict] = []
    for i in range(1, 121):
        cat = CANONICAL_SLUGS[(i - 1) % len(CANONICAL_SLUGS)]
        sec = [CANONICAL_SLUGS[i % len(CANONICAL_SLUGS)]] if i % 3 == 0 else []
        age = 60 + (i * 15) if i <= 15 else 300 + (i * 10)
        repos.append(
            _make_repo(
                i,
                f"org{i}/ai-project-{i}",
                cat,
                secondary=sec,
                stars=150_000 - (i * 1_000),
                stars_per_day=round(220.0 - i * 1.2, 2),
                age_days=age,
                created_at="2026-01-10T00:00:00Z" if age <= 180 else "2024-02-01T00:00:00Z",
                homepage=f"https://ai-project-{i}.dev" if i % 2 == 0 else None,
                everyday_useful=(i <= 35),
                is_model_related=(i % 4 == 0),
                delta_1d=500 - (i * 3),
                delta_7d=3000 - (i * 15),
                growth_pct_7d=round(5.0 - i * 0.03, 2),
                rising_score=round(200.0 - i * 1.1, 2),
                growth_source="snapshot_7d",
                related=[f"org{(i % 120) + 1}/ai-project-{(i % 120) + 1}"],
            )
        )

    top_100 = repos[:100]
    trending = repos[:50]
    everyday_ai = [r for r in repos if r["everyday_useful"]]
    github_models = [r for r in repos if r["is_model_related"]]
    hf_models = [
        {
            "id": f"hf-org/open-model-{i}",
            "author": "hf-org",
            "name": f"open-model-{i}",
            "url": f"https://huggingface.co/hf-org/open-model-{i}",
            "pipeline_tag": "text-generation",
            "likes": 5000 - i * 100,
            "downloads": 2_000_000 - i * 50_000,
            "trending_score": 100.0 - i,
            "tags": ["transformers", "llm", "open"],
        }
        for i in range(1, 26)
    ]

    counts = {slug: sum(1 for r in repos if r["category"] == slug) for slug in CANONICAL_SLUGS}
    dataset = {
        "generated_at": "2026-04-26T06:00:00Z",
        "date": "2026-04-26",
        "repo_url": "https://github.com/konradhanus/top-100-ai",
        "site_url": "https://konradhanus.github.io/top-100-ai/",
        "snapshot_count": 8,
        "has_24h_delta": True,
        "has_7d_delta": True,
        "stats": {
            "total_tracked": len(repos),
            "top_count": len(top_100),
            "trending_count": len(trending),
            "everyday_count": len(everyday_ai),
            "models_count": len(github_models),
            "hf_models_count": len(hf_models),
            "categories_count": 8,
            "total_stars_top100": sum(r["stars"] for r in top_100),
        },
        "categories": [{**c, "count": counts[c["slug"]]} for c in CANONICAL_CATEGORIES],
        "top_100": top_100,
        "trending": trending,
        "everyday_ai": everyday_ai,
        "github_models": github_models,
        "hf_models": hf_models,
        "movers": {
            "new_entries": [repos[98], repos[99]],
            "biggest_gainers": repos[:10],
        },
        "history_dates": ["2026-04-26"],
    }

    generated = generate_all_markdown(dataset, tmp_path)
    assert len(generated) == 30

    # Full 100 entries in top-100.md, full 50 in trending.md, all 25 HF models in models.md.
    top100_en = (tmp_path / "rankings/en/top-100.md").read_text(encoding="utf-8")
    trending_en = (tmp_path / "rankings/en/trending.md").read_text(encoding="utf-8")
    models_en = (tmp_path / "rankings/en/models.md").read_text(encoding="utf-8")
    readme_en = (tmp_path / "README.md").read_text(encoding="utf-8")

    assert "org1/ai-project-1" in top100_en
    assert "org100/ai-project-100" in top100_en
    assert "🥇 1" in top100_en and "🥈 2" in top100_en and "🥉 3" in top100_en
    assert "org50/ai-project-50" in trending_en
    assert "hf-org/open-model-25" in models_en
    # README previews stay compact (Top 15 / Top 5 HF) rather than dumping all 100/25.
    assert "org15/ai-project-15" in readme_en
    assert "org100/ai-project-100" not in readme_en
    assert "hf-org/open-model-5" in readme_en
    assert "hf-org/open-model-25" not in readme_en

    # Official CLI validator reports zero broken relative links!
    assert validate_markdown_links(tmp_path) == []
    for path in generated:
        _assert_all_tables_valid(path)


def test_archive_and_polish_pluralization(tmp_path: Path) -> None:
    """Verify EN (1 report / N reports) and PL (1 raport / 2-4 raporty / 5+ raportów) pluralization."""
    from top100ai.md_generator import _plural_en, _plural_pl

    assert _plural_en(0, "report", "reports") == "reports"
    assert _plural_en(1, "report", "reports") == "report"
    assert _plural_en(2, "report", "reports") == "reports"

    for n, expected in (
        (0, "raportów"),
        (1, "raport"),
        (2, "raporty"),
        (3, "raporty"),
        (4, "raporty"),
        (5, "raportów"),
        (11, "raportów"),
        (12, "raportów"),
        (14, "raportów"),
        (21, "raportów"),
        (22, "raporty"),
        (24, "raporty"),
        (25, "raportów"),
        (112, "raportów"),
    ):
        assert _plural_pl(n, "raport", "raporty", "raportów") == expected

    # 1 report in archive
    generate_all_markdown(_build_mock_dataset(date="2026-04-15"), tmp_path)
    assert "**1** report archived" in (tmp_path / "rankings/en/archive.md").read_text(encoding="utf-8")
    assert "**1** raport w archiwum" in (tmp_path / "rankings/pl/archive.md").read_text(encoding="utf-8")

    # 2 reports in archive
    generate_all_markdown(_build_mock_dataset(date="2026-04-16"), tmp_path)
    assert "**2** reports archived" in (tmp_path / "rankings/en/archive.md").read_text(encoding="utf-8")
    assert "**2** raporty w archiwum" in (tmp_path / "rankings/pl/archive.md").read_text(encoding="utf-8")

    # 5 reports in archive
    for d in ("2026-04-17", "2026-04-18", "2026-04-19"):
        generate_all_markdown(_build_mock_dataset(date=d), tmp_path)
    assert "**5** reports archived" in (tmp_path / "rankings/en/archive.md").read_text(encoding="utf-8")
    assert "**5** raportów w archiwum" in (tmp_path / "rankings/pl/archive.md").read_text(encoding="utf-8")
    assert _collect_broken_relative_links(tmp_path) == []


