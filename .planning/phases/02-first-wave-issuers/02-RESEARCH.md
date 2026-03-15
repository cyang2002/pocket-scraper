# Phase 02: First Wave Issuers - Research

**Researched:** 2026-03-14
**Domain:** Credit card earn rate parsing — Capital One, Citi, Discover
**Confidence:** HIGH (based on actual HTML dumps in the repo, live code inspection)

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| CAPONE-01 | At least one Capital One card entry in cards.yaml with valid cardId from upstream API | Must query `curl localhost:8080/api/cards?issuer=CAPITAL_ONE` to get real cardId; Venture X is the target card |
| CAPONE-02 | Capital One earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories | HTML dump confirms page renders with Playwright; earn rates in `showcase-headline` / `showcase-body` elements; seed script is safer given Angular SSR uncertainty |
| CAPONE-03 | Capital One parser (or seed script) follows existing patterns — PARSERS table entry or seed_*.py file | `seed_amex.py` is the direct template for a seed script; a parser would add issuer key to PARSERS dict in `main.py` |
| CITI-01 | At least one Citi card entry in cards.yaml with valid cardId from upstream API | Must query `curl localhost:8080/api/cards?issuer=CITI` to get real cardId; Citi Double Cash is the target card |
| CITI-02 | Citi earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories | HTML dump confirms Citi page renders with Playwright (Angular SSR); earn rates in `accelerator-bar` + `item-heading` elements; scraping is plausible |
| CITI-03 | Citi parser (or seed script) follows existing patterns | Scrape path: add `parse_citi` to PARSERS dict; seed path: `seed_citi.py` modeled on `seed_amex.py` |
| DISC-01 | At least one Discover card entry in cards.yaml with valid cardId from upstream API | Must query `curl localhost:8080/api/cards?issuer=DISCOVER` to get real cardId; Discover it Cash Back is the target |
| DISC-02 | Discover earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories | HTML dump confirms Discover page renders (server-side rendered HTML, NOT Angular); earn rates in `cf-list__item-element` + `cmp-title_text-heading-2` elements; scraping is plausible |
| DISC-03 | Discover parser (or seed script) follows existing patterns | Scrape path: add `parse_discover` to PARSERS dict; seed path: `seed_discover.py` modeled on `seed_amex.py` |
</phase_requirements>

---

## Summary

Phase 2 adds three new issuers — Capital One, Citi, and Discover — each requiring: a `cards.yaml` entry with a real upstream API `cardId`, earn rates written to SQLite using canonical categories, and an implementation that follows one of two existing patterns (a PARSERS dispatch entry in `main.py` for live scraping, or a `seed_*.py` script for blocked/hardcoded issuers).

The project already has working HTML dumps (`html_dumps/capitalone.html`, `citi.html`, `discover.html`) that were captured by running `analyze_html.py`. These dumps reveal the exact HTML structure for each issuer's earn rate section. The Playwright infrastructure (headless Chromium with bot detection evasion) already exists in `main.py` and successfully rendered all three sites during the dump phase. Whether each site will render consistently enough for production scraping requires a test run via `diag_issuers.py`, but the HTML evidence strongly suggests all three are viable scrape targets. The seed pattern (`seed_amex.py`) is available as a fallback.

All three issuers' earn rates map cleanly to existing canonical categories — no new categories are needed. The normalizer handles case and whitespace normalization automatically, but category aliases may need to be extended in `categories.yaml` to match the exact raw strings emitted by each issuer's page.

**Primary recommendation:** Attempt live scraping for all three issuers first (HTML dumps confirm content renders); use seed scripts as fallback if production runs fail. Follow the Capital One seed pattern for any blocked issuer since its earn rates are simple and well-documented.

---

## Standard Stack

### Core (all inherited from Phase 1 infrastructure)
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Playwright (sync_api) | already installed | Headless Chromium scraping | Existing infrastructure in `main.py` |
| BeautifulSoup4 | already installed | HTML parsing after Playwright renders | Existing infrastructure |
| PyYAML | already installed | Read `cards.yaml` and `categories.yaml` | Existing infrastructure |
| sqlite3 (stdlib) | stdlib | Database writes via `db.py` | Existing infrastructure |

