# Phase 4: Second Wave Issuers - Context

**Gathered:** 2026-03-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Add US Bank and Bilt to the LLM extraction pipeline. Each issuer gets a cards.yaml entry (with FETCH_FROM_API placeholder until the upstream API is running) and earn rates stored in SQLite. The existing `process_card()` fallback mechanism handles blocked issuers automatically — no new architecture required. Phase succeeds when both issuers produce earn rate rows in SQLite via `python main.py`.

</domain>

<decisions>
## Implementation Decisions

### US Bank card selection
- Target card: **US Bank Cash+ Visa Signature**
- URL: https://www.usbank.com/credit-cards/cash-plus-visa-credit-card.html (standard product page)
- Crawl4ai + LLM extracts rates; seed fallback fires automatically if blocked

### US Bank seed script (if needed)
- Cash+ has flexible 5% categories (cardholder chooses 2 per quarter from a list) plus a guaranteed 2% everyday category
- If seed script is required: hardcode representative 5% categories (e.g. utilities, fast food) with `is_rotating=true`
- Also include the 2% everyday category

### Bilt card selection
- Target card: **Bilt Mastercard** (only Bilt card)
- Earn rates: 3x dining, 2x travel, 1x everywhere else
- URL: https://www.biltrewards.com/card

### Bilt HTML reference
- No html_dumps/bilt.html exists yet (Phase 1 deferred this)
- Approach: try crawl4ai first; only capture HTML dump and write seed_bilt.py if crawl4ai is blocked
- No blocking prerequisite — capture is contingent on whether crawl4ai succeeds

### FETCH_FROM_API placeholder
- Both USB and Bilt cards use `FETCH_FROM_API` placeholder in cards.yaml (upstream API not running at execution time)
- Never invent a cardId

### Claude's Discretion
- Which specific 5% categories to hardcode in a US Bank seed script (beyond "utilities, fast food" guidance)
- crawl4ai configuration tweaks for US Bank / Bilt if needed
- Whether to add new aliases to categories.yaml for any unrecognized category strings from these issuers

</decisions>

<specifics>
## Specific Ideas

- The fallback is already automatic — `process_card()` in llm_extractor.py calls `run_seed_fallback(issuer, db_path)` if crawl4ai returns `ok=False`
- Both issuers follow exactly the same pattern as Capital One/Citi/Discover from Phase 2/3

</specifics>

<code_context>
## Existing Code Insights

### Reusable Assets
- `llm_extractor.process_card()`: handles fetch → extract → normalize → upsert with automatic seed fallback — no changes needed
- `seed_amex.py`: pattern for seed scripts (`--db` flag, calls `upsert_earn_rate()`, uses `FETCH_FROM_API` guard or real cardId)
- `db.py`: `upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, db_path)` — unchanged write interface
- `normalizer.py`: `normalize()` — LLM output passes through this; new category strings may need aliases in categories.yaml
- `dump_html.py` / `html_dumps/`: existing HTML capture tooling — used if seed script development is needed for Bilt
- `html_dumps/usbank.html`: US Bank HTML reference already exists from Phase 1

### Established Patterns
- `FETCH_FROM_API` placeholder in cards.yaml — never invent a cardId
- `is_rotating=True` for category-rotation cards (Discover it pattern established in Phase 3)
- UNIQUE(card_id, category) SQLite constraint — seed scripts must not produce duplicate categories per card

### Integration Points
- `cards.yaml`: add new entries for USB and Bilt — this is the only required change for non-blocked issuers
- `categories.yaml`: may need new aliases if US Bank / Bilt use category strings not yet covered (run `find_unknown_categories.py` after parsers exist)
- Seed scripts live at project root: `seed_usbank.py`, `seed_bilt.py` — `run_seed_fallback()` finds them by convention

</code_context>

<deferred>
## Deferred Ideas

- None — discussion stayed within phase scope

</deferred>

---

*Phase: 04-second-wave-issuers*
*Context gathered: 2026-03-14*
