# Phase 4: Second Wave Issuers - Research

**Researched:** 2026-03-14
**Domain:** Python CLI pipeline — cards.yaml config expansion + seed scripts for US Bank and Bilt
**Confidence:** HIGH

## Summary

Phase 4 adds US Bank Cash+ Visa Signature and Bilt Mastercard to the existing LLM extraction pipeline. The infrastructure for this is already fully operational: `main.py` iterates `cards.yaml`, calls `llm_extractor.process_card()` per card, and the fallback mechanism (`run_seed_fallback`) automatically invokes `seed_{issuer}.py` if crawl4ai returns `ok=False`. No new architecture is needed.

Both issuers follow an identical pattern to prior issuers: add a cards.yaml entry (using `FETCH_FROM_API` placeholder since the upstream API is not running at execution time), attempt crawl4ai live extraction, and pre-write a seed script as fallback. The key action is writing `seed_usbank.py` and `seed_bilt.py` at the project root — the fallback dispatcher finds them by naming convention.

One critical correctness issue discovered during research: `seed_amex.py` (the sole surviving seed script from Phase 2) calls `upsert_earn_rate` with the old 4-argument form `(card_id, category, multiplier, caveats, db_path)` — it is missing `is_rotating`. The current `db.py` signature requires 5 arguments: `(card_id, category, multiplier, is_rotating, caveats, db_path)`. New seed scripts MUST use the updated signature. If `seed_amex.py` is invoked, it will currently fail — this is a latent bug outside Phase 4 scope, but new scripts must not repeat the pattern.

**Primary recommendation:** Write `seed_usbank.py` and `seed_bilt.py` using the current `db.upsert_earn_rate` 5-argument signature, add cards.yaml entries with `FETCH_FROM_API` placeholder, and verify `pytest tests/test_cards_yaml.py` passes for both new issuers.

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**US Bank card selection**
- Target card: US Bank Cash+ Visa Signature
- URL: https://www.usbank.com/credit-cards/cash-plus-visa-credit-card.html (standard product page)
- Crawl4ai + LLM extracts rates; seed fallback fires automatically if blocked

**US Bank seed script (if needed)**
- Cash+ has flexible 5% categories (cardholder chooses 2 per quarter from a list) plus a guaranteed 2% everyday category
- If seed script is required: hardcode representative 5% categories (e.g. utilities, fast food) with `is_rotating=true`
- Also include the 2% everyday category

**Bilt card selection**
- Target card: Bilt Mastercard (only Bilt card)
- Earn rates: 3x dining, 2x travel, 1x everywhere else
- URL: https://www.biltrewards.com/card

**Bilt HTML reference**
- No html_dumps/bilt.html exists yet (Phase 1 deferred this)
- Approach: try crawl4ai first; only capture HTML dump and write seed_bilt.py if crawl4ai is blocked
- No blocking prerequisite — capture is contingent on whether crawl4ai succeeds

**FETCH_FROM_API placeholder**
- Both USB and Bilt cards use `FETCH_FROM_API` placeholder in cards.yaml (upstream API not running at execution time)
- Never invent a cardId

### Claude's Discretion
- Which specific 5% categories to hardcode in a US Bank seed script (beyond "utilities, fast food" guidance)
- crawl4ai configuration tweaks for US Bank / Bilt if needed
- Whether to add new aliases to categories.yaml for any unrecognized category strings from these issuers

### Deferred Ideas (OUT OF SCOPE)
- None — discussion stayed within phase scope
</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| USB-01 | At least one US Bank card entry in cards.yaml with valid cardId from upstream API | cards.yaml pattern is established; use FETCH_FROM_API placeholder per locked decision |
| USB-02 | US Bank earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories | llm_extractor.process_card handles live scraping; seed_usbank.py provides fallback; usbank.html confirms category strings |
| USB-03 | US Bank parser (or seed script) follows existing patterns | seed_usbank.py modeled on seed_amex.py pattern; must use updated upsert_earn_rate signature |
| BILT-01 | At least one Bilt card entry in cards.yaml with valid cardId from upstream API | cards.yaml pattern is established; use FETCH_FROM_API placeholder per locked decision |
| BILT-02 | Bilt earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories | llm_extractor.process_card handles live scraping; seed_bilt.py provides fallback if blocked |
| BILT-03 | Bilt parser (or seed script) follows existing patterns | seed_bilt.py modeled on seed_amex.py pattern; must use updated upsert_earn_rate signature |
</phase_requirements>