**Installation:** No new dependencies required for this phase.

---

## Architecture Patterns

### Pattern 1: Live Scraper (PARSERS entry in main.py)

**What:** Write a `parse_<issuer>(soup: BeautifulSoup) -> list[tuple[float, str, str | None]]` function; add the issuer key to the `PARSERS` dict; add a `WAIT_SELECTORS` entry for the JS-rendered element to wait for.

**When to use:** When the HTML dump shows earn rate content is present and CSS selectors are stable.

**Template (from existing `parse_chase`):**
```python
# Source: main.py — existing parse_chase and parse_amex patterns

def parse_<issuer>(soup: BeautifulSoup) -> list[tuple[float, str, str | None]]:
    results = []
    for item in soup.select("<css_selector_for_earn_rate_rows>"):
        multiplier = float(...)
        raw_category = ...
        caveat = ...
        results.append((multiplier, raw_category, caveat))
    return results

PARSERS = {
    "chase": parse_chase,
    "amex": parse_amex,
    "<issuer>": parse_<issuer>,   # ADD HERE
}

WAIT_SELECTORS = {
    "chase": "div.product-hero-card-point",
    "amex": "li[class*='_listItem_']",
    "<issuer>": "<wait_selector>",  # ADD HERE
}
```

**cards.yaml entry template:**
```yaml
  - id: "<32-char-hex-from-upstream-api>"
    name: <Card Name>
    issuer: <issuer_key>     # must match PARSERS key exactly
    url: <card_url>
```

### Pattern 2: Seed Script (seed_*.py)

**What:** Standalone Python file with hardcoded RATES list; call `upsert_earn_rate` for each row; run manually when data needs refreshing.

**When to use:** When live scraping is blocked or CSS selectors are too fragile.

**Template (from `seed_amex.py`):**
```python
#!/usr/bin/env python3
"""
Seed <Issuer> earn rates manually — <Issuer> blocks headless browsers so live scraping isn't viable.
Rates hardcoded from published card terms. Run when data needs refreshing.
Usage: python seed_<issuer>.py [--db data/cardoptimizer.db]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from db import ensure_schema, upsert_earn_rate, DB_PATH

CARD_ID = "<32-char-hex-from-upstream-api>"

RATES = [
    (CARD_ID, "travel",    10.0, "Hotels & rental cars booked through Capital One Travel"),
    (CARD_ID, "travel",     5.0, "Flights and vacation rentals booked through Capital One Travel"),
    (CARD_ID, "other",      2.0, None),
]

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH, type=Path)
    args = ap.parse_args()
    ensure_schema(args.db)
    for card_id, category, multiplier, caveats in RATES:
        upsert_earn_rate(card_id, category, multiplier, caveats, args.db)
        print(f"  {multiplier}x  {category:<20s}  ({card_id[:8]}...)")
    print(f"\nSeeded {len(RATES)} rows into {args.db}")

if __name__ == "__main__":
    main()
```

### Anti-Patterns to Avoid
- **Inventing cardIds:** Never hardcode a made-up ID. Always fetch from `curl -s "localhost:8080/api/cards?issuer=<ISSUER>"` — the upstream service owns those IDs.
- **Adding a cards.yaml entry with `issuer` key not in PARSERS:** The scrape path will silently skip the card; ensure the key matches exactly.
- **Skipping WAIT_SELECTORS:** Without a wait selector, Playwright returns the page before Angular/JS renders the earn rate content, producing an empty parse.
- **Hardcoding new canonical categories:** The 12-category vocabulary is locked. Add aliases to `categories.yaml` instead of new top-level entries.
- **One-off scripts outside the two patterns:** Requirements explicitly require PARSERS entry OR seed_*.py. An ad-hoc script that bypasses these patterns fails CAPONE-03/CITI-03/DISC-03.

---

## Issuer-Specific HTML Findings

