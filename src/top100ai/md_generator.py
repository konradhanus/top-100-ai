"""Bilingual (English + Polish) Markdown generator for top-100-ai.

Pure Python 3.12 standard library implementation that converts ``data/latest.json``
into richly interlinked Markdown rankings, category pages, daily digests, and
bilingual README hubs across the repository.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import posixpath
import re
from typing import Any
from urllib.parse import quote

DEFAULT_REPO_URL = "https://github.com/konradhanus/top-100-ai"
DEFAULT_SITE_URL = "https://konradhanus.github.io/top-100-ai/"

CANONICAL_CATEGORIES: tuple[dict[str, str], ...] = (
    {
        "slug": "agents-automation",
        "icon": "🤖",
        "name_en": "AI Agents & Automation",
        "name_pl": "Agenci AI i Automatyzacja",
        "desc_en": "Autonomous AI agents, multi-agent frameworks, MCP servers, and workflow automation.",
        "desc_pl": "Autonomiczni agenci AI, frameworki wieloagentowe, serwery MCP i automatyzacja procesów.",
    },
    {
        "slug": "chat-assistants",
        "icon": "💬",
        "name_en": "Chatbots, UI & Everyday Assistants",
        "name_pl": "Chatboty, Interfejsy i Asystenci",
        "desc_en": "Ready-to-use chat interfaces, desktop AI clients, and personal everyday assistants.",
        "desc_pl": "Gotowe interfejsy czatu, aplikacje desktopowe i osobiści asystenci AI na co dzień.",
    },
    {
        "slug": "coding-devtools",
        "icon": "💻",
        "name_en": "Coding & Developer Tools",
        "name_pl": "Programowanie i Narzędzia Dev",
        "desc_en": "AI coding assistants, terminal agents, IDE copilots, and developer productivity tools.",
        "desc_pl": "Asystenci kodowania AI, agenci terminalowi, narzędzia IDE i wsparcie programistów.",
    },
    {
        "slug": "models-local-llm",
        "icon": "🧠",
        "name_en": "Open Models & Local LLM Runners",
        "name_pl": "Otwarte Modele i Lokalne LLM",
        "desc_en": "Open-weight LLMs, local inference engines, quantization tools, and self-hosted runners.",
        "desc_pl": "Otwarte modele językowe, silniki lokalnej inferencji, kwantyzacja i uruchamianie offline.",
    },
    {
        "slug": "image-video-audio",
        "icon": "🎨",
        "name_en": "Image, Video & Audio AI",
        "name_pl": "AI do Obrazu, Wideo i Dźwięku",
        "desc_en": "Generative image studios, video synthesis, speech recognition, TTS, and music AI.",
        "desc_pl": "Generowanie obrazów i wideo, rozpoznawanie mowy, synteza głosu (TTS) oraz muzyka AI.",
    },
    {
        "slug": "rag-productivity",
        "icon": "📚",
        "name_en": "RAG, Knowledge & Productivity",
        "name_pl": "RAG, Wiedza i Produktywność",
        "desc_en": "Document Q&A, knowledge bases, vector search, note-taking, and research workflows.",
        "desc_pl": "Praca z dokumentami, bazy wiedzy, wyszukiwanie wektorowe, notatki i organizacja wiedzy.",
    },
    {
        "slug": "frameworks-mlops",
        "icon": "⚙️",
        "name_en": "Frameworks, Fine-Tuning & MLOps",
        "name_pl": "Frameworki, Trenowanie i MLOps",
        "desc_en": "Core deep learning frameworks, fine-tuning suites, evaluation, and model serving ops.",
        "desc_pl": "Główne frameworki ML/DL, dostrajanie modeli (fine-tuning), ewaluacja i MLOps.",
    },
    {
        "slug": "multimodal-vision",
        "icon": "🔬",
        "name_en": "Multimodal, Vision & Robotics",
        "name_pl": "Multimodalność, Wizja i Robotyka",
        "desc_en": "Computer vision, OCR, multimodal understanding, embodied AI, and robotics stacks.",
        "desc_pl": "Wizja komputerowa, OCR, modele multimodalne, embodied AI oraz robotyka.",
    },
)

CANONICAL_SLUGS: tuple[str, ...] = tuple(c["slug"] for c in CANONICAL_CATEGORIES)

_DAILY_FILE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.md$")
_BARE_DOMAIN_RE = re.compile(
    r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?)+(?:/[^\s]*)?$"
)
_WHITESPACE_RE = re.compile(r"\s+")

UI: dict[str, dict[str, str]] = {
    "en": {
        "lang_self": "🇬🇧 English",
        "lang_other": "🇵🇱 Polski",
        "other_lang": "pl",
        "hub_title": "🏆 Top 100 AI Projects on GitHub",
        "hub_subtitle": (
            "An automated, daily-updated directory of the most popular, fastest-growing, and most practical "
            "open-source AI projects on GitHub — plus trending open models from Hugging Face."
        ),
        "hub_intro": (
            "Every day via GitHub Actions, this repository scans GitHub and Hugging Face, filters out pure link lists "
            "and archived spam, tracks star growth over time, classifies every project into 8 clear AI domains, and "
            "publishes bilingual **English & Polish** rankings alongside a searchable interactive web app."
        ),
        "badge_updated_label": "Updated",
        "badge_tracked_label": "Top 100 AI Projects",
        "badge_auto_label": "Auto-Updated",
        "badge_auto_msg": "Daily via GitHub Actions",
        "badge_web_label": "Interactive Web App",
        "badge_web_msg": "Explore Live",
        "badge_license_label": "License",
        "badge_alt_updated": "Updated",
        "badge_alt_tracked": "Top 100 AI Projects",
        "badge_alt_auto": "Auto-Updated Daily",
        "badge_alt_web": "Interactive Web App",
        "badge_alt_license": "License",
        "nav_home": "🏠 Home",
        "nav_top100": "🏆 Top 100",
        "nav_trending": "🚀 Fastest Growing",
        "nav_everyday": "✨ Everyday AI",
        "nav_models": "🧠 Open Models",
        "nav_categories": "📂 Categories",
        "nav_daily": "📰 Daily Digest",
        "nav_archive": "🗂️ Archive",
        "nav_webapp": "🌐 Interactive Web App",
        "cat_anchor": "categories",
        "kpi_tracked": "Tracked AI Projects",
        "kpi_stars": "Top 100 Combined Stars",
        "kpi_everyday": "Everyday AI Tools",
        "kpi_models": "Open Models (GH + HF)",
        "kpi_snapshots": "Daily Snapshots",
        "kpi_updated": "Last Updated",
        "sec_categories": "📂 Browse by AI Category",
        "sec_categories_note": "Jump straight into any of the 8 core AI domains. Every category page lists all primary and cross-listed projects, top risers, and related tools.",
        "sec_top15": "🏆 Top 15 Most Popular AI Projects",
        "sec_top15_cta": "→ View the full Top 100 AI Projects ranking",
        "sec_trending10": "🚀 Top 10 Fastest Growing & Rising Stars",
        "sec_trending_cta": "→ View all {count} Fastest Growing AI Projects & New Surging repos",
        "sec_everyday8": "✨ Everyday AI Picks — AI Tools That Make Life Easier",
        "sec_everyday_intro": "Practical, ready-to-use AI apps, chat UIs, local LLM runners, voice/image studios, and coding assistants you can start using today.",
        "sec_everyday_cta": "→ Browse all {count} {tools_word} in Everyday AI Picks",
        "sec_models": "🧠 Open AI Models & Local Runners Spotlight",
        "sec_models_gh": "Top Open Models & Local Runners on GitHub",
        "sec_models_hf": "Trending Open Models on Hugging Face",
        "sec_models_cta": "→ Explore full Open Models & Hugging Face leaderboard",
        "sec_daily": "📰 Daily Digest & Snapshot Archive",
        "sec_daily_desc": "Every daily run records a timestamped snapshot so you can track new Top 100 entrants, daily star gainers, and category trends over time.",
        "sec_daily_today": "Today's Daily Digest",
        "sec_daily_archive": "Browse Full Daily Archive",
        "sec_methodology": "⚙️ How It Works & Methodology",
        "methodology_bullets": (
            "- **Multi-Query Discovery:** Combines targeted GitHub REST Search queries across core AI/LLM/agent/GenAI topics with a curated watchlist of landmark open-source AI projects and live Hugging Face trending models.\n"
            "- **Real-Tool Quality Filter:** Automatically excludes pure link collections (`awesome-*`), reading lists, empty repos, and archived spam so every slot highlights usable software, frameworks, or open models.\n"
            "- **Daily Growth Tracking:** Commits daily compact snapshots (`data/snapshots/YYYY-MM-DD.json`) to compute exact 24h and 7d star deltas, falling back transparently to star velocity (`⭐/day`) + recency momentum on initial snapshots.\n"
            "- **Deterministic Classification & Bilingual Output:** Maps every project into 8 canonical categories (primary + secondary tags), flags practical everyday tools and open models, links related projects, and generates clean English & Polish Markdown + static web data using pure Python 3.12 stdlib."
        ),
        "sec_contribute": "🤝 How to Use & Contribute",
        "contribute_text": (
            "- **Explore interactively:** Open the [Interactive Web App]({site_url}) to search, filter by category/language, sort by velocity or stars, and switch EN/PL live.\n"
            "- **Read directly on GitHub:** Bookmark this README or jump into any category page under `rankings/en/` (or `rankings/pl/` for Polish).\n"
            "- **Run locally:** Clone the repo and execute `python scripts/run_daily.py --validate-links` (Python 3.12+, zero third-party runtime dependencies).\n"
            "- **Suggest a project or improve translations:** Read the [Contributing Guide]({contributing_url}), open an [Issue]({issues_url}), or inspect the daily workflow in [GitHub Actions]({actions_url}). Licensed under the [MIT License]({license_url})."
        ),
        "col_rank": "#",
        "col_project": "Project",
        "col_tool": "Tool",
        "col_links": "Links",
        "col_category": "Category",
        "col_projects_count": "Projects",
        "col_focus": "Focus",
        "col_top3": "Top 3 Projects",
        "col_stars": "Stars",
        "col_delta_1d": "24h Δ",
        "col_delta_7d": "7d Δ",
        "col_velocity": "Velocity",
        "col_rising": "Rising Score",
        "col_created": "Created",
        "col_age": "Age",
        "col_language": "Language",
        "col_license": "License",
        "col_desc": "Description",
        "col_helps_with": "How It Helps",
        "col_related": "Related Projects",
        "col_scope": "Scope",
        "col_model": "Model",
        "col_author": "Author",
        "col_task": "Task",
        "col_likes": "Likes",
        "col_downloads": "Downloads",
        "col_tags": "Tags",
        "col_date": "Date",
        "col_report": "Digest Report",
        "col_other_lang": "Polish Version",
        "col_share": "Share",
        "col_leader": "Top Project",
        "col_metric": "Metric",
        "col_value": "Value",
        "vel_unit": "⭐/day",
        "day1_velocity_note": (
            "> **Growth Mode (Velocity):** Showing initial baseline snapshot (`#{count}`). "
            "Rising rankings currently combine star velocity (`⭐/day`) and recency momentum; "
            "exact `24h Δ` and `7d Δ` star deltas activate automatically from snapshot `#2` onward."
        ),
        "delta_active_note": (
            "> **Growth Mode (Live Snapshots):** Tracking live daily star deltas across `{count}` recorded snapshots "
            "alongside long-term star velocity (`⭐/day`)."
        ),
        "top100_title": "🏆 Top 100 Most Popular AI Projects on GitHub",
        "top100_subtitle": "The 100 highest-starred active, usable open-source AI repositories on GitHub as of **{date}**.",
        "trending_title": "🚀 Fastest Growing & Rising AI Projects",
        "trending_subtitle": "The {count} fastest-rising AI repositories ranked by live growth momentum and star velocity as of **{date}**.",
        "trending_new_title": "🔥 New & Surging (<180 Days Old)",
        "trending_new_intro": "Breakout AI repositories created within the last 180 days that are already attracting rapid community adoption.",
        "trending_new_empty": "_No tracked repositories under 180 days old appeared in today's snapshot._",
        "everyday_title": "✨ Everyday AI Picks — Practical Tools That Make Life Easier",
        "everyday_subtitle": (
            "Hand-filtered practical AI apps, chat UIs, local LLM runners, voice/image studios, document assistants, "
            "and coding copilots you can install and use right away — {tools_phrase} as of **{date}**."
        ),
        "everyday_jump": "**Jump to section:**",
        "everyday_empty": "_No everyday AI tools matched in today's snapshot._",
        "everyday_view_cat": "View all projects in {name} →",
        "models_title": "🧠 Open AI Models & Local Runners",
        "models_subtitle": "Leading open-weight AI models, local inference engines on GitHub, and live trending models on Hugging Face as of **{date}**.",
        "models_gh_title": "1. Top Open-Source AI Models & Local Runners on GitHub",
        "models_gh_empty": "_No GitHub model repositories matched in today's snapshot._",
        "models_hf_title": "2. Trending Open AI Models on Hugging Face",
        "models_hf_empty": "_Hugging Face trending models were unavailable during this snapshot run and will refresh on the next scheduled update._",
        "cat_switch_label": "**Categories:**",
        "cat_stats": "**{total} {total_word}** ({primary} primary · {secondary} cross-listed) · **{stars} combined stars** · Updated **{date}**",
        "cat_legend": "_Legend: `★ Primary` projects belong primarily to this domain; `↗` entries are cross-listed here from another primary category._",
        "cat_rising_title": "🚀 Fastest Growing in {name}",
        "cat_all_title": "📋 All Tracked Projects in {name}",
        "cat_empty": "_No tracked projects are currently assigned to this category._",
        "cat_explore_other": "🧭 Explore Other AI Categories",
        "scope_primary": "★ Primary",
        "daily_title": "📰 Daily AI Digest — {date}",
        "daily_subtitle": "Daily snapshot summary of the Top 100 AI GitHub landscape, fastest movers, and category distribution.",
        "daily_metrics_title": "📊 Snapshot Overview",
        "daily_gainers_title": "🚀 Biggest Gainers & Movers",
        "daily_new_title": "🆕 New Entries in Top 100",
        "daily_new_day1": "_Baseline snapshot `#1` — new Top 100 entrants will be highlighted automatically starting from the next daily snapshot._",
        "daily_new_none": "_No new repositories entered the Top 100 compared to the previous snapshot._",
        "daily_top10_title": "🏆 Top 10 AI Projects of the Day",
        "daily_dist_title": "📂 Category Distribution Snapshot",
        "daily_growth_mode_label": "Growth Tracking Mode",
        "daily_mode_7d": "24h & 7d Snapshot Deltas",
        "daily_mode_24h": "24h Snapshot Deltas + Velocity",
        "daily_mode_vel": "Velocity Mode (Baseline Snapshot)",
        "daily_generated_label": "Generated At (UTC)",
        "archive_title": "🗂️ Daily Digest Archive",
        "archive_subtitle": "Chronological archive of all daily AI Top 100 snapshots ({reports_phrase}, latest: **{date}**).",
        "archive_latest_badge": "*(Latest)*",
        "archive_digest_link": "📰 Daily Digest — {date}",
        "website_label": "Website",
        "github_label": "GitHub",
        "back_to_top": "↑ Back to Top",
        "footer_generated": "Auto-generated on `{generated_at}` by `top-100-ai`",
        "age_day": "d",
        "age_month": "mo",
        "age_year": "yr",
        "no_data": "—",
        "projects_word": "projects",
    },
    "pl": {
        "lang_self": "🇵🇱 Polski",
        "lang_other": "🇬🇧 English",
        "other_lang": "en",
        "hub_title": "🏆 Top 100 Projektów AI na GitHubie",
        "hub_subtitle": (
            "Automatyczny, codziennie aktualizowany katalog najpopularniejszych, najszybciej rosnących i najbardziej "
            "praktycznych projektów open-source AI na GitHubie — wraz z najpopularniejszymi otwartymi modelami z Hugging Face."
        ),
        "hub_intro": (
            "Każdego dnia GitHub Actions skanuje GitHuba oraz Hugging Face, odfiltrowuje puste listy linków i porzucone "
            "repozytoria, śledzi przyrost gwiazdek w czasie, przypisuje projekty do 8 przejrzystych kategorii AI i publikuje "
            "dwujęzyczne rankingi (**Polski i English**) oraz szybką interaktywną aplikację webową."
        ),
        "badge_updated_label": "Aktualizacja",
        "badge_tracked_label": "Top 100 AI",
        "badge_auto_label": "Automatyzacja",
        "badge_auto_msg": "Codziennie (GitHub Actions)",
        "badge_web_label": "Aplikacja Webowa",
        "badge_web_msg": "Otwórz ranking",
        "badge_license_label": "Licencja",
        "badge_alt_updated": "Data aktualizacji",
        "badge_alt_tracked": "Śledzone projekty AI",
        "badge_alt_auto": "Aktualizowane codziennie",
        "badge_alt_web": "Interaktywna aplikacja webowa",
        "badge_alt_license": "Licencja MIT",
        "nav_home": "🏠 Strona główna",
        "nav_top100": "🏆 Top 100",
        "nav_trending": "🚀 Najszybciej rosnące",
        "nav_everyday": "✨ AI na co dzień",
        "nav_models": "🧠 Otwarte modele",
        "nav_categories": "📂 Kategorie",
        "nav_daily": "📰 Raport dzienny",
        "nav_archive": "🗂️ Archiwum",
        "nav_webapp": "🌐 Aplikacja webowa",
        "cat_anchor": "kategorie",
        "kpi_tracked": "Śledzone projekty AI",
        "kpi_stars": "Łącznie gwiazdek (Top 100)",
        "kpi_everyday": "Narzędzia AI na co dzień",
        "kpi_models": "Otwarte modele (GH + HF)",
        "kpi_snapshots": "Zapisane snapshoty",
        "kpi_updated": "Ostatnia aktualizacja",
        "sec_categories": "📂 Kategorie projektów AI",
        "sec_categories_note": "Przejdź bezpośrednio do jednej z 8 głównych dziedzin AI. Każda strona kategorii zawiera projekty główne i powiązane, najszybciej rosnące narzędzia oraz linki pokrewne.",
        "sec_top15": "🏆 Top 15 Najpopularniejszych Projektów AI",
        "sec_top15_cta": "→ Zobacz pełny ranking Top 100 projektów AI",
        "sec_trending10": "🚀 Top 10 Najszybciej Rosnących Projektów AI",
        "sec_trending_cta": "→ Zobacz wszystkie {count} najszybciej rosnących projektów i nowe hity",
        "sec_everyday8": "✨ Wybory AI na co dzień — Narzędzia AI ułatwiające codzienność",
        "sec_everyday_intro": "Praktyczne, gotowe do użycia aplikacje AI, interfejsy czatu, lokalne uruchamianie modeli LLM, narzędzia do głosu, grafiki, dokumentów i kodowania.",
        "sec_everyday_cta": "→ Przeglądaj wszystkie {count} {tools_word} AI na co dzień",
        "sec_models": "🧠 Otwarte modele AI i lokalne uruchamianie",
        "sec_models_gh": "Najpopularniejsze otwarte modele i silniki lokalne na GitHubie",
        "sec_models_hf": "Zyskujące popularność otwarte modele na Hugging Face",
        "sec_models_cta": "→ Zobacz pełne zestawienie otwartych modeli (GitHub + Hugging Face)",
        "sec_daily": "📰 Raport dzienny i archiwum snapshotów",
        "sec_daily_desc": "Każde codzienne uruchomienie zapisuje snapshot z datą, co pozwala śledzić nowe wejścia do Top 100, największe dobowe wzrosty i trendy w kategoriach.",
        "sec_daily_today": "Dzisiejszy raport dzienny",
        "sec_daily_archive": "Przeglądaj pełne archiwum raportów",
        "sec_methodology": "⚙️ Jak to działa i metodologia",
        "methodology_bullets": (
            "- **Wielowątkowe odkrywanie:** Łączy celowane zapytania do GitHub REST Search API z wyselekcjonowaną listą kluczowych projektów open-source AI oraz bieżącymi trendami z Hugging Face.\n"
            "- **Filtr jakości realnych narzędzi:** Automatycznie wyklucza zwykłe listy linków (`awesome-*`), zbiory artykułów, puste repozytoria i zarchiwizowany spam, aby każde miejsce zajmowało użyteczne oprogramowanie, framework lub otwarty model.\n"
            "- **Codzienne śledzenie wzrostów:** Zapisuje codzienne snapshoty (`data/snapshots/YYYY-MM-DD.json`), wyliczając dokładne przyrosty 24h i 7d — a przy pierwszym snapshotcie przejrzyście prezentuje tempo przyrostu gwiazdek (`⭐/dz.`) oraz dynamikę nowości.\n"
            "- **Deterministyczna klasyfikacja i dwujęzyczność:** Przypisuje projekty do 8 kanonicznych kategorii (główna + dodatkowe), oznacza praktyczne narzędzia codzienne i otwarte modele, łączy powiązane projekty oraz generuje raporty PL/EN i dane dla strony w czystym Pythonie 3.12 stdlib."
        ),
        "sec_contribute": "🤝 Jak korzystać i współtworzyć",
        "contribute_text": (
            "- **Przeglądaj interaktywnie:** Otwórz [Interaktywną aplikację webową]({site_url}), aby wyszukiwać projekty, filtrować po kategorii i języku, sortować po tempie wzrostu oraz przełączać język PL/EN.\n"
            "- **Czytaj bezpośrednio na GitHubie:** Dodaj to repozytorium do zakładek lub przejdź od razu do stron kategorii w `rankings/pl/` (lub `rankings/en/` po angielsku).\n"
            "- **Uruchom lokalnie:** Sklonuj repozytorium i wykonaj `python scripts/run_daily.py --validate-links` (Python 3.12+, zero zewnętrznych zależności uruchomieniowych).\n"
            "- **Zaproponuj projekt lub popraw tłumaczenie:** Zajrzyj do [Przewodnika współtworzenia]({contributing_url}), zgłoś [Issue]({issues_url}) lub sprawdź codzienny przebieg w [GitHub Actions]({actions_url}). Projekt udostępniany na licencji [MIT]({license_url})."
        ),
        "col_rank": "#",
        "col_project": "Projekt",
        "col_tool": "Narzędzie",
        "col_links": "Linki",
        "col_category": "Kategoria",
        "col_projects_count": "Projekty",
        "col_focus": "Zakres",
        "col_top3": "Top 3 projekty",
        "col_stars": "Gwiazdki",
        "col_delta_1d": "Zmiana 24h",
        "col_delta_7d": "Zmiana 7d",
        "col_velocity": "Tempo",
        "col_rising": "Indeks wzrostu",
        "col_created": "Utworzono",
        "col_age": "Wiek",
        "col_language": "Język",
        "col_license": "Licencja",
        "col_desc": "Opis",
        "col_helps_with": "W czym pomaga",
        "col_related": "Powiązane projekty",
        "col_scope": "Rola",
        "col_model": "Model",
        "col_author": "Autor",
        "col_task": "Zadanie",
        "col_likes": "Polubienia",
        "col_downloads": "Pobrania",
        "col_tags": "Tagi",
        "col_date": "Data",
        "col_report": "Raport dzienny",
        "col_other_lang": "Wersja angielska",
        "col_share": "Udział",
        "col_leader": "Lider kategorii",
        "col_metric": "Metryka",
        "col_value": "Wartość",
        "vel_unit": "⭐/dz.",
        "day1_velocity_note": (
            "> **Tryb wzrostu (Tempo):** Wyświetlany jest snapshot bazowy (`#{count}`). "
            "Ranking wzrostowy łączy tempo przyrostu gwiazdek (`⭐/dz.` — gwiazdek dziennie) oraz dynamikę nowych projektów; "
            "dokładne delty `24h` i `7d` aktywują się automatycznie od snapshotu `#2`."
        ),
        "delta_active_note": (
            "> **Tryb wzrostu (Dzienne snapshoty):** Prezentowane są bieżące dobowe przyrosty gwiazdek na podstawie "
            "`{count}` zapisanych snapshotów wraz z długoterminowym tempem przyrostu (`⭐/dz.`)."
        ),
        "top100_title": "🏆 Top 100 Najpopularniejszych Projektów AI na GitHubie",
        "top100_subtitle": "100 najwyżej ocenianych aktywnych i użytecznych projektów open-source AI na GitHubie — stan na **{date}**.",
        "trending_title": "🚀 Najszybciej Rosnące Projekty AI",
        "trending_subtitle": "{count} najszybciej zyskujących popularność repozytoriów AI według bieżącej dynamiki i tempa przyrostu gwiazdek — stan na **{date}**.",
        "trending_new_title": "🔥 Nowe i błyskawicznie rosnące (<180 dni)",
        "trending_new_intro": "Świeże repozytoria AI utworzone w ciągu ostatnich 180 dni, które już zdobywają błyskawiczną popularność wśród społeczności.",
        "trending_new_empty": "_W dzisiejszym zestawieniu brak śledzonych repozytoriów młodszych niż 180 dni._",
        "everyday_title": "✨ Narzędzia AI na co dzień — Praktyczne aplikacje ułatwiające pracę i życie",
        "everyday_subtitle": (
            "Wyselekcjonowane, gotowe do użycia aplikacje AI, interfejsy czatu, lokalne uruchamianie LLM, studia audio/wideo/obrazu, "
            "asystenci dokumentów i narzędzia do kodowania — {tools_phrase} na dzień **{date}**."
        ),
        "everyday_jump": "**Przejdź do sekcji:**",
        "everyday_empty": "_W dzisiejszym zestawieniu brak dopasowanych narzędzi AI na co dzień._",
        "everyday_view_cat": "Zobacz wszystkie projekty w kategorii {name} →",
        "models_title": "🧠 Otwarte Modele AI i Lokalne Silniki LLM",
        "models_subtitle": "Czołowe otwarte modele AI i narzędzia do lokalnego uruchamiania na GitHubie oraz najpopularniejsze modele na Hugging Face — stan na **{date}**.",
        "models_gh_title": "1. Najpopularniejsze otwarte modele i silniki lokalne na GitHubie",
        "models_gh_empty": "_W dzisiejszym zestawieniu brak dopasowanych repozytoriów modeli na GitHubie._",
        "models_hf_title": "2. Zyskujące popularność otwarte modele na Hugging Face",
        "models_hf_empty": "_Dane o trendujących modelach z Hugging Face były chwilowo niedostępne podczas generowania snapshotu i zostaną odświeżone w kolejnej aktualizacji._",
        "cat_switch_label": "**Kategorie:**",
        "cat_stats": "**{total} {total_word}** ({primary} {primary_word} · {secondary} {secondary_word}) · **{stars} łącznie gwiazdek** · Aktualizacja: **{date}**",
        "cat_legend": "_Legenda: projekty `★ Główna` należą bezpośrednio do tej dziedziny; pozycje `↗` są tu dodatkowo podlinkowane z innej kategorii głównej._",
        "cat_rising_title": "🚀 Najszybciej rosnące w kategorii: {name}",
        "cat_all_title": "📋 Wszystkie śledzone projekty w kategorii: {name}",
        "cat_empty": "_Obecnie żaden śledzony projekt nie jest przypisany do tej kategorii._",
        "cat_explore_other": "🧭 Odkryj pozostałe kategorie AI",
        "scope_primary": "★ Główna",
        "daily_title": "📰 Dzienny Raport AI — {date}",
        "daily_subtitle": "Codzienne podsumowanie rankingu Top 100 AI na GitHubie, największych wzrostów oraz rozkładu kategorii.",
        "daily_metrics_title": "📊 Podsumowanie snapshotu",
        "daily_gainers_title": "🚀 Największe wzrosty dnia",
        "daily_new_title": "🆕 Nowe wejścia do Top 100",
        "daily_new_day1": "_Pierwszy snapshot bazowy `#1` — nowe wejścia do Top 100 będą wyróżniane automatycznie od kolejnego dnia._",
        "daily_new_none": "_Brak nowych projektów wchodzących do Top 100 względem poprzedniego snapshotu._",
        "daily_top10_title": "🏆 Top 10 projektów AI dnia",
        "daily_dist_title": "📂 Rozkład według kategorii",
        "daily_growth_mode_label": "Tryb śledzenia wzrostów",
        "daily_mode_7d": "Delty ze snapshotów 24h i 7d",
        "daily_mode_24h": "Delty ze snapshotów 24h + tempo",
        "daily_mode_vel": "Tryb tempa wzrostu (snapshot bazowy)",
        "daily_generated_label": "Wygenerowano (UTC)",
        "archive_title": "🗂️ Archiwum raportów dziennych",
        "archive_subtitle": "Chronologiczny indeks wszystkich dziennych snapshotów Top 100 AI ({reports_phrase}, najnowszy: **{date}**).",
        "archive_latest_badge": "*(Najnowszy)*",
        "archive_digest_link": "📰 Raport dzienny — {date}",
        "website_label": "Strona",
        "github_label": "GitHub",
        "back_to_top": "↑ Powrót na górę",
        "footer_generated": "Wygenerowano automatycznie `{generated_at}` przez `top-100-ai`",
        "age_day": "dni",
        "age_month": "mies.",
        "age_year": "l.",
        "no_data": "—",
        "projects_word": "projektów",
    },
}


@dataclass
class _Context:
    """Normalized data bundle shared across all Markdown renderers."""

    data: dict[str, Any]
    root_dir: Path
    date: str
    generated_at: str
    repo_url: str
    site_url: str
    snapshot_count: int
    has_24h_delta: bool
    has_7d_delta: bool
    stats: dict[str, Any]
    categories: list[dict[str, Any]]
    cat_map: dict[str, dict[str, Any]]
    top_100: list[dict[str, Any]]
    trending: list[dict[str, Any]]
    everyday_ai: list[dict[str, Any]]
    github_models: list[dict[str, Any]]
    hf_models: list[dict[str, Any]]
    movers: dict[str, Any]
    repo_index: dict[str, dict[str, Any]] = field(default_factory=dict)
    category_primary: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    category_secondary: dict[str, list[dict[str, Any]]] = field(default_factory=dict)


def _rel_link(from_rel: str, to_rel: str) -> str:
    """Return a POSIX relative path from ``from_rel`` file to ``to_rel`` file."""
    start_dir = posixpath.dirname(from_rel) or "."
    return posixpath.relpath(to_rel, start=start_dir)


def _hub_rel(lang: str) -> str:
    return "README.md" if lang == "en" else "README.pl.md"


def _page_rel(lang: str, page: str) -> str:
    return f"rankings/{lang}/{page}"


def _cat_rel(lang: str, slug: str) -> str:
    return f"rankings/{lang}/categories/{slug}.md"


def _daily_rel(lang: str, date_str: str) -> str:
    return f"rankings/{lang}/daily/{date_str}.md"


def _sanitize_external_url(url: str | None) -> str | None:
    """Normalize an external URL or return ``None`` if unusable/relative."""
    if not url or not isinstance(url, str):
        return None
    cleaned = url.strip()
    if not cleaned:
        return None
    lower = cleaned.lower()
    if lower.startswith(("http://", "https://")):
        safe = cleaned
    elif _BARE_DOMAIN_RE.match(cleaned):
        safe = f"https://{cleaned}"
    else:
        return None
    # Prevent characters that break Markdown inline link syntax `[text](url)`.
    safe = (
        safe.replace(" ", "%20")
        .replace("(", "%28")
        .replace(")", "%29")
        .replace("<", "%3C")
        .replace(">", "%3E")
    )
    return safe


def _normalize_whitespace(text: str | None) -> str:
    if not text:
        return ""
    return _WHITESPACE_RE.sub(" ", str(text)).strip()


def _truncate(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    cutoff = max_len - 1
    candidate = text[:cutoff]
    last_space = candidate.rfind(" ")
    if last_space >= int(max_len * 0.6):
        candidate = candidate[:last_space]
    return candidate.rstrip(" ,;:-") + "…"


def _escape_cell(text: str | None, max_len: int | None = None, empty: str = "—") -> str:
    """Sanitize arbitrary text for safe placement inside a GFM table cell."""
    cleaned = _normalize_whitespace(text)
    if not cleaned:
        return empty
    if max_len is not None and len(cleaned) > max_len:
        cleaned = _truncate(cleaned, max_len)
    cleaned = cleaned.replace("\\", "\\\\")
    cleaned = cleaned.replace("|", "\\|")
    cleaned = cleaned.replace("<", "&lt;").replace(">", "&gt;")
    cleaned = cleaned.replace("[", "\\[").replace("]", "\\]")
    return cleaned


def _escape_link_label(text: str | None, max_len: int | None = None) -> str:
    """Sanitize text used inside `[label](url)` within a Markdown table."""
    return _escape_cell(text, max_len=max_len, empty="repo")


def _code_span(text: str | None, max_len: int = 30) -> str:
    """Render an inline code span safe for placement inside a GFM table cell."""
    cleaned = _normalize_whitespace(text)
    if not cleaned:
        return "—"
    cleaned = cleaned.replace("`", "'")
    if len(cleaned) > max_len:
        cleaned = _truncate(cleaned, max_len)
    cleaned = cleaned.replace("|", "\\|")
    return f"`{cleaned}`"


def _shields_part(text: str) -> str:
    """Escape a shields.io path segment (`-` -> `--`, `_` -> `__`, URL-encoded)."""
    escaped = text.replace("-", "--").replace("_", "__")
    return quote(escaped, safe="")


def _shields_badge(label: str, message: str, color: str, style: str = "flat-square") -> str:
    return (
        f"https://img.shields.io/badge/"
        f"{_shields_part(label)}-{_shields_part(message)}-{color}?style={style}"
    )


def _format_compact(value: int | float | None) -> str:
    if value is None:
        return "—"
    try:
        num = float(value)
    except (TypeError, ValueError):
        return "—"
    abs_num = abs(num)
    if abs_num >= 1_000_000:
        return f"{num / 1_000_000:.2f}M"
    if abs_num >= 100_000:
        return f"{num / 1_000:.1f}k"
    if abs_num >= 1_000:
        return f"{num / 1_000:.1f}k"
    return f"{int(round(num))}"


def _format_int(value: int | float | None, lang: str) -> str:
    if value is None:
        return "—"
    try:
        num = int(round(float(value)))
    except (TypeError, ValueError):
        return "—"
    formatted = f"{num:,}"
    if lang == "pl":
        return formatted.replace(",", " ")
    return formatted


def _format_rank(rank: int | None, fallback: int) -> str:
    num = rank if isinstance(rank, int) and rank > 0 else fallback
    if num == 1:
        return "🥇 1"
    if num == 2:
        return "🥈 2"
    if num == 3:
        return "🥉 3"
    return str(num)


def _format_date(iso_str: str | None) -> str:
    if not iso_str or not isinstance(iso_str, str):
        return "—"
    s = iso_str.strip()
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        return s[:10]
    return _escape_cell(s, max_len=16)


def _plural_en(count: int, singular: str, plural: str) -> str:
    """Select English singular or plural noun form."""
    return singular if abs(count) == 1 else plural


def _plural_pl(count: int, one: str, few: str, many: str) -> str:
    """Select Polish singular (1), few (2-4, 22-24...), or many (0, 5-21...) noun form."""
    n = abs(count)
    if n == 1:
        return one
    if 2 <= (n % 10) <= 4 and not (12 <= (n % 100) <= 14):
        return few
    return many


def _format_age(age_days: int | float | None, lang: str) -> str:
    if age_days is None:
        return "—"
    try:
        days = max(0, int(age_days))
    except (TypeError, ValueError):
        return "—"
    t = UI[lang]
    if days < 45:
        if lang == "pl":
            return f"{days} {_plural_pl(days, 'dzień', 'dni', 'dni')}"
        return f"{days}{t['age_day']}"
    if days < 365:
        months = max(1, round(days / 30.4))
        return f"{months} {t['age_month']}"
    years = days / 365.25
    return f"{years:.1f} {t['age_year']}"


def _format_delta(delta: int | float | None, lang: str) -> str:
    if delta is None:
        return "—"
    try:
        val = int(round(float(delta)))
    except (TypeError, ValueError):
        return "—"
    if val > 0:
        return f"+{_format_int(val, lang)}"
    if val < 0:
        return _format_int(val, lang)
    return "0"


def _format_velocity(stars_per_day: float | int | None, lang: str) -> str:
    if stars_per_day is None:
        return "—"
    try:
        val = float(stars_per_day)
    except (TypeError, ValueError):
        return "—"
    unit = UI[lang]["vel_unit"]
    if val >= 100:
        return f"{val:.0f} {unit}"
    return f"{val:.1f} {unit}"


def _format_growth_cell(repo: dict[str, Any], has_24h_delta: bool, lang: str) -> str:
    if has_24h_delta and repo.get("delta_1d") is not None:
        return f"**{_format_delta(repo.get('delta_1d'), lang)}**"
    return _format_velocity(repo.get("stars_per_day"), lang)


def _repo_description(repo: dict[str, Any], lang: str, max_len: int = 135) -> str:
    primary_key = "description_pl" if lang == "pl" else "description_en"
    fallback_key = "description_en" if lang == "pl" else "description_pl"
    text = repo.get(primary_key) or repo.get(fallback_key) or ""
    return _escape_cell(text, max_len=max_len)


def _repo_url(repo: dict[str, Any]) -> str:
    url = _sanitize_external_url(repo.get("url"))
    if url:
        return url
    full_name = str(repo.get("full_name") or "").strip("/")
    if full_name:
        return f"https://github.com/{full_name}"
    return DEFAULT_REPO_URL


def _render_project_cell(repo: dict[str, Any], include_owner: bool = True) -> str:
    full_name = str(repo.get("full_name") or repo.get("name") or "unknown")
    label_raw = full_name if include_owner else str(repo.get("name") or full_name.split("/")[-1])
    label = _escape_link_label(label_raw, max_len=50)
    url = _repo_url(repo)
    cell = f"[**{label}**]({url})"
    homepage = _sanitize_external_url(repo.get("homepage"))
    if homepage:
        cell += f" [🌐]({homepage})"
    return cell


def _render_category_link(
    slug: str | None,
    ctx: _Context,
    from_rel: str,
    lang: str,
    short: bool = False,
) -> str:
    if not slug or slug not in ctx.cat_map:
        return UI[lang]["no_data"]
    cat = ctx.cat_map[slug]
    name = cat["name_pl"] if lang == "pl" else cat["name_en"]
    if short:
        # Compact label for dense tables while remaining clear
        label = f"{cat['icon']} {_escape_link_label(name, max_len=36)}"
    else:
        label = f"{cat['icon']} {_escape_link_label(name)}"
    href = _rel_link(from_rel, _cat_rel(lang, slug))
    return f"[{label}]({href})"


def _render_related_links(
    related: list[str] | None,
    repo_index: dict[str, dict[str, Any]],
    max_items: int = 3,
) -> str:
    if not related:
        return "—"
    parts: list[str] = []
    seen: set[str] = set()
    for item in related:
        if not isinstance(item, str):
            continue
        key = item.strip()
        if not key or key in seen:
            continue
        seen.add(key)
        entry = repo_index.get(key)
        if entry:
            name = str(entry.get("name") or key.split("/")[-1])
            url = _repo_url(entry)
        elif "/" in key:
            name = key.split("/")[-1]
            url = f"https://github.com/{key.strip('/')}"
        else:
            continue
        parts.append(f"[{_escape_link_label(name, max_len=28)}]({url})")
        if len(parts) >= max_items:
            break
    return " · ".join(parts) if parts else "—"


def _render_table(
    headers: list[str],
    rows: list[list[str]],
    alignments: list[str] | None = None,
) -> str:
    """Render a clean GFM Markdown table with guaranteed column alignment."""
    col_count = len(headers)
    if alignments and len(alignments) == col_count:
        align_tokens = alignments
    else:
        align_tokens = ["---"] * col_count

    header_line = "| " + " | ".join(headers) + " |"
    sep_line = "| " + " | ".join(align_tokens) + " |"
    lines = [header_line, sep_line]
    for row in rows:
        padded = list(row[:col_count])
        if len(padded) < col_count:
            padded.extend(["—"] * (col_count - len(padded)))
        lines.append("| " + " | ".join(padded) + " |")
    return "\n".join(lines)


def _progress_bar(pct: float, width: int = 10) -> str:
    clamped = max(0.0, min(100.0, pct))
    filled = int(round((clamped / 100.0) * width))
    return "█" * filled + "░" * (width - filled)


def _repo_file_link(ctx: _Context, from_rel: str, filename: str) -> str:
    """Link relatively to a root repo file if present on disk, else via GitHub URL."""
    if (ctx.root_dir / filename).exists():
        return _rel_link(from_rel, filename)
    return f"{ctx.repo_url.rstrip('/')}/blob/main/{filename}"


def _build_context(data: dict[str, Any], root_dir: Path) -> _Context:
    date_str = str(data.get("date") or "1970-01-01")[:10]
    generated_at = str(data.get("generated_at") or f"{date_str}T00:00:00Z")
    repo_url = _sanitize_external_url(data.get("repo_url")) or DEFAULT_REPO_URL
    site_url = _sanitize_external_url(data.get("site_url")) or DEFAULT_SITE_URL
    snapshot_count = int(data.get("snapshot_count") or 1)
    has_24h_delta = bool(data.get("has_24h_delta", False))
    has_7d_delta = bool(data.get("has_7d_delta", False))

    top_100 = list(data.get("top_100") or [])
    trending = list(data.get("trending") or [])
    everyday_ai = list(data.get("everyday_ai") or [])
    github_models = list(data.get("github_models") or [])
    hf_models = list(data.get("hf_models") or [])
    movers = dict(data.get("movers") or {})

    # Build deduplicated master repository index across all lists in priority order.
    repo_index: dict[str, dict[str, Any]] = {}
    for bucket in (
        top_100,
        trending,
        everyday_ai,
        github_models,
        data.get("all_repos") or [],
        movers.get("new_entries") or [],
        movers.get("biggest_gainers") or [],
    ):
        for entry in bucket:
            if not isinstance(entry, dict):
                continue
            full_name = entry.get("full_name")
            if not full_name:
                continue
            if full_name not in repo_index:
                repo_index[full_name] = entry
            else:
                # Preserve existing (e.g., top_100 rank) while filling missing fields.
                existing = repo_index[full_name]
                merged = dict(existing)
                for key, val in entry.items():
                    if merged.get(key) is None and val is not None:
                        merged[key] = val
                repo_index[full_name] = merged

    # Normalize canonical 8 categories, merging incoming metadata.
    incoming_cats: dict[str, dict[str, Any]] = {}
    for item in data.get("categories") or []:
        if isinstance(item, dict) and item.get("slug"):
            incoming_cats[str(item["slug"])] = item

    category_primary: dict[str, list[dict[str, Any]]] = {slug: [] for slug in CANONICAL_SLUGS}
    category_secondary: dict[str, list[dict[str, Any]]] = {slug: [] for slug in CANONICAL_SLUGS}

    for entry in repo_index.values():
        primary_slug = entry.get("category")
        if primary_slug in category_primary:
            category_primary[primary_slug].append(entry)
        for sec_slug in entry.get("secondary_categories") or []:
            if sec_slug in category_secondary and sec_slug != primary_slug:
                category_secondary[sec_slug].append(entry)

    for slug in CANONICAL_SLUGS:
        category_primary[slug].sort(
            key=lambda r: (-(int(r.get("stars") or 0)), str(r.get("full_name") or "").lower())
        )
        category_secondary[slug].sort(
            key=lambda r: (-(int(r.get("stars") or 0)), str(r.get("full_name") or "").lower())
        )

    categories: list[dict[str, Any]] = []
    cat_map: dict[str, dict[str, Any]] = {}
    for default_cat in CANONICAL_CATEGORIES:
        slug = default_cat["slug"]
        inc = incoming_cats.get(slug, {})
        total_in_cat = len(category_primary[slug]) + len(category_secondary[slug])
        count_val = inc.get("count")
        if count_val is None:
            count_val = len(category_primary[slug]) or total_in_cat
        normalized = {
            "slug": slug,
            "icon": inc.get("icon") or default_cat["icon"],
            "name_en": inc.get("name_en") or default_cat["name_en"],
            "name_pl": inc.get("name_pl") or default_cat["name_pl"],
            "desc_en": inc.get("desc_en") or default_cat["desc_en"],
            "desc_pl": inc.get("desc_pl") or default_cat["desc_pl"],
            "count": int(count_val),
        }
        categories.append(normalized)
        cat_map[slug] = normalized

    raw_stats = dict(data.get("stats") or {})
    stats = {
        "total_tracked": int(raw_stats.get("total_tracked") or len(repo_index)),
        "top_count": int(raw_stats.get("top_count") or len(top_100)),
        "trending_count": int(raw_stats.get("trending_count") or len(trending)),
        "everyday_count": int(raw_stats.get("everyday_count") or len(everyday_ai)),
        "models_count": int(raw_stats.get("models_count") or len(github_models)),
        "hf_models_count": int(raw_stats.get("hf_models_count") or len(hf_models)),
        "categories_count": int(raw_stats.get("categories_count") or len(categories)),
        "total_stars_top100": int(
            raw_stats.get("total_stars_top100") or sum(int(r.get("stars") or 0) for r in top_100)
        ),
    }

    return _Context(
        data=data,
        root_dir=root_dir,
        date=date_str,
        generated_at=generated_at,
        repo_url=repo_url,
        site_url=site_url,
        snapshot_count=snapshot_count,
        has_24h_delta=has_24h_delta,
        has_7d_delta=has_7d_delta,
        stats=stats,
        categories=categories,
        cat_map=cat_map,
        top_100=top_100,
        trending=trending,
        everyday_ai=everyday_ai,
        github_models=github_models,
        hf_models=hf_models,
        movers=movers,
        repo_index=repo_index,
        category_primary=category_primary,
        category_secondary=category_secondary,
    )


def _resolve_mover_entries(raw_items: list[Any] | None, ctx: _Context) -> list[dict[str, Any]]:
    """Resolve mover entries whether provided as RepoEntry dicts or full_name strings."""
    resolved: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw_items or []:
        if isinstance(item, str):
            entry = ctx.repo_index.get(item.strip())
            if entry and entry.get("full_name") not in seen:
                seen.add(str(entry["full_name"]))
                resolved.append(entry)
        elif isinstance(item, dict):
            full_name = str(item.get("full_name") or "").strip()
            base = ctx.repo_index.get(full_name, {}) if full_name else {}
            merged = dict(base)
            merged.update({k: v for k, v in item.items() if v is not None})
            key = full_name or str(merged.get("name") or len(resolved))
            if key not in seen:
                seen.add(key)
                resolved.append(merged)
    return resolved


def _render_subpage_nav(ctx: _Context, current_rel: str, lang: str, other_rel: str) -> str:
    t = UI[lang]
    items = [
        f"[{t['nav_home']}]({_rel_link(current_rel, _hub_rel(lang))})",
        f"[{t['lang_other']}]({_rel_link(current_rel, other_rel)})",
        f"[{t['nav_top100']}]({_rel_link(current_rel, _page_rel(lang, 'top-100.md'))})",
        f"[{t['nav_trending']}]({_rel_link(current_rel, _page_rel(lang, 'trending.md'))})",
        f"[{t['nav_everyday']}]({_rel_link(current_rel, _page_rel(lang, 'everyday-ai.md'))})",
        f"[{t['nav_models']}]({_rel_link(current_rel, _page_rel(lang, 'models.md'))})",
        f"[{t['nav_archive']}]({_rel_link(current_rel, _page_rel(lang, 'archive.md'))})",
        f"[{t['nav_webapp']}]({ctx.site_url})",
    ]
    return " · ".join(items)


def _render_category_bar(
    ctx: _Context,
    current_rel: str,
    lang: str,
    active_slug: str | None = None,
) -> str:
    t = UI[lang]
    links: list[str] = []
    for cat in ctx.categories:
        slug = cat["slug"]
        name = cat["name_pl"] if lang == "pl" else cat["name_en"]
        label = f"{cat['icon']} {name}"
        if slug == active_slug:
            links.append(f"**{label}**")
        else:
            href = _rel_link(current_rel, _cat_rel(lang, slug))
            links.append(f"[{label}]({href})")
    return f"{t['cat_switch_label']} " + " · ".join(links)


def _render_footer(ctx: _Context, current_rel: str, lang: str, other_rel: str) -> str:
    t = UI[lang]
    nav = " · ".join(
        [
            f"[{t['back_to_top']}](#top)",
            f"[{t['nav_home']}]({_rel_link(current_rel, _hub_rel(lang))})",
            f"[{t['lang_other']}]({_rel_link(current_rel, other_rel)})",
            f"[{t['nav_webapp']}]({ctx.site_url})",
        ]
    )
    generated = t["footer_generated"].format(generated_at=ctx.generated_at)
    return f"---\n\n{nav}\n\n_{generated}_\n"


def _render_growth_banner(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    if ctx.has_24h_delta:
        return t["delta_active_note"].format(count=ctx.snapshot_count)
    return t["day1_velocity_note"].format(count=ctx.snapshot_count)


# ---------------------------------------------------------------------------
# 1. Bilingual Hub Pages: README.md & README.pl.md
# ---------------------------------------------------------------------------


def _render_readme(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _hub_rel(lang)
    other_rel = _hub_rel(other_lang)

    # Top Language Switcher
    if lang == "en":
        lang_switch = f"**{t['lang_self']}** | [{t['lang_other']}]({other_rel})"
    else:
        lang_switch = f"[{t['lang_other']}]({other_rel}) | **{t['lang_self']}**"

    # Shields.io badges
    license_url = _repo_file_link(ctx, current_rel, "LICENSE")
    actions_url = f"{ctx.repo_url.rstrip('/')}/actions"
    total_tracked = ctx.stats["total_tracked"]
    tracked_word = (
        _plural_pl(total_tracked, "projekt", "projekty", "projektów")
        if lang == "pl"
        else _plural_en(total_tracked, "project", "projects")
    )
    tracked_msg = f"{total_tracked} {tracked_word}"
    badges = " ".join(
        [
            f"![{t['badge_alt_updated']}]({_shields_badge(t['badge_updated_label'], ctx.date, '0ea5e9')})",
            f"![{t['badge_alt_tracked']}]({_shields_badge(t['badge_tracked_label'], tracked_msg, '10b981')})",
            f"[![{t['badge_alt_auto']}]({_shields_badge(t['badge_auto_label'], t['badge_auto_msg'], '2563eb')})]({actions_url})",
            f"[![{t['badge_alt_web']}]({_shields_badge(t['badge_web_label'], t['badge_web_msg'], '059669')})]({ctx.site_url})",
            f"[![{t['badge_alt_license']}]({_shields_badge(t['badge_license_label'], 'MIT', '475569')})]({license_url})",
        ]
    )

    # Quick Nav Bar
    quick_nav = " · ".join(
        [
            f"[{t['nav_top100']}]({_rel_link(current_rel, _page_rel(lang, 'top-100.md'))})",
            f"[{t['nav_trending']}]({_rel_link(current_rel, _page_rel(lang, 'trending.md'))})",
            f"[{t['nav_everyday']}]({_rel_link(current_rel, _page_rel(lang, 'everyday-ai.md'))})",
            f"[{t['nav_models']}]({_rel_link(current_rel, _page_rel(lang, 'models.md'))})",
            f"[{t['nav_categories']}](#{t['cat_anchor']})",
            f"[{t['nav_daily']}]({_rel_link(current_rel, _daily_rel(lang, ctx.date))})",
            f"[{t['nav_webapp']}]({ctx.site_url})",
        ]
    )

    # KPI Summary Strip
    total_models = ctx.stats["models_count"] + ctx.stats["hf_models_count"]
    kpi_table = _render_table(
        [
            t["kpi_tracked"],
            t["kpi_stars"],
            t["kpi_everyday"],
            t["kpi_models"],
            t["kpi_snapshots"],
            t["kpi_updated"],
        ],
        [
            [
                f"**{_format_int(ctx.stats['total_tracked'], lang)}**",
                f"**{_format_compact(ctx.stats['total_stars_top100'])} ⭐**",
                f"**{_format_int(ctx.stats['everyday_count'], lang)}**",
                f"**{_format_int(total_models, lang)}** ({ctx.stats['models_count']} + {ctx.stats['hf_models_count']})",
                f"**#{ctx.snapshot_count}**",
                f"**`{ctx.date}`**",
            ]
        ],
        [":---:", ":---:", ":---:", ":---:", ":---:", ":---:"],
    )

    # Category Directory Table
    cat_rows: list[list[str]] = []
    for cat in ctx.categories:
        slug = cat["slug"]
        cat_name = cat["name_pl"] if lang == "pl" else cat["name_en"]
        cat_desc = cat["desc_pl"] if lang == "pl" else cat["desc_en"]
        cat_href = _rel_link(current_rel, _cat_rel(lang, slug))
        candidates = ctx.category_primary[slug] + ctx.category_secondary[slug]
        top3_links = " · ".join(
            f"[{_escape_link_label(str(r.get('name') or str(r.get('full_name', '')).split('/')[-1]), max_len=24)}]({_repo_url(r)})"
            for r in candidates[:3]
        ) or "—"
        display_count = cat["count"] if cat["count"] > 0 else len(candidates)
        cat_rows.append(
            [
                f"[{cat['icon']} **{_escape_link_label(cat_name)}**]({cat_href})",
                f"**{display_count}**",
                _escape_cell(cat_desc, max_len=110),
                top3_links,
            ]
        )
    cat_table = _render_table(
        [t["col_category"], t["col_projects_count"], t["col_focus"], t["col_top3"]],
        cat_rows,
        ["---", "---:", "---", "---"],
    )

    # Top 15 Most Popular AI Projects
    growth_col = t["col_delta_1d"] if ctx.has_24h_delta else t["col_velocity"]
    top15_rows: list[list[str]] = []
    for idx, repo in enumerate(ctx.top_100[:15], start=1):
        top15_rows.append(
            [
                _format_rank(repo.get("rank"), idx),
                _render_project_cell(repo),
                _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                f"**{_format_compact(repo.get('stars'))}**",
                _format_growth_cell(repo, ctx.has_24h_delta, lang),
                _escape_cell(repo.get("language"), max_len=20),
                _repo_description(repo, lang, max_len=115),
            ]
        )
    top15_table = _render_table(
        [
            t["col_rank"],
            t["col_project"],
            t["col_category"],
            t["col_stars"],
            growth_col,
            t["col_language"],
            t["col_desc"],
        ],
        top15_rows,
        [":---:", "---", "---", "---:", "---:", "---", "---"],
    )
    top100_href = _rel_link(current_rel, _page_rel(lang, "top-100.md"))

    # Top 10 Fastest Growing / Rising Stars
    trending_headers = [
        t["col_rank"],
        t["col_project"],
        t["col_category"],
        t["col_stars"],
    ]
    trending_align = [":---:", "---", "---", "---:"]
    if ctx.has_24h_delta:
        trending_headers.append(t["col_delta_1d"])
        trending_align.append("---:")
    trending_headers.extend([t["col_velocity"], t["col_desc"]])
    trending_align.extend(["---:", "---"])

    trending10_rows: list[list[str]] = []
    for idx, repo in enumerate(ctx.trending[:10], start=1):
        row = [
            _format_rank(idx, idx),
            _render_project_cell(repo),
            _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
            f"**{_format_compact(repo.get('stars'))}**",
        ]
        if ctx.has_24h_delta:
            row.append(f"**{_format_delta(repo.get('delta_1d'), lang)}**")
        row.extend(
            [
                _format_velocity(repo.get("stars_per_day"), lang),
                _repo_description(repo, lang, max_len=110),
            ]
        )
        trending10_rows.append(row)
    trending10_table = _render_table(trending_headers, trending10_rows, trending_align)
    trending_href = _rel_link(current_rel, _page_rel(lang, "trending.md"))

    # Top 8 Everyday AI Picks
    everyday_rows: list[list[str]] = []
    for idx, repo in enumerate(ctx.everyday_ai[:8], start=1):
        url = _repo_url(repo)
        homepage = _sanitize_external_url(repo.get("homepage"))
        links_parts = [f"[{t['github_label']}]({url})"]
        if homepage:
            links_parts.append(f"[🌐 {t['website_label']}]({homepage})")
        everyday_rows.append(
            [
                str(idx),
                f"[**{_escape_link_label(str(repo.get('name') or repo.get('full_name')), max_len=36)}**]({url})",
                " · ".join(links_parts),
                _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                f"**{_format_compact(repo.get('stars'))}**",
                _repo_description(repo, lang, max_len=115),
            ]
        )
    everyday_table = _render_table(
        [
            t["col_rank"],
            t["col_tool"],
            t["col_links"],
            t["col_category"],
            t["col_stars"],
            t["col_helps_with"],
        ],
        everyday_rows,
        [":---:", "---", "---", "---", "---:", "---"],
    )
    everyday_href = _rel_link(current_rel, _page_rel(lang, "everyday-ai.md"))

    # Open AI Models & Local Runners Spotlight (Top 5 GH + Top 5 HF)
    gh_model_rows: list[list[str]] = []
    for idx, repo in enumerate(ctx.github_models[:5], start=1):
        gh_model_rows.append(
            [
                str(idx),
                _render_project_cell(repo),
                f"**{_format_compact(repo.get('stars'))}**",
                _format_growth_cell(repo, ctx.has_24h_delta, lang),
                _repo_description(repo, lang, max_len=115),
            ]
        )
    gh_models_block = (
        _render_table(
            [t["col_rank"], t["col_project"], t["col_stars"], growth_col, t["col_desc"]],
            gh_model_rows,
            [":---:", "---", "---:", "---:", "---"],
        )
        if gh_model_rows
        else t["models_gh_empty"]
    )

    hf_rows: list[list[str]] = []
    for idx, model in enumerate(ctx.hf_models[:5], start=1):
        model_id = str(model.get("id") or model.get("name") or "unknown")
        model_url = _sanitize_external_url(model.get("url")) or f"https://huggingface.co/{model_id}"
        task = model.get("pipeline_tag")
        task_cell = _code_span(task, max_len=28) if task else "—"
        hf_rows.append(
            [
                str(idx),
                f"[**{_escape_link_label(model_id, max_len=48)}**]({model_url})",
                task_cell,
                f"❤️ {_format_compact(model.get('likes'))}",
                f"⬇️ {_format_compact(model.get('downloads'))}",
            ]
        )
    hf_models_block = (
        _render_table(
            [t["col_rank"], t["col_model"], t["col_task"], t["col_likes"], t["col_downloads"]],
            hf_rows,
            [":---:", "---", "---", "---:", "---:"],
        )
        if hf_rows
        else t["models_hf_empty"]
    )
    models_href = _rel_link(current_rel, _page_rel(lang, "models.md"))

    # Daily Digest & Archive links
    daily_href = _rel_link(current_rel, _daily_rel(lang, ctx.date))
    archive_href = _rel_link(current_rel, _page_rel(lang, "archive.md"))

    # Contribute links
    contributing_url = _repo_file_link(ctx, current_rel, "CONTRIBUTING.md")
    issues_url = f"{ctx.repo_url.rstrip('/')}/issues"
    contribute_body = t["contribute_text"].format(
        site_url=ctx.site_url,
        contributing_url=contributing_url,
        issues_url=issues_url,
        actions_url=actions_url,
        license_url=license_url,
    )

    sections = [
        '<a id="top"></a>',
        "",
        lang_switch,
        "",
        f"# {t['hub_title']}",
        "",
        badges,
        "",
        f"**{t['hub_subtitle']}**",
        "",
        quick_nav,
        "",
        t["hub_intro"],
        "",
        kpi_table,
        "",
        f'<a id="{t["cat_anchor"]}"></a>',
        "",
        f"## {t['sec_categories']}",
        "",
        t["sec_categories_note"],
        "",
        cat_table,
        "",
        f"## {t['sec_top15']}",
        "",
        top15_table,
        "",
        f"**[{t['sec_top15_cta']}]({top100_href})**",
        "",
        f"## {t['sec_trending10']}",
        "",
        _render_growth_banner(ctx, lang),
        "",
        trending10_table,
        "",
        f"**[{t['sec_trending_cta'].format(count=len(ctx.trending))}]({trending_href})**",
        "",
        f"## {t['sec_everyday8']}",
        "",
        t["sec_everyday_intro"],
        "",
        everyday_table,
        "",
        f"**[{t['sec_everyday_cta'].format(count=len(ctx.everyday_ai), tools_word=_plural_pl(len(ctx.everyday_ai), 'narzędzie', 'narzędzia', 'narzędzi') if lang == 'pl' else _plural_en(len(ctx.everyday_ai), 'tool', 'tools'))}]({everyday_href})**",
        "",
        f"## {t['sec_models']}",
        "",
        f"### {t['sec_models_gh']}",
        "",
        gh_models_block,
        "",
        f"### {t['sec_models_hf']}",
        "",
        hf_models_block,
        "",
        f"**[{t['sec_models_cta']}]({models_href})**",
        "",
        f"## {t['sec_daily']}",
        "",
        t["sec_daily_desc"],
        "",
        f"- **[{t['sec_daily_today']} ({ctx.date})]({daily_href})**",
        f"- **[{t['sec_daily_archive']}]({archive_href})**",
        "",
        f"## {t['sec_methodology']}",
        "",
        t["methodology_bullets"],
        "",
        f"## {t['sec_contribute']}",
        "",
        contribute_body,
        "",
        _render_footer(ctx, current_rel, lang, other_rel),
    ]
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# 2. Full Top 100 Rankings: rankings/{lang}/top-100.md
# ---------------------------------------------------------------------------


def _render_top_100(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _page_rel(lang, "top-100.md")
    other_rel = _page_rel(other_lang, "top-100.md")

    growth_col = t["col_delta_1d"] if ctx.has_24h_delta else t["col_velocity"]
    rows: list[list[str]] = []
    for idx, repo in enumerate(ctx.top_100, start=1):
        rows.append(
            [
                _format_rank(repo.get("rank"), idx),
                _render_project_cell(repo),
                _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                f"**{_format_compact(repo.get('stars'))}**",
                _format_growth_cell(repo, ctx.has_24h_delta, lang),
                _escape_cell(repo.get("language"), max_len=20),
                _repo_description(repo, lang, max_len=140),
                _render_related_links(repo.get("related"), ctx.repo_index, max_items=3),
            ]
        )

    table = _render_table(
        [
            t["col_rank"],
            t["col_project"],
            t["col_category"],
            t["col_stars"],
            growth_col,
            t["col_language"],
            t["col_desc"],
            t["col_related"],
        ],
        rows,
        [":---:", "---", "---", "---:", "---:", "---", "---", "---"],
    )

    sections = [
        '<a id="top"></a>',
        "",
        _render_subpage_nav(ctx, current_rel, lang, other_rel),
        "",
        f"# {t['top100_title']}",
        "",
        t["top100_subtitle"].format(date=ctx.date),
        "",
        _render_category_bar(ctx, current_rel, lang),
        "",
        _render_growth_banner(ctx, lang),
        "",
        table,
        "",
        _render_footer(ctx, current_rel, lang, other_rel),
    ]
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# 3. Fastest Growing / Trending: rankings/{lang}/trending.md
# ---------------------------------------------------------------------------


def _render_trending(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _page_rel(lang, "trending.md")
    other_rel = _page_rel(other_lang, "trending.md")

    headers = [
        t["col_rank"],
        t["col_project"],
        t["col_category"],
        t["col_stars"],
    ]
    aligns = [":---:", "---", "---", "---:"]
    if ctx.has_24h_delta:
        headers.append(t["col_delta_1d"])
        aligns.append("---:")
    if ctx.has_7d_delta:
        headers.append(t["col_delta_7d"])
        aligns.append("---:")
    headers.extend([t["col_velocity"], t["col_created"], t["col_desc"], t["col_related"]])
    aligns.extend(["---:", "---", "---", "---"])

    rows: list[list[str]] = []
    for idx, repo in enumerate(ctx.trending, start=1):
        created_cell = f"{_format_date(repo.get('created_at'))} ({_format_age(repo.get('age_days'), lang)})"
        row = [
            _format_rank(idx, idx),
            _render_project_cell(repo),
            _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
            f"**{_format_compact(repo.get('stars'))}**",
        ]
        if ctx.has_24h_delta:
            row.append(f"**{_format_delta(repo.get('delta_1d'), lang)}**")
        if ctx.has_7d_delta:
            d7 = _format_delta(repo.get("delta_7d"), lang)
            pct = repo.get("growth_pct_7d")
            if d7 != "—" and pct is not None:
                row.append(f"{d7} ({float(pct):+.1f}%)")
            else:
                row.append(d7)
        row.extend(
            [
                _format_velocity(repo.get("stars_per_day"), lang),
                created_cell,
                _repo_description(repo, lang, max_len=130),
                _render_related_links(repo.get("related"), ctx.repo_index, max_items=3),
            ]
        )
        rows.append(row)

    main_table = _render_table(headers, rows, aligns)

    # New & Surging (<180 days) subsection
    seen_new: set[str] = set()
    new_surging: list[dict[str, Any]] = []
    for repo in ctx.trending:
        age = repo.get("age_days")
        full_name = str(repo.get("full_name") or "")
        if age is not None and int(age) <= 180 and full_name not in seen_new:
            seen_new.add(full_name)
            new_surging.append(repo)
    if len(new_surging) < 10:
        extra = [
            r
            for r in ctx.repo_index.values()
            if r.get("age_days") is not None
            and int(r["age_days"]) <= 180
            and str(r.get("full_name") or "") not in seen_new
        ]
        extra.sort(
            key=lambda r: (
                -(float(r.get("rising_score") or 0.0)),
                -(float(r.get("stars_per_day") or 0.0)),
                -(int(r.get("stars") or 0)),
            )
        )
        new_surging.extend(extra[: max(0, 20 - len(new_surging))])

    if new_surging:
        new_rows: list[list[str]] = []
        for idx, repo in enumerate(new_surging[:20], start=1):
            new_rows.append(
                [
                    _format_rank(idx, idx),
                    _render_project_cell(repo),
                    _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                    f"**{_format_compact(repo.get('stars'))}**",
                    _format_velocity(repo.get("stars_per_day"), lang),
                    f"{_format_date(repo.get('created_at'))} ({_format_age(repo.get('age_days'), lang)})",
                    _repo_description(repo, lang, max_len=130),
                ]
            )
        new_block = _render_table(
            [
                t["col_rank"],
                t["col_project"],
                t["col_category"],
                t["col_stars"],
                t["col_velocity"],
                t["col_created"],
                t["col_desc"],
            ],
            new_rows,
            [":---:", "---", "---", "---:", "---:", "---", "---"],
        )
    else:
        new_block = t["trending_new_empty"]

    sections = [
        '<a id="top"></a>',
        "",
        _render_subpage_nav(ctx, current_rel, lang, other_rel),
        "",
        f"# {t['trending_title']}",
        "",
        t["trending_subtitle"].format(count=len(ctx.trending), date=ctx.date),
        "",
        _render_category_bar(ctx, current_rel, lang),
        "",
        _render_growth_banner(ctx, lang),
        "",
        main_table,
        "",
        f"## {t['trending_new_title']}",
        "",
        t["trending_new_intro"],
        "",
        new_block,
        "",
        _render_footer(ctx, current_rel, lang, other_rel),
    ]
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# 4. Everyday AI Picks: rankings/{lang}/everyday-ai.md
# ---------------------------------------------------------------------------


def _render_everyday_ai(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _page_rel(lang, "everyday-ai.md")
    other_rel = _page_rel(other_lang, "everyday-ai.md")

    # Group everyday AI tools by canonical category while keeping stars desc inside each group.
    grouped: dict[str, list[dict[str, Any]]] = {slug: [] for slug in CANONICAL_SLUGS}
    uncategorized: list[dict[str, Any]] = []
    for repo in ctx.everyday_ai:
        slug = repo.get("category")
        if slug in grouped:
            grouped[slug].append(repo)
        else:
            uncategorized.append(repo)

    active_groups: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []
    for cat in ctx.categories:
        items = grouped[cat["slug"]]
        if items:
            items.sort(key=lambda r: (-(int(r.get("stars") or 0)), str(r.get("full_name") or "").lower()))
            active_groups.append((cat, items))

    growth_col = t["col_delta_1d"] if ctx.has_24h_delta else t["col_velocity"]

    jump_links: list[str] = []
    group_sections: list[str] = []
    for cat, items in active_groups:
        slug = cat["slug"]
        cat_name = cat["name_pl"] if lang == "pl" else cat["name_en"]
        cat_desc = cat["desc_pl"] if lang == "pl" else cat["desc_en"]
        anchor = f"group-{slug}"
        jump_links.append(f"[{cat['icon']} {cat_name} ({len(items)})](#{anchor})")

        rows: list[list[str]] = []
        for idx, repo in enumerate(items, start=1):
            url = _repo_url(repo)
            homepage = _sanitize_external_url(repo.get("homepage"))
            link_parts = [f"[{t['github_label']}]({url})"]
            if homepage:
                link_parts.append(f"[🌐 {t['website_label']}]({homepage})")
            rows.append(
                [
                    str(idx),
                    f"[**{_escape_link_label(str(repo.get('full_name') or repo.get('name')), max_len=44)}**]({url})",
                    " · ".join(link_parts),
                    _render_category_link(slug, ctx, current_rel, lang, short=True),
                    f"**{_format_compact(repo.get('stars'))}**",
                    _format_growth_cell(repo, ctx.has_24h_delta, lang),
                    _repo_description(repo, lang, max_len=135),
                    _render_related_links(repo.get("related"), ctx.repo_index, max_items=3),
                ]
            )

        table = _render_table(
            [
                t["col_rank"],
                t["col_tool"],
                t["col_links"],
                t["col_category"],
                t["col_stars"],
                growth_col,
                t["col_helps_with"],
                t["col_related"],
            ],
            rows,
            [":---:", "---", "---", "---", "---:", "---:", "---", "---"],
        )
        cat_href = _rel_link(current_rel, _cat_rel(lang, slug))
        group_sections.extend(
            [
                f'<a id="{anchor}"></a>',
                "",
                f"## {cat['icon']} {cat_name}",
                "",
                f"{cat_desc} — [{t['everyday_view_cat'].format(name=cat_name)}]({cat_href})",
                "",
                table,
                "",
            ]
        )

    if uncategorized:
        rows = []
        for idx, repo in enumerate(uncategorized, start=1):
            url = _repo_url(repo)
            homepage = _sanitize_external_url(repo.get("homepage"))
            link_parts = [f"[{t['github_label']}]({url})"]
            if homepage:
                link_parts.append(f"[🌐 {t['website_label']}]({homepage})")
            rows.append(
                [
                    str(idx),
                    f"[**{_escape_link_label(str(repo.get('full_name') or repo.get('name')), max_len=44)}**]({url})",
                    " · ".join(link_parts),
                    "—",
                    f"**{_format_compact(repo.get('stars'))}**",
                    _format_growth_cell(repo, ctx.has_24h_delta, lang),
                    _repo_description(repo, lang, max_len=135),
                    _render_related_links(repo.get("related"), ctx.repo_index, max_items=3),
                ]
            )
        group_sections.extend(
            [
                _render_table(
                    [
                        t["col_rank"],
                        t["col_tool"],
                        t["col_links"],
                        t["col_category"],
                        t["col_stars"],
                        growth_col,
                        t["col_helps_with"],
                        t["col_related"],
                    ],
                    rows,
                    [":---:", "---", "---", "---", "---:", "---:", "---", "---"],
                ),
                "",
            ]
        )

    everyday_count = len(ctx.everyday_ai)
    if lang == "pl":
        tools_phrase = f"**{everyday_count} {_plural_pl(everyday_count, 'narzędzie', 'narzędzia', 'narzędzi')}**"
    else:
        tools_phrase = f"**{everyday_count} {_plural_en(everyday_count, 'tool', 'tools')}**"

    sections = [
        '<a id="top"></a>',
        "",
        _render_subpage_nav(ctx, current_rel, lang, other_rel),
        "",
        f"# {t['everyday_title']}",
        "",
        t["everyday_subtitle"].format(tools_phrase=tools_phrase, date=ctx.date),
        "",
    ]
    if jump_links:
        sections.extend([f"{t['everyday_jump']} " + " · ".join(jump_links), ""])
    if group_sections:
        sections.extend(group_sections)
    else:
        sections.extend([t["everyday_empty"], ""])

    sections.append(_render_footer(ctx, current_rel, lang, other_rel))
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# 5. Open Models & Hugging Face: rankings/{lang}/models.md
# ---------------------------------------------------------------------------


def _render_models(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _page_rel(lang, "models.md")
    other_rel = _page_rel(other_lang, "models.md")

    growth_col = t["col_delta_1d"] if ctx.has_24h_delta else t["col_velocity"]

    if ctx.github_models:
        gh_rows: list[list[str]] = []
        for idx, repo in enumerate(ctx.github_models, start=1):
            gh_rows.append(
                [
                    _format_rank(idx, idx),
                    _render_project_cell(repo),
                    _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                    f"**{_format_compact(repo.get('stars'))}**",
                    _format_growth_cell(repo, ctx.has_24h_delta, lang),
                    _escape_cell(repo.get("language"), max_len=18),
                    _escape_cell(repo.get("license"), max_len=18),
                    _repo_description(repo, lang, max_len=130),
                    _render_related_links(repo.get("related"), ctx.repo_index, max_items=3),
                ]
            )
        gh_block = _render_table(
            [
                t["col_rank"],
                t["col_project"],
                t["col_category"],
                t["col_stars"],
                growth_col,
                t["col_language"],
                t["col_license"],
                t["col_desc"],
                t["col_related"],
            ],
            gh_rows,
            [":---:", "---", "---", "---:", "---:", "---", "---", "---", "---"],
        )
    else:
        gh_block = t["models_gh_empty"]

    if ctx.hf_models:
        hf_rows: list[list[str]] = []
        for idx, model in enumerate(ctx.hf_models, start=1):
            model_id = str(model.get("id") or model.get("name") or "unknown")
            author = str(model.get("author") or (model_id.split("/")[0] if "/" in model_id else "—"))
            model_url = _sanitize_external_url(model.get("url")) or f"https://huggingface.co/{model_id}"
            task = model.get("pipeline_tag")
            task_cell = _code_span(task, max_len=30) if task else "—"
            raw_tags = [str(tag) for tag in (model.get("tags") or []) if tag][:3]
            tags_cell = ", ".join(_code_span(tag, max_len=24) for tag in raw_tags) if raw_tags else "—"
            hf_rows.append(
                [
                    _format_rank(idx, idx),
                    f"[**{_escape_link_label(model_id, max_len=52)}**]({model_url})",
                    _escape_cell(author, max_len=24),
                    task_cell,
                    f"❤️ {_format_compact(model.get('likes'))}",
                    f"⬇️ {_format_compact(model.get('downloads'))}",
                    tags_cell,
                ]
            )
        hf_block = _render_table(
            [
                t["col_rank"],
                t["col_model"],
                t["col_author"],
                t["col_task"],
                t["col_likes"],
                t["col_downloads"],
                t["col_tags"],
            ],
            hf_rows,
            [":---:", "---", "---", "---", "---:", "---:", "---"],
        )
    else:
        hf_block = t["models_hf_empty"]

    sections = [
        '<a id="top"></a>',
        "",
        _render_subpage_nav(ctx, current_rel, lang, other_rel),
        "",
        f"# {t['models_title']}",
        "",
        t["models_subtitle"].format(date=ctx.date),
        "",
        _render_category_bar(ctx, current_rel, lang, active_slug="models-local-llm"),
        "",
        f"## {t['models_gh_title']}",
        "",
        gh_block,
        "",
        f"## {t['models_hf_title']}",
        "",
        hf_block,
        "",
        _render_footer(ctx, current_rel, lang, other_rel),
    ]
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# 6. Category Pages (8 x 2 = 16 files): rankings/{lang}/categories/{slug}.md
# ---------------------------------------------------------------------------


def _render_category_page(ctx: _Context, slug: str, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _cat_rel(lang, slug)
    other_rel = _cat_rel(other_lang, slug)

    cat = ctx.cat_map[slug]
    cat_name = cat["name_pl"] if lang == "pl" else cat["name_en"]
    cat_desc = cat["desc_pl"] if lang == "pl" else cat["desc_en"]

    primary_list = ctx.category_primary[slug]
    secondary_list = ctx.category_secondary[slug]
    combined: list[tuple[bool, dict[str, Any]]] = [
        *((True, r) for r in primary_list),
        *((False, r) for r in secondary_list),
    ]
    total_stars = sum(int(r.get("stars") or 0) for _, r in combined)
    growth_col = t["col_delta_1d"] if ctx.has_24h_delta else t["col_velocity"]

    # Fastest Growing in this Category (top 5)
    all_in_cat = [r for _, r in combined]
    risers = sorted(
        all_in_cat,
        key=lambda r: (
            -(int(r["delta_1d"]) if (ctx.has_24h_delta and r.get("delta_1d") is not None) else -10**9),
            -(float(r.get("rising_score") or 0.0)),
            -(float(r.get("stars_per_day") or 0.0)),
            -(int(r.get("stars") or 0)),
        ),
    )[:5]

    if risers:
        riser_rows: list[list[str]] = []
        for idx, repo in enumerate(risers, start=1):
            riser_rows.append(
                [
                    _format_rank(idx, idx),
                    _render_project_cell(repo),
                    f"**{_format_compact(repo.get('stars'))}**",
                    _format_growth_cell(repo, ctx.has_24h_delta, lang),
                    _format_velocity(repo.get("stars_per_day"), lang),
                    _repo_description(repo, lang, max_len=125),
                ]
            )
        riser_headers = [
            t["col_rank"],
            t["col_project"],
            t["col_stars"],
            growth_col,
            t["col_velocity"],
            t["col_desc"],
        ]
        riser_aligns = [":---:", "---", "---:", "---:", "---:", "---"]
        # Avoid duplicate Velocity column on Day 1
        if not ctx.has_24h_delta:
            riser_headers.pop(3)
            riser_aligns.pop(3)
            riser_rows = [r[:3] + r[4:] for r in riser_rows]
        risers_block = _render_table(riser_headers, riser_rows, riser_aligns)
    else:
        risers_block = t["cat_empty"]

    # Full Ranked Table (Primary first, then Cross-listed)
    if combined:
        all_rows: list[list[str]] = []
        for idx, (is_primary, repo) in enumerate(combined, start=1):
            if is_primary:
                scope_cell = f"**{t['scope_primary']}**"
            else:
                primary_slug = repo.get("category")
                if primary_slug and primary_slug in ctx.cat_map:
                    scope_cell = f"↗ {_render_category_link(primary_slug, ctx, current_rel, lang, short=True)}"
                else:
                    scope_cell = "↗"
            all_rows.append(
                [
                    _format_rank(idx, idx),
                    _render_project_cell(repo),
                    scope_cell,
                    f"**{_format_compact(repo.get('stars'))}**",
                    _format_growth_cell(repo, ctx.has_24h_delta, lang),
                    _escape_cell(repo.get("language"), max_len=18),
                    _repo_description(repo, lang, max_len=135),
                    _render_related_links(repo.get("related"), ctx.repo_index, max_items=3),
                ]
            )
        all_table = _render_table(
            [
                t["col_rank"],
                t["col_project"],
                t["col_scope"],
                t["col_stars"],
                growth_col,
                t["col_language"],
                t["col_desc"],
                t["col_related"],
            ],
            all_rows,
            [":---:", "---", "---", "---:", "---:", "---", "---", "---"],
        )
    else:
        all_table = t["cat_empty"]

    # Explore Other 7 Categories footer table
    other_rows: list[list[str]] = []
    for other_cat in ctx.categories:
        o_slug = other_cat["slug"]
        if o_slug == slug:
            continue
        o_name = other_cat["name_pl"] if lang == "pl" else other_cat["name_en"]
        o_desc = other_cat["desc_pl"] if lang == "pl" else other_cat["desc_en"]
        o_href = _rel_link(current_rel, _cat_rel(lang, o_slug))
        o_count = other_cat["count"] or (len(ctx.category_primary[o_slug]) + len(ctx.category_secondary[o_slug]))
        other_rows.append(
            [
                f"[{other_cat['icon']} **{_escape_link_label(o_name)}**]({o_href})",
                f"**{o_count}**",
                _escape_cell(o_desc, max_len=115),
            ]
        )
    other_cats_table = _render_table(
        [t["col_category"], t["col_projects_count"], t["col_focus"]],
        other_rows,
        ["---", "---:", "---"],
    )

    total_cat = len(combined)
    primary_count = len(primary_list)
    secondary_count = len(secondary_list)
    if lang == "pl":
        cat_stats_line = t["cat_stats"].format(
            total=total_cat,
            total_word=_plural_pl(total_cat, "projekt", "projekty", "projektów"),
            primary=primary_count,
            primary_word=_plural_pl(primary_count, "główny", "główne", "głównych"),
            secondary=secondary_count,
            secondary_word=_plural_pl(secondary_count, "powiązany", "powiązane", "powiązanych"),
            stars=_format_compact(total_stars),
            date=ctx.date,
        )
    else:
        cat_stats_line = t["cat_stats"].format(
            total=total_cat,
            total_word=_plural_en(total_cat, "project", "projects"),
            primary=primary_count,
            secondary=secondary_count,
            stars=_format_compact(total_stars),
            date=ctx.date,
        )

    sections = [
        '<a id="top"></a>',
        "",
        _render_subpage_nav(ctx, current_rel, lang, other_rel),
        "",
        _render_category_bar(ctx, current_rel, lang, active_slug=slug),
        "",
        f"# {cat['icon']} {cat_name}",
        "",
        cat_desc,
        "",
        cat_stats_line,
        "",
        f"## {t['cat_rising_title'].format(name=cat_name)}",
        "",
        risers_block,
        "",
        f"## {t['cat_all_title'].format(name=cat_name)}",
        "",
        t["cat_legend"],
        "",
        all_table,
        "",
        f"## {t['cat_explore_other']}",
        "",
        other_cats_table,
        "",
        _render_footer(ctx, current_rel, lang, other_rel),
    ]
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# 7. Daily Snapshot Digest: rankings/{lang}/daily/{date}.md
# ---------------------------------------------------------------------------


def _render_daily_digest(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _daily_rel(lang, ctx.date)
    other_rel = _daily_rel(other_lang, ctx.date)

    if ctx.has_7d_delta:
        growth_mode = t["daily_mode_7d"]
    elif ctx.has_24h_delta:
        growth_mode = t["daily_mode_24h"]
    else:
        growth_mode = t["daily_mode_vel"]

    metrics_table = _render_table(
        [t["col_metric"], t["col_value"]],
        [
            [t["col_date"], f"**`{ctx.date}`**"],
            [t["daily_generated_label"], f"`{ctx.generated_at}`"],
            [t["kpi_tracked"], f"**{_format_int(ctx.stats['total_tracked'], lang)}**"],
            [t["kpi_stars"], f"**{_format_int(ctx.stats['total_stars_top100'], lang)} ⭐**"],
            [t["kpi_everyday"], f"**{_format_int(ctx.stats['everyday_count'], lang)}**"],
            [
                t["kpi_models"],
                f"**{_format_int(ctx.stats['models_count'] + ctx.stats['hf_models_count'], lang)}** "
                f"(GitHub: {ctx.stats['models_count']} · Hugging Face: {ctx.stats['hf_models_count']})",
            ],
            [t["kpi_snapshots"], f"**#{ctx.snapshot_count}**"],
            [t["daily_growth_mode_label"], growth_mode],
        ],
        ["---", "---"],
    )

    # Biggest Gainers / Movers
    gainers = _resolve_mover_entries(ctx.movers.get("biggest_gainers"), ctx)
    if not gainers:
        gainers = ctx.trending[:10]

    growth_col = t["col_delta_1d"] if ctx.has_24h_delta else t["col_velocity"]
    gainer_rows: list[list[str]] = []
    for idx, repo in enumerate(gainers[:10], start=1):
        gainer_rows.append(
            [
                _format_rank(idx, idx),
                _render_project_cell(repo),
                _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                f"**{_format_compact(repo.get('stars'))}**",
                _format_growth_cell(repo, ctx.has_24h_delta, lang),
                _repo_description(repo, lang, max_len=120),
            ]
        )
    gainers_block = (
        _render_table(
            [t["col_rank"], t["col_project"], t["col_category"], t["col_stars"], growth_col, t["col_desc"]],
            gainer_rows,
            [":---:", "---", "---", "---:", "---:", "---"],
        )
        if gainer_rows
        else t["no_data"]
    )

    # New Entries in Top 100
    new_entries = _resolve_mover_entries(ctx.movers.get("new_entries"), ctx)
    if new_entries:
        new_rows: list[list[str]] = []
        for idx, repo in enumerate(new_entries, start=1):
            new_rows.append(
                [
                    _format_rank(repo.get("rank"), idx),
                    _render_project_cell(repo),
                    _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                    f"**{_format_compact(repo.get('stars'))}**",
                    _repo_description(repo, lang, max_len=125),
                ]
            )
        new_entries_block = _render_table(
            [t["col_rank"], t["col_project"], t["col_category"], t["col_stars"], t["col_desc"]],
            new_rows,
            [":---:", "---", "---", "---:", "---"],
        )
    elif ctx.snapshot_count <= 1 and not ctx.has_24h_delta:
        new_entries_block = t["daily_new_day1"]
    else:
        new_entries_block = t["daily_new_none"]

    # Top 10 of the Day
    top10_rows: list[list[str]] = []
    for idx, repo in enumerate(ctx.top_100[:10], start=1):
        top10_rows.append(
            [
                _format_rank(repo.get("rank"), idx),
                _render_project_cell(repo),
                _render_category_link(repo.get("category"), ctx, current_rel, lang, short=True),
                f"**{_format_compact(repo.get('stars'))}**",
                _format_growth_cell(repo, ctx.has_24h_delta, lang),
                _escape_cell(repo.get("language"), max_len=18),
                _repo_description(repo, lang, max_len=115),
            ]
        )
    top10_table = _render_table(
        [
            t["col_rank"],
            t["col_project"],
            t["col_category"],
            t["col_stars"],
            growth_col,
            t["col_language"],
            t["col_desc"],
        ],
        top10_rows,
        [":---:", "---", "---", "---:", "---:", "---", "---"],
    )

    # Category Distribution Snapshot
    cat_counts = [
        (cat, cat["count"] if cat["count"] > 0 else len(ctx.category_primary[cat["slug"]]))
        for cat in ctx.categories
    ]
    total_cat_projects = sum(c for _, c in cat_counts) or 1
    dist_rows: list[list[str]] = []
    for cat, count in cat_counts:
        slug = cat["slug"]
        cat_name = cat["name_pl"] if lang == "pl" else cat["name_en"]
        cat_href = _rel_link(current_rel, _cat_rel(lang, slug))
        pct = (count / total_cat_projects) * 100.0
        candidates = ctx.category_primary[slug] or ctx.category_secondary[slug]
        leader_cell = (
            f"[{_escape_link_label(str(candidates[0].get('name') or candidates[0].get('full_name')), max_len=28)}]({_repo_url(candidates[0])}) "
            f"({_format_compact(candidates[0].get('stars'))} ⭐)"
            if candidates
            else "—"
        )
        dist_rows.append(
            [
                f"[{cat['icon']} **{_escape_link_label(cat_name)}**]({cat_href})",
                f"**{count}**",
                f"`{_progress_bar(pct)}` {pct:.1f}%",
                leader_cell,
            ]
        )
    dist_table = _render_table(
        [t["col_category"], t["col_projects_count"], t["col_share"], t["col_leader"]],
        dist_rows,
        ["---", "---:", "---", "---"],
    )

    sections = [
        '<a id="top"></a>',
        "",
        _render_subpage_nav(ctx, current_rel, lang, other_rel),
        "",
        f"# {t['daily_title'].format(date=ctx.date)}",
        "",
        t["daily_subtitle"],
        "",
        f"## {t['daily_metrics_title']}",
        "",
        metrics_table,
        "",
        f"## {t['daily_gainers_title']}",
        "",
        gainers_block,
        "",
        f"## {t['daily_new_title']}",
        "",
        new_entries_block,
        "",
        f"## {t['daily_top10_title']}",
        "",
        top10_table,
        "",
        f"## {t['daily_dist_title']}",
        "",
        dist_table,
        "",
        _render_footer(ctx, current_rel, lang, other_rel),
    ]
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# 8. Daily Digest Archive Index: rankings/{lang}/archive.md
# ---------------------------------------------------------------------------


def _scan_daily_dates(root_dir: Path, lang: str, current_date: str) -> list[str]:
    """Return sorted descending YYYY-MM-DD list for existing daily digest files."""
    daily_dir = root_dir / "rankings" / lang / "daily"
    dates: set[str] = {current_date}
    if daily_dir.is_dir():
        for entry in daily_dir.iterdir():
            if entry.is_file():
                match = _DAILY_FILE_RE.match(entry.name)
                if match:
                    dates.add(match.group(1))
    return sorted(dates, reverse=True)


def _render_archive(ctx: _Context, lang: str) -> str:
    t = UI[lang]
    other_lang = t["other_lang"]
    current_rel = _page_rel(lang, "archive.md")
    other_rel = _page_rel(other_lang, "archive.md")

    dates = _scan_daily_dates(ctx.root_dir, lang, ctx.date)
    other_daily_dir = ctx.root_dir / "rankings" / other_lang / "daily"

    rows: list[list[str]] = []
    for idx, d in enumerate(dates, start=1):
        report_href = _rel_link(current_rel, _daily_rel(lang, d))
        label = t["archive_digest_link"].format(date=d)
        if idx == 1:
            report_cell = f"[**{label}**]({report_href}) {t['archive_latest_badge']}"
        else:
            report_cell = f"[{label}]({report_href})"

        if (other_daily_dir / f"{d}.md").is_file() or d == ctx.date:
            other_href = _rel_link(current_rel, _daily_rel(other_lang, d))
            other_cell = f"[{t['lang_other']} ({d})]({other_href})"
        else:
            other_cell = "—"

        rows.append([str(idx), f"`{d}`", report_cell, other_cell])

    table = _render_table(
        [t["col_rank"], t["col_date"], t["col_report"], t["col_other_lang"]],
        rows,
        [":---:", "---", "---", "---"],
    )

    report_count = len(dates)
    if lang == "pl":
        reports_phrase = f"**{report_count}** {_plural_pl(report_count, 'raport', 'raporty', 'raportów')} w archiwum"
    else:
        reports_phrase = f"**{report_count}** {_plural_en(report_count, 'report', 'reports')} archived"

    sections = [
        '<a id="top"></a>',
        "",
        _render_subpage_nav(ctx, current_rel, lang, other_rel),
        "",
        f"# {t['archive_title']}",
        "",
        t["archive_subtitle"].format(reports_phrase=reports_phrase, date=dates[0] if dates else ctx.date),
        "",
        _render_category_bar(ctx, current_rel, lang),
        "",
        table,
        "",
        _render_footer(ctx, current_rel, lang, other_rel),
    ]
    return "\n".join(sections)


# ---------------------------------------------------------------------------
# Public Entrypoint
# ---------------------------------------------------------------------------


def _write_utf8(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not content.endswith("\n"):
        content += "\n"
    path.write_text(content, encoding="utf-8", newline="\n")
    return path


def generate_all_markdown(data: dict, root_dir: Path) -> list[Path]:
    """Generate all bilingual (EN + PL) Markdown files from ``data`` under ``root_dir``.

    Returns the list of generated file paths in deterministic order.
    """
    root = Path(root_dir)
    ctx = _build_context(data, root)
    generated: list[Path] = []

    # 1. Generate daily digests FIRST so archive scanning sees both EN & PL files on disk.
    for lang in ("en", "pl"):
        path = root / _daily_rel(lang, ctx.date)
        generated.append(_write_utf8(path, _render_daily_digest(ctx, lang)))

    # 2. Generate archive indexes, primary rankings, and all 8 category pages per language.
    for lang in ("en", "pl"):
        generated.append(_write_utf8(root / _page_rel(lang, "archive.md"), _render_archive(ctx, lang)))
        generated.append(_write_utf8(root / _page_rel(lang, "top-100.md"), _render_top_100(ctx, lang)))
        generated.append(_write_utf8(root / _page_rel(lang, "trending.md"), _render_trending(ctx, lang)))
        generated.append(_write_utf8(root / _page_rel(lang, "everyday-ai.md"), _render_everyday_ai(ctx, lang)))
        generated.append(_write_utf8(root / _page_rel(lang, "models.md"), _render_models(ctx, lang)))
        for slug in CANONICAL_SLUGS:
            generated.append(
                _write_utf8(root / _cat_rel(lang, slug), _render_category_page(ctx, slug, lang))
            )

    # 3. Generate bilingual README hubs last.
    generated.append(_write_utf8(root / "README.md", _render_readme(ctx, "en")))
    generated.append(_write_utf8(root / "README.pl.md", _render_readme(ctx, "pl")))

    return generated
