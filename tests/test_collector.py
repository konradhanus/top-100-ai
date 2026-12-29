"""Comprehensive unit & integration tests for the top100ai data pipeline (offline, no network)."""

from __future__ import annotations

import io
import json
import urllib.error
from datetime import date
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from top100ai.categories import (
    CATEGORIES,
    CATEGORY_SLUGS,
    CURATED_OVERRIDES,
    classify_repo,
    compute_related_repos,
)
from top100ai.collector import (
    compute_rising_score,
    filter_repositories,
    is_quality_ai_repo,
    run_collection,
)
from top100ai.config import build_search_queries
from top100ai.github_client import GitHubClient, RateLimitError, resolve_github_token
from top100ai.hf_client import fetch_trending_hf_models, parse_hf_model
from top100ai.translator import load_pl_glossary, translate_description

REQUIRED_TOP_LEVEL_KEYS = {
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

REQUIRED_STATS_KEYS = {
    "total_tracked",
    "top_count",
    "trending_count",
    "everyday_count",
    "models_count",
    "hf_models_count",
    "categories_count",
    "total_stars_top100",
}

REQUIRED_CATEGORY_KEYS = {
    "slug",
    "icon",
    "name_en",
    "name_pl",
    "desc_en",
    "desc_pl",
    "count",
}

REQUIRED_REPO_ENTRY_KEYS = {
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
}

REQUIRED_HF_MODEL_KEYS = {
    "id",
    "author",
    "name",
    "url",
    "pipeline_tag",
    "likes",
    "downloads",
    "trending_score",
    "tags",
}


def _make_raw_repo(
    full_name: str,
    *,
    stars: int = 10000,
    forks: int = 1000,
    open_issues: int = 50,
    description: str = "Open-source AI assistant and local LLM tool",
    homepage: str = "https://example.ai",
    language: str | None = "Python",
    license_spdx: str | None = "MIT",
    topics: list[str] | None = None,
    created_at: str = "2024-06-01T00:00:00Z",
    pushed_at: str = "2026-12-25T12:00:00Z",
    archived: bool = False,
    disabled: bool = False,
    fork: bool = False,
    size: int = 5000,
) -> dict[str, Any]:
    owner, name = full_name.split("/", 1)
    return {
        "full_name": full_name,
        "name": name,
        "owner": {"login": owner},
        "html_url": f"https://github.com/{full_name}",
        "homepage": homepage,
        "description": description,
        "stargazers_count": stars,
        "forks_count": forks,
        "open_issues_count": open_issues,
        "language": language,
        "license": {"spdx_id": license_spdx} if license_spdx else None,
        "topics": topics if topics is not None else ["ai", "llm"],
        "created_at": created_at,
        "pushed_at": pushed_at,
        "archived": archived,
        "disabled": disabled,
        "fork": fork,
        "size": size,
    }


def _build_rich_fixture_repos() -> list[dict[str, Any]]:
    """Create a realistic mixed set of iconic repos, fresh surging repos, and noise repos."""
    repos = [
        _make_raw_repo(
            "tensorflow/tensorflow",
            stars=189000,
            description="An Open Source Machine Learning Framework for Everyone",
            homepage="https://tensorflow.org",
            language="C++",
            license_spdx="Apache-2.0",
            topics=["machine-learning", "deep-learning", "tensorflow"],
            created_at="2015-11-07T01:19:20Z",
        ),
        _make_raw_repo(
            "pytorch/pytorch",
            stars=89000,
            description="Tensors and Dynamic neural networks in Python with strong GPU acceleration",
            homepage="https://pytorch.org",
            language="Python",
            license_spdx="BSD-3-Clause",
            topics=["pytorch", "deep-learning", "machine-learning"],
            created_at="2016-08-13T05:26:41Z",
        ),
        _make_raw_repo(
            "huggingface/transformers",
            stars=142000,
            description="Transformers: State-of-the-art Machine Learning for Pytorch, TensorFlow, and JAX.",
            homepage="https://huggingface.co/transformers",
            language="Python",
            license_spdx="Apache-2.0",
            topics=["transformers", "llm", "nlp", "pytorch"],
            created_at="2018-10-29T13:56:00Z",
        ),
        _make_raw_repo(
            "ollama/ollama",
            stars=135000,
            description="Get up and running with Llama 3.3, DeepSeek-R1, Qwen, and other large language models.",
            homepage="https://ollama.com",
            language="Go",
            license_spdx="MIT",
            topics=["ollama", "llm", "local-llm", "llama"],
            created_at="2023-06-26T19:39:32Z",
        ),
        _make_raw_repo(
            "AUTOMATIC1111/stable-diffusion-webui",
            stars=150000,
            description="Stable Diffusion web UI",
            homepage="",
            language="Python",
            license_spdx="AGPL-3.0",
            topics=["stable-diffusion", "image-generation", "webui"],
            created_at="2022-08-22T14:05:26Z",
        ),
        _make_raw_repo(
            "comfyanonymous/ComfyUI",
            stars=72000,
            description="The most powerful and modular diffusion model GUI, api and backend with a graph/nodes interface.",
            homepage="https://comfy.org",
            language="Python",
            license_spdx="GPL-3.0",
            topics=["comfyui", "stable-diffusion", "diffusion"],
            created_at="2023-01-17T08:00:00Z",
        ),
        _make_raw_repo(
            "langchain-ai/langchain",
            stars=104000,
            description="Build context-aware reasoning applications",
            homepage="https://python.langchain.com",
            language="Python",
            license_spdx="MIT",
            topics=["langchain", "ai-agents", "llm", "rag"],
            created_at="2022-10-17T02:58:36Z",
        ),
        _make_raw_repo(
            "langgenius/dify",
            stars=88000,
            description="Dify is an open-source LLM app development platform for AI workflows and agents.",
            homepage="https://dify.ai",
            language="TypeScript",
            license_spdx="NOASSERTION",
            topics=["llm", "ai-agents", "rag", "workflow"],
            created_at="2023-04-12T07:40:24Z",
        ),
        _make_raw_repo(
            "open-webui/open-webui",
            stars=86000,
            description="User-friendly AI Interface (Supports Ollama, OpenAI API, ...)",
            homepage="https://openwebui.com",
            language="Svelte",
            license_spdx="NOASSERTION",
            topics=["ollama", "webui", "chat-ui", "llm"],
            created_at="2023-10-06T22:55:26Z",
        ),
        _make_raw_repo(
            "ggerganov/llama.cpp",
            stars=76000,
            description="LLM inference in C/C++",
            homepage="",
            language="C++",
            license_spdx="MIT",
            topics=["llama-cpp", "gguf", "inference", "llm"],
            created_at="2023-03-10T18:58:00Z",
        ),
        _make_raw_repo(
            "n8n-io/n8n",
            stars=74000,
            description="Fair-code workflow automation platform with native AI capabilities.",
            homepage="https://n8n.io",
            language="TypeScript",
            license_spdx="NOASSERTION",
            topics=["workflow", "automation", "ai-agents", "mcp"],
            created_at="2019-06-22T12:00:00Z",
        ),
        _make_raw_repo(
            "deepseek-ai/DeepSeek-R1",
            stars=85000,
            description="DeepSeek-R1 open reasoning model",
            homepage="https://deepseek.com",
            language=None,  # Model repo without code language must still pass!
            license_spdx="MIT",
            topics=["deepseek", "llm", "reasoning"],
            created_at="2025-01-20T09:00:00Z",
        ),
        _make_raw_repo(
            "vllm-project/vllm",
            stars=44000,
            description="A high-throughput and memory-efficient inference and serving engine for LLMs",
            homepage="https://docs.vllm.ai",
            language="Python",
            license_spdx="Apache-2.0",
            topics=["vllm", "inference", "llm-serving"],
            created_at="2023-02-09T11:23:20Z",
        ),
        _make_raw_repo(
            "openai/whisper",
            stars=79000,
            description="Robust Speech Recognition via Large-Scale Weak Supervision",
            homepage="",
            language="Python",
            license_spdx="MIT",
            topics=["whisper", "speech-to-text", "audio"],
            created_at="2022-09-16T20:00:00Z",
        ),
        _make_raw_repo(
            "Aider-AI/aider",
            stars=31000,
            description="aider is AI pair programming in your terminal",
            homepage="aider.chat",
            language="Python",
            license_spdx="Apache-2.0",
            topics=["coding-assistant", "cli", "llm"],
            created_at="2023-05-05T10:00:00Z",
        ),
        _make_raw_repo(
            "cline/cline",
            stars=38000,
            description="Autonomous coding agent right in your IDE",
            homepage="https://cline.bot",
            language="TypeScript",
            license_spdx="Apache-2.0",
            topics=["coding-agent", "vscode", "mcp"],
            created_at="2024-07-08T10:00:00Z",
        ),
        _make_raw_repo(
            "Mintplex-Labs/anything-llm",
            stars=39000,
            description="The all-in-one Desktop & Docker AI application with built-in RAG and AI agents",
            homepage="https://anythingllm.com",
            language="JavaScript",
            license_spdx="MIT",
            topics=["rag", "knowledge-base", "desktop-app", "ollama"],
            created_at="2023-06-05T10:00:00Z",
        ),
        _make_raw_repo(
            "infiniflow/ragflow",
            stars=45000,
            description="RAGFlow is an open-source RAG engine based on deep document understanding.",
            homepage="https://ragflow.io",
            language="Python",
            license_spdx="Apache-2.0",
            topics=["rag", "knowledge-base", "llm"],
            created_at="2023-12-12T08:00:00Z",
        ),
        _make_raw_repo(
            "ultralytics/ultralytics",
            stars=40000,
            description="Ultralytics YOLO for object detection, segmentation, and computer vision.",
            homepage="https://ultralytics.com",
            language="Python",
            license_spdx="AGPL-3.0",
            topics=["computer-vision", "yolo", "object-detection"],
            created_at="2022-09-11T10:00:00Z",
        ),
        _make_raw_repo(
            "huggingface/lerobot",
            stars=14000,
            description="Making AI for Robotics more accessible with end-to-end learning",
            homepage="",
            language="Python",
            license_spdx="Apache-2.0",
            topics=["robotics", "embodied-ai", "pytorch"],
            created_at="2024-05-01T10:00:00Z",
        ),
        # Brand new surging non-curated repo (to test classifier + Polish fallback + velocity)
        _make_raw_repo(
            "nova-labs/mcp-browser-pilot",
            stars=6500,
            description="Open-source MCP server and browser automation agent for everyday web tasks.",
            homepage="https://mcp-pilot.dev",
            language="TypeScript",
            license_spdx="MIT",
            topics=["mcp", "mcp-server", "ai-agents", "browser-automation"],
            created_at="2026-12-05T00:00:00Z",
            pushed_at="2026-12-28T18:00:00Z",
        ),
        # Another non-curated repo in coding-devtools
        _make_raw_repo(
            "acme-ai/term-coder",
            stars=4200,
            description="Fast local AI coding assistant in your terminal powered by Ollama.",
            homepage="",
            language="Rust",
            license_spdx="MIT",
            topics=["coding-assistant", "cli", "ollama"],
            created_at="2026-11-15T00:00:00Z",
            pushed_at="2026-12-28T10:00:00Z",
        ),
        # Noise / spam repos that MUST be excluded
        _make_raw_repo(
            "f/awesome-chatgpt-prompts",
            stars=120000,
            description="A curated list of ChatGPT prompts",
            language="HTML",
            topics=["chatgpt", "awesome", "prompts"],
        ),
        _make_raw_repo(
            "curated/awesome-ai-tools",
            stars=25000,
            description="A curated list of awesome AI tools and websites",
            language=None,
            topics=["ai", "awesome-list"],
        ),
        _make_raw_repo(
            "scholar/papers-llm-2026",
            stars=18000,
            description="Collection of papers on Large Language Models",
            language="Markdown",
            topics=["llm", "papers"],
        ),
        _make_raw_repo(
            "freebies/free-openai-api",
            stars=15000,
            description="Free OpenAI API keys and mirrors",
            language="Python",
            topics=["openai", "chatgpt"],
        ),
        _make_raw_repo(
            "someone/reading-list-genai",
            stars=9000,
            description="Reading list for generative AI",
            language=None,
            topics=["generative-ai"],
        ),
        _make_raw_repo(
            "archived-org/old-agent",
            stars=30000,
            description="Old archived AI agent",
            archived=True,
            topics=["ai-agents"],
        ),
        _make_raw_repo(
            "forker/ollama-copy",
            stars=500,
            description="My fork of ollama local LLM runner",
            fork=True,
            topics=["ollama", "llm"],
        ),
        _make_raw_repo(
            "empty-org/empty-ai",
            stars=5,
            description="",
            size=0,
            topics=["ai"],
        ),
        _make_raw_repo(
            "generic/web-calendar",
            stars=40000,
            description="A lightweight calendar widget for browsers",
            language="JavaScript",
            topics=["calendar", "widget"],
        ),
    ]
    return repos


class TestCanonicalCategoriesAndClassifier:
    def test_exact_eight_canonical_categories(self) -> None:
        assert len(CATEGORIES) == 8
        assert CATEGORY_SLUGS == (
            "agents-automation",
            "chat-assistants",
            "coding-devtools",
            "models-local-llm",
            "image-video-audio",
            "rag-productivity",
            "frameworks-mlops",
            "multimodal-vision",
        )
        for slug, ov in CURATED_OVERRIDES.items():
            assert ov["category"] in CATEGORY_SLUGS, f"Invalid curated category for {slug}"
            for sec in ov.get("secondary", []):
                assert sec in CATEGORY_SLUGS and sec != ov["category"]

    def test_iconic_repos_classified_accurately(self) -> None:
        expected = {
            "ollama/ollama": ("models-local-llm", True, True),
            "open-webui/open-webui": ("chat-assistants", True, True),
            "n8n-io/n8n": ("agents-automation", True, False),
            "langgenius/dify": ("agents-automation", True, False),
            "langchain-ai/langchain": ("agents-automation", False, False),
            "Aider-AI/aider": ("coding-devtools", True, False),
            "cline/cline": ("coding-devtools", True, False),
            "comfyanonymous/ComfyUI": ("image-video-audio", True, True),
            "AUTOMATIC1111/stable-diffusion-webui": ("image-video-audio", True, True),
            "openai/whisper": ("image-video-audio", True, True),
            "Mintplex-Labs/anything-llm": ("rag-productivity", True, False),
            "tensorflow/tensorflow": ("frameworks-mlops", False, False),
            "pytorch/pytorch": ("frameworks-mlops", False, False),
            "huggingface/transformers": ("frameworks-mlops", False, True),
            "deepseek-ai/DeepSeek-R1": ("models-local-llm", False, True),
            "vllm-project/vllm": ("models-local-llm", False, True),
            "ggerganov/llama.cpp": ("models-local-llm", False, True),
            "ultralytics/ultralytics": ("multimodal-vision", False, True),
        }
        for full_name, (cat, everyday, model_rel) in expected.items():
            res = classify_repo(full_name, full_name.split("/")[1], "", [])
            assert res.category == cat, f"{full_name} expected {cat}, got {res.category}"
            assert res.everyday_useful is everyday, f"{full_name} everyday mismatch"
            assert res.is_model_related is model_rel, f"{full_name} model_related mismatch"

    def test_deterministic_non_curated_classification(self) -> None:
        r1 = classify_repo(
            "demo/voice-clone-studio",
            "voice-clone-studio",
            "Local text-to-speech and voice cloning desktop app",
            ["tts", "voice-cloning", "audio"],
        )
        r2 = classify_repo(
            "demo/voice-clone-studio",
            "voice-clone-studio",
            "Local text-to-speech and voice cloning desktop app",
            ["tts", "voice-cloning", "audio"],
        )
        assert r1 == r2
        assert r1.category == "image-video-audio"
        assert r1.everyday_useful is True
        assert r1.is_model_related is True

        rag = classify_repo(
            "demo/doc-vault",
            "doc-vault",
            "Retrieval-augmented generation knowledge base to chat with your PDFs",
            ["rag", "knowledge-base", "vector-search"],
        )
        assert rag.category == "rag-productivity"
        assert rag.everyday_useful is True

        kernel = classify_repo(
            "demo/fast-cuda-ops",
            "fast-cuda-ops",
            "High-throughput CUDA kernel compiler for distributed training and MLOps",
            ["cuda", "deep-learning", "mlops"],
        )
        assert kernel.category == "frameworks-mlops"
        assert kernel.everyday_useful is False


class TestQualityFiltering:
    def test_excludes_spam_lists_forks_archived_and_passes_real_repos(self) -> None:
        raw = _build_rich_fixture_repos()
        kept = filter_repositories(raw, min_stars=10)
        kept_names = {r["full_name"] for r in kept}

        # Every iconic genuine project must pass cleanly
        for must_keep in (
            "tensorflow/tensorflow",
            "pytorch/pytorch",
            "huggingface/transformers",
            "ollama/ollama",
            "AUTOMATIC1111/stable-diffusion-webui",
            "comfyanonymous/ComfyUI",
            "langchain-ai/langchain",
            "langgenius/dify",
            "open-webui/open-webui",
            "ggerganov/llama.cpp",
            "n8n-io/n8n",
            "deepseek-ai/DeepSeek-R1",
            "vllm-project/vllm",
            "openai/whisper",
            "nova-labs/mcp-browser-pilot",
            "acme-ai/term-coder",
        ):
            assert must_keep in kept_names, f"{must_keep} was unexpectedly filtered out"

        # All spam/awesome/paper/free/archived/casual-fork/empty/non-AI repos must be excluded
        for must_drop in (
            "f/awesome-chatgpt-prompts",
            "curated/awesome-ai-tools",
            "scholar/papers-llm-2026",
            "freebies/free-openai-api",
            "someone/reading-list-genai",
            "archived-org/old-agent",
            "forker/ollama-copy",
            "empty-org/empty-ai",
            "generic/web-calendar",
        ):
            assert must_drop not in kept_names, f"{must_drop} should have been excluded"

    def test_deduplication_keeps_higher_stars(self) -> None:
        r_low = _make_raw_repo("ollama/ollama", stars=100000)
        r_high = _make_raw_repo("Ollama/Ollama", stars=135000)
        kept = filter_repositories([r_low, r_high], min_stars=10)
        assert len(kept) == 1
        assert kept[0]["stargazers_count"] == 135000

    def test_toolkit_description_not_falsely_blocked(self) -> None:
        repo = _make_raw_repo(
            "acme/mcp-tools-kit",
            stars=1500,
            description="A collection of tools for MCP agents and workflow automation",
            topics=["mcp", "ai-agents"],
        )
        assert is_quality_ai_repo(repo, min_stars=50) is True


class TestPolishGlossaryAndTranslator:
    def test_glossary_has_100_plus_natural_polish_entries(self) -> None:
        glossary = load_pl_glossary()
        assert len(glossary) >= 100
        for key in (
            "ollama/ollama",
            "open-webui/open-webui",
            "n8n-io/n8n",
            "langgenius/dify",
            "comfyanonymous/comfyui",
            "deepseek-ai/deepseek-r1",
            "openai/whisper",
            "tensorflow/tensorflow",
        ):
            assert key in glossary
            assert len(glossary[key]) >= 25

    def test_fallback_translation_is_clean_polish_lead(self) -> None:
        pl = translate_description(
            "nova-labs/mcp-browser-pilot",
            "🚀 Open-source MCP server and browser automation agent.",
            "agents-automation",
            topics=["mcp", "browser-automation"],
            glossary={},
        )
        assert pl.startswith("Serwer i integracja MCP:")
        assert "🚀" not in pl

        empty_pl = translate_description(
            "nova-labs/mystery-ai",
            "",
            "rag-productivity",
            glossary={},
        )
        assert "RAG" in empty_pl
        assert empty_pl.endswith(".")


class TestHuggingFaceClient:
    def test_parse_hf_model_contract(self) -> None:
        raw = {
            "id": "deepseek-ai/DeepSeek-R1",
            "pipeline_tag": "text-generation",
            "likes": 12450,
            "downloads": 3500000,
            "trendingScore": 98.456,
            "tags": [
                "transformers",
                "safetensors",
                "deepseek_v3",
                "region:us",
                "arxiv:2501.12948",
                "endpoints_compatible",
                "conversational",
            ],
        }
        parsed = parse_hf_model(raw)
        assert parsed is not None
        assert set(parsed.keys()) == REQUIRED_HF_MODEL_KEYS
        assert parsed["author"] == "deepseek-ai"
        assert parsed["name"] == "DeepSeek-R1"
        assert parsed["url"] == "https://huggingface.co/deepseek-ai/DeepSeek-R1"
        assert parsed["trending_score"] == 98.46
        assert "region:us" not in parsed["tags"]
        assert "arxiv:2501.12948" not in parsed["tags"]
        assert "transformers" in parsed["tags"]

    def test_fetch_hf_graceful_fallback_on_network_error(self) -> None:
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            result = fetch_trending_hf_models(limit=10, timeout=1.0)
        assert result == []

    def test_fetch_hf_success_mocked(self) -> None:
        mock_payload = json.dumps(
            [
                {
                    "id": "Qwen/Qwen3-32B",
                    "pipeline_tag": "text-generation",
                    "likes": 4200,
                    "downloads": 890000,
                    "trendingScore": 77.5,
                    "tags": ["transformers", "qwen3"],
                }
            ]
        ).encode("utf-8")
        mock_resp = MagicMock()
        mock_resp.__enter__.return_value.read.return_value = mock_payload
        with patch("urllib.request.urlopen", return_value=mock_resp):
            models = fetch_trending_hf_models(limit=5, timeout=1.0)
        assert len(models) == 1
        assert models[0]["id"] == "Qwen/Qwen3-32B"


class TestGitHubClientAndQueries:
    def test_search_queries_respect_github_boolean_limit(self) -> None:
        queries = build_search_queries(date(2026, 12, 29))
        assert len(queries) >= 12
        for spec in queries:
            q = str(spec["q"])
            op_count = q.count(" OR ") + q.count(" AND ") + q.count(" NOT ")
            assert op_count <= 4, f"Too many boolean operators ({op_count}) in: {q}"

    def test_token_resolution_priority(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("GITHUB_TOKEN", "env-gh-token")
        monkeypatch.setenv("GH_TOKEN", "env-alt-token")
        assert resolve_github_token("explicit-token") == "explicit-token"
        assert resolve_github_token(None) == "env-gh-token"

        monkeypatch.delenv("GITHUB_TOKEN")
        assert resolve_github_token(None) == "env-alt-token"

        monkeypatch.delenv("GH_TOKEN")
        fake_proc = MagicMock(returncode=0, stdout="cli-gh-token\n")
        with patch("subprocess.run", return_value=fake_proc):
            assert resolve_github_token(None) == "cli-gh-token"

        with patch("subprocess.run", side_effect=FileNotFoundError):
            assert resolve_github_token(None) is None

    def test_rate_limit_header_retry_then_succeed(self) -> None:
        client = GitHubClient(token="tok", search_delay=0.0, core_delay=0.0, max_wait_seconds=10.0)
        err_headers = {"Retry-After": "1", "X-RateLimit-Remaining": "0"}
        http_429 = urllib.error.HTTPError(
            url="https://api.github.com/search/repositories",
            code=429,
            msg="Too Many Requests",
            hdrs=err_headers,  # type: ignore[arg-type]
            fp=io.BytesIO(b"{}"),
        )
        ok_resp = MagicMock()
        ok_resp.headers = {"X-RateLimit-Remaining": "29"}
        ok_resp.read.return_value = json.dumps({"items": [{"full_name": "ollama/ollama"}]}).encode(
            "utf-8"
        )
        ok_cm = MagicMock()
        ok_cm.__enter__.return_value = ok_resp

        with (
            patch("urllib.request.urlopen", side_effect=[http_429, ok_cm]),
            patch("time.sleep") as mock_sleep,
        ):
            items = client.search_repositories("topic:llm")

        assert len(items) == 1
        assert items[0]["full_name"] == "ollama/ollama"
        assert client.search_remaining == 29
        mock_sleep.assert_called_once()

    def test_rate_limit_exceeds_max_wait_raises_cleanly(self) -> None:
        client = GitHubClient(token="tok", search_delay=0.0, max_wait_seconds=5.0)
        err_headers = {"Retry-After": "3600", "X-RateLimit-Remaining": "0"}
        http_403 = urllib.error.HTTPError(
            url="https://api.github.com/search/repositories",
            code=403,
            msg="Forbidden",
            hdrs=err_headers,  # type: ignore[arg-type]
            fp=io.BytesIO(b"{}"),
        )
        with patch("urllib.request.urlopen", side_effect=http_403):
            with pytest.raises(RateLimitError):
                client.search_repositories("topic:llm")


class TestSnapshotDeltasRelatedAndFullPipeline:
    def test_day1_day2_day8_progression_and_schema_compliance(self, tmp_path: Path) -> None:
        data_dir = tmp_path / "data"
        fixture_day1 = tmp_path / "fixture_day1.json"
        hf_mock = [
            {
                "id": "deepseek-ai/DeepSeek-R1",
                "pipeline_tag": "text-generation",
                "likes": 15000,
                "downloads": 4000000,
                "trendingScore": 99.1,
                "tags": ["transformers", "safetensors"],
            }
        ]
        repos_day1 = _build_rich_fixture_repos()
        fixture_day1.write_text(
            json.dumps({"date": "2026-12-20", "repos": repos_day1, "hf_models": hf_mock}),
            encoding="utf-8",
        )

        # --- DAY 1: Velocity-based rising score, no prior snapshots ---
        res_day1 = run_collection(data_dir=data_dir, dry_run_fixture=fixture_day1)

        assert set(res_day1.keys()) == REQUIRED_TOP_LEVEL_KEYS
        assert set(res_day1["stats"].keys()) == REQUIRED_STATS_KEYS
        assert res_day1["date"] == "2026-12-20"
        assert res_day1["snapshot_count"] == 1
        assert res_day1["has_24h_delta"] is False
        assert res_day1["has_7d_delta"] is False
        assert res_day1["movers"]["new_entries"] == []
        assert len(res_day1["movers"]["biggest_gainers"]) > 0
        assert res_day1["history_dates"] == ["2026-12-20"]

        # Verify all 8 categories present with exact schema
        assert len(res_day1["categories"]) == 8
        for cat in res_day1["categories"]:
            assert set(cat.keys()) == REQUIRED_CATEGORY_KEYS
            assert cat["count"] >= 1

        # Verify every RepoEntry matches exact schema & related links resolve inside exported pool
        exported_names = {
            e["full_name"]
            for bucket in (
                res_day1["top_100"],
                res_day1["trending"],
                res_day1["everyday_ai"],
                res_day1["github_models"],
            )
            for e in bucket
        }
        for entry in res_day1["top_100"]:
            assert set(entry.keys()) == REQUIRED_REPO_ENTRY_KEYS
            assert entry["delta_1d"] is None
            assert entry["delta_7d"] is None
            assert entry["growth_pct_7d"] is None
            assert entry["growth_source"] == "velocity"
            assert entry["rising_score"] > 0
            assert 3 <= len(entry["related"]) <= 4
            assert entry["full_name"] not in entry["related"]
            for rel in entry["related"]:
                assert rel in exported_names

        # Check homepage normalization (aider.chat -> https://aider.chat)
        aider_entry = next(e for e in res_day1["top_100"] if e["full_name"] == "Aider-AI/aider")
        assert aider_entry["homepage"] == "https://aider.chat"

        # Check curated EN description overrides for DeepSeek-R1 (no slug fallback)
        r1_entry = next(e for e in res_day1["top_100"] if e["full_name"] == "deepseek-ai/DeepSeek-R1")
        assert "models local llm" not in r1_entry["description_en"].lower()
        assert "DeepSeek-R1" in r1_entry["description_en"]

        # Check files written cleanly on disk
        assert (data_dir / "latest.json").exists()
        assert (data_dir / "snapshots" / "2026-12-20.json").exists()
        assert (data_dir / "history.json").exists()

        # --- DAY 2: 24h delta exists, 7d delta still None, new entry detected ---
        repos_day2 = []
        for r in repos_day1:
            clone = json.loads(json.dumps(r))
            if clone["full_name"] == "ollama/ollama":
                clone["stargazers_count"] += 420
            elif clone["full_name"] == "nova-labs/mcp-browser-pilot":
                clone["stargazers_count"] += 950
            else:
                clone["stargazers_count"] += 25
            repos_day2.append(clone)
        # Add a brand-new repo entering Top 100 on Day 2
        repos_day2.append(
            _make_raw_repo(
                "spark-ai/local-voice-agent",
                stars=8000,
                description="Realtime local voice AI agent with Ollama and Whisper",
                topics=["voice-assistant", "ai-agents", "ollama", "whisper"],
                created_at="2026-12-18T00:00:00Z",
                pushed_at="2026-12-21T08:00:00Z",
            )
        )
        fixture_day2 = tmp_path / "fixture_day2.json"
        fixture_day2.write_text(
            json.dumps({"date": "2026-12-21", "repos": repos_day2, "hf_models": hf_mock}),
            encoding="utf-8",
        )

        res_day2 = run_collection(data_dir=data_dir, dry_run_fixture=fixture_day2)
        assert res_day2["snapshot_count"] == 2
        assert res_day2["has_24h_delta"] is True
        assert res_day2["has_7d_delta"] is False
        assert res_day2["history_dates"] == ["2026-12-20", "2026-12-21"]

        pilot_day2 = next(
            e for e in res_day2["top_100"] if e["full_name"] == "nova-labs/mcp-browser-pilot"
        )
        assert pilot_day2["delta_1d"] == 950
        assert pilot_day2["delta_7d"] is None
        assert pilot_day2["growth_pct_7d"] is None
        assert pilot_day2["growth_source"] == "snapshot_24h"
        assert res_day2["trending"][0]["full_name"] == "nova-labs/mcp-browser-pilot"
        assert res_day2["movers"]["biggest_gainers"][0]["full_name"] == "nova-labs/mcp-browser-pilot"

        new_entry_names = {e["full_name"] for e in res_day2["movers"]["new_entries"]}
        assert "spark-ai/local-voice-agent" in new_entry_names

        # --- DAY 8: Both 24h delta (vs Day 7) and 7d delta (vs Day 1) computed ---
        # Seed a Day 7 snapshot so Day 8 has both a 1-day baseline and a 7-day baseline.
        day7_snap = json.loads((data_dir / "snapshots" / "2026-12-21.json").read_text(encoding="utf-8"))
        for fn, meta in day7_snap.items():
            meta["stars"] += 100
        (data_dir / "snapshots" / "2026-12-26.json").write_text(
            json.dumps(day7_snap, indent=2),
            encoding="utf-8",
        )

        repos_day8 = []
        for r in repos_day2:
            clone = json.loads(json.dumps(r))
            if clone["full_name"] == "ollama/ollama":
                # Day 1 = 135000, Day 2 = 135420, Day 7 = 135520 -> Day 8 = 136350
                clone["stargazers_count"] = 136350
            elif clone["full_name"] == "nova-labs/mcp-browser-pilot":
                # Day 1 = 6500, Day 2 = 7450, Day 7 = 7550 -> Day 8 = 9100
                clone["stargazers_count"] = 9100
            else:
                clone["stargazers_count"] += 300
            repos_day8.append(clone)
        fixture_day8 = tmp_path / "fixture_day8.json"
        fixture_day8.write_text(
            json.dumps({"date": "2026-12-27", "repos": repos_day8, "hf_models": hf_mock}),
            encoding="utf-8",
        )

        res_day8 = run_collection(data_dir=data_dir, dry_run_fixture=fixture_day8)
        assert res_day8["snapshot_count"] == 4  # Dec 20, 21, 26, 27
        assert res_day8["has_24h_delta"] is True
        assert res_day8["has_7d_delta"] is True

        ollama_day8 = next(e for e in res_day8["top_100"] if e["full_name"] == "ollama/ollama")
        assert ollama_day8["delta_1d"] == 136350 - 135520
        assert ollama_day8["delta_7d"] == 136350 - 135000
        assert ollama_day8["growth_pct_7d"] == round(((136350 - 135000) / 135000) * 100.0, 2)
        assert ollama_day8["growth_source"] == "snapshot_24h"

        pilot_day8 = next(
            e for e in res_day8["top_100"] if e["full_name"] == "nova-labs/mcp-browser-pilot"
        )
        assert pilot_day8["delta_1d"] == 9100 - 7550
        assert pilot_day8["delta_7d"] == 9100 - 6500
        assert pilot_day8["growth_pct_7d"] == 40.0

        # Verify history.json tracks timeline cleanly
        history = json.loads((data_dir / "history.json").read_text(encoding="utf-8"))
        assert history["dates"] == ["2026-12-20", "2026-12-21", "2026-12-27"]
        assert history["repos"]["ollama/ollama"]["2026-12-20"] == 135000
        assert history["repos"]["ollama/ollama"]["2026-12-27"] == 136350

    def test_rising_score_prefers_surging_new_repo_over_ancient_stale_repo_on_day1(self) -> None:
        surging, src1 = compute_rising_score(
            stars=6000,
            age_days=30,
            pushed_days_ago=1,
            stars_per_day=200.0,
            delta_1d=None,
            delta_7d=None,
        )
        stale, src2 = compute_rising_score(
            stars=50000,
            age_days=1200,
            pushed_days_ago=400,
            stars_per_day=41.67,
            delta_1d=None,
            delta_7d=None,
        )
        assert src1 == "velocity"
        assert src2 == "velocity"
        assert surging > stale

    def test_related_repos_prefers_same_category_and_topic_overlap(self) -> None:
        entries = [
            {
                "full_name": "a/rag-one",
                "owner": "a",
                "category": "rag-productivity",
                "secondary_categories": ["chat-assistants"],
                "topics": ["rag", "vector-database", "pdf"],
                "everyday_useful": True,
                "is_model_related": False,
                "language": "Python",
                "stars": 15000,
            },
            {
                "full_name": "b/rag-two",
                "owner": "b",
                "category": "rag-productivity",
                "secondary_categories": ["chat-assistants"],
                "topics": ["rag", "vector-database", "knowledge-base"],
                "everyday_useful": True,
                "is_model_related": False,
                "language": "Python",
                "stars": 12000,
            },
            {
                "full_name": "c/vision-bot",
                "owner": "c",
                "category": "multimodal-vision",
                "secondary_categories": [],
                "topics": ["robotics", "yolo"],
                "everyday_useful": False,
                "is_model_related": True,
                "language": "C++",
                "stars": 50000,
            },
            {
                "full_name": "d/rag-three",
                "owner": "d",
                "category": "rag-productivity",
                "secondary_categories": [],
                "topics": ["rag", "pdf"],
                "everyday_useful": True,
                "is_model_related": False,
                "language": "Python",
                "stars": 8000,
            },
            {
                "full_name": "e/chat-app",
                "owner": "e",
                "category": "chat-assistants",
                "secondary_categories": ["rag-productivity"],
                "topics": ["chat-ui", "rag"],
                "everyday_useful": True,
                "is_model_related": False,
                "language": "TypeScript",
                "stars": 20000,
            },
        ]
        related = compute_related_repos(entries, limit=3)
        assert related["a/rag-one"][0] == "b/rag-two"
        assert "c/vision-bot" not in related["a/rag-one"]
        assert "a/rag-one" not in related["a/rag-one"]

    def test_bare_list_fixture_and_snapshot_7d_fallback(self, tmp_path: Path) -> None:
        data_dir = tmp_path / "data"
        snapshots_dir = data_dir / "snapshots"
        snapshots_dir.mkdir(parents=True, exist_ok=True)

        # Day 1 (7 days before today): contains ollama/ollama
        (snapshots_dir / "2026-12-20.json").write_text(
            json.dumps({"ollama/ollama": {"stars": 130000, "forks": 9000, "rank": 1}}),
            encoding="utf-8",
        )
        # Day 7 (1 day before today): missing ollama/ollama, contains another repo
        (snapshots_dir / "2026-12-26.json").write_text(
            json.dumps({"n8n-io/n8n": {"stars": 73500, "forks": 18000, "rank": 1}}),
            encoding="utf-8",
        )

        # Bare JSON list fixture (not wrapped in {"repos": ...})
        fixture_list = tmp_path / "bare_list.json"
        fixture_list.write_text(
            json.dumps(
                [
                    _make_raw_repo("ollama/ollama", stars=135200, topics=["ollama", "llm"]),
                    _make_raw_repo("n8n-io/n8n", stars=74000, topics=["workflow", "ai-agents"]),
                ]
            ),
            encoding="utf-8",
        )

        res = run_collection(
            data_dir=data_dir,
            dry_run_fixture=fixture_list,
            today=date(2026, 12, 27),
        )
        assert res["has_24h_delta"] is True
        assert res["has_7d_delta"] is True

        ollama = next(e for e in res["top_100"] if e["full_name"] == "ollama/ollama")
        assert ollama["delta_1d"] is None
        assert ollama["delta_7d"] == 5200
        assert ollama["growth_pct_7d"] == 4.0
        assert ollama["growth_source"] == "snapshot_7d"

        n8n = next(e for e in res["top_100"] if e["full_name"] == "n8n-io/n8n")
        assert n8n["delta_1d"] == 500
        assert n8n["delta_7d"] is None
        assert n8n["growth_source"] == "snapshot_24h"

    def test_history_prunes_beyond_30_days(self, tmp_path: Path) -> None:
        data_dir = tmp_path / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        # Seed 35 old dates in history.json
        old_dates = [f"2026-11-{d:02d}" for d in range(1, 31)] + [
            f"2026-12-{d:02d}" for d in range(1, 6)
        ]
        (data_dir / "history.json").write_text(
            json.dumps(
                {
                    "updated_at": "2026-12-05T00:00:00Z",
                    "dates": old_dates,
                    "repos": {"ollama/ollama": {d: 100000 for d in old_dates}},
                }
            ),
            encoding="utf-8",
        )
        fixture = tmp_path / "repos.json"
        fixture.write_text(
            json.dumps([_make_raw_repo("ollama/ollama", stars=135000, topics=["ollama", "llm"])]),
            encoding="utf-8",
        )

        res = run_collection(
            data_dir=data_dir,
            dry_run_fixture=fixture,
            today=date(2026, 12, 29),
        )
        assert len(res["history_dates"]) == 30
        assert res["history_dates"][-1] == "2026-12-29"
        assert "2026-11-01" not in res["history_dates"]

        history = json.loads((data_dir / "history.json").read_text(encoding="utf-8"))
        assert len(history["dates"]) == 30
        assert len(history["repos"]["ollama/ollama"]) == 30

