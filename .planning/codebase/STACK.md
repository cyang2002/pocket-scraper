# Technology Stack

**Analysis Date:** 2026-03-14

## Languages

**Primary:**
- Python 3.x - All application code (system Python 3.9.6 detected; no `.python-version` pinning)

## Runtime

**Environment:**
- CPython — standard interpreter, no special runtime requirements

**Package Manager:**
- pip (implied by `requirements.txt`)
- Lockfile: Not present — `requirements.txt` has no pinned versions

## Frameworks

**Core:**
- None — plain Python scripts; entry point is `main.py`

**Testing:**
- pytest — test runner; config in `pytest.ini`
- pytest-asyncio — async test support (`asyncio_mode = auto` in `pytest.ini`)

**Build/Dev:**
- None detected — no build system, no Makefile

## Key Dependencies

**Critical:**
- `playwright` (unpinned) — headless Chromium browser automation for scraping JavaScript-rendered card pages; used in `main.py` via `playwright.sync_api.sync_playwright`
- `beautifulsoup4` (unpinned) — HTML parsing after Playwright renders pages; used in `main.py` via `bs4.BeautifulSoup`
- `pyyaml` (unpinned) — loads `cards.yaml` (card config) and `categories.yaml` (normalization aliases); used in `main.py` and `normalizer.py`

**Infrastructure:**
- `sqlite3` (stdlib) — local database layer; accessed directly in `db.py`

**Testing:**
- `pytest` (unpinned) — test runner
- `pytest-asyncio` (unpinned) — async test mode

## Configuration

**Environment:**
- No `.env` file pattern detected; no environment variables used
- Card targets configured via `cards.yaml`
- Category normalization configured via `categories.yaml`

**Build:**
- No build config files — no `pyproject.toml`, `setup.py`, or `setup.cfg`

## Platform Requirements

**Development:**
- Python 3.x (3.9+ recommended given `from __future__ import annotations` usage and union type hints like `str | None`)
- Playwright browser binaries must be installed separately: `playwright install chromium`

**Production:**
- No deployment target detected — designed as a local CLI tool
- Chromium must be available in the execution environment for live scraping
- SQLite database stored at `data/cardoptimizer.db` (not committed; `data/` is gitignored)
- Amex cards require manual seeding via `seed_amex.py` — live Amex scraping is blocked by bot detection

---

*Stack analysis: 2026-03-14*