---

## Standard Stack

### Core (already installed — no new dependencies)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python (stdlib) | 3.9+ | Scripting | Project standard |
| PyYAML | installed | cards.yaml / categories.yaml parsing | Used in main.py and tests |
| sqlite3 | stdlib | earn_rates persistence | Established schema in db.py |
| anthropic | installed | Claude Haiku tool-use extraction | Established in llm_extractor.py |
| crawl4ai | 0.4.248 | JS-rendered page fetching | Phase 3 pinned version (Python 3.9 compatible) |
| beautifulsoup4 | installed | HTML stripping | Used in llm_extractor.strip_html |
| pytest + pytest-asyncio | installed | Test suite | pytest.ini: asyncio_mode=auto |

**Installation:** No new packages required for Phase 4.

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Seed script fallback | Live crawl4ai only | US Bank has static product page with HTML dump available — seed is simpler and more reliable |
| FETCH_FROM_API placeholder | Real cardId | Upstream API not running — placeholder is the locked decision |

---

## Architecture Patterns

### Recommended Project Structure (additions only)

```
pocket-scraper/
├── cards.yaml               # add usbank + bilt entries
├── seed_usbank.py           # NEW — fallback seed script
├── seed_bilt.py             # NEW — fallback seed script (if crawl4ai blocked)
├── categories.yaml          # may need new aliases after running find_unknown_categories.py
└── tests/
    └── test_cards_yaml.py   # add test_usbank_entry + test_bilt_entry
```

### Pattern 1: cards.yaml Entry with FETCH_FROM_API Placeholder

**What:** Every issuer card gets a YAML entry with all required fields. When the upstream API is unavailable, use `FETCH_FROM_API` as the `id` value. `process_card()` guards against placeholder IDs and skips the card without error.

**When to use:** Always for new issuers while the upstream API is offline.

```yaml
# Source: existing cards.yaml pattern; process_card() guard in llm_extractor.py line 182
  - id: "FETCH_FROM_API"
    name: U.S. Bank Cash+ Visa Signature
    issuer: usbank
    url: https://www.usbank.com/credit-cards/cash-plus-visa-credit-card.html

  - id: "FETCH_FROM_API"
    name: Bilt Mastercard
    issuer: bilt
    url: https://www.biltrewards.com/card
```

**Guard in process_card (line 182):**
```python
if card_id.startswith("REPLACE") or card_id.startswith("FETCH_FROM_API"):
    log.warning("[%s] Placeholder card_id '%s' — skipping", card_name, card_id)
    return 0
```

Note: With `FETCH_FROM_API` placeholder, `process_card()` returns early before attempting fetch — the seed fallback is NOT triggered automatically. Seed scripts for these issuers must be run directly as standalone scripts until real cardIds are populated.

### Pattern 2: Seed Script (Updated Signature)

**What:** Hardcoded earn rates run as `python seed_{issuer}.py --db path/to/db`. The `run_seed_fallback()` dispatcher in llm_extractor.py finds them by naming convention when crawl4ai is blocked.

**Critical:** Use the current `db.upsert_earn_rate` 5-argument signature. `seed_amex.py` uses the **old** 4-argument form and will fail at runtime — do NOT copy its call site.

```python
# Source: db.py upsert_earn_rate signature (current)
# CORRECT — 5 arguments before db_path:
upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, db_path)

# WRONG — seed_amex.py old pattern (missing is_rotating):
upsert_earn_rate(card_id, category, multiplier, caveats, args.db)  # DO NOT USE
```

