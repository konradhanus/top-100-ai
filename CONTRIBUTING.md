# Contributing to `top-100-ai` / Jak współtworzyć `top-100-ai`

[🇬🇧 English](#english) | [🇵🇱 Polski](#polski)

---

## English

Thank you for helping keep **Top 100 AI** accurate, practical, and genuinely useful!

### How This Repository Works

- **Automated daily updates**: A GitHub Actions workflow (`.github/workflows/daily-update.yml`) runs every day at `06:00 UTC` via `python scripts/run_daily.py --validate-links`.
- **Zero runtime dependencies**: The entire pipeline in `src/top100ai/` uses pure Python 3.12 standard library only (no `pip install` needed in production).
- **Generated files**: `README.md`, `README.pl.md`, `rankings/**/*.md`, `data/latest.json`, `data/snapshots/*.json`, `data/history.json`, and `docs/data.json` are generated automatically — do not hand-edit generated Markdown tables; edit the source modules or glossary instead.

### High-Impact Ways to Contribute

1. **Suggest a missing AI project or fix a category**: Update category rules or curated overrides in `src/top100ai/categories.py` (or open an issue).
2. **Improve Polish descriptions**: Add or refine natural Polish one-line summaries in `data/pl_glossary.json`.
3. **Enhance Markdown reports or the web portal**: Edit `src/top100ai/md_generator.py`, `src/top100ai/site_builder.py`, or `docs/` (`index.html`, `styles.css`, `app.js`).

### Local Development & Testing

```bash
# 1. Install test dependencies (Python 3.12+)
pip install -r requirements-dev.txt

# 2. Fast regeneration from existing data/latest.json (no GitHub API calls)
python scripts/run_daily.py --skip-collect --validate-links

# 3. Full live refresh (set GITHUB_TOKEN to avoid low rate limits)
python scripts/run_daily.py --validate-links

# 4. Run tests and verify web portal JS syntax
pytest -v
node --check docs/app.js
```

### Pull Request Checklist

- Keep runtime code strictly Python 3.12 stdlib (no third-party runtime packages).
- Always specify `encoding="utf-8"` for file I/O (Windows + Polish diacritics & emoji safety).
- Ensure `pytest -v`, `node --check docs/app.js`, and `python scripts/run_daily.py --validate-links-only` all pass.

---

## Polski

Dziękujemy za pomoc w utrzymaniu rankingu **Top 100 AI** aktualnym, rzetelnym i praktycznym!

### Jak działa to repozytorium

- **Codzienna automatyzacja**: Workflow GitHub Actions (`.github/workflows/daily-update.yml`) uruchamia się codziennie o `06:00 UTC` poleceniem `python scripts/run_daily.py --validate-links`.
- **Zero zależności uruchomieniowych**: Cały pipeline w `src/top100ai/` korzysta wyłącznie z biblioteki standardowej Pythona 3.12.
- **Pliki generowane automatycznie**: `README.md`, `README.pl.md`, `rankings/**/*.md`, `data/latest.json`, `data/snapshots/*.json`, `data/history.json` oraz `docs/data.json` są odświeżane automatycznie — zamiast ręcznie edytować wygenerowane tabele Markdown, wprowadź zmianę w kodzie generatora lub słowniku.

### Najlepsze sposoby na wkład

1. **Zgłoś brakujący projekt AI lub popraw kategorię**: Zaktualizuj reguły lub ręczne przypisania w `src/top100ai/categories.py` (albo utwórz Issue).
2. **Ulepsz polskie opisy**: Dodaj lub popraw naturalne, zwięzłe polskie opisy w `data/pl_glossary.json`.
3. **Rozwijaj raporty Markdown lub stronę webową**: Edytuj `src/top100ai/md_generator.py`, `src/top100ai/site_builder.py` lub pliki w `docs/` (`index.html`, `styles.css`, `app.js`).

### Lokalne uruchomienie i testy

```bash
# 1. Zainstaluj zależności testowe (Python 3.12+)
pip install -r requirements-dev.txt

# 2. Szybkie przeliczenie Markdown i strony z istniejącego data/latest.json (bez zapytań API)
python scripts/run_daily.py --skip-collect --validate-links

# 3. Pełne odświeżenie z GitHub API (zalecana zmienna środowiskowa GITHUB_TOKEN)
python scripts/run_daily.py --validate-links

# 4. Uruchom testy i sprawdź składnię JS portalu
pytest -v
node --check docs/app.js
```

### Lista kontrolna przed Pull Requestem

- Kod uruchomieniowy korzysta wyłącznie z biblioteki standardowej Pythona 3.12.
- Wszystkie operacje na plikach jawnie ustawiają `encoding="utf-8"` (polskie znaki i emoji na Windows).
- Polecenia `pytest -v`, `node --check docs/app.js` oraz `python scripts/run_daily.py --validate-links-only` kończą się bez błędów.