### Capital One Venture X

**URL:** `https://www.capitalone.com/credit-cards/venture-x/`
**Rendering:** Angular SPA — content IS present in HTML dump, page renders with Playwright.
**Earn rate HTML structure (confirmed from `html_dumps/capitalone.html`):**

The earn rates appear in a `card-showcase-default` section with id `venture-rtb`. Each tier is a `showcase-item` div:
```html
<h3 class="showcase-headline">10X</h3>
<div class="showcase-body">Miles on hotels & rental cars booked through Capital One Travel</div>

<h3 class="showcase-headline">5X</h3>
<div class="showcase-body">Miles on flights and vacation rentals booked through Capital One Travel</div>

<h3 class="showcase-headline">2X</h3>
<div class="showcase-body">Miles on all other purchases, every day</div>
```

**CSS selector strategy:**
```python
section#venture-rtb .showcase-item
# Per item: h3.showcase-headline gives "10X", "5X", "2X"
# Per item: div.showcase-body gives the category description
```

**Multiplier extraction:** Regex `r"(\d+)X"` on the headline text.
**Category extraction:** The body text maps as:
- "hotels & rental cars booked through Capital One Travel" → `travel`
- "flights and vacation rentals booked through Capital One Travel" → `travel`
- "all other purchases" → `other`

**Note:** Both 10X and 5X map to `travel`. The `(card_id, category)` UNIQUE constraint means only one travel rate can be stored. This is a design constraint; the higher rate (10X) would win if written last, or the first written survives. The seed approach gives explicit control over which rate to store (recommend storing 10X for hotels/rental cars as the headline rate, 5X for flights — but they conflict on the same canonical category). **This is a key open question** — see Open Questions section.

**Seed approach earn rates:**
```
10.0x  travel    "Hotels & rental cars booked through Capital One Travel"
5.0x   travel    "Flights and vacation rentals booked through Capital One Travel"  ← CONFLICTS with above
2.0x   other     None
```

Given the UNIQUE(card_id, category) constraint, one approach is to store both under `travel` as separate upserts — the last write wins. Alternatively, store only the 2X base rate + a single 10X travel rate with the combined caveat. The planner should decide.

**Recommended approach:** Seed script (Capital One uses Angular SSR — `_ngcontent-web-shell-*` attributes are stable but rely on Angular rendering; a seed is more maintainable for a premium card with well-known fixed rates).

---

### Citi Double Cash

**URL:** `https://www.citi.com/credit-cards/citi-double-cash-credit-card`
**Rendering:** Angular SPA — content IS present in HTML dump, page renders with Playwright.
**Earn rate HTML structure (confirmed from `html_dumps/citi.html` and `html_dumps/analysis.md`):**

The key earn rate container uses `accelerator-bar` divs with `item-heading` h3 elements:
```html
<div class="accelerator-bar ...">
  <h3 class="item-heading mb-1" id="c0-accerator-h3-1">
    <span style="color: #FFF">Unlimited 2% cash back</span>
  </h3>
  <div class="item-description ...">
    Earn unlimited 1% cash back when you buy, plus an additional 1% as you pay, on every purchase.
  </div>
</div>
```

Additional benefit `h3` via `benefit-header` div:
```html
<h3 class="item-heading m-0" id="c0-feature-layout-content-list-1-benefit-h3">
  Plus, earn a total of 5% on select travel
</h3>
```

**Card's actual earn structure:**
- 2% cash back on all purchases (1% when you buy + 1% when you pay) → `other` at 2.0x
- 5% on hotels, car rentals, and attractions via Citi Travel portal → `travel` at 5.0x (bonus, portal-specific)

**Note:** Citi Double Cash is a flat-rate card. Its simplicity makes it ideal for a seed script:
```
2.0x  other   "1% when you buy + 1% as you pay on every purchase"
5.0x  travel  "Hotels, car rentals, and attractions booked through Citi Travel portal"
```