**seed_usbank.py structure:**
```python
#!/usr/bin/env python3
"""Seed US Bank Cash+ earn rates manually..."""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from db import ensure_schema, upsert_earn_rate, DB_PATH

CARD_ID = "FETCH_FROM_API"  # Replace when upstream API runs

RATES = [
    # 5% rotating categories (cardholder chooses 2 per quarter)
    (CARD_ID, "dining",           5.0, True,  "Fast food — one of two 5% categories chosen by cardholder each quarter; first $2,000 combined then 1%"),
    (CARD_ID, "home_improvement", 5.0, True,  "Home utilities — one of two 5% categories chosen by cardholder each quarter; first $2,000 combined then 1%"),
    # 2% everyday category (cardholder chooses 1 per quarter)
    (CARD_ID, "gas",              2.0, True,  "Gas stations — 2% everyday category chosen by cardholder each quarter"),
    # 1% base
    (CARD_ID, "other",            1.0, False, None),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH, type=Path)
    args = ap.parse_args()
    ensure_schema(args.db)
    for card_id, category, multiplier, is_rotating, caveats in RATES:
        upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, args.db)
        print(f"  {multiplier}x  {category:<20s}  ({card_id[:8]}...)")
    print(f"\nSeeded {len(RATES)} rows into {args.db}")

if __name__ == "__main__":
    main()
```

**seed_bilt.py structure:**
```python
# Bilt Mastercard: 3x dining, 2x travel, 1x other — no rotating categories
RATES = [
    (CARD_ID, "dining",  3.0, False, "At restaurants"),
    (CARD_ID, "travel",  2.0, False, "On travel purchases"),
    (CARD_ID, "other",   1.0, False, None),
]
```

### Pattern 3: Test Coverage for cards.yaml Entries

The existing `tests/test_cards_yaml.py` tests capitalone, citi, discover entries. Add parallel functions for usbank and bilt. The test asserts the issuer key exists, all required fields are present, and id is a non-empty string.

```python
# Source: tests/test_cards_yaml.py existing pattern
def test_usbank_entry():
    cards_by_issuer = _load_by_issuer()
    entries = cards_by_issuer.get("usbank")
    assert entries, "No usbank entry found in cards.yaml"
    card = entries[0]
    for field in REQUIRED_FIELDS:
        assert field in card, f"Missing field {field!r} in usbank entry"
    assert card["issuer"] == "usbank"
    assert isinstance(card["id"], str) and card["id"], "id must be a non-empty string"

def test_bilt_entry():
    # same pattern, issuer: "bilt"
```

### Pattern 4: US Bank Category Mapping

The usbank.html dump (already in html_dumps/) confirms the full list of US Bank Cash+ 5% categories. Category strings from that page that need alias coverage:

| US Bank raw string | Canonical | Alias needed? |
|-------------------|-----------|---------------|
| Fast food | dining | "fast_food" → dining |
| Home utilities | home_improvement | "home_utilities" → home_improvement |
| TV, internet and streaming | streaming | "tv,_internet_and_streaming" → streaming |
| Department stores | other | "department_stores" → other |
| Cell phone | business | "cell_phone" → business |
| Electronic stores | other | "electronic_stores" → other |
| Sporting goods stores | other | "sporting_goods_stores" → other |
| Movie theaters | entertainment | "movie_theaters" → entertainment |
| Gyms/fitness centers | entertainment | "gyms/fitness_centers" → entertainment |
| Ground transportation | transit | "ground_transportation" → transit |
| Grocery stores and grocery delivery* | groceries | already covered by "grocery_stores" |
| Restaurants | dining | already covered |
| Gas stations | gas | already covered |

Run `python find_unknown_categories.py` after adding usbank to in-scope list to verify. The LLM will output canonical names directly, so aliases are only needed if LLM returns raw page strings that need normalization.

### Anti-Patterns to Avoid

