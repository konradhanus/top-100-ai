"""Canonical 8 AI categories, deterministic classifier, flags, and related-repo linker."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any

CATEGORIES: tuple[dict[str, str], ...] = (
    {
        "slug": "agents-automation",
        "icon": "🤖",
        "name_en": "AI Agents & Automation",
        "name_pl": "Agenci AI i Automatyzacja",
        "desc_en": (
            "Autonomous agents, multi-agent orchestration, MCP servers, "
            "and AI-powered workflow automation."
        ),
        "desc_pl": (
            "Autonomiczni agenci, orkiestracja wieloagentowa, serwery MCP "
            "i automatyzacja przepływów pracy z AI."
        ),
    },
    {
        "slug": "chat-assistants",
        "icon": "💬",
        "name_en": "Chatbots, UI & Everyday Assistants",
        "name_pl": "Chatboty, Interfejsy i Asystenci",
        "desc_en": (
            "Ready-to-use chat interfaces, desktop/web AI clients, "
            "personal assistants, and interactive AI frontends."
        ),
        "desc_pl": (
            "Gotowe interfejsy czatu, desktopowe i webowe klienty AI, "
            "osobiści asystenci oraz panele do pracy z modelami."
        ),
    },
    {
        "slug": "coding-devtools",
        "icon": "💻",
        "name_en": "Coding & Developer Tools",
        "name_pl": "Programowanie i Narzędzia Dev",
        "desc_en": (
            "AI coding assistants, terminal agents, IDE integrations, "
            "LLM gateways, evals, and developer SDKs."
        ),
        "desc_pl": (
            "Asystenci programowania AI, agenci terminalowi, wtyczki IDE, "
            "bramki LLM, ewaluacja i narzędzia dla developerów."
        ),
    },
    {
        "slug": "models-local-llm",
        "icon": "🧠",
        "name_en": "Open Models & Local LLM Runners",
        "name_pl": "Otwarte Modele i Lokalne LLM",
        "desc_en": (
            "Open-weight foundation models, high-speed inference servers, "
            "and local LLM runners for consumer hardware."
        ),
        "desc_pl": (
            "Otwarte modele bazowe, wydajne silniki inferencji "
            "oraz narzędzia do uruchamiania LLM lokalnie na własnym sprzęcie."
        ),
    },
    {
        "slug": "image-video-audio",
        "icon": "🎨",
        "name_en": "Image, Video & Audio AI",
        "name_pl": "AI do Obrazu, Wideo i Dźwięku",
        "desc_en": (
            "Diffusion studios, image/video generation, speech-to-text, "
            "text-to-speech, voice cloning, and media editing."
        ),
        "desc_pl": (
            "Studia dyfuzyjne, generowanie obrazów i wideo, transkrypcja mowy, "
            "synteza głosu oraz obróbka multimediów z AI."
        ),
    },
    {
        "slug": "rag-productivity",
        "icon": "📚",
        "name_en": "RAG, Knowledge & Productivity",
        "name_pl": "RAG, Wiedza i Produktywność",
        "desc_en": (
            "Document Q&A, vector databases, AI memory layers, web scrapers "
            "for LLMs, and personal knowledge tools."
        ),
        "desc_pl": (
            "Praca z dokumentami (RAG), bazy wektorowe, pamięć dla AI, "
            "ekstrakcja danych z sieci i bazy wiedzy."
        ),
    },
    {
        "slug": "frameworks-mlops",
        "icon": "⚙️",
        "name_en": "Frameworks, Fine-Tuning & MLOps",
        "name_pl": "Frameworki, Trenowanie i MLOps",
        "desc_en": (
            "Deep learning frameworks, fine-tuning suites, distributed training, "
            "experiment tracking, and model optimization."
        ),
        "desc_pl": (
            "Frameworki deep learning, narzędzia do douczania (fine-tuning), "
            "trening rozproszony, MLOps i optymalizacja modeli."
        ),
    },
    {
        "slug": "multimodal-vision",
        "icon": "🔬",
        "name_en": "Multimodal, Vision & Robotics",
        "name_pl": "Multimodalność, Wizja i Robotyka",
        "desc_en": (
            "Computer vision, OCR, object detection, vision-language models, "
            "3D simulation, and embodied robotics AI."
        ),
        "desc_pl": (
            "Wizja komputerowa, OCR, detekcja obiektów, modele wizyjno-językowe, "
            "symulacja 3D i robotyka wspierana przez AI."
        ),
    },
)

CATEGORY_SLUGS: tuple[str, ...] = tuple(c["slug"] for c in CATEGORIES)
CATEGORY_BY_SLUG: dict[str, dict[str, str]] = {c["slug"]: c for c in CATEGORIES}

# Curated crisp English descriptions for iconic repos whose GitHub description is
# empty or primarily non-English. Keyed by lowercase "owner/repo".
CURATED_EN_DESCRIPTIONS: dict[str, str] = {
    "deepseek-ai/deepseek-r1": (
        "DeepSeek-R1 open-weight reasoning model delivering frontier performance "
        "across math, code, and complex logic."
    ),
    "deepseek-ai/deepseek-v3": (
        "DeepSeek-V3 open-weight Mixture-of-Experts foundation model balancing "
        "frontier quality with low inference cost."
    ),
    "ccch1mneyyy/dsh-go": (
        "Mobile AI agent companion for running DeepSeek Harness, Claude Code, and Codex "
        "locally on your phone or remotely controlling your desktop."
    ),
    "harry0703/moneyprinterturbo": (
        "Generate HD short videos from a single topic or keyword using LLMs "
        "and an automated AI video workflow."
    ),
    "zhulinsen/daily_stock_analysis": (
        "LLM-powered multi-market stock analysis system with multi-source market data, "
        "real-time news, decision dashboard, and automated alerts."
    ),
    "sansan0/trendradar": (
        "AI-driven public opinion and trend monitor with multi-platform aggregation, "
        "RSS, web search, MCP integration, and smart alerts."
    ),
    "lemomo-ai/lemo-opuscar": (
        "A toolbox of 99 ready-to-use film styles written in code for Claude Code "
        "to generate cinematic demos without a video model."
    ),
    "pdfmathtranslate/pdfmathtranslate": (
        "AI-powered scientific PDF translator preserving formulas, layouts, and formatting "
        "across Ollama, OpenAI, DeepL, and Zotero."
    ),
}


@dataclass(frozen=True)
class ClassificationResult:
    category: str
    secondary_categories: list[str]
    everyday_useful: bool
    is_model_related: bool


# Curated overrides guarantee exact classification & practical flags for iconic AI repos.
# Keyed by lowercase "owner/repo".
CURATED_OVERRIDES: dict[str, dict[str, Any]] = {
    # --- Agents & Automation ---
    "n8n-io/n8n": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "langgenius/dify": {
        "category": "agents-automation",
        "secondary": ["rag-productivity", "chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "langchain-ai/langchain": {
        "category": "agents-automation",
        "secondary": ["frameworks-mlops", "rag-productivity"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "langchain-ai/langgraph": {
        "category": "agents-automation",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "significant-gravitas/autogpt": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "foundationagents/metagpt": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "geekan/metagpt": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "crewaiinc/crewai": {
        "category": "agents-automation",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "microsoft/autogen": {
        "category": "agents-automation",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "browser-use/browser-use": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "flowiseai/flowise": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "langflow-ai/langflow": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "agno-agi/agno": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "pydantic/pydantic-ai": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "modelcontextprotocol/servers": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "openai/openai-agents-python": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "google/adk-python": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "mastra-ai/mastra": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "activepieces/activepieces": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "composiohq/composio": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "open-interpreter/open-interpreter": {
        "category": "agents-automation",
        "secondary": ["coding-devtools", "chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "e2b-dev/e2b": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "livekit/agents": {
        "category": "agents-automation",
        "secondary": ["image-video-audio"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "pipecat-ai/pipecat": {
        "category": "agents-automation",
        "secondary": ["image-video-audio", "multimodal-vision"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "copilotkit/copilotkit": {
        "category": "agents-automation",
        "secondary": ["chat-assistants", "coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "browserbase/stagehand": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    # --- Chatbots, UI & Everyday Assistants ---
    "open-webui/open-webui": {
        "category": "chat-assistants",
        "secondary": ["models-local-llm", "rag-productivity"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "lobehub/lobe-chat": {
        "category": "chat-assistants",
        "secondary": ["agents-automation", "rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "chatgptnextweb/nextchat": {
        "category": "chat-assistants",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "danny-avila/librechat": {
        "category": "chat-assistants",
        "secondary": ["agents-automation", "rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "librechat-ai/librechat": {
        "category": "chat-assistants",
        "secondary": ["agents-automation", "rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "zhayujie/cowagent": {
        "category": "chat-assistants",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "chatboxai/chatbox": {
        "category": "chat-assistants",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "cherryhq/cherry-studio": {
        "category": "chat-assistants",
        "secondary": ["models-local-llm", "rag-productivity"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "itzcrazykns/perplexica": {
        "category": "chat-assistants",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "sillytavern/sillytavern": {
        "category": "chat-assistants",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "mckaywrigley/chatbot-ui": {
        "category": "chat-assistants",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "gradio-app/gradio": {
        "category": "chat-assistants",
        "secondary": ["frameworks-mlops", "coding-devtools"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "streamlit/streamlit": {
        "category": "chat-assistants",
        "secondary": ["coding-devtools", "frameworks-mlops"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "chainlit/chainlit": {
        "category": "chat-assistants",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "khoj-ai/khoj": {
        "category": "chat-assistants",
        "secondary": ["rag-productivity", "agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "nanbingxyz/5ire": {
        "category": "chat-assistants",
        "secondary": ["rag-productivity", "agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "mediar-ai/screenpipe": {
        "category": "chat-assistants",
        "secondary": ["rag-productivity", "agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "leon-ai/leon": {
        "category": "chat-assistants",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    # --- Coding & Developer Tools ---
    "all-hands-ai/openhands": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "openhands/openhands": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "obra/superpowers": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "affaan-m/ecc": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "dietrichgebert/ponytail": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "farion1231/cc-switch": {
        "category": "coding-devtools",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "github/spec-kit": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "garrytan/gstack": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "pbakaus/impeccable": {
        "category": "coding-devtools",
        "secondary": ["image-video-audio"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "juliusbrussee/caveman": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "pingdotgg/t3code": {
        "category": "coding-devtools",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "cheaper-inference/omniroute": {
        "category": "coding-devtools",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "rtk-ai/rtk": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "code-yeongyu/oh-my-openagent": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "upstash/context7": {
        "category": "coding-devtools",
        "secondary": ["rag-productivity", "agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "chromedevtools/chrome-devtools-mcp": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "yetone/magpie": {
        "category": "coding-devtools",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "google/elephant-goldfish-model": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "ifixai-ai/ifixai": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "aaif-goose/goose": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "herdrdev/herdr": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "codewhale-hq/codewhale": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "aider-ai/aider": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "paul-gauthier/aider": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "cline/cline": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "roocodeinc/roo-code": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "continuedev/continue": {
        "category": "coding-devtools",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "anthropics/claude-code": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "openai/codex": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "google-gemini/gemini-cli": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "stackblitz/bolt.new": {
        "category": "coding-devtools",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "tabbyml/tabby": {
        "category": "coding-devtools",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "vercel/ai": {
        "category": "coding-devtools",
        "secondary": ["chat-assistants", "agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "berriai/litellm": {
        "category": "coding-devtools",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "langfuse/langfuse": {
        "category": "coding-devtools",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "promptfoo/promptfoo": {
        "category": "coding-devtools",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "instructor-ai/instructor": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "stanfordnlp/dspy": {
        "category": "coding-devtools",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "dottxt-ai/outlines": {
        "category": "coding-devtools",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "openai/openai-python": {
        "category": "coding-devtools",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "anthropics/anthropic-sdk-python": {
        "category": "coding-devtools",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "anomalyco/opencode": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "sst/opencode": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "plandex-ai/plandex": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "codium-ai/pr-agent": {
        "category": "coding-devtools",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "vanna-ai/vanna": {
        "category": "coding-devtools",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    # --- Open Models & Local LLM Runners ---
    "ollama/ollama": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "ggml-org/llama.cpp": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "ggerganov/llama.cpp": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "vllm-project/vllm": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "deepseek-ai/deepseek-r1": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "deepseek-ai/deepseek-v3": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "sgl-project/sglang": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "janhq/jan": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "menloresearch/jan": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "nomic-ai/gpt4all": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "oobabooga/text-generation-webui": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "oobabooga/textgen": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "lyogavin/airllm": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "alexsjones/llmfit": {
        "category": "models-local-llm",
        "secondary": ["coding-devtools"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "mozilla-ocho/llamafile": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "lostruins/koboldcpp": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "mlc-ai/mlc-llm": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "qwenlm/qwen2.5": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "qwenlm/qwen3": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "meta-llama/llama3": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "meta-llama/llama": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "mistralai/mistral-inference": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "google-deepmind/gemma": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "ml-explore/mlx-lm": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "nvidia/tensorrt-llm": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "huggingface/text-generation-inference": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "mudler/localai": {
        "category": "models-local-llm",
        "secondary": ["image-video-audio", "chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "lmstudio-ai/lms": {
        "category": "models-local-llm",
        "secondary": ["coding-devtools"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "exo-explore/exo": {
        "category": "models-local-llm",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    # --- Image, Video & Audio AI ---
    "automatic1111/stable-diffusion-webui": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "comfyanonymous/comfyui": {
        "category": "image-video-audio",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "comfy-org/comfyui": {
        "category": "image-video-audio",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "openai/whisper": {
        "category": "image-video-audio",
        "secondary": ["multimodal-vision"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "ggml-org/whisper.cpp": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "ggerganov/whisper.cpp": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "systran/faster-whisper": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "lllyasviel/fooocus": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "invoke-ai/invokeai": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "black-forest-labs/flux": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "huggingface/diffusers": {
        "category": "image-video-audio",
        "secondary": ["frameworks-mlops", "models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "wan-video/wan2.1": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "suno-ai/bark": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "coqui-ai/tts": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "rvc-boss/gpt-sovits": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "fishaudio/fish-speech": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "hexgrad/kokoro": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "2noise/chattts": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "facebookresearch/audiocraft": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "sanster/iopaint": {
        "category": "image-video-audio",
        "secondary": ["multimodal-vision"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "danielgatis/rembg": {
        "category": "image-video-audio",
        "secondary": ["multimodal-vision"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "upscayl/upscayl": {
        "category": "image-video-audio",
        "secondary": ["multimodal-vision"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "stability-ai/generative-models": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "lllyasviel/controlnet": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "bmaltais/kohya_ss": {
        "category": "image-video-audio",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "harry0703/moneyprinterturbo": {
        "category": "image-video-audio",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "debpalash/voicestudio": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "heygen-com/hyperframes": {
        "category": "image-video-audio",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "hacksider/deep-live-cam": {
        "category": "image-video-audio",
        "secondary": ["multimodal-vision"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "openmontageinc/openmontage": {
        "category": "image-video-audio",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "jamiepine/voicebox": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "corentinj/real-time-voice-cloning": {
        "category": "image-video-audio",
        "secondary": ["models-local-llm"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "lemomo-ai/lemo-opuscar": {
        "category": "image-video-audio",
        "secondary": ["coding-devtools"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "hypit-ai/hypit": {
        "category": "image-video-audio",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "vincentwei1021/video-shotcraft": {
        "category": "image-video-audio",
        "secondary": ["coding-devtools"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "deepfakes/faceswap": {
        "category": "image-video-audio",
        "secondary": ["multimodal-vision"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    # --- RAG, Knowledge & Productivity ---
    "mintplex-labs/anything-llm": {
        "category": "rag-productivity",
        "secondary": ["chat-assistants", "agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "infiniflow/ragflow": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "run-llama/llama_index": {
        "category": "rag-productivity",
        "secondary": ["agents-automation", "frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "chroma-core/chroma": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "qdrant/qdrant": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "milvus-io/milvus": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "weaviate/weaviate": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "pgvector/pgvector": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "mem0ai/mem0": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "getzep/graphiti": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "docling-project/docling": {
        "category": "rag-productivity",
        "secondary": ["multimodal-vision"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "vikparuchuri/marker": {
        "category": "rag-productivity",
        "secondary": ["multimodal-vision"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "datalab-to/marker": {
        "category": "rag-productivity",
        "secondary": ["multimodal-vision"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "pathwaycom/serviette": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "microsoft/markitdown": {
        "category": "rag-productivity",
        "secondary": ["coding-devtools"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "mendableai/firecrawl": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "firecrawl/firecrawl": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "graphify-labs/graphify": {
        "category": "rag-productivity",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "panniantong/agent-reach": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "thedotmack/claude-mem": {
        "category": "rag-productivity",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "tt-a1i/archify": {
        "category": "rag-productivity",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "d4vinci/scrapling": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "koala73/worldmonitor": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "headroomlabs-ai/headroom": {
        "category": "rag-productivity",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "openbq-org/openbb": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "sansan0/trendradar": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "mempalace/mempalace": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "meilisearch/meilisearch": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "zylon-ai/private-gpt": {
        "category": "rag-productivity",
        "secondary": ["models-local-llm", "chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "unclecode/crawl4ai": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "quivrhq/quivr": {
        "category": "rag-productivity",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "onyx-dot-app/onyx": {
        "category": "rag-productivity",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "cinnamon/kotaemon": {
        "category": "rag-productivity",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "microsoft/graphrag": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "hkuds/lightrag": {
        "category": "rag-productivity",
        "secondary": ["agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "deepset-ai/haystack": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops", "agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "netease-youdao/qanything": {
        "category": "rag-productivity",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "mindsdb/mindsdb": {
        "category": "rag-productivity",
        "secondary": ["frameworks-mlops", "agents-automation"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    # --- Frameworks, Fine-Tuning & MLOps ---
    "tensorflow/tensorflow": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "pytorch/pytorch": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "huggingface/transformers": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "keras-team/keras": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "scikit-learn/scikit-learn": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "unslothai/unsloth": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "hiyouga/llama-factory": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "hiyouga/llamafactory": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "axolotl-ai-cloud/axolotl": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "lightning-ai/pytorch-lightning": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "ray-project/ray": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "mlflow/mlflow": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "deepspeedai/deepspeed": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "microsoft/deepspeed": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "huggingface/peft": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "huggingface/trl": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "huggingface/accelerate": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "ml-explore/mlx": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "tinygrad/tinygrad": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "jax-ml/jax": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "onnx/onnx": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "microsoft/onnxruntime": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "triton-lang/triton": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "dmlc/xgboost": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "microsoft/lightgbm": {
        "category": "frameworks-mlops",
        "secondary": [],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "hpcaitech/colossalai": {
        "category": "frameworks-mlops",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    # --- Multimodal, Vision & Robotics ---
    "opencv/opencv": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "ultralytics/ultralytics": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops", "models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "facebookresearch/segment-anything": {
        "category": "multimodal-vision",
        "secondary": ["image-video-audio"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "facebookresearch/sam2": {
        "category": "multimodal-vision",
        "secondary": ["image-video-audio"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "huggingface/lerobot": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "genesis-embodied-ai/genesis": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "qwenlm/qwen2.5-vl": {
        "category": "multimodal-vision",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "openbmb/minicpm-v": {
        "category": "multimodal-vision",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "haotian-liu/llava": {
        "category": "multimodal-vision",
        "secondary": ["models-local-llm"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "paddlepaddle/paddleocr": {
        "category": "multimodal-vision",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "jaidedai/easyocr": {
        "category": "multimodal-vision",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "vikparuchuri/surya": {
        "category": "multimodal-vision",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "google-ai-edge/mediapipe": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "insightface/insightface": {
        "category": "multimodal-vision",
        "secondary": ["image-video-audio"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "idea-research/grounded-segment-anything": {
        "category": "multimodal-vision",
        "secondary": ["image-video-audio"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "open-mmlab/mmdetection": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "isl-org/open3d": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "ruvnet/ruview": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "tesseract-ocr/tesseract": {
        "category": "multimodal-vision",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "ultralytics/yolov5": {
        "category": "multimodal-vision",
        "secondary": ["frameworks-mlops"],
        "everyday_useful": False,
        "is_model_related": True,
    },
    "wrong-nebula/sculta": {
        "category": "multimodal-vision",
        "secondary": ["image-video-audio", "agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    # --- Additional Live Top Agents, Assistants & Local Runners ---
    "deepseek-ai/deepseek-harness": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "nousresearch/hermes-agent": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "stablyai/orca": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "tauricresearch/tradingagents": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "paperclipai/paperclip": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "career-ops-hq/career-ops": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "bytedance/deer-flow": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "ruvnet/ruflo": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "ccch1mneyyy/dsh-go": {
        "category": "chat-assistants",
        "secondary": ["agents-automation", "coding-devtools"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "zhulinsen/daily_stock_analysis": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "ai-job-search-dev/ai-job-search": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "hkuds/deeptutor": {
        "category": "chat-assistants",
        "secondary": ["rag-productivity"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "coreyhaines31/marketingskills": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "walidboulanouar/freefall": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "baarai/artex": {
        "category": "agents-automation",
        "secondary": ["coding-devtools"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "saadkamal/opensky": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "51bodila/all-uncensored-ai": {
        "category": "models-local-llm",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": True,
    },
    "lymvista/deskdive": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "codewithnitish01/openultron": {
        "category": "chat-assistants",
        "secondary": ["agents-automation"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "lexmount/moli": {
        "category": "agents-automation",
        "secondary": ["rag-productivity"],
        "everyday_useful": False,
        "is_model_related": False,
    },
    "hkuds/nanobot": {
        "category": "agents-automation",
        "secondary": ["chat-assistants"],
        "everyday_useful": True,
        "is_model_related": False,
    },
    "mindsdb/mindshub": {
        "category": "agents-automation",
        "secondary": ["models-local-llm", "rag-productivity"],
        "everyday_useful": True,
        "is_model_related": True,
    },
}

# Weighted topic & keyword rules for deterministic classification of any non-curated repo.
_CATEGORY_TOPIC_WEIGHTS: dict[str, dict[str, float]] = {
    "agents-automation": {
        "ai-agents": 5.0,
        "ai-agent": 5.0,
        "agents": 4.5,
        "agent": 4.0,
        "autonomous-agents": 5.0,
        "multi-agent": 5.0,
        "multi-agent-systems": 5.0,
        "agentic": 4.5,
        "agentic-ai": 4.5,
        "mcp": 5.0,
        "mcp-server": 5.0,
        "model-context-protocol": 5.0,
        "workflow": 4.0,
        "workflow-automation": 4.5,
        "automation": 3.5,
        "orchestration": 3.5,
        "browser-automation": 4.5,
        "function-calling": 3.5,
        "tool-use": 3.5,
        "langchain": 3.0,
        "langgraph": 4.0,
        "autogpt": 4.0,
    },
    "chat-assistants": {
        "chatbot": 5.0,
        "chat": 4.0,
        "chatgpt": 4.5,
        "chat-ui": 5.0,
        "webui": 4.0,
        "web-ui": 4.0,
        "ai-assistant": 5.0,
        "assistant": 4.0,
        "personal-assistant": 5.0,
        "voice-assistant": 4.0,
        "desktop-app": 3.0,
        "ollama-webui": 5.0,
        "chatgpt-ui": 5.0,
        "claude": 3.0,
        "perplexity": 4.0,
        "ai-search": 4.0,
        "gradio": 3.0,
    },
    "coding-devtools": {
        "coding-assistant": 5.0,
        "code-generation": 5.0,
        "code-assistant": 5.0,
        "ai-coding": 5.0,
        "coding-agent": 5.0,
        "copilot": 4.5,
        "ide": 4.0,
        "vscode": 4.0,
        "vscode-extension": 4.5,
        "neovim": 4.0,
        "cli": 2.5,
        "developer-tools": 4.0,
        "devtools": 4.0,
        "code-review": 4.5,
        "llm-evaluation": 4.0,
        "evals": 4.0,
        "observability": 3.5,
        "llm-gateway": 4.5,
        "sdk": 3.5,
        "structured-outputs": 4.0,
        "prompt-testing": 4.0,
        "sql": 3.0,
    },
    "models-local-llm": {
        "ollama": 5.0,
        "llama-cpp": 5.0,
        "llamacpp": 5.0,
        "gguf": 5.0,
        "local-llm": 5.0,
        "self-hosted-llm": 5.0,
        "vllm": 5.0,
        "inference": 4.5,
        "llm-inference": 5.0,
        "inference-engine": 5.0,
        "quantization": 4.5,
        "llama": 4.0,
        "llama3": 4.5,
        "deepseek": 4.5,
        "qwen": 4.5,
        "mistral": 4.5,
        "gemma": 4.5,
        "foundation-model": 4.5,
        "open-weights": 5.0,
        "small-language-model": 4.5,
        "language-model": 3.5,
        "llm-serving": 5.0,
    },
    "image-video-audio": {
        "stable-diffusion": 5.0,
        "comfyui": 5.0,
        "diffusion": 4.5,
        "diffusion-models": 4.5,
        "text-to-image": 5.0,
        "image-generation": 5.0,
        "text-to-video": 5.0,
        "video-generation": 5.0,
        "text-to-speech": 5.0,
        "tts": 5.0,
        "speech-to-text": 5.0,
        "stt": 4.5,
        "asr": 4.5,
        "whisper": 5.0,
        "voice-cloning": 5.0,
        "audio": 3.5,
        "speech": 4.0,
        "music-generation": 5.0,
        "flux": 4.5,
        "inpainting": 4.5,
        "upscaling": 4.5,
        "super-resolution": 4.5,
        "controlnet": 4.5,
    },
    "rag-productivity": {
        "rag": 5.5,
        "retrieval-augmented-generation": 5.5,
        "vector-database": 5.0,
        "vector-search": 5.0,
        "vector-store": 5.0,
        "embeddings": 4.0,
        "semantic-search": 4.5,
        "knowledge-base": 5.0,
        "knowledge-graph": 4.5,
        "document-parsing": 4.5,
        "pdf": 3.5,
        "markdown": 2.5,
        "web-scraping": 4.0,
        "crawler": 4.0,
        "memory": 4.0,
        "ai-memory": 5.0,
        "productivity": 4.0,
        "second-brain": 5.0,
        "note-taking": 4.0,
        "llamaindex": 4.5,
    },
    "frameworks-mlops": {
        "deep-learning": 4.0,
        "machine-learning": 3.5,
        "pytorch": 4.5,
        "tensorflow": 4.5,
        "jax": 4.5,
        "mlops": 5.0,
        "fine-tuning": 5.0,
        "finetuning": 5.0,
        "lora": 4.5,
        "qlora": 4.5,
        "rlhf": 4.5,
        "distributed-training": 5.0,
        "training": 3.5,
        "neural-network": 4.0,
        "neural-networks": 4.0,
        "transformers": 4.0,
        "onnx": 4.5,
        "cuda": 4.0,
        "gpu": 3.5,
        "compiler": 4.0,
        "experiment-tracking": 4.5,
        "model-registry": 4.5,
        "gradient-boosting": 4.5,
    },
    "multimodal-vision": {
        "computer-vision": 5.0,
        "vision": 4.0,
        "multimodal": 5.0,
        "vlm": 5.0,
        "vision-language-model": 5.0,
        "object-detection": 5.0,
        "yolo": 5.0,
        "segmentation": 5.0,
        "ocr": 5.0,
        "robotics": 5.0,
        "embodied-ai": 5.0,
        "opencv": 5.0,
        "3d": 4.0,
        "3d-reconstruction": 4.5,
        "gaussian-splatting": 4.5,
        "face-recognition": 4.5,
        "pose-estimation": 4.5,
        "autonomous-driving": 4.5,
        "simulation": 3.5,
    },
}

_CATEGORY_TEXT_KEYWORDS: dict[str, tuple[tuple[str, float], ...]] = {
    "agents-automation": (
        ("multi-agent", 4.0),
        ("autonomous agent", 4.0),
        ("ai agent", 4.0),
        ("agent framework", 4.0),
        ("agentic", 3.5),
        ("mcp server", 4.5),
        ("model context protocol", 4.5),
        ("workflow automation", 4.0),
        ("browser automation", 4.0),
        ("orchestrat", 2.5),
        ("automation platform", 3.5),
        ("function calling", 2.5),
    ),
    "chat-assistants": (
        ("chat ui", 4.5),
        ("web ui", 3.5),
        ("webui", 3.5),
        ("chatbot", 4.0),
        ("desktop client", 3.5),
        ("desktop app", 2.5),
        ("personal ai", 4.0),
        ("ai assistant", 3.5),
        ("voice ai assistant", 4.5),
        ("tutoring", 3.5),
        ("chat interface", 4.5),
        ("chatgpt client", 4.5),
        ("ai search engine", 3.5),
        ("conversational", 2.5),
    ),
    "coding-devtools": (
        ("coding agent", 4.5),
        ("coding assistant", 4.5),
        ("code assistant", 4.5),
        ("agentic coding", 4.5),
        ("claude code", 4.0),
        ("codex", 3.5),
        ("ai code", 3.5),
        ("code editor", 4.0),
        ("pair programmer", 4.5),
        ("terminal agent", 4.0),
        ("in your terminal", 3.5),
        ("ide extension", 4.0),
        ("vs code", 3.5),
        ("vscode", 3.5),
        ("code review", 3.5),
        ("devtools", 4.0),
        ("llm gateway", 4.0),
        ("ai gateway", 4.0),
        ("llm proxy", 4.0),
        ("token consumption", 4.0),
        ("observability", 3.0),
        ("prompt evaluation", 4.0),
        ("structured output", 3.5),
        ("developer tool", 3.0),
        ("software development", 3.0),
        ("software engineering agent", 4.5),
        ("full-stack web app", 3.0),
    ),
    "models-local-llm": (
        ("run llm", 4.5),
        ("local llm", 4.5),
        ("locally", 2.5),
        ("open-weight", 4.5),
        ("open weight", 4.5),
        ("foundation model", 4.0),
        ("inference engine", 4.5),
        ("serving engine", 4.5),
        ("llm serving", 4.5),
        ("gguf", 4.5),
        ("quantiz", 3.5),
        ("language model", 3.0),
        ("reasoning model", 4.5),
        ("offline", 2.5),
        ("on-device", 3.5),
        ("apple silicon", 3.0),
        ("ollama", 3.5),
    ),
    "image-video-audio": (
        ("text-to-image", 4.5),
        ("image generation", 4.5),
        ("text-to-video", 4.5),
        ("video generation", 4.5),
        ("video editor", 4.5),
        ("edit video", 4.5),
        ("short video", 4.0),
        ("viral video", 4.0),
        ("face swap", 4.5),
        ("text-to-speech", 4.5),
        ("speech-to-text", 4.5),
        ("speech recognition", 4.5),
        ("voice cloning", 4.5),
        ("clone a voice", 4.5),
        ("voice studio", 4.5),
        ("elevenlabs", 4.5),
        ("stable diffusion", 4.5),
        ("diffusion model", 4.0),
        ("transcrib", 4.0),
        ("audio generation", 4.0),
        ("music generation", 4.5),
        ("image upscal", 4.0),
        ("inpainting", 4.0),
        ("remove background", 4.0),
        ("voice synthesis", 4.5),
    ),
    "rag-productivity": (
        ("retrieval-augmented", 5.0),
        ("retrieval augmented", 5.0),
        ("vector database", 5.0),
        ("vector search", 4.5),
        ("hybrid search", 4.5),
        ("knowledge base", 4.5),
        ("knowledge graph", 4.5),
        ("knowledge infrastructure", 4.5),
        ("chat with your", 4.5),
        ("document parsing", 4.0),
        ("pdf to markdown", 4.5),
        ("web crawler", 3.5),
        ("web scraping", 4.0),
        ("scrape", 3.0),
        ("memory layer", 4.5),
        ("memory system", 4.5),
        ("persistent context", 4.5),
        ("second brain", 4.5),
        ("enterprise search", 4.0),
        ("rag engine", 5.0),
        ("rag framework", 5.0),
        ("rag chunks", 4.5),
    ),
    "frameworks-mlops": (
        ("deep learning framework", 5.0),
        ("machine learning framework", 5.0),
        ("fine-tuning", 4.5),
        ("fine-tune", 4.5),
        ("finetuning", 4.5),
        ("distributed training", 4.5),
        ("mlops", 4.5),
        ("experiment tracking", 4.0),
        ("tensor", 3.0),
        ("neural network", 3.5),
        ("cuda", 3.0),
        ("rlhf", 4.0),
        ("lora", 3.5),
        ("reinforcement learning", 3.5),
        ("gradient boosting", 4.0),
        ("model training", 4.0),
    ),
    "multimodal-vision": (
        ("computer vision", 4.5),
        ("object detection", 4.5),
        ("image segmentation", 4.5),
        ("vision-language", 4.5),
        ("vision language", 4.5),
        ("multimodal", 4.0),
        ("robotics", 4.5),
        ("embodied ai", 4.5),
        ("physics engine", 4.0),
        ("ocr", 4.0),
        ("optical character", 4.5),
        ("3d reconstruction", 4.5),
        ("gaussian splatting", 4.5),
        ("face recognition", 4.5),
        ("pose estimation", 4.5),
    ),
}

_EVERYDAY_POSITIVE_SIGNALS: tuple[str, ...] = (
    "webui",
    "web-ui",
    "web ui",
    "chat-ui",
    "chat ui",
    "desktop-app",
    "desktop app",
    "desktop client",
    "chatbot",
    "assistant",
    "personal-assistant",
    "personal ai",
    "local-llm",
    "local llm",
    "ollama",
    "workflow",
    "automation",
    "coding-assistant",
    "coding assistant",
    "code assistant",
    "coding agent",
    "pair programmer",
    "vscode",
    "vs code",
    "ide",
    "browser-extension",
    "chrome-extension",
    "transcription",
    "transcribe",
    "speech-to-text",
    "text-to-speech",
    "voice-cloning",
    "voice assistant",
    "image-generation",
    "image generation",
    "upscal",
    "remove background",
    "inpainting",
    "knowledge-base",
    "knowledge base",
    "second brain",
    "chat with your",
    "pdf to markdown",
    "document",
    "note-taking",
    "search engine",
    "self-hosted",
    "no-code",
    "low-code",
    "mcp-server",
    "mcp server",
    "cli",
    "terminal",
    "ocr",
)

_EVERYDAY_NEGATIVE_SIGNALS: tuple[str, ...] = (
    "deep learning framework",
    "machine learning framework",
    "cuda kernel",
    "compiler",
    "distributed training",
    "mlops",
    "experiment tracking",
    "benchmark",
    "vector database",
    "tensor",
    "reinforcement learning",
    "fine-tuning framework",
    "training framework",
    "model weights",
    "inference engine for",
    "high-throughput",
    "serving engine",
    "python sdk",
    "typescript sdk",
    "client library",
    "physics engine",
    "robotics",
    "embodied ai",
)

_MODEL_RELATED_SIGNALS: tuple[str, ...] = (
    "open-weight",
    "open weight",
    "foundation model",
    "reasoning model",
    "language model",
    "vision-language",
    "vision language",
    "diffusion model",
    "gguf",
    "ollama",
    "vllm",
    "llama.cpp",
    "llama-cpp",
    "local-llm",
    "local llm",
    "inference",
    "serving engine",
    "quantization",
    "quantized",
    "fine-tuning",
    "fine-tune",
    "finetuning",
    "lora",
    "qlora",
    "peft",
    "rlhf",
    "transformers",
    "diffusers",
    "stable-diffusion",
    "comfyui",
    "whisper",
    "text-to-speech",
    "tts",
    "text-to-image",
    "text-to-video",
    "deepseek",
    "qwen",
    "llama3",
    "mistral",
    "gemma",
    "flux",
    "onnx",
    "yolo",
    "segment-anything",
    "ocr",
)

_GENERIC_TOPICS: frozenset[str] = frozenset(
    {
        "ai",
        "artificial-intelligence",
        "machine-learning",
        "deep-learning",
        "python",
        "typescript",
        "javascript",
        "rust",
        "go",
        "cpp",
        "c",
        "open-source",
        "opensource",
        "generative-ai",
        "genai",
        "llm",
        "llms",
    }
)


def _tokenize_name(name: str) -> set[str]:
    return {tok for tok in re.split(r"[^a-z0-9]+", name.lower()) if len(tok) >= 2}


def classify_repo(
    full_name: str,
    name: str,
    description: str,
    topics: list[str],
) -> ClassificationResult:
    """Deterministically classify a repository into the 8 canonical categories."""
    key = full_name.strip().lower()
    if key in CURATED_OVERRIDES:
        ov = CURATED_OVERRIDES[key]
        primary = ov["category"]
        secondary = [s for s in ov.get("secondary", []) if s != primary and s in CATEGORY_BY_SLUG][:2]
        return ClassificationResult(
            category=primary,
            secondary_categories=secondary,
            everyday_useful=bool(ov["everyday_useful"]),
            is_model_related=bool(ov["is_model_related"]),
        )

    topics_lower = [t.strip().lower() for t in topics if t and t.strip()]
    topics_set = set(topics_lower)
    name_lower = name.strip().lower()
    name_tokens = _tokenize_name(name_lower)
    desc_lower = (description or "").strip().lower()
    combined_text = f"{name_lower} {desc_lower} {' '.join(topics_lower)}"

    scores: dict[str, float] = {slug: 0.0 for slug in CATEGORY_SLUGS}

    for slug in CATEGORY_SLUGS:
        t_weights = _CATEGORY_TOPIC_WEIGHTS[slug]
        for topic in topics_set:
            if topic in t_weights:
                scores[slug] += t_weights[topic]
        for token in name_tokens:
            if token in t_weights:
                scores[slug] += min(t_weights[token] * 0.75, 3.5)
        for phrase, weight in _CATEGORY_TEXT_KEYWORDS[slug]:
            if phrase in desc_lower:
                scores[slug] += weight
            elif phrase in name_lower:
                scores[slug] += weight * 0.85

    # Deterministic sort: highest score first, breaking ties by canonical category order.
    ranked = sorted(
        enumerate(CATEGORY_SLUGS),
        key=lambda item: (-scores[item[1]], item[0]),
    )
    best_slug = ranked[0][1]
    best_score = scores[best_slug]

    if best_score <= 0.0:
        # Sensible deterministic fallback based on broad signals.
        if any(t in topics_set for t in ("llm", "chatgpt", "openai", "chatbot")):
            best_slug = "chat-assistants"
        elif any(t in topics_set for t in ("machine-learning", "deep-learning", "pytorch", "tensorflow")):
            best_slug = "frameworks-mlops"
        else:
            best_slug = "agents-automation"

    secondary: list[str] = []
    for _, slug in ranked[1:]:
        sc = scores[slug]
        if sc >= 3.0 and (best_score <= 0.0 or sc >= best_score * 0.35):
            secondary.append(slug)
            if len(secondary) == 2:
                break

    pos_hits = sum(1 for sig in _EVERYDAY_POSITIVE_SIGNALS if sig in combined_text)
    neg_hits = sum(1 for sig in _EVERYDAY_NEGATIVE_SIGNALS if sig in combined_text)
    if best_slug == "chat-assistants":
        everyday_useful = neg_hits == 0
    elif best_slug == "frameworks-mlops":
        everyday_useful = pos_hits >= 2 and neg_hits == 0
    else:
        everyday_useful = pos_hits >= 1 and neg_hits == 0

    is_model_related = (
        best_slug == "models-local-llm"
        or "models-local-llm" in secondary
        or any(sig in combined_text for sig in _MODEL_RELATED_SIGNALS)
    )

    return ClassificationResult(
        category=best_slug,
        secondary_categories=secondary,
        everyday_useful=everyday_useful,
        is_model_related=is_model_related,
    )


def compute_related_repos(
    entries: list[dict[str, Any]],
    limit: int = 4,
) -> dict[str, list[str]]:
    """Compute 3-4 related tracked full_names for every entry in the exported pool."""
    if len(entries) <= 1 or limit <= 0:
        return {e["full_name"]: [] for e in entries}

    result: dict[str, list[str]] = {}
    precomputed = [
        (
            e["full_name"],
            e["owner"].lower(),
            e["category"],
            set(e.get("secondary_categories", [])),
            set(e.get("topics", [])),
            bool(e.get("everyday_useful")),
            bool(e.get("is_model_related")),
            (e.get("language") or "").lower(),
            int(e.get("stars", 0)),
        )
        for e in entries
    ]

    for idx, src in enumerate(precomputed):
        src_fn, src_owner, src_cat, src_sec, src_topics, src_ev, src_mod, src_lang, _ = src
        scored: list[tuple[float, int, str]] = []

        for jdx, dst in enumerate(precomputed):
            if idx == jdx:
                continue
            dst_fn, dst_owner, dst_cat, dst_sec, dst_topics, dst_ev, dst_mod, dst_lang, dst_stars = dst

            score = 0.0
            if src_cat == dst_cat:
                score += 6.0
            if src_cat in dst_sec:
                score += 3.0
            if dst_cat in src_sec:
                score += 3.0
            sec_overlap = src_sec & dst_sec
            if sec_overlap:
                score += 1.5 * len(sec_overlap)

            topic_overlap = src_topics & dst_topics
            if topic_overlap:
                specific = topic_overlap - _GENERIC_TOPICS
                generic = topic_overlap & _GENERIC_TOPICS
                score += min(len(specific) * 2.5, 10.0) + min(len(generic) * 0.3, 1.2)

            if src_ev and dst_ev:
                score += 1.0
            if src_mod and dst_mod:
                score += 1.0
            if src_lang and src_lang == dst_lang:
                score += 0.5
            if src_owner == dst_owner:
                score -= 0.5

            # Small popularity tie-breaker so related picks are recognizable peers.
            score += min(math.log10(max(dst_stars, 10)) * 0.25, 1.5)
            scored.append((score, dst_stars, dst_fn))

        scored.sort(key=lambda item: (-item[0], -item[1], item[2].lower()))
        result[src_fn] = [item[2] for item in scored[:limit]]

    return result
