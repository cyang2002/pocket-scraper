# Architecture

**Analysis Date:** 2026-03-14

## Pattern Overview

**Overall:** Flat pipeline script — single-entry CLI tool with no framework, no HTTP server, no async layers.

**Key Characteristics:**
- Linear pipeline: config load → browser fetch → HTML parse → normalize → DB upsert
- Issuer-specific logic is isolated via a `PARSERS` dispatch table keyed by issuer slug
- All state is external (SQLite on disk, YAML config files); no in-process state between runs
- No classes or OOP; everything is module-level functions

## Layers

**Configuration Layer:**
- Purpose: Declare which cards to scrape and what canonical categories exist
- Location: `cards.yaml`, `categories.yaml`
- Contains: Card IDs, URLs, issuers; canonical category list and alias mappings
- Depends on: Nothing
- Used by: `main.py` (cards), `normalizer.py` (categories)

**Browser/Fetch Layer:**
- Purpose: Render JavaScript-heavy issuer pages and return raw HTML
- Location: `main.py` → `fetch_html()`
- Contains: Playwright Chromium setup with anti-bot headers, `fetch_html()` function
- Depends on: Playwright
- Used by: `scrape_card()` in `main.py`

**Parse Layer:**
- Purpose: Extract raw earn rate tuples `(multiplier, raw_category, caveat)` from rendered HTML
- Location: `main.py` → `parse_chase()`, `parse_amex()`
- Contains: Per-issuer BeautifulSoup CSS-selector logic and regex patterns
- Depends on: BeautifulSoup, raw HTML string from fetch layer
- Used by: `scrape_card()` in `main.py`

**Normalization Layer:**
- Purpose: Map raw issuer-specific category strings to a fixed canonical vocabulary
- Location: `normalizer.py`
- Contains: `load_aliases()`, `normalize()`, internal `_normalize_key()`
- Depends on: `categories.yaml`
- Used by: `scrape_card()` in `main.py`

**Persistence Layer:**
- Purpose: Write earn rates to SQLite with upsert semantics
- Location: `db.py`
- Contains: `get_conn()`, `ensure_schema()`, `upsert_earn_rate()`
- Depends on: `sqlite3` stdlib, WAL-mode SQLite file at `data/cardoptimizer.db`
- Used by: `main.py`, `seed_amex.py`

## Data Flow

**Primary scrape flow:**

1. `main()` in `main.py` reads `cards.yaml` and calls `load_aliases()` + `ensure_schema()`
2. A single shared Playwright Chromium browser + page object is created
3. For each card, `scrape_card()` is called, which calls `fetch_html()` to render the URL
4. The rendered HTML string is passed to the issuer-specific parser (`parse_chase` or `parse_amex`)
5. Each raw `(multiplier, raw_category, caveat)` tuple is run through `_normalize_category()` → `normalize()`
6. Successfully normalized tuples are written to SQLite via `upsert_earn_rate()`

**Manual seed flow (Amex bypass):**

1. `seed_amex.py` contains hardcoded earn rate data (Amex blocks headless browsers)
2. Calls `ensure_schema()` then `upsert_earn_rate()` directly — skips fetch and parse layers entirely

**State Management:**
- Module-level globals in `normalizer.py` (`_ALIAS_MAP`, `_CANONICAL`) loaded once at startup via `load_aliases()`
- All other state is in SQLite; the script is otherwise stateless between runs

## Key Abstractions

**PARSERS dispatch table:**
- Purpose: Routes parsing to the correct issuer-specific function without conditionals throughout
- Location: `main.py` lines 115–118
- Pattern: `PARSERS = {"chase": parse_chase, "amex": parse_amex}` — issuer slug from `cards.yaml` is the key

**WAIT_SELECTORS table:**
- Purpose: Per-issuer CSS selector used to confirm JS has rendered before scraping
- Location: `main.py` lines 121–124
- Pattern: Paired with `PARSERS` — each issuer entry covers both fetch-readiness and parsing

**Canonical category vocabulary:**
- Purpose: Fixed set of 12 spend categories shared across all issuers and the upstream card API
- Location: `categories.yaml` (canonical list), `normalizer.py` (runtime mapping)
- Pattern: Alias map normalizes diverse raw strings; unknown strings are dropped with a warning

**Earn rate tuple:**
- Purpose: Intermediate representation between parse and persist layers
- Pattern: `(multiplier: float, raw_category: str, caveat: str | None)` — never a class, always a 3-tuple

## Entry Points

**`main.py` CLI:**
- Location: `main.py` → `main()`
- Triggers: `python main.py [--cards cards.yaml] [--db data/cardoptimizer.db] [--verbose]`
- Responsibilities: Argument parsing, logging setup, browser lifecycle, card iteration, error isolation

**`seed_amex.py` CLI:**
- Location: `seed_amex.py` → `main()`
- Triggers: `python seed_amex.py [--db data/cardoptimizer.db]`
- Responsibilities: Hardcode-seed Amex card earn rates directly to DB when live scraping is blocked

**Diagnostic scripts (not production):**
- `diag_issuers.py`: Probe issuer pages for bot-detection markers and content health
- `dump_html.py`: Save raw HTML from issuer pages to `html_dumps/` for selector development
- `analyze_html.py`: Fetch issuer pages, extract earn-rate-adjacent HTML, write `html_dumps/analysis.md`

## Error Handling

**Strategy:** Log-and-continue at the card level; per-category failures skip and warn.

**Patterns:**
- `scrape_card()` returns 0 and logs a warning on missing parser, no earn rates found, or unnormalizable category
- `main()` wraps each `scrape_card()` call in `try/except Exception` with `log.exception()` so one card failure does not abort the run
- No retry logic; failures are silent-skip with log output

## Cross-Cutting Concerns

**Logging:** `logging` stdlib via module-level `log = logging.getLogger(__name__)` in `main.py`; level set by `--verbose` flag
**Validation:** Category normalization acts as implicit validation — unknown categories are dropped, not stored
**Authentication:** None — scraper uses browser user-agent spoofing and webdriver flag suppression to evade bot detection