- **Copying seed_amex.py call site verbatim:** seed_amex.py uses the old 4-argument upsert_earn_rate form (missing is_rotating). Always use the current 5-argument form.
- **Inventing a cardId:** Never hardcode a made-up UUID. Use `FETCH_FROM_API` literal string — process_card() guards on this prefix.
- **Adding issuer-specific logic to main.py:** main.py must stay zero-issuer-logic; all dispatch is inside llm_extractor.
- **Multiple rows per category:** UNIQUE(card_id, category) constraint — one row per category per card. For US Bank's 5% choosable categories, pick 2 representative ones; don't add all 12 possible choices.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| crawl4ai fallback dispatch | Custom if/else per issuer in main.py | `run_seed_fallback(issuer, db_path)` in llm_extractor.py | Already implemented; finds seed_*.py by naming convention |
| DB write with conflict handling | Raw INSERT ... ON CONFLICT | `db.upsert_earn_rate()` | Already handles UNIQUE constraint, last_verified timestamp, WAL mode |
| Category normalization | String matching logic | `normalizer.normalize()` + categories.yaml aliases | Already handles case, spaces, hyphens |
| Schema migrations | Manual ALTER TABLE | `db.ensure_schema()` | Already applies migrations idempotently |
| HTML stripping | Custom regex | `llm_extractor.strip_html()` | Already removes script/style/nav/header/footer/aside/svg |

---

## Common Pitfalls

### Pitfall 1: FETCH_FROM_API Skips the Seed Fallback

**What goes wrong:** Developer adds cards.yaml entry with `id: "FETCH_FROM_API"`, expects the seed fallback to run. It doesn't — process_card() returns 0 immediately when it sees the placeholder ID, before any crawl attempt.

**Why it happens:** The placeholder guard fires at the top of process_card() before `fetch_html()` is called. run_seed_fallback() is only invoked when `fetch_html()` returns `ok=False`.

**How to avoid:** To populate earn rates while using FETCH_FROM_API, run the seed script directly: `python seed_usbank.py --db path/to/db`. The seed script writes rows using the placeholder string as card_id — rows will be updated automatically once the real cardId replaces FETCH_FROM_API in the DB.

**Warning signs:** Running `python main.py` logs `"Placeholder card_id 'FETCH_FROM_API' — skipping"` for new issuers — this is expected and correct behavior.

### Pitfall 2: seed_amex.py Signature Mismatch

**What goes wrong:** Copy-pasting the upsert_earn_rate call from seed_amex.py causes a TypeError at runtime — the function now requires is_rotating as the 4th positional argument.

**Why it happens:** seed_amex.py was written before the is_rotating column was added in Phase 3 Plan 03. It was never updated to match the new signature.

**How to avoid:** Always use the full 5-argument form:
```python
upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, db_path)
```

**Warning signs:** `TypeError: upsert_earn_rate() takes 5 positional arguments but 6 were given` (or vice versa) when running a seed script.

### Pitfall 3: US Bank UNIQUE Constraint on Rotating Categories

**What goes wrong:** Adding multiple rows for different 5% categories (fast food, home utilities, TV streaming, etc.) under different category names appears valid, but some may map to the same canonical category (e.g., both "Electronic stores" and "Department stores" → "other"), causing silent ON CONFLICT overwrites.

**Why it happens:** US Bank has 12+ choosable 5% categories; several map to the same canonical bucket.

**How to avoid:** Pick 2 representative 5% categories that map to distinct canonical values. Mark all `is_rotating=True`. The caveat string documents the full choosable list.

### Pitfall 4: Bilt HTML Capture Prerequisite

**What goes wrong:** Attempting to write seed_bilt.py before knowing whether crawl4ai succeeds on biltrewards.com.

**Why it happens:** Bilt has no html_dump yet — the CONTEXT decision is "try crawl4ai first; only write seed_bilt.py if crawl4ai is blocked."

**How to avoid:** The plan should have two branches: (a) crawl4ai succeeds → no seed script needed, just verify earn rates in SQLite; (b) crawl4ai blocked → capture html_dumps/bilt.html, then write seed_bilt.py. The planner should structure tasks accordingly.

---

## Code Examples

### Current upsert_earn_rate Signature

```python
# Source: db.py lines 50-76 (verified from file)
def upsert_earn_rate(
    card_id: str,
    category: str,
    multiplier: float,
    is_rotating: bool,
    caveats: str | None,
    db_path: str | Path = DB_PATH,
) -> None:
```

