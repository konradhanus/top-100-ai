"""Pure-stdlib Hugging Face open models fetcher (no API key required)."""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from typing import Any

from .config import HF_MODELS_LIMIT, HF_TRENDING_API_URL, USER_AGENT

logger = logging.getLogger(__name__)

_NOISY_TAG_PREFIXES: tuple[str, ...] = (
    "region:",
    "arxiv:",
    "base_model:",
    "license:",
    "dataset:",
    "doi:",
)
_NOISY_EXACT_TAGS: frozenset[str] = frozenset(
    {
        "endpoints_compatible",
        "autotrain_compatible",
        "text-generation-inference",
        "has_space",
        "custom_code",
    }
)


def _clean_tags(raw_tags: Any, max_tags: int = 8) -> list[str]:
    if not isinstance(raw_tags, list):
        return []
    cleaned: list[str] = []
    seen: set[str] = set()
    for item in raw_tags:
        if not isinstance(item, str):
            continue
        tag = item.strip()
        if not tag:
            continue
        low = tag.lower()
        if low in seen or low in _NOISY_EXACT_TAGS:
            continue
        if any(low.startswith(prefix) for prefix in _NOISY_TAG_PREFIXES):
            continue
        seen.add(low)
        cleaned.append(tag)
        if len(cleaned) >= max_tags:
            break
    return cleaned


def parse_hf_model(raw: dict[str, Any]) -> dict[str, Any] | None:
    """Normalize a single Hugging Face API model record into the schema contract."""
    if not isinstance(raw, dict):
        return None
    model_id = str(raw.get("id") or raw.get("modelId") or "").strip()
    if not model_id:
        return None

    if "/" in model_id:
        author, name = model_id.split("/", 1)
    else:
        author = str(raw.get("author") or "huggingface").strip()
        name = model_id

    pipeline_tag = str(raw.get("pipeline_tag") or "").strip()
    try:
        likes = max(int(raw.get("likes") or 0), 0)
    except (TypeError, ValueError):
        likes = 0
    try:
        downloads = max(int(raw.get("downloads") or 0), 0)
    except (TypeError, ValueError):
        downloads = 0
    raw_score = raw.get("trendingScore")
    if raw_score is None:
        raw_score = raw.get("trending_score", 0.0)
    try:
        trending_score = round(float(raw_score or 0.0), 2)
    except (TypeError, ValueError):
        trending_score = 0.0

    return {
        "id": model_id,
        "author": author,
        "name": name,
        "url": f"https://huggingface.co/{model_id}",
        "pipeline_tag": pipeline_tag,
        "likes": likes,
        "downloads": downloads,
        "trending_score": trending_score,
        "tags": _clean_tags(raw.get("tags")),
    }


def fetch_trending_hf_models(
    limit: int = HF_MODELS_LIMIT,
    timeout: float = 12.0,
) -> list[dict[str, Any]]:
    """Fetch top trending open models from Hugging Face public API.

    Returns an empty list on network errors or unexpected payloads so the main
    GitHub pipeline always succeeds cleanly.
    """
    url = HF_TRENDING_API_URL.format(limit=max(1, int(limit)))
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = resp.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        logger.warning("Hugging Face trending fetch failed (non-fatal): %s", exc)
        return []

    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        logger.warning("Invalid JSON from Hugging Face API: %s", exc)
        return []

    if not isinstance(data, list):
        logger.warning("Unexpected Hugging Face response shape: %s", type(data).__name__)
        return []

    models: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for item in data:
        parsed = parse_hf_model(item)
        if parsed and parsed["id"] not in seen_ids:
            seen_ids.add(parsed["id"])
            models.append(parsed)
            if len(models) >= limit:
                break
    return models
