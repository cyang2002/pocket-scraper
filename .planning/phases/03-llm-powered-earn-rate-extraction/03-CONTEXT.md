# Phase 3: LLM-Powered Earn Rate Extraction - Context

**Gathered:** 2026-03-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Replace all per-issuer CSS parsers and Phase 2 seed scripts with a single LLM-powered extractor. crawl4ai fetches each card page and passes HTML to Claude Haiku; normalized earn rates are stored via the existing db/normalizer pipeline. After Phase 3, no issuer-specific parser code is required — cards.yaml entry + run is sufficient for all non-blocked issuers. Blocked issuers fall back to seed scripts automatically.

</domain>

<decisions>
## Implementation Decisions

### Command interface
- `main.py` is rewritten as the LLM extractor — same entry point (`python main.py`), same `cards.yaml` config
- Users don't change how they run the pipeline
- The Chase CSS parser (`parse_chase()`) and `PARSERS` dispatch table are deleted — clean break

### Blocked issuer fallback
- General pattern (deliberate exception to the no-fallback principle): try crawl4ai first; if blocked or returns no rates AND a `seed_*.py` exists for that issuer, run it automatically
- Fallback is logged as a warning, not silently swallowed
- Applies to any issuer with a seed script, not just Amex — this makes Phase 4 issuers (US Bank, Bilt) work the same way if they're blocked

### Amex handling
- crawl4ai attempts Amex first; if blocked, auto-runs `seed_amex.py` as fallback
- `seed_amex.py` is kept as-is — it is the active fallback, not dead code

### Phase 2 seed script fate
- `seed_capitalone.py`, `seed_citi.py`, `seed_discover.py` are deleted — these were Phase 2 bridges
- LLM extractor handles Capital One, Citi, and Discover via crawl4ai
- Card IDs in `cards.yaml` are real (backfill was completed in Phase 2) — no cleanup needed

### Claude's Discretion
- Prompt design for Claude Haiku (how HTML is passed, output format, structured JSON schema)
- crawl4ai configuration (stealth headers, wait selectors, JS rendering settings)
- Error handling for malformed LLM responses
- Whether to pre-process HTML before passing to Haiku (e.g., strip scripts/nav) or pass full page

</decisions>

<specifics>
## Specific Ideas

- "Zero per-card maintenance" applies to all non-blocked issuers — adding a card to cards.yaml and running the extractor should be sufficient
- The Amex fallback is a general mechanism, not a one-off hack — any issuer with a seed script gets this behavior

</specifics>

<code_context>
## Existing Code Insights

### Reusable Assets
- `normalizer.py`: `load_aliases()` and `normalize()` — LLM output passes through this; categories extracted by Claude Haiku must normalize to canonical names
- `db.py`: `ensure_schema()`, `upsert_earn_rate()`, `DB_PATH` — unchanged; LLM extractor writes via the same interface
- `cards.yaml`: existing card config (id, name, issuer, url) — unchanged; LLM extractor reads this
- `seed_amex.py`: active Amex fallback — kept, called by the extractor when crawl4ai is blocked
- `categories.yaml`: canonical 12-category vocabulary — LLM prompt should reference these categories

### Established Patterns
- `upsert_earn_rate(card_id, category, multiplier, caveats, db_path)` — the write interface; extractor must produce (card_id, canonical_category, multiplier, caveat) tuples
- UNIQUE(card_id, category) SQLite constraint — LLM must not produce duplicate categories per card (or upsert handles it)
- Card IDs in cards.yaml are real 32-char hex IDs from the upstream API

### Integration Points
- `main.py` is rewritten — becomes the crawl4ai + Claude Haiku entry point
- Chase CSS parser and PARSERS table are removed from main.py
- Fallback mechanism calls `seed_*.py` scripts directly when crawl4ai fails for a given issuer

</code_context>

<deferred>
## Deferred Ideas

- None — discussion stayed within phase scope

</deferred>

---

*Phase: 03-llm-powered-earn-rate-extraction*
*Context gathered: 2026-03-14*
