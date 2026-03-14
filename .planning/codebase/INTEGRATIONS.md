# External Integrations

**Analysis Date:** 2026-03-14

## APIs & External Services

**Credit Card Issuer Websites (scraped — not formal API integrations):**
- Chase — earn rates scraped from public card detail pages
  - Client: Playwright headless Chromium + BeautifulSoup
  - Auth: None (public pages)
  - Example URLs: `https://creditcards.chase.com/rewards-credit-cards/sapphire/preferred`
  - Wait selector: `div.product-hero-card-point`

- American Express — earn rates NOT live-scraped (bot detection blocks headless browsers)
  - Client: N/A for live scraping; rates hardcoded in `seed_amex.py`
  - Auth: None
  - Example URLs: `https://www.americanexpress.com/us/credit-cards/card/gold-card/`
  - Note: `parse_amex()` in `main.py` exists as a parser but Amex actively blocks headless browsers; `seed_amex.py` is the operational path

**Upstream Card API (referenced but not directly called from scraper):**
- Local API at `localhost:8080` — referenced in `cards.yaml` comments for card ID lookup
  - Used manually to resolve card IDs: `GET /api/cards?issuer=CHASE`
  - Not called programmatically by this codebase; ID values are hardcoded in `cards.yaml`

## Data Storage

**Databases:**
- SQLite — local file at `data/cardoptimizer.db`
  - Connection: hardcoded path `DB_PATH = Path(__file__).parent / "data" / "cardoptimizer.db"` in `db.py`; overridable via `--db` CLI flag
  - Client: stdlib `sqlite3` with WAL journal mode enabled
  - Schema: single table `earn_rates(id, card_id, category, multiplier, caveats, last_verified)`
  - The `--db` flag allows pointing at an external SQLite file (e.g., from a `card-api` project)

**File Storage:**
- Local filesystem only — `data/` directory for SQLite DB, `html_dumps/` for debug HTML snapshots

**Caching:**
- None

## Authentication & Identity

**Auth Provider:**
- None — no user authentication in this tool
- Playwright context uses a spoofed Chrome user-agent and disables `navigator.webdriver` to avoid bot detection on scraped sites

## Monitoring & Observability

**Error Tracking:**
- None — errors logged to stderr via Python stdlib `logging`

**Logs:**
- stdlib `logging` module; format `%(levelname)s  %(message)s`
- Log level controlled by `--verbose` / `-v` CLI flag (DEBUG vs INFO)

## CI/CD & Deployment

**Hosting:**
- Not applicable — local CLI script only

**CI Pipeline:**
- None detected

## Environment Configuration

**Required env vars:**
- None — no environment variables used anywhere in the codebase

**Secrets location:**
- Not applicable — no secrets or credentials required

## Webhooks & Callbacks

**Incoming:**
- None

**Outgoing:**
- None

---

*Integration audit: 2026-03-14*
