# Pocket Scraper

## What This Is

A data pipeline that scrapes credit card earn rate categories (e.g. "4x groceries", "5x travel") from issuer websites and normalizes them into a canonical vocabulary stored in SQLite. It feeds an upstream card optimization service that provides card metadata but lacks earn rate data. Chase cards are scraped live via Playwright; issuers that block headless browsers (e.g. Amex) are handled via hardcoded seed scripts.

## Core Value

Every card in the upstream API has accurate, normalized earn rate categories so the card optimization service can recommend the best card for any spend category.

## Requirements

### Validated

- ✓ Chase cards scraped live via Playwright — existing
- ✓ Amex cards seeded via hardcoded script (blocked issuer bypass) — existing
- ✓ Raw earn rates normalized to canonical 12-category vocabulary — existing
- ✓ Earn rates upserted to SQLite with card IDs from upstream API — existing
- ✓ PARSERS dispatch table for adding new issuers without restructuring — existing

### Active

- [ ] Capital One: one card scraped or hardcoded with normalized earn rates
- [ ] Citi: one card scraped or hardcoded with normalized earn rates
- [ ] Discover: one card scraped or hardcoded with normalized earn rates
- [ ] US Bank: one card scraped or hardcoded with normalized earn rates
- [ ] Bilt: one card scraped or hardcoded with normalized earn rates
- [ ] Each new issuer follows the same pattern (cards.yaml entry + parser or seed script)
- [ ] Blocked issuers get a seed script with clear update instructions (like seed_amex.py)

### Out of Scope

- Full catalog coverage (all cards per issuer) — one card per issuer for v1, expand later
- Real-time/live data freshness guarantees — script is run on-demand
- Dynamic scraping fallback (try scrape → fall back to hardcode) — keep it simple per issuer

## Context

- Upstream API at `localhost:8080` provides card metadata (cardId, name, issuer) but no earn rate data
- SQLite at `data/cardoptimizer.db` is the shared data store read by the upstream service
- Existing PARSERS dispatch table in `main.py` is the extension point for new scrapeable issuers
- seed_amex.py is the established pattern for blocked issuers — replicate for each blocked issuer
- cards.yaml + categories.yaml are the config layer; no code changes needed to add a card entry
- The canonical category vocabulary (12 categories) in categories.yaml should cover all new issuers; extend if needed

## Constraints

- **Tech Stack**: Python + Playwright + BeautifulSoup + SQLite — no new dependencies unless required
- **Issuer Blocking**: Assume any non-Chase issuer may block headless browsers; test first, hardcode if needed
- **Card IDs**: Each card entry in cards.yaml must use the cardId from the upstream API (not invented)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| One card per issuer for v1 | Validate scraping approach per issuer before full catalog coverage | — Pending |
| Hardcode blocked issuers (no fallback logic) | Keeps pipeline simple; fallback adds complexity for rare cases | — Pending |
| Reuse existing seed_amex.py pattern for blocked issuers | Established pattern, consistent with existing codebase | — Pending |

---
*Last updated: 2026-03-14 after initialization*