**Recommended approach:** Seed script. The Angular attribute names (`_ngcontent-cardsmarketingjs-c3041964511=""`) change on deploy, making CSS selectors fragile. The `item-heading` class is stable but the earn rate text ("Unlimited 2% cash back") requires regex parsing that's more complex than it's worth for a flat-rate card.

---

### Discover it Cash Back

**URL:** `https://www.discover.com/credit-cards/cash-back/it-card.html`
**Rendering:** Server-side rendered HTML (NOT Angular) — Discover uses a CMS-based server-rendered page.
**Earn rate HTML structure (confirmed from `html_dumps/discover.html`):**

```html
<div class="cf-list__item-element-value cmp-title_text-heading-2">
  <div class="title">
    Earn <span class="orange-text"><strong>5</strong>% Cash Back</span>
  </div>
</div>
<div class="cf-list__item-element-value cmp-text-subcontent">
  <p>On everyday purchases at different places you shop each quarter – like grocery
  stores, restaurants, gas stations, and more – up to the quarterly maximum when you activate.</p>
</div>
```

**Card's actual earn structure:**
- 5% on rotating quarterly categories (groceries, restaurants, gas stations, etc.) → challenging to represent as a single canonical category; best seeded as `other` at 5.0x with caveat, or the most common rotating category
- 1% on all other purchases → `other` at 1.0x

**Note:** The Discover it Cash Back rotating categories make it non-trivial to model. The canonical category vocabulary doesn't have a "rotating" category. The practical approach is to seed it as `other` at 1.0% base rate with a caveat noting the 5% rotating categories, OR to pick the most prominent category (e.g., `groceries` at 5.0x with caveat). The 1% base rate on everything is the stable fact.

**Recommended approach:** Seed script. The 5% rotating categories change quarterly and cannot be accurately represented with a static category mapping. A seed script documents the base rate accurately.

**Seed approach earn rates:**
```
5.0x  other   "Rotating quarterly categories up to quarterly max when activated (groceries, restaurants, gas stations, and more)"
1.0x  other   "All other purchases"
```

Note: Both are `other` — the UNIQUE constraint means only one `other` row can exist. Recommend storing just the base 1% as `other` with a descriptive caveat, and making a judgment call on whether to add a second row under a more specific category. See Open Questions.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| CardId lookup | Manual research / hardcoding | `curl localhost:8080/api/cards?issuer=<ISSUER>` | Upstream API owns the IDs; hardcoded IDs will break |
| DB schema / upsert | Custom SQL | `db.upsert_earn_rate()` | Already handles UNIQUE conflict, timestamps, WAL mode |
| Category normalization | Custom string matching | `normalizer.normalize()` + `categories.yaml` aliases | Already handles case, spaces, hyphens; extend aliases not code |
| Bot evasion for scraping | Custom browser config | Playwright context in `main.py` | Already configured with user-agent spoofing, webdriver flag hiding |

---

## Common Pitfalls

### Pitfall 1: Wrong Issuer String in cards.yaml
**What goes wrong:** `issuer: capital_one` or `issuer: Capital One` causes `PARSERS.get(issuer)` to return None, scraping silently skipped.
**Why it happens:** The `scrape_card` function does `card["issuer"].lower()` and looks up in PARSERS. PARSERS keys must match exactly.
**How to avoid:** Use lowercase, underscore-free key that exactly matches the PARSERS key you add (e.g., `issuer: capitalone`).
**Warning signs:** Log line "No parser for issuer 'X' — skipping".

### Pitfall 2: CardId from Wrong Issuer Query String
**What goes wrong:** `curl localhost:8080/api/cards?issuer=CAPITALONE` returns 0 results because the upstream API uses a different enum value (e.g., `CAPITAL_ONE`).
**Why it happens:** The upstream API issuer enum is separate from our internal `issuer` key in cards.yaml.
**How to avoid:** Try multiple enum variants: `CAPITAL_ONE`, `CAPITALONE`, `CapitalOne`. Compare with existing working examples (`CHASE`, `AMERICAN_EXPRESS`).
**Warning signs:** Empty JSON array response from the API.

