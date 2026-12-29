"""Automated AI repository collector, quality filter, snapshot tracker, and dataset builder."""

from __future__ import annotations

import json
import logging
import math
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from .categories import (
    CATEGORIES,
    CATEGORY_BY_SLUG,
    CURATED_EN_DESCRIPTIONS,
    CURATED_OVERRIDES,
    classify_repo,
    compute_related_repos,
)
from .config import (
    ALLOWED_FORKS,
    DEFAULT_REPO_URL,
    DEFAULT_SITE_URL,
    EVERYDAY_COUNT,
    EXCLUDED_REPOS,
    HF_MODELS_LIMIT,
    HISTORY_MAX_DAYS,
    MIN_STARS_DEFAULT,
    MODELS_COUNT,
    RELATED_COUNT,
    TOP_COUNT,
    TRENDING_COUNT,
)
from .github_client import GitHubClient
from .hf_client import fetch_trending_hf_models, parse_hf_model
from .translator import load_pl_glossary, translate_description

logger = logging.getLogger(__name__)

_SNAPSHOT_FILENAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.json$")
_WHITESPACE_RE = re.compile(r"\s+")

_LIST_NAME_PREFIXES: tuple[str, ...] = (
    "awesome-",
    "awesome_",
    "papers-",
    "paper-",
    "free-",
    "learn-",
    "reading-list",
    "curated-",
    "interview-",
    "llm-course",
    "ml-course",
    "ai-course",
    "roadmap",
    "100-days",
)

_LIST_NAME_SUBSTRINGS: tuple[str, ...] = (
    "-awesome",
    "awesome-",
    "_awesome",
    "awesome_",
    "papers-list",
    "reading-list",
    "cheat-sheet",
    "cheatsheet",
    "study-guide",
    "prompt-list",
    "prompt-guide",
    "prompt-engineering-guide",
    "chatgpt-prompts",
    "system-prompts",
    "system_prompts",
    "free-api",
    "free-gpt",
    "free-model",
    "chatgpt-mirrors",
    "ai-resources",
    "learning-resources",
    "study-notes",
    "for-beginners",
    "-tutorial",
    "tutorials",
    "-cookbook",
    "from-scratch",
    "-bootcamp",
    "-handbook",
    "-textbook",
    "-book",
    "-checklist",
    "best-practice",
    "best-practices",
    "-syllabus",
    "-curriculum",
)

_LIST_DESC_RE = re.compile(
    r"(?:"
    r"\b(?:a\s+)?curated\s+list\s+of\b|"
    r"\bawesome\s+list\b|"
    r"\bcollection\s+of\s+(?:[\w-]+\s+){0,3}(?:papers|prompts|links|resources|courses|tutorials|books)\b|"
    r"\blist\s+of\s+(?:[\w-]+\s+){0,3}(?:papers|prompts|ai\s+tools|resources|courses|links)\b|"
    r"\breading\s+list\b|"
    r"\bpaper\s+list\b|"
    r"\bdaily\s+papers\b|"
    r"\bsystem\s+prompts\s+and\s+models\b|"
    r"\bfree\s+(?:chatgpt|openai|gpt)\s+api\b|"
    r"\binterview\s+questions\b|"
    r"\broadmap\s+to\s+becoming\b|"
    r"\bstep-by-step\s+guide\s+to\s+learning\b|"
    r"\blessons,\s+get\s+started\s+building\b|"
    r"\bfree\s+course\b|"
    r"面试|全书正文|编译版\s*PDF|从零开始构建|原理与实践教程|免费使用.*前沿模型"
    r")",
    re.IGNORECASE,
)

_NON_CODE_LANGUAGES: frozenset[str] = frozenset({"", "markdown", "tex", "html", "css"})
_LIST_TOPICS: frozenset[str] = frozenset(
    {
        "awesome",
        "awesome-list",
        "curated-list",
        "reading-list",
        "papers",
        "paper-list",
        "cheatsheet",
        "roadmap",
        "interview",
        "course",
        "tutorial",
        "book",
        "prompts",
        "prompt-engineering",
    }
)

