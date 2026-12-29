"""Bilingual Polish glossary lookup and clean natural Polish description builder."""

from __future__ import annotations

import json
import re
from pathlib import Path

from .categories import CATEGORY_BY_SLUG

_DEFAULT_GLOSSARY_PATH = Path(__file__).resolve().parents[2] / "data" / "pl_glossary.json"

_CATEGORY_PL_LEADS: dict[str, str] = {
    "agents-automation": "Agent AI i automatyzacja",
    "chat-assistants": "Asystent i interfejs czatu AI",
    "coding-devtools": "Narzędzie AI dla programistów",
    "models-local-llm": "Otwarty model lub silnik lokalnych LLM",
    "image-video-audio": "Narzędzie AI do obrazu, wideo lub dźwięku",
    "rag-productivity": "System RAG i narzędzie do pracy z wiedzą",
    "frameworks-mlops": "Framework ML i narzędzie MLOps",
    "multimodal-vision": "Projekt multimodalny, wizji AI lub robotyki",
}

_CATEGORY_PL_EMPTY: dict[str, str] = {
    "agents-automation": "Otwarty projekt agentów AI i automatyzacji przepływów pracy.",
    "chat-assistants": "Otwarty interfejs czatu i asystent AI codziennego użytku.",
    "coding-devtools": "Otwarte narzędzie AI wspierające programowanie i pracę developerską.",
    "models-local-llm": "Otwarty model językowy lub silnik do lokalnego uruchamiania LLM.",
    "image-video-audio": "Otwarte narzędzie AI do generowania i przetwarzania obrazu, wideo lub audio.",
    "rag-productivity": "Otwarty system RAG do wyszukiwania wiedzy i pracy z dokumentami.",
    "frameworks-mlops": "Otwarty framework uczenia maszynowego, trenowania lub MLOps.",
    "multimodal-vision": "Otwarty projekt z zakresu wizji komputerowej, multimodalności lub robotyki AI.",
}

_ROLE_SIGNAL_LEADS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("mcp-server", "mcp server", "model context protocol", "mcp"), "Serwer i integracja MCP"),
    (("browser-automation", "browser automation", "browser agent"), "Agent AI automatyzujący przeglądarkę"),
    (("multi-agent", "autonomous agent", "agent framework"), "Framework wieloagentowy AI"),
    (("coding-agent", "coding assistant", "code assistant", "pair programmer"), "Asystent kodowania AI"),
    (("llm gateway", "llm proxy", "observability", "prompt evaluation"), "Narzędzie dev i brama LLM"),
    (("text-to-speech", "voice cloning", "voice synthesis", "tts"), "Synteza mowy i głosu AI (TTS)"),
    (("speech-to-text", "speech recognition", "whisper", "transcrib"), "Rozpoznawanie i transkrypcja mowy AI"),
    (("text-to-video", "video generation"), "Generowanie wideo z pomocą AI"),
    (("text-to-image", "image generation", "stable diffusion", "comfyui"), "Generowanie i edycja obrazów AI"),
    (("vector database", "vector-database", "vector search"), "Baza wektorowa dla wyszukiwania AI i RAG"),
    (("knowledge base", "second brain", "chat with your"), "Baza wiedzy i praca z dokumentami AI"),
    (("web crawler", "web-scraping", "pdf to markdown", "document parsing"), "Konwersja dokumentów i stron dla LLM"),
    (("fine-tuning", "finetuning", "lora", "qlora", "rlhf"), "Narzędzie do douczania modeli AI (fine-tuning)"),
    (("inference engine", "serving engine", "local llm", "gguf", "ollama"), "Silnik i środowisko do uruchamiania LLM"),
    (("ocr", "optical character"), "Rozpoznawanie tekstu (OCR) oparte na AI"),
    (("object detection", "segmentation", "yolo", "computer vision"), "Wizja komputerowa i analiza obrazu AI"),
    (("robotics", "embodied ai"), "Robotyka i symulacja wspierana przez AI"),
    (("chat ui", "web ui", "webui", "desktop client", "chatbot"), "Interfejs czatu i klient AI"),
)

_LEADING_DECORATION_RE = re.compile(r"^[\W_]+", re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+")


def load_pl_glossary(path: Path | None = None) -> dict[str, str]:
    """Load curated Polish repo descriptions keyed by lowercase full_name."""
    target = Path(path) if path is not None else _DEFAULT_GLOSSARY_PATH
    if not target.exists():
        return {}
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}
    return {
        str(k).strip().lower(): str(v).strip()
        for k, v in raw.items()
        if isinstance(k, str) and isinstance(v, str) and k.strip() and v.strip()
    }


def _clean_en_snippet(text: str, max_len: int = 125) -> str:
    cleaned = _WHITESPACE_RE.sub(" ", (text or "").strip())
    # Strip decorative leading symbols/emoji clusters while keeping alphanumeric start.
    cleaned = re.sub(r"^[^\w\(\[\"'#]+", "", cleaned, flags=re.UNICODE).strip()
    if len(cleaned) <= max_len:
        return cleaned
    clipped = cleaned[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return f"{clipped}…" if clipped else f"{cleaned[: max_len - 1]}…"


def translate_description(
    full_name: str,
    description_en: str,
    category_slug: str,
    topics: list[str] | None = None,
    glossary: dict[str, str] | None = None,
) -> str:
    """Return a crisp, natural Polish description for a repository.

    Uses curated `pl_glossary.json` first; otherwise builds a clean, natural
    Polish category/role lead paired with a concise technical summary (never
    broken word-by-word machine output).
    """
    active_glossary = glossary if glossary is not None else load_pl_glossary()
    key = full_name.strip().lower()
    if key in active_glossary:
        return active_glossary[key]

    snippet = _clean_en_snippet(description_en, max_len=118)
    if not snippet:
        return _CATEGORY_PL_EMPTY.get(
            category_slug,
            "Otwarty projekt sztucznej inteligencji na GitHubie.",
        )

    topics_lower = " ".join((t or "").lower() for t in (topics or []))
    haystack = f"{snippet.lower()} {topics_lower}"

    lead = ""
    for signals, pl_lead in _ROLE_SIGNAL_LEADS:
        if any(sig in haystack for sig in signals):
            lead = pl_lead
            break

    if not lead:
        if category_slug in _CATEGORY_PL_LEADS:
            lead = _CATEGORY_PL_LEADS[category_slug]
        else:
            cat_meta = CATEGORY_BY_SLUG.get(category_slug)
            lead = cat_meta["name_pl"] if cat_meta else "Projekt AI"

    return f"{lead}: {snippet}"