### Pitfall 3: Angular-Rendered CSS Selectors Break
**What goes wrong:** A parser using `_ngcontent-cardsmarketingjs-c3041964511=""` attribute selectors works once but fails after Citi/Capital One deploys a new Angular build (attribute hashes change).
**Why it happens:** Angular scoped attribute selectors (`_ngcontent-*`) are generated at build time and change on every deployment.
**How to avoid:** Use stable class names only (`accelerator-bar`, `item-heading`, `showcase-headline`, `showcase-body`). Avoid any `_ngcontent-*` selectors.
**Warning signs:** Parser returns 0 results after a site update.

### Pitfall 4: UNIQUE Constraint Violation on Duplicate Categories
**What goes wrong:** A card has multiple earn rates for the same canonical category (e.g., Capital One Venture X has 10X and 5X both mapped to `travel`). Only one row is stored; the other is silently overwritten.
**Why it happens:** SQLite schema enforces `UNIQUE (card_id, category)` — by design.
**How to avoid:** Decide upfront which rate to store when a card has multiple tiers for the same canonical category. Document the decision in the seed script or parser comments.
**Warning signs:** Fewer rows than expected in the database after seeding.

### Pitfall 5: Discover's Rotating Categories Have No Stable Mapping
**What goes wrong:** Trying to parse Discover's 5% rotating category list results in a category string like "grocery stores, restaurants, gas stations" which doesn't map to any single canonical category.
**Why it happens:** Discover it Cash Back uses quarterly rotating categories by design.
**How to avoid:** Hardcode Discover in a seed script; use `other` for the base rate with a descriptive caveat.
**Warning signs:** `normalize()` returns None for the category string; log shows many "Cannot normalize category" warnings.

### Pitfall 6: Missing WAIT_SELECTORS Entry for New Issuer
**What goes wrong:** `scrape_card` falls through to `WAIT_SELECTORS.get(issuer, "body")` — it waits for `body` (always present), then parses before JS/Angular has rendered earn rate content.
**Why it happens:** WAIT_SELECTORS dict is checked via `.get()` with a `"body"` default.
**How to avoid:** Always add a WAIT_SELECTORS entry alongside every PARSERS entry. Pick a CSS selector that only appears after the earn rate section renders.
**Warning signs:** Parser returns 0 results even though manual inspection of the page shows earn rates.

---

## Code Examples

### Adding a New Issuer to PARSERS (scrape path)
```python
# Source: main.py — existing pattern

def parse_capitalone(soup: BeautifulSoup) -> list[tuple[float, str, str | None]]:
    results = []
    section = soup.select_one("section#venture-rtb")
    if not section:
        return results
    for item in section.select(".showcase-item"):
        headline = item.select_one(".showcase-headline")
        body = item.select_one(".showcase-body")
        if not headline or not body:
            continue
        m = re.match(r"(\d+)X", headline.get_text(strip=True))
        if not m:
            continue
        multiplier = float(m.group(1))
        raw_category = body.get_text(separator=" ", strip=True)
        results.append((multiplier, raw_category, None))
    return results

PARSERS = {
    "chase": parse_chase,
    "amex": parse_amex,
    "capitalone": parse_capitalone,   # new
}

WAIT_SELECTORS = {
    "chase": "div.product-hero-card-point",
    "amex": "li[class*='_listItem_']",
    "capitalone": "section#venture-rtb",  # new
}
```

### Adding a cards.yaml Entry
```yaml
  - id: "<32-char-hex-from-upstream-api>"
    name: Capital One Venture X
    issuer: capitalone
    url: https://www.capitalone.com/credit-cards/venture-x/
```

### Fetching cardId from Upstream API
```bash
# Find the correct issuer enum (check existing cards for pattern):
curl -s "localhost:8080/api/cards?issuer=CHASE" | python3 -m json.tool | head -10

# Then try for new issuers:
curl -s "localhost:8080/api/cards?issuer=CAPITAL_ONE" | python3 -m json.tool
curl -s "localhost:8080/api/cards?issuer=CITI" | python3 -m json.tool
curl -s "localhost:8080/api/cards?issuer=DISCOVER" | python3 -m json.tool
```