_AI_RELEVANCE_TOPICS: frozenset[str] = frozenset(
    {
        "ai",
        "artificial-intelligence",
        "llm",
        "llms",
        "large-language-models",
        "generative-ai",
        "genai",
        "ai-agents",
        "ai-agent",
        "agentic-ai",
        "autonomous-agents",
        "multi-agent",
        "mcp",
        "mcp-server",
        "model-context-protocol",
        "rag",
        "retrieval-augmented-generation",
        "machine-learning",
        "deep-learning",
        "neural-network",
        "neural-networks",
        "pytorch",
        "tensorflow",
        "transformers",
        "huggingface",
        "ollama",
        "llama",
        "llama3",
        "llama-cpp",
        "vllm",
        "gguf",
        "deepseek",
        "qwen",
        "mistral",
        "openai",
        "chatgpt",
        "claude",
        "anthropic",
        "gemini",
        "langchain",
        "langgraph",
        "llamaindex",
        "stable-diffusion",
        "comfyui",
        "diffusion",
        "text-to-image",
        "text-to-video",
        "text-to-speech",
        "speech-to-text",
        "whisper",
        "tts",
        "voice-cloning",
        "computer-vision",
        "multimodal",
        "vlm",
        "ocr",
        "yolo",
        "object-detection",
        "robotics",
        "embodied-ai",
        "fine-tuning",
        "lora",
        "qlora",
        "rlhf",
        "mlops",
        "vector-database",
        "vector-search",
        "embeddings",
        "chatbot",
        "ai-assistant",
        "coding-assistant",
        "copilot",
        "local-llm",
    }
)

_AI_RELEVANCE_TEXT_RE = re.compile(
    r"\b(?:"
    r"llm|llms|large language model|language model|generative ai|genai|"
    r"ai agent|ai agents|multi-agent|agentic|autonomous agent|"
    r"mcp|model context protocol|rag|retrieval[- ]augmented|"
    r"machine learning|deep learning|neural network|transformer|diffusion|"
    r"stable diffusion|comfyui|ollama|vllm|gguf|llama\.cpp|deepseek|qwen|mistral|"
    r"openai|chatgpt|claude|anthropic|gemini|whisper|text-to-speech|speech-to-text|"
    r"text-to-image|text-to-video|voice cloning|computer vision|multimodal|"
    r"fine-tuning|fine-tune|lora|qlora|rlhf|mlops|vector database|embeddings|"
    r"chatbot|ai assistant|coding assistant|coding agent|open-weight|open weight|"
    r"pytorch|tensorflow|onnx|ocr|yolo|robotics|embodied ai|ai-powered|powered by ai"
    r")\b",
    re.IGNORECASE,
)