### run_seed_fallback Naming Convention

```python
# Source: llm_extractor.py lines 154-168 (verified from file)
def run_seed_fallback(issuer: str, db_path: Path) -> bool:
    seed_script = Path(__file__).parent / f"seed_{issuer}.py"
    if not seed_script.exists():
        return False
    # ...
    result = subprocess.run(
        [sys.executable, str(seed_script), "--db", str(db_path)],
        ...
    )
```

The `issuer` value comes from `card["issuer"]` in cards.yaml. So `issuer: usbank` → looks for `seed_usbank.py`. `issuer: bilt` → looks for `seed_bilt.py`.

### process_card FETCH_FROM_API Guard

```python
# Source: llm_extractor.py lines 182-184 (verified from file)
if card_id.startswith("REPLACE") or card_id.startswith("FETCH_FROM_API"):
    log.warning("[%s] Placeholder card_id '%s' — skipping", card_name, card_id)
    return 0
```

### US Bank Cash+ Rate Structure (from html_dumps/usbank.html)

Confirmed from HTML dump (lines 3179-3693):
- **5% cash back:** Two cardholder-chosen categories per quarter — from a list of ~12 options (fast food, home utilities, TV/internet/streaming, department stores, cell phone, electronic stores, sporting goods, movie theaters, gyms, ground transportation, etc.) — capped at first $2,000 combined purchases per quarter
- **2% cash back:** One cardholder-chosen everyday category per quarter (gas stations/EV charging, grocery stores, restaurants)
- **1% cash back:** All other eligible purchases

### Bilt Mastercard Rate Structure (from CONTEXT.md, confirmed)

- 3x dining
- 2x travel
- 1x everywhere else (other)

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Separate seed scripts per issuer (seed_capitalone.py, seed_citi.py, seed_discover.py) | Single LLM extractor (llm_extractor.process_card) with seed fallback | Phase 3 Plan 03 | seed_amex.py is only surviving legacy seed script |
| Raw JSON prompting for LLM extraction | Anthropic tool-use API (tools parameter) | Phase 3 Plan 03 | More reliable structured output |
| earn_rates without is_rotating | earn_rates with is_rotating column | Phase 3 Plan 03 | Captures rotating-category cards correctly |
| 4-argument upsert_earn_rate | 5-argument upsert_earn_rate (added is_rotating) | Phase 3 Plan 03 | seed_amex.py not updated — latent bug |

**Deprecated/outdated:**
- `seed_amex.py` call site: uses old `(card_id, category, multiplier, caveats, db_path)` form — will fail if invoked. New scripts must not copy this pattern.

---

## Open Questions

1. **Does crawl4ai succeed on biltrewards.com?**
   - What we know: Bilt uses `biltrewards.com/card`; no html_dump exists
   - What's unclear: Whether the site blocks headless browsers (Bilt is a newer/smaller issuer, may not have bot detection as aggressive as Citi/Capital One)
   - Recommendation: First task in Phase 4 should attempt a crawl4ai fetch and check `ok` status. If ok=True and earn rates are extracted, no seed script is needed.

2. **Does crawl4ai succeed on US Bank Cash+ page?**
   - What we know: html_dumps/usbank.html already exists (captured in Phase 1); the page has earn rate content
   - What's unclear: Whether the live page blocks crawl4ai at run time vs. the static dump being usable
   - Recommendation: Attempt live crawl first per CONTEXT decision; seed script is ready fallback.

3. **Should seed scripts guard against FETCH_FROM_API card_id?**
   - What we know: seed_amex.py uses a real hardcoded CARD_ID constant; no guard exists
   - What's unclear: Whether seed scripts called directly with FETCH_FROM_API as card_id will cause DB integrity issues
   - Recommendation: SQLite will store rows with "FETCH_FROM_API" as card_id — this is valid and intentional. When real IDs are populated later, rows will need to be re-seeded or the card_id updated. Document this in seed script docstring.