### Extending categories.yaml with New Aliases
```yaml
# Source: categories.yaml — extend aliases section only, never add top-level canonical
travel:
  # ... existing aliases ...
  - hotels_and_rental_cars_booked_through_capital_one_travel
  - flights_and_vacation_rentals_booked_through_capital_one_travel

other:
  # ... existing aliases ...
  - every_purchase
  - all_purchases_every_day
```

### Seed Script Invocation
```bash
# Run seed for a blocked issuer:
python seed_capitalone.py
python seed_citi.py
python seed_discover.py

# Or point at production DB:
python seed_capitalone.py --db /path/to/cardoptimizer.db
```

### Running find_unknown_categories.py After Writing Parsers
```bash
# Verify no new raw category strings are being dropped:
python find_unknown_categories.py
# Should report 0 unknown strings; any reported mean aliases need to be added to categories.yaml
```

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| One-off scraper per issuer | PARSERS dispatch table + seed_*.py pattern | Phase 1 | Adding a new issuer is additive, not structural |
| Extend canonical categories | Extend aliases only | Phase 1 decision | 12 categories frozen; category strings from new issuers handled via alias mapping |

---

## Open Questions

1. **Capital One: 10X vs 5X conflict on `travel` canonical category**
   - What we know: Both 10X (hotels/rentals) and 5X (flights) map to `travel`. UNIQUE(card_id, category) allows only one row.
   - What's unclear: Which rate should be stored? Should both be stored with different caveats under the same category (last write wins), or should one be dropped?
   - Recommendation: Store 10X for `travel` with caveat "Hotels & rental cars via Capital One Travel"; a future schema change could add a `sub_category` to distinguish. For now, document the decision explicitly in the seed script.

2. **Discover: 5% rotating categories — which canonical category to use?**
   - What we know: The 5% rate applies to rotating quarterly categories (groceries, restaurants, gas, etc.) not a single canonical category.
   - What's unclear: Store as `other` at 5.0x? Or store as the "most common" rotating category (e.g., `groceries`)?
   - Recommendation: Store 1% base as `other` with caveat. Skip the 5% rotating rate or store it under `other` at 5.0x with a caveat explaining the rotation. The card optimization service's use case (recommend best card per category) won't be well-served by a rotating 5% under `other` anyway.

3. **Whether upstream API issuer enum strings are known**
   - What we know: Existing working values are `CHASE` and `AMERICAN_EXPRESS` (inferred from `seed_amex.py` comment).
   - What's unclear: Exact enum values for `CAPITAL_ONE`, `CITI`, `DISCOVER`.
   - Recommendation: The planner's first task for each issuer should be to run `curl localhost:8080/api/cards?issuer=...` with several candidate strings and confirm which returns results.

4. **Whether Citi/Capital One Angular pages are stable enough to scrape in production**
   - What we know: HTML dumps confirmed content renders. But `_ngcontent-*` attributes change on deploy.
   - What's unclear: Whether stable class selectors (`accelerator-bar`, `showcase-item`, `item-heading`) survive Angular recompilation.
   - Recommendation: Use seed scripts for both Citi and Capital One (both are flat-rate or simple-tiered cards with well-known fixed rates); these are lower maintenance than scrapers for sites that deploy frequently.

