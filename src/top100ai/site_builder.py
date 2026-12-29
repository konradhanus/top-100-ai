"""Static site data builder for the top-100-ai GitHub Pages portal.

Transforms the canonical ``data/latest.json`` dataset dictionary into a
clean, compact ``docs/data.json`` payload consumed by the static bilingual
web portal in ``docs/`` and ensures ``docs/.nojekyll`` is present.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

DEFAULT_REPO_URL = "https://github.com/konradhanus/top-100-ai"
DEFAULT_SITE_URL = "https://konradhanus.github.io/top-100-ai/"

REPO_ENTRY_KEYS: tuple[str, ...] = (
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

CATEGORY_KEYS: tuple[str, ...] = (
    "slug",
    "icon",
    "name_en",
    "name_pl",
    "desc_en",
    "desc_pl",
    "count",
)

HF_MODEL_KEYS: tuple[str, ...] = (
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


def _safe_int(value: Any, default: int = 0) -> int:
    if value is None or isinstance(value, bool):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_opt_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _safe_float(value: Any, default: float = 0.0) -> float:
    if value is None or isinstance(value, bool):
        return default
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return default


def _safe_opt_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return None


def _safe_str(value: Any, default: str = "") -> str:
    if value is None:
        return default
    return str(value).strip()


def _safe_url(value: Any) -> str:
    text = _safe_str(value)
    if not text:
        return ""
    if text.startswith(("https://", "http://")):
        return text
    if "://" not in text and "." in text and " " not in text:
        return f"https://{text}"
    return ""


def _safe_str_list(value: Any, limit: int | None = None) -> list[str]:
    if not isinstance(value, list):
        return []
    result = [str(item).strip() for item in value if item is not None and str(item).strip()]
    if limit is not None:
        return result[:limit]
    return result


def _normalize_repo_entry(entry: dict[str, Any], fallback_rank: int) -> dict[str, Any]:
    full_name = _safe_str(entry.get("full_name"))
    owner = _safe_str(entry.get("owner"))
    name = _safe_str(entry.get("name"))
    if full_name and "/" in full_name:
        split_owner, split_name = full_name.split("/", 1)
        owner = owner or split_owner
        name = name or split_name
    elif owner and name:
        full_name = f"{owner}/{name}"

    url = _safe_url(entry.get("url"))
    if not url and full_name:
        url = f"https://github.com/{full_name}"

    description_en = _safe_str(entry.get("description_en"))
    description_pl = _safe_str(entry.get("description_pl")) or description_en

    language_raw = entry.get("language")
    language = _safe_str(language_raw) if language_raw else None

    license_raw = entry.get("license")
    license_name = _safe_str(license_raw) if license_raw else None

    return {
        "rank": _safe_int(entry.get("rank"), fallback_rank),
        "full_name": full_name,
        "name": name,
        "owner": owner,
        "url": url,
        "homepage": _safe_url(entry.get("homepage")),
        "description_en": description_en,
        "description_pl": description_pl,
        "stars": _safe_int(entry.get("stars"), 0),
        "forks": _safe_int(entry.get("forks"), 0),
        "open_issues": _safe_int(entry.get("open_issues"), 0),
        "language": language,
        "license": license_name,
        "topics": _safe_str_list(entry.get("topics"), limit=12),
        "category": _safe_str(entry.get("category"), "frameworks-mlops"),
        "secondary_categories": _safe_str_list(entry.get("secondary_categories"), limit=3),
        "everyday_useful": bool(entry.get("everyday_useful", False)),
        "is_model_related": bool(entry.get("is_model_related", False)),
        "created_at": _safe_str(entry.get("created_at")),
        "pushed_at": _safe_str(entry.get("pushed_at")),
        "age_days": _safe_int(entry.get("age_days"), 0),
        "stars_per_day": _safe_float(entry.get("stars_per_day"), 0.0),
        "delta_1d": _safe_opt_int(entry.get("delta_1d")),
        "delta_7d": _safe_opt_int(entry.get("delta_7d")),
        "growth_pct_7d": _safe_opt_float(entry.get("growth_pct_7d")),
        "rising_score": _safe_float(entry.get("rising_score"), 0.0),
        "growth_source": _safe_str(entry.get("growth_source"), "velocity"),
        "related": _safe_str_list(entry.get("related"), limit=6),
    }


def _normalize_category(cat: dict[str, Any]) -> dict[str, Any]:
    slug = _safe_str(cat.get("slug"))
    name_en = _safe_str(cat.get("name_en"), slug)
    return {
        "slug": slug,
        "icon": _safe_str(cat.get("icon")),
        "name_en": name_en,
        "name_pl": _safe_str(cat.get("name_pl"), name_en),
        "desc_en": _safe_str(cat.get("desc_en")),
        "desc_pl": _safe_str(cat.get("desc_pl"), _safe_str(cat.get("desc_en"))),
        "count": _safe_int(cat.get("count"), 0),
    }


def _normalize_hf_model(model: dict[str, Any]) -> dict[str, Any]:
    model_id = _safe_str(model.get("id"))
    author = _safe_str(model.get("author"))
    name = _safe_str(model.get("name"))
    if model_id and "/" in model_id:
        split_author, split_name = model_id.split("/", 1)
        author = author or split_author
        name = name or split_name
    elif author and name:
        model_id = f"{author}/{name}"

    url = _safe_url(model.get("url"))
    if not url and model_id:
        url = f"https://huggingface.co/{model_id}"

    return {
        "id": model_id,
        "author": author,
        "name": name or model_id,
        "url": url,
        "pipeline_tag": _safe_str(model.get("pipeline_tag")),
        "likes": _safe_int(model.get("likes"), 0),
        "downloads": _safe_int(model.get("downloads"), 0),
        "trending_score": _safe_float(model.get("trending_score"), 0.0),
        "tags": _safe_str_list(model.get("tags"), limit=10),
    }


def _normalize_mover_list(items: Any) -> list[dict[str, Any]]:
    if not isinstance(items, list):
        return []
    out: list[dict[str, Any]] = []
    for item in items:
        if isinstance(item, dict):
            cleaned: dict[str, Any] = {}
            for key in (
                "full_name",
                "name",
                "owner",
                "url",
                "rank",
                "stars",
                "delta_1d",
                "delta_7d",
                "stars_per_day",
                "category",
                "description_en",
                "description_pl",
            ):
                if key in item:
                    cleaned[key] = item[key]
            if cleaned:
                out.append(cleaned)
        elif isinstance(item, str) and item.strip():
            out.append({"full_name": item.strip()})
    return out


def normalize_site_payload(data: dict[str, Any]) -> dict[str, Any]:
    """Return a clean, schema-compliant payload ready for ``docs/data.json``."""
    if not isinstance(data, dict):
        raise TypeError("data must be a dictionary matching the latest.json schema")

    top_100 = [
        _normalize_repo_entry(item, idx)
        for idx, item in enumerate(data.get("top_100") or [], start=1)
        if isinstance(item, dict)
    ]
    trending = [
        _normalize_repo_entry(item, idx)
        for idx, item in enumerate(data.get("trending") or [], start=1)
        if isinstance(item, dict)
    ]
    everyday_ai = [
        _normalize_repo_entry(item, idx)
        for idx, item in enumerate(data.get("everyday_ai") or [], start=1)
        if isinstance(item, dict)
    ]
    github_models = [
        _normalize_repo_entry(item, idx)
        for idx, item in enumerate(data.get("github_models") or [], start=1)
        if isinstance(item, dict)
    ]
    hf_models = [
        _normalize_hf_model(item)
        for item in (data.get("hf_models") or [])
        if isinstance(item, dict)
    ]
    categories = [
        _normalize_category(item)
        for item in (data.get("categories") or [])
        if isinstance(item, dict)
    ]

    unique_repos = {
        entry["full_name"]
        for group in (top_100, trending, everyday_ai, github_models)
        for entry in group
        if entry["full_name"]
    }

    raw_stats = data.get("stats") if isinstance(data.get("stats"), dict) else {}
    computed_total_stars = sum(entry["stars"] for entry in top_100)
    stats = {
        "total_tracked": _safe_int(raw_stats.get("total_tracked"), len(unique_repos)),
        "top_count": _safe_int(raw_stats.get("top_count"), len(top_100)),
        "trending_count": _safe_int(raw_stats.get("trending_count"), len(trending)),
        "everyday_count": _safe_int(raw_stats.get("everyday_count"), len(everyday_ai)),
        "models_count": _safe_int(raw_stats.get("models_count"), len(github_models)),
        "hf_models_count": _safe_int(raw_stats.get("hf_models_count"), len(hf_models)),
        "categories_count": _safe_int(raw_stats.get("categories_count"), len(categories)),
        "total_stars_top100": _safe_int(
            raw_stats.get("total_stars_top100"), computed_total_stars
        ),
    }

    raw_movers = data.get("movers") if isinstance(data.get("movers"), dict) else {}
    movers = {
        "new_entries": _normalize_mover_list(raw_movers.get("new_entries")),
        "biggest_gainers": _normalize_mover_list(raw_movers.get("biggest_gainers")),
    }

    history_dates = _safe_str_list(data.get("history_dates"))

    return {
        "generated_at": _safe_str(data.get("generated_at")),
        "date": _safe_str(data.get("date")),
        "repo_url": _safe_url(data.get("repo_url")) or DEFAULT_REPO_URL,
        "site_url": _safe_url(data.get("site_url")) or DEFAULT_SITE_URL,
        "snapshot_count": _safe_int(data.get("snapshot_count"), 1),
        "has_24h_delta": bool(data.get("has_24h_delta", False)),
        "has_7d_delta": bool(data.get("has_7d_delta", False)),
        "stats": stats,
        "categories": categories,
        "top_100": top_100,
        "trending": trending,
        "everyday_ai": everyday_ai,
        "github_models": github_models,
        "hf_models": hf_models,
        "movers": movers,
        "history_dates": history_dates,
    }


def build_site_data(data: dict[str, Any], docs_dir: Path) -> Path:
    """Write compact ``docs/data.json`` and ensure ``docs/.nojekyll`` exists.

    Parameters
    ----------
    data:
        Dataset dictionary matching the ``data/latest.json`` schema contract.
    docs_dir:
        Target GitHub Pages directory (typically ``<repo>/docs``).

    Returns
    -------
    Path
        Absolute or relative path to the written ``docs/data.json`` file.
    """
    docs_path = Path(docs_dir)
    docs_path.mkdir(parents=True, exist_ok=True)

    nojekyll_path = docs_path / ".nojekyll"
    if not nojekyll_path.exists():
        nojekyll_path.write_text("", encoding="utf-8")

    payload = normalize_site_payload(data)
    output_path = docs_path / "data.json"
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    output_path.write_text(f"{serialized}\n", encoding="utf-8")
    return output_path


def build_site_data_from_file(latest_json: Path, docs_dir: Path) -> Path:
    """Load ``latest_json`` from disk and emit ``docs/data.json``."""
    raw = json.loads(Path(latest_json).read_text(encoding="utf-8"))
    return build_site_data(raw, docs_dir)


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build docs/data.json from data/latest.json."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/latest.json"),
        help="Path to latest.json dataset.",
    )
    parser.add_argument(
        "--docs-dir",
        type=Path,
        default=Path("docs"),
        help="Target GitHub Pages docs directory.",
    )
    args = parser.parse_args(argv)
    out = build_site_data_from_file(args.input, args.docs_dir)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