---

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest with pytest-asyncio |
| Config file | pytest.ini (asyncio_mode = auto, testpaths = tests) |
| Quick run command | `pytest tests/test_cards_yaml.py -x -q` |
| Full suite command | `pytest tests/ -x -q` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| USB-01 | cards.yaml has usbank entry with required fields | smoke | `pytest tests/test_cards_yaml.py::test_usbank_entry -x` | Wave 0 |
| USB-02 | seed_usbank.py writes correct earn rate rows | integration | `python seed_usbank.py --db /tmp/test_usbank.db && python3 -c "from db import get_conn; rows=list(get_conn('/tmp/test_usbank.db').execute('SELECT category,multiplier FROM earn_rates')); assert len(rows) >= 2"` | Wave 0 |
| USB-03 | seed_usbank.py follows existing patterns (--db flag, upsert_earn_rate) | smoke | `pytest tests/test_seed_usbank.py -x` | Wave 0 |
| BILT-01 | cards.yaml has bilt entry with required fields | smoke | `pytest tests/test_cards_yaml.py::test_bilt_entry -x` | Wave 0 |
| BILT-02 | seed_bilt.py (if written) writes correct earn rate rows | integration | `python seed_bilt.py --db /tmp/test_bilt.db && python3 -c "from db import get_conn; rows=list(get_conn('/tmp/test_bilt.db').execute('SELECT category,multiplier FROM earn_rates')); assert len(rows) >= 2"` | Wave 0 (conditional) |
| BILT-03 | seed_bilt.py follows existing patterns | smoke | `pytest tests/test_seed_bilt.py -x` | Wave 0 (conditional) |

### Sampling Rate

- **Per task commit:** `pytest tests/test_cards_yaml.py -x -q`
- **Per wave merge:** `pytest tests/ -x -q`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps

- [ ] `tests/test_cards_yaml.py` — add `test_usbank_entry` and `test_bilt_entry` functions (file exists, new test functions needed)
- [ ] `tests/test_seed_usbank.py` — new file covering USB-02/USB-03
- [ ] `tests/test_seed_bilt.py` — new file covering BILT-02/BILT-03 (conditional on whether crawl4ai is blocked)

---

## Sources

### Primary (HIGH confidence)

- `/Users/christopher/Documents/code/pocket-scraper/llm_extractor.py` — verified process_card flow, run_seed_fallback naming convention, FETCH_FROM_API guard
- `/Users/christopher/Documents/code/pocket-scraper/db.py` — verified current upsert_earn_rate signature (5 args + db_path)
- `/Users/christopher/Documents/code/pocket-scraper/seed_amex.py` — verified old 4-arg call site (signature mismatch with db.py)
- `/Users/christopher/Documents/code/pocket-scraper/cards.yaml` — verified FETCH_FROM_API placeholder pattern and entry format
- `/Users/christopher/Documents/code/pocket-scraper/html_dumps/usbank.html` — verified US Bank Cash+ earn rate structure (5%/2%/1% tiers, category list)
- `/Users/christopher/Documents/code/pocket-scraper/.planning/phases/03-llm-powered-earn-rate-extraction/03-03-SUMMARY.md` — confirmed seed_capitalone.py/seed_citi.py/seed_discover.py were deleted in Phase 3
- `/Users/christopher/Documents/code/pocket-scraper/pytest.ini` — verified test framework config

### Secondary (MEDIUM confidence)

- CONTEXT.md locked decisions — Bilt earn rates (3x dining, 2x travel, 1x other) taken as authoritative per user decision

### Tertiary (LOW confidence)

- Whether crawl4ai will succeed on biltrewards.com — unknown until attempted

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — no new dependencies; all existing code verified directly
- Architecture: HIGH — patterns verified from live codebase; seed script structure confirmed
- Pitfalls: HIGH — signature mismatch confirmed from direct code inspection; FETCH_FROM_API skip behavior confirmed from llm_extractor.py
- US Bank category data: HIGH — confirmed from html_dumps/usbank.html (Phase 1 capture)
- Bilt crawlability: LOW — no html_dump; must be determined at execution time

**Research date:** 2026-03-14
**Valid until:** 2026-04-14 (stable codebase; only risk is crawl4ai behavior on Bilt site)