---

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (pytest.ini present, testpaths = tests) |
| Config file | `pytest.ini` |
| Quick run command | `pytest tests/ -x -q` |
| Full suite command | `pytest tests/ -v` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| CAPONE-01 | cards.yaml has valid Capital One entry | smoke | `pytest tests/test_cards_yaml.py::test_capitalone_entry -x` | ❌ Wave 0 |
| CAPONE-02 | Seed or scraper writes Capital One earn rate to SQLite | integration | `pytest tests/test_seed_capitalone.py -x` OR `pytest tests/test_parser_capitalone.py -x` | ❌ Wave 0 |
| CAPONE-03 | Implementation follows patterns (seed or PARSERS entry) | unit | covered by CAPONE-02 test structure | ❌ Wave 0 |
| CITI-01 | cards.yaml has valid Citi entry | smoke | `pytest tests/test_cards_yaml.py::test_citi_entry -x` | ❌ Wave 0 |
| CITI-02 | Seed or scraper writes Citi earn rate to SQLite | integration | `pytest tests/test_seed_citi.py -x` OR `pytest tests/test_parser_citi.py -x` | ❌ Wave 0 |
| CITI-03 | Implementation follows patterns | unit | covered by CITI-02 test structure | ❌ Wave 0 |
| DISC-01 | cards.yaml has valid Discover entry | smoke | `pytest tests/test_cards_yaml.py::test_discover_entry -x` | ❌ Wave 0 |
| DISC-02 | Seed or scraper writes Discover earn rate to SQLite | integration | `pytest tests/test_seed_discover.py -x` OR `pytest tests/test_parser_discover.py -x` | ❌ Wave 0 |
| DISC-03 | Implementation follows patterns | unit | covered by DISC-02 test structure | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/ -x -q`
- **Per wave merge:** `pytest tests/ -v`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_cards_yaml.py` — validates cards.yaml structure and required issuer entries (CAPONE-01, CITI-01, DISC-01)
- [ ] `tests/test_seed_capitalone.py` — integration test: run seed, verify rows in tmp_db (CAPONE-02)
- [ ] `tests/test_seed_citi.py` — integration test: run seed, verify rows in tmp_db (CITI-02)
- [ ] `tests/test_seed_discover.py` — integration test: run seed, verify rows in tmp_db (DISC-02)
- [ ] If parsers chosen: `tests/test_parser_capitalone.py`, `tests/test_parser_citi.py`, `tests/test_parser_discover.py` — parse from saved HTML fixture, assert returned tuples

**Note on parser tests:** Parser unit tests should load the saved `html_dumps/<issuer>.html` as a fixture (not require live network access). This pattern was not used for existing parsers but is the correct approach for testable, network-free unit tests.

---

## Sources

### Primary (HIGH confidence)
- `html_dumps/capitalone.html` — Live Playwright capture of Capital One Venture X page; earn rates confirmed in `section#venture-rtb .showcase-item`
- `html_dumps/citi.html` — Live Playwright capture of Citi Double Cash page; earn rates in `accelerator-bar` + `item-heading` elements
- `html_dumps/discover.html` — Live Playwright capture of Discover it Cash Back page; earn rates in `cf-list__item-element` + `cmp-title_text-heading-2` elements
- `main.py` — Source of truth for PARSERS pattern, WAIT_SELECTORS pattern, scrape_card function
- `seed_amex.py` — Source of truth for seed script pattern
- `db.py` — Source of truth for `upsert_earn_rate` signature and UNIQUE constraint
- `categories.yaml` — Locked 12-category vocabulary and alias mechanism
- `normalizer.py` — `normalize()` and `_normalize_key()` behavior
- `cards.yaml` — Existing entry format for reference
- `.planning/STATE.md` — Key decisions: issuer blocking concern, one card per issuer, hardcode blocked issuers

### Secondary (MEDIUM confidence)
- `html_dumps/analysis.md` — Pre-parsed earn-rate-adjacent HTML elements from Playwright run; confirms all three sites render

### Tertiary (LOW confidence)
- None — all findings are directly from project source files and live HTML captures.

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — no new dependencies; all tooling confirmed working in Phase 1
- Architecture: HIGH — two patterns confirmed from existing code; HTML structure confirmed from live dumps
- Pitfalls: HIGH — directly observed from code inspection (UNIQUE constraint, Angular attribute selectors, WAIT_SELECTORS default)
- Issuer-specific HTML selectors: MEDIUM — confirmed in HTML dumps but may change on issuer site redeployment

**Research date:** 2026-03-14
**Valid until:** 2026-04-14 for seed approaches (issuer earn rates are stable); 2026-03-28 for parser CSS selectors (Angular sites redeploy frequently)
