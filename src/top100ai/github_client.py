"""Pure-stdlib GitHub REST API client with token resolution and rate-limit handling."""

from __future__ import annotations

import json
import logging
import os
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from typing import Any

from .config import GITHUB_API_BASE, SEED_REPOS, USER_AGENT, build_search_queries

logger = logging.getLogger(__name__)


class RateLimitError(RuntimeError):
    """Raised when GitHub API rate limit cannot be waited out within budget."""


def resolve_github_token(explicit_token: str | None = None) -> str | None:
    """Resolve GitHub API token in strict priority order:
    1. explicit_token parameter
    2. GITHUB_TOKEN env var
    3. GH_TOKEN env var
    4. `gh auth token` CLI subprocess fallback
    5. None (unauthenticated)
    """
    if explicit_token and explicit_token.strip():
        return explicit_token.strip()

    for env_key in ("GITHUB_TOKEN", "GH_TOKEN"):
        val = os.environ.get(env_key, "").strip()
        if val:
            return val

    try:
        proc = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            tok = (proc.stdout or "").strip()
            if tok:
                return tok
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass

    return None


class GitHubClient:
    """Resilient pure-stdlib GitHub REST API v3 client."""

    def __init__(
        self,
        token: str | None = None,
        timeout: float = 15.0,
        max_wait_seconds: float = 65.0,
        search_delay: float | None = None,
        core_delay: float | None = None,
    ) -> None:
        self.token = resolve_github_token(token)
        self.timeout = timeout
        self.max_wait_seconds = max_wait_seconds
        self.search_delay = (
            search_delay if search_delay is not None else (0.7 if self.token else 2.5)
        )
        self.core_delay = (
            core_delay if core_delay is not None else (0.08 if self.token else 0.5)
        )
        self.search_remaining: int | None = None
        self.core_remaining: int | None = None

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": USER_AGENT,
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _update_rate_headers(self, headers: Any, is_search: bool) -> None:
        if headers is None:
            return
        raw_rem = headers.get("X-RateLimit-Remaining")
        if raw_rem is not None:
            try:
                rem = int(raw_rem)
                if is_search:
                    self.search_remaining = rem
                else:
                    self.core_remaining = rem
            except ValueError:
                pass

    def _compute_retry_wait(self, headers: Any, attempt: int) -> float:
        if headers is not None:
            retry_after = headers.get("Retry-After")
            if retry_after:
                try:
                    return max(float(retry_after), 1.0)
                except ValueError:
                    pass
            remaining = headers.get("X-RateLimit-Remaining")
            reset_ts = headers.get("X-RateLimit-Reset")
            if remaining == "0" and reset_ts:
                try:
                    wait = float(reset_ts) - time.time() + 1.5
                    return max(wait, 1.0)
                except ValueError:
                    pass
        return min(2.0 ** (attempt + 1), 15.0)

    def _request_json(
        self,
        url: str,
        *,
        is_search: bool = False,
        allow_404: bool = False,
        max_retries: int = 3,
    ) -> Any:
        req = urllib.request.Request(url, headers=self._headers(), method="GET")
        for attempt in range(max_retries):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    self._update_rate_headers(resp.headers, is_search=is_search)
                    body = resp.read().decode("utf-8", errors="replace")
                    return json.loads(body)
            except urllib.error.HTTPError as exc:
                self._update_rate_headers(exc.headers, is_search=is_search)
                status = exc.code
                if allow_404 and status in (404, 410, 451):
                    return None
                if status in (403, 429):
                    wait = self._compute_retry_wait(exc.headers, attempt)
                    if wait <= self.max_wait_seconds and attempt < max_retries - 1:
                        logger.warning(
                            "GitHub rate limit (HTTP %d); sleeping %.1fs before retry",
                            status,
                            wait,
                        )
                        time.sleep(wait)
                        continue
                    raise RateLimitError(
                        f"GitHub API rate limit exceeded (HTTP {status}, reset wait {wait:.0f}s)"
                    ) from exc
                if status >= 500 and attempt < max_retries - 1:
                    time.sleep(min(2.0 ** attempt, 8.0))
                    continue
                if status == 422:
                    logger.warning("GitHub API rejected query (HTTP 422): %s", url)
                    return None
                logger.warning("GitHub API HTTP %d for %s", status, url)
                return None
            except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
                if attempt < max_retries - 1:
                    time.sleep(min(2.0 ** attempt, 6.0))
                    continue
                logger.warning("GitHub API request failed for %s: %s", url, exc)
                return None
        return None

    def search_repositories(
        self,
        query: str,
        *,
        per_page: int = 100,
        sort: str = "stars",
        order: str = "desc",
        page: int = 1,
    ) -> list[dict[str, Any]]:
        """Execute a single GitHub repository search query."""
        params = urllib.parse.urlencode(
            {
                "q": query,
                "sort": sort,
                "order": order,
                "per_page": min(max(int(per_page), 1), 100),
                "page": max(int(page), 1),
            }
        )
        url = f"{GITHUB_API_BASE}/search/repositories?{params}"
        payload = self._request_json(url, is_search=True)
        if not isinstance(payload, dict):
            return []
        items = payload.get("items")
        return items if isinstance(items, list) else []

    def get_repository(self, full_name: str) -> dict[str, Any] | None:
        """Fetch live metadata for a single repository (follows redirects automatically)."""
        owner, _, repo = full_name.partition("/")
        if not owner or not repo:
            return None
        url = (
            f"{GITHUB_API_BASE}/repos/"
            f"{urllib.parse.quote(owner, safe='')}/{urllib.parse.quote(repo, safe='')}"
        )
        payload = self._request_json(url, is_search=False, allow_404=True)
        return payload if isinstance(payload, dict) and payload.get("full_name") else None

    def fetch_all_candidates(
        self,
        today: date,
        seed_repos: tuple[str, ...] = SEED_REPOS,
    ) -> list[dict[str, Any]]:
        """Run all targeted search queries + seed watchlist, deduplicated by full_name."""
        by_key: dict[str, dict[str, Any]] = {}

        def _store(repo: dict[str, Any]) -> None:
            fn = str(repo.get("full_name") or "").strip()
            if not fn:
                return
            key = fn.lower()
            existing = by_key.get(key)
            if existing is None or int(repo.get("stargazers_count") or 0) >= int(
                existing.get("stargazers_count") or 0
            ):
                by_key[key] = repo

        queries = build_search_queries(today)
        for idx, spec in enumerate(queries):
            if idx > 0 and self.search_delay > 0:
                time.sleep(self.search_delay)
            try:
                items = self.search_repositories(
                    str(spec["q"]),
                    per_page=int(spec.get("per_page", 100)),
                    sort=str(spec.get("sort", "stars")),
                )
            except RateLimitError as exc:
                logger.warning("Stopping search loop early due to rate limit: %s", exc)
                break
            for item in items:
                if isinstance(item, dict):
                    _store(item)

        # Fetch iconic seed repos missing from search hits (uses Core API quota).
        min_core_buffer = 25 if self.token else 15
        for seed in seed_repos:
            if seed.lower() in by_key:
                continue
            if self.core_remaining is not None and self.core_remaining <= min_core_buffer:
                logger.warning(
                    "Core API remaining=%d; skipping remaining seed fetches.",
                    self.core_remaining,
                )
                break
            if self.core_delay > 0:
                time.sleep(self.core_delay)
            try:
                repo = self.get_repository(seed)
            except RateLimitError as exc:
                logger.warning("Stopping seed fetch due to rate limit: %s", exc)
                break
            if repo is not None:
                _store(repo)

        return list(by_key.values())