def _clean_text(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return _WHITESPACE_RE.sub(" ", value).strip()


def _normalize_homepage(raw_homepage: Any, repo_url: str) -> str:
    hp = _clean_text(raw_homepage)
    if not hp:
        return ""
    lower = hp.lower()
    if lower.startswith(("javascript:", "mailto:", "ftp:")):
        return ""
    if not lower.startswith(("http://", "https://")):
        if "." in hp and " " not in hp:
            hp = f"https://{hp}"
        else:
            return ""
    if hp.rstrip("/").lower() == repo_url.rstrip("/").lower():
        return ""
    return hp


def _extract_license(raw_license: Any) -> str:
    if isinstance(raw_license, str):
        lic = raw_license.strip()
    elif isinstance(raw_license, dict):
        lic = str(raw_license.get("spdx_id") or raw_license.get("name") or "").strip()
    else:
        lic = ""
    if not lic or lic.upper() == "NONE":
        return ""
    if lic.upper() == "NOASSERTION":
        return "Custom"
    return lic


def _extract_topics(raw_topics: Any, max_topics: int = 12) -> list[str]:
    if not isinstance(raw_topics, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for item in raw_topics:
        if not isinstance(item, str):
            continue
        t = item.strip().lower()
        if t and t not in seen:
            seen.add(t)
            out.append(t)
            if len(out) >= max_topics:
                break
    return out


def _parse_iso_date(ts: Any, fallback: date) -> date:
    if not isinstance(ts, str) or not ts.strip():
        return fallback
    text = ts.strip()
    try:
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        return datetime.fromisoformat(text).date()
    except ValueError:
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            return fallback


def is_quality_ai_repo(
    raw: dict[str, Any],
    *,
    min_stars: int = MIN_STARS_DEFAULT,
) -> bool:
    """Filter out archived spam, empty repos, casual forks, awesome/paper lists, and non-AI repos."""
    if not isinstance(raw, dict):
        return False

    full_name = _clean_text(raw.get("full_name"))
    if "/" not in full_name:
        return False
    key = full_name.lower()

    if bool(raw.get("archived")) or bool(raw.get("disabled")):
        return False
    if key in EXCLUDED_REPOS:
        return False

    stars = int(raw.get("stargazers_count") or 0)
    desc = _clean_text(raw.get("description"))
    size = raw.get("size")
    if stars < min_stars:
        return False
    if size is not None and int(size) == 0 and not desc:
        return False

    # Curated canonical AI repos bypass heuristic list/fork exclusions.
    if key in CURATED_OVERRIDES:
        return True

    is_fork = bool(raw.get("fork"))
    if is_fork and key not in ALLOWED_FORKS and stars < 15000:
        return False

    name = _clean_text(raw.get("name") or full_name.split("/", 1)[1]).lower()
    topics = _extract_topics(raw.get("topics"))
    topics_set = set(topics)
    language = _clean_text(raw.get("language")).lower()

    # Reject awesome lists, paper lists, free-API lists, prompt lists, courses, and roadmaps.
    if any(name.startswith(prefix) for prefix in _LIST_NAME_PREFIXES):
        return False
    if any(sub in name for sub in _LIST_NAME_SUBSTRINGS):
        return False
    if desc and _LIST_DESC_RE.search(desc):
        return False
    if language in _NON_CODE_LANGUAGES and (topics_set & _LIST_TOPICS):
        return False
    if "awesome" in topics_set or "awesome-list" in topics_set or "curated-list" in topics_set:
        if language in _NON_CODE_LANGUAGES or "list" in desc.lower():
            return False

    # Verify genuine AI relevance (avoid generic non-AI repos that happen to tag one keyword).
    ai_topic_hits = len(topics_set & _AI_RELEVANCE_TOPICS)
    ai_text_hit = bool(_AI_RELEVANCE_TEXT_RE.search(f"{name} {desc}"))
    if ai_topic_hits == 0 and not ai_text_hit:
        return False
    if ai_topic_hits == 1 and not ai_text_hit and stars > 5000:
        # Non-AI repos with only a single casual AI/MCP tag and zero AI description.
        return False

    return True


def filter_repositories(
    raw_repos: list[dict[str, Any]],
    *,
    min_stars: int = MIN_STARS_DEFAULT,
) -> list[dict[str, Any]]:
    """Deduplicate by canonical full_name (case-insensitive) and apply quality filtering."""
    deduped: dict[str, dict[str, Any]] = {}
    for repo in raw_repos:
        if not isinstance(repo, dict):
            continue
        fn = _clean_text(repo.get("full_name"))
        if not fn:
            continue
        key = fn.lower()
        prev = deduped.get(key)
        if prev is None or int(repo.get("stargazers_count") or 0) > int(
            prev.get("stargazers_count") or 0
        ):
            deduped[key] = repo

    return [r for r in deduped.values() if is_quality_ai_repo(r, min_stars=min_stars)]


def _read_snapshot_file(path: Path) -> dict[str, dict[str, int]]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}
    source = raw.get("repos") if isinstance(raw.get("repos"), dict) else raw
    result: dict[str, dict[str, int]] = {}
    for fn, meta in source.items():
        if not isinstance(fn, str) or not isinstance(meta, dict):
            continue
        try:
            result[fn.lower()] = {
                "stars": int(meta.get("stars", 0)),
                "forks": int(meta.get("forks", 0)),
                "rank": int(meta.get("rank", 0)),
            }
        except (TypeError, ValueError):
            continue
    return result


def load_prior_snapshots(
    snapshots_dir: Path,
    today: date,
) -> tuple[list[date], dict[str, dict[str, int]] | None, dict[str, dict[str, int]] | None]:
    """Load prior snapshots strictly before `today`.

    Returns:
      - sorted list of prior snapshot dates (< today)
      - prev_1d_map: latest snapshot strictly < today (ideally yesterday)
      - prev_7d_map: snapshot closest to 7 days old (within 5..14 days ago)
    """
    if not snapshots_dir.exists():
        return [], None, None

    date_to_path: dict[date, Path] = {}
    for child in snapshots_dir.iterdir():
        if not child.is_file():
            continue
        m = _SNAPSHOT_FILENAME_RE.match(child.name)
        if not m:
            continue
        try:
            snap_date = date.fromisoformat(m.group(1))
        except ValueError:
            continue
        if snap_date < today:
            date_to_path[snap_date] = child

    prior_dates = sorted(date_to_path.keys())
    if not prior_dates:
        return [], None, None

    prev_1d_date = prior_dates[-1]
    prev_1d_map = _read_snapshot_file(date_to_path[prev_1d_date])

    candidates_7d = [d for d in prior_dates if 5 <= (today - d).days <= 14]
    prev_7d_map: dict[str, dict[str, int]] | None = None
    if candidates_7d:
        best_7d_date = min(candidates_7d, key=lambda d: (abs((today - d).days - 7), -d.toordinal()))
        prev_7d_map = _read_snapshot_file(date_to_path[best_7d_date])

    return prior_dates, prev_1d_map, prev_7d_map


def compute_rising_score(
    *,
    stars: int,
    age_days: int,
    pushed_days_ago: int,
    stars_per_day: float,
    delta_1d: int | None,
    delta_7d: int | None,
) -> tuple[float, str]:
    """Compute rising_score and growth_source ('snapshot_24h' | 'snapshot_7d' | 'velocity')."""
    if pushed_days_ago <= 14:
        active_bonus = 1.25
    elif pushed_days_ago <= 30:
        active_bonus = 1.12
    elif pushed_days_ago <= 90:
        active_bonus = 1.0
    elif pushed_days_ago <= 180:
        active_bonus = 0.85
    else:
        active_bonus = 0.65

    if age_days <= 90:
        recency_bonus = 1.45
    elif age_days <= 180:
        recency_bonus = 1.30
    elif age_days <= 365:
        recency_bonus = 1.15
    elif age_days <= 730:
        recency_bonus = 1.0
    else:
        recency_bonus = 0.85

    if delta_1d is not None:
        gain_1d = max(delta_1d, 0)
        gain_7d_daily = max(delta_7d, 0) / 7.0 if delta_7d is not None else float(gain_1d)
        base = (gain_1d * 2.5) + (gain_7d_daily * 1.5) + (stars_per_day * 0.35)
        score = round(base * active_bonus * (0.85 + 0.15 * recency_bonus), 2)
        return score, "snapshot_24h"

    if delta_7d is not None:
        gain_7d_daily = max(delta_7d, 0) / 7.0
        base = (gain_7d_daily * 3.5) + (stars_per_day * 0.40)
        score = round(base * active_bonus * (0.85 + 0.15 * recency_bonus), 2)
        return score, "snapshot_7d"

    star_factor = math.log10(max(stars, 10))
    base = (max(stars_per_day, 0.0) ** 0.85) * (1.0 + 0.35 * star_factor)
    score = round(base * recency_bonus * active_bonus, 2)
    return score, "velocity"


def _build_repo_entry(
    raw: dict[str, Any],
    *,
    today: date,
    prev_1d_map: dict[str, dict[str, int]] | None,
    prev_7d_map: dict[str, dict[str, int]] | None,
    glossary: dict[str, str],
) -> dict[str, Any]:
    full_name = _clean_text(raw.get("full_name"))
    owner_part, _, name_part = full_name.partition("/")
    owner = _clean_text(
        raw.get("owner", {}).get("login") if isinstance(raw.get("owner"), dict) else owner_part
    ) or owner_part
    name = _clean_text(raw.get("name")) or name_part
    url = _clean_text(raw.get("html_url")) or f"https://github.com/{full_name}"
    homepage = _normalize_homepage(raw.get("homepage"), url)
    topics = _extract_topics(raw.get("topics"))
    raw_desc = _clean_text(raw.get("description"))

    cls = classify_repo(full_name=full_name, name=name, description=raw_desc, topics=topics)
    key = full_name.lower()
    curated_en = CURATED_EN_DESCRIPTIONS.get(key)
    cat_name_en = CATEGORY_BY_SLUG[cls.category]["name_en"]
    description_en = curated_en or raw_desc or f"Open-source {cat_name_en} project."
    description_pl = translate_description(
        full_name=full_name,
        description_en=curated_en or raw_desc,
        category_slug=cls.category,
        topics=topics,
        glossary=glossary,
    )

    stars = max(int(raw.get("stargazers_count") or 0), 0)
    forks = max(int(raw.get("forks_count") or 0), 0)
    open_issues = max(int(raw.get("open_issues_count") or 0), 0)
    language = _clean_text(raw.get("language"))
    license_id = _extract_license(raw.get("license"))

    created_at = _clean_text(raw.get("created_at")) or f"{today.isoformat()}T00:00:00Z"
    pushed_at = _clean_text(raw.get("pushed_at")) or created_at
    created_date = _parse_iso_date(created_at, today)
    pushed_date = _parse_iso_date(pushed_at, created_date)

    age_days = max((today - created_date).days, 1)
    pushed_days_ago = max((today - pushed_date).days, 0)
    stars_per_day = round(stars / age_days, 2)

    delta_1d: int | None = None
    if prev_1d_map is not None and key in prev_1d_map:
        delta_1d = stars - prev_1d_map[key]["stars"]

    delta_7d: int | None = None
    growth_pct_7d: float | None = None
    if prev_7d_map is not None and key in prev_7d_map:
        prev_7d_stars = prev_7d_map[key]["stars"]
        delta_7d = stars - prev_7d_stars
        if prev_7d_stars > 0:
            growth_pct_7d = round((delta_7d / prev_7d_stars) * 100.0, 2)

    rising_score, growth_source = compute_rising_score(
        stars=stars,
        age_days=age_days,
        pushed_days_ago=pushed_days_ago,
        stars_per_day=stars_per_day,
        delta_1d=delta_1d,
        delta_7d=delta_7d,
    )

    return {
        "rank": 0,
        "full_name": full_name,
        "name": name,
        "owner": owner,
        "url": url,
        "homepage": homepage,
        "description_en": description_en,
        "description_pl": description_pl,
        "stars": stars,
        "forks": forks,
        "open_issues": open_issues,
        "language": language,
        "license": license_id,
        "topics": topics,
        "category": cls.category,
        "secondary_categories": cls.secondary_categories,
        "everyday_useful": cls.everyday_useful,
        "is_model_related": cls.is_model_related,
        "created_at": created_at,
        "pushed_at": pushed_at,
        "age_days": age_days,
        "stars_per_day": stars_per_day,
        "delta_1d": delta_1d,
        "delta_7d": delta_7d,
        "growth_pct_7d": growth_pct_7d,
        "rising_score": rising_score,
        "growth_source": growth_source,
        "related": [],
    }


def _ranked_copy(entries: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for idx, entry in enumerate(entries[:limit], start=1):
        clone = dict(entry)
        clone["rank"] = idx
        out.append(clone)
    return out


def _update_history(
    history_path: Path,
    today_str: str,
    generated_at: str,
    tracked_entries: list[dict[str, Any]],
    max_days: int = HISTORY_MAX_DAYS,
) -> list[str]:
    history: dict[str, Any] = {"updated_at": generated_at, "dates": [], "repos": {}}
    if history_path.exists():
        try:
            loaded = json.loads(history_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                history["dates"] = [
                    str(d) for d in loaded.get("dates", []) if isinstance(d, str)
                ]
                if isinstance(loaded.get("repos"), dict):
                    history["repos"] = loaded["repos"]
        except (OSError, json.JSONDecodeError):
            pass

    dates_set = set(history["dates"])
    dates_set.add(today_str)
    trimmed_dates = sorted(dates_set)[-max_days:]
    allowed_dates = set(trimmed_dates)

    repos_map: dict[str, dict[str, int]] = {}
    for fn, timeline in history["repos"].items():
        if not isinstance(fn, str) or not isinstance(timeline, dict):
            continue
        pruned = {
            d: int(s)
            for d, s in timeline.items()
            if isinstance(d, str) and d in allowed_dates
        }
        if pruned:
            repos_map[fn] = pruned

    for entry in tracked_entries:
        fn = entry["full_name"]
        timeline = repos_map.setdefault(fn, {})
        timeline[today_str] = int(entry["stars"])

    payload = {
        "updated_at": generated_at,
        "dates": trimmed_dates,
        "repos": repos_map,
    }
    history_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return trimmed_dates


def _load_fixture(
    fixture_path: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], date | None]:
    raw = json.loads(fixture_path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw, [], None
    if isinstance(raw, dict):
        repos = raw.get("repos", [])
        hf_raw = raw.get("hf_models", [])
        hf_models: list[dict[str, Any]] = []
        if isinstance(hf_raw, list):
            for item in hf_raw:
                parsed = parse_hf_model(item)
                if parsed is not None:
                    hf_models.append(parsed)
        fixture_date: date | None = None
        if isinstance(raw.get("date"), str) and raw["date"].strip():
            try:
                fixture_date = date.fromisoformat(raw["date"].strip()[:10])
            except ValueError:
                fixture_date = None
        return repos if isinstance(repos, list) else [], hf_models, fixture_date
    raise ValueError(f"Unsupported fixture format in {fixture_path}")


def run_collection(
    data_dir: Path,
    repo_url: str = DEFAULT_REPO_URL,
    site_url: str = DEFAULT_SITE_URL,
    token: str | None = None,
    dry_run_fixture: Path | None = None,
    *,
    today: date | str | None = None,
) -> dict[str, Any]:
    """Run the full AI GitHub + Hugging Face collection pipeline and write JSON outputs."""
    data_path = Path(data_dir)
    snapshots_dir = data_path / "snapshots"
    data_path.mkdir(parents=True, exist_ok=True)
    snapshots_dir.mkdir(parents=True, exist_ok=True)

    now_utc = datetime.now(timezone.utc)
    resolved_today: date | None = None
    if isinstance(today, date):
        resolved_today = today
    elif isinstance(today, str) and today.strip():
        resolved_today = date.fromisoformat(today.strip()[:10])

    if dry_run_fixture is not None:
        raw_repos, hf_models, fixture_date = _load_fixture(Path(dry_run_fixture))
        effective_today = resolved_today or fixture_date or now_utc.date()
        min_stars = 10
    else:
        effective_today = resolved_today or now_utc.date()
        client = GitHubClient(token=token)
        raw_repos = client.fetch_all_candidates(effective_today)
        hf_models = fetch_trending_hf_models(limit=HF_MODELS_LIMIT)
        min_stars = MIN_STARS_DEFAULT

    today_str = effective_today.isoformat()
    generated_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

    # Load glossary from data_dir first if present, falling back to repo default.
    local_glossary_path = data_path / "pl_glossary.json"
    glossary = load_pl_glossary(local_glossary_path if local_glossary_path.exists() else None)

    prior_dates, prev_1d_map, prev_7d_map = load_prior_snapshots(snapshots_dir, effective_today)

    filtered_raw = filter_repositories(raw_repos, min_stars=min_stars)
    all_entries = [
        _build_repo_entry(
            raw,
            today=effective_today,
            prev_1d_map=prev_1d_map,
            prev_7d_map=prev_7d_map,
            glossary=glossary,
        )
        for raw in filtered_raw
    ]

    # Sort all tracked repositories by stars descending for overall rank and snapshot storage.
    all_entries.sort(key=lambda e: (-e["stars"], e["full_name"].lower()))
    for overall_rank, entry in enumerate(all_entries, start=1):
        entry["rank"] = overall_rank

    # Build curated views.
    top_100 = _ranked_copy(all_entries, TOP_COUNT)

    trending_candidates = [e for e in all_entries if e["stars"] >= 100]
    if len(trending_candidates) < min(TRENDING_COUNT, len(all_entries)):
        trending_candidates = list(all_entries)
    trending_sorted = sorted(
        trending_candidates,
        key=lambda e: (-e["rising_score"], -e["stars_per_day"], -e["stars"], e["full_name"].lower()),
    )
    trending = _ranked_copy(trending_sorted, TRENDING_COUNT)

    everyday_sorted = sorted(
        [e for e in all_entries if e["everyday_useful"]],
        key=lambda e: (-e["stars"], -e["rising_score"], e["full_name"].lower()),
    )
    everyday_ai = _ranked_copy(everyday_sorted, EVERYDAY_COUNT)

    models_sorted = sorted(
        [e for e in all_entries if e["is_model_related"]],
        key=lambda e: (-e["stars"], -e["rising_score"], e["full_name"].lower()),
    )
    github_models = _ranked_copy(models_sorted, MODELS_COUNT)

    # Build deduplicated exported pool so every `related` link resolves inside latest.json.
    exported_by_fn: dict[str, dict[str, Any]] = {}
    for bucket in (top_100, trending, everyday_ai, github_models):
        for item in bucket:
            if item["full_name"] not in exported_by_fn:
                exported_by_fn[item["full_name"]] = item

    exported_pool = list(exported_by_fn.values())
    related_map = compute_related_repos(exported_pool, limit=RELATED_COUNT)
    for bucket in (top_100, trending, everyday_ai, github_models):
        for item in bucket:
            item["related"] = list(related_map.get(item["full_name"], []))

    # Category counts across exported unique repos (primary category).
    cat_counts: dict[str, int] = {c["slug"]: 0 for c in CATEGORIES}
    for item in exported_pool:
        slug = item["category"]
        if slug in cat_counts:
            cat_counts[slug] += 1

    categories_out = [
        {
            "slug": c["slug"],
            "icon": c["icon"],
            "name_en": c["name_en"],
            "name_pl": c["name_pl"],
            "desc_en": c["desc_en"],
            "desc_pl": c["desc_pl"],
            "count": cat_counts[c["slug"]],
        }
        for c in CATEGORIES
    ]

    has_24h_delta = prev_1d_map is not None and any(
        e["delta_1d"] is not None for e in exported_pool
    )
    has_7d_delta = prev_7d_map is not None and any(
        e["delta_7d"] is not None for e in exported_pool
    )

    # Movers: new entries in Top 100 vs previous snapshot + top 10 biggest gainers.
    new_entries: list[dict[str, Any]] = []
    if prev_1d_map is not None:
        prev_top100 = {
            fn_lower
            for fn_lower, meta in prev_1d_map.items()
            if 1 <= meta.get("rank", 0) <= TOP_COUNT
        }
        for item in top_100:
            if item["full_name"].lower() not in prev_top100:
                new_entries.append(dict(item))
                if len(new_entries) >= 15:
                    break

    positive_24h = [
        item for item in exported_pool if item["delta_1d"] is not None and item["delta_1d"] > 0
    ]
    if has_24h_delta and positive_24h:
        gainers_sorted = sorted(
            positive_24h,
            key=lambda e: (-(e["delta_1d"] or 0), -e["stars_per_day"], -e["stars"]),
        )
    else:
        gainers_sorted = sorted(
            exported_pool,
            key=lambda e: (-e["stars_per_day"], -e["rising_score"], -e["stars"]),
        )
    biggest_gainers = [dict(item) for item in gainers_sorted[:10]]

    # Persist compact daily snapshot (all tracked repos so tomorrow's movers have baselines).
    snapshot_payload = {
        entry["full_name"]: {
            "stars": entry["stars"],
            "forks": entry["forks"],
            "rank": entry["rank"],
        }
        for entry in all_entries
    }
    snapshot_file = snapshots_dir / f"{today_str}.json"
    snapshot_file.write_text(
        json.dumps(snapshot_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Persist rolling 30-day history (exported pool + top 250 tracked).
    history_candidates = list({
        e["full_name"]: e for e in (exported_pool + all_entries[:250])
    }.values())
    history_dates = _update_history(
        data_path / "history.json",
        today_str=today_str,
        generated_at=generated_at,
        tracked_entries=history_candidates,
    )

    all_snapshot_dates = set(prior_dates)
    all_snapshot_dates.add(effective_today)
    snapshot_count = len(all_snapshot_dates)

    latest: dict[str, Any] = {
        "generated_at": generated_at,
        "date": today_str,
        "repo_url": repo_url,
        "site_url": site_url,
        "snapshot_count": snapshot_count,
        "has_24h_delta": has_24h_delta,
        "has_7d_delta": has_7d_delta,
        "stats": {
            "total_tracked": len(all_entries),
            "top_count": len(top_100),
            "trending_count": len(trending),
            "everyday_count": len(everyday_ai),
            "models_count": len(github_models),
            "hf_models_count": len(hf_models),
            "categories_count": len(categories_out),
            "total_stars_top100": sum(item["stars"] for item in top_100),
        },
        "categories": categories_out,
        "top_100": top_100,
        "trending": trending,
        "everyday_ai": everyday_ai,
        "github_models": github_models,
        "hf_models": hf_models,
        "movers": {
            "new_entries": new_entries,
            "biggest_gainers": biggest_gainers,
        },
        "history_dates": history_dates,
    }

    latest_path = data_path / "latest.json"
    latest_path.write_text(
        json.dumps(latest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    return latest
