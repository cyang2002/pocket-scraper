---
phase: 03-llm-powered-earn-rate-extraction
plan: "03"
subsystem: pipeline
tags: [crawl4ai, anthropic, claude-haiku, sqlite, python, argparse]

# Dependency graph
requires:
  - phase: 03-llm-powered-earn-rate-extraction-02
    provides: llm_extractor.py with process_card, fetch_html, extract_rates_from_html interfaces
provides:
  - Rewritten main.py as sole entry point using crawl4ai + Claude Haiku extraction
  - Deleted Phase 2 seed bridge scripts (seed_capitalone.py, seed_citi.py, seed_discover.py)
  - is_rotating column added to earn_rates table and wired through extractor
  - Human-verified end-to-end pipeline producing earn rates in SQLite
affects:
  - Phase 4 (any downstream consumer of main.py or earn_rates schema)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "main.py delegates all per-card extraction to llm_extractor.process_card — no issuer-specific logic in entry point"
    - "seed_amex.py retained as active fallback invoked by llm_extractor.run_seed_fallback when crawl4ai is blocked"
    - "Blocked issuers log WARNING and continue; pipeline never crashes on blocked issuer"

key-files:
  created: []
  modified:
    - main.py
    - db.py
    - llm_extractor.py

key-decisions:
  - "main.py contains zero issuer-specific logic — all dispatch handled inside llm_extractor"
  - "is_rotating column added to earn_rates to capture Amex/Discover rotating-category cards"
  - "Anthropic tool-use API (tools parameter) used instead of raw JSON prompting — more reliable structured extraction"
  - "seed_capitalone.py, seed_citi.py, seed_discover.py deleted; seed_amex.py kept as sole active fallback"

patterns-established:
  - "Entry point pattern: load config → ensure schema → iterate cards via llm_extractor.process_card → log total"
  - "Fallback pattern: crawl4ai attempt → on block, run_seed_fallback → WARNING log if no seed exists"

requirements-completed: [LLM-01, LLM-02, LLM-03]

# Metrics
duration: ~45min
completed: 2026-03-14
---

# Phase 3 Plan 03: Main.py Rewrite and Pipeline Verification Summary

**main.py rewritten as crawl4ai + Claude Haiku entry point; Phase 2 seed bridge scripts deleted; is_rotating column added; end-to-end pipeline human-verified with earn rates in SQLite**

## Performance

- **Duration:** ~45 min
- **Started:** ~2026-03-14T03:48Z
- **Completed:** 2026-03-14
- **Tasks:** 2 (1 auto + 1 human-verify checkpoint)
- **Files modified:** 3

## Accomplishments

- Rewrote main.py to call `llm_extractor.process_card` for every card — no Playwright, no PARSERS table, no parse_chase/parse_amex functions
- Deleted seed_capitalone.py, seed_citi.py, seed_discover.py from project root; kept seed_amex.py as active Amex fallback
- Added `is_rotating` boolean column to earn_rates table and wired it through the extractor output
- Fixed Anthropic tool-use API call (tools parameter) and improved crawl4ai HTML extraction
- Human verified end-to-end: Chase and Amex earn rates populated in SQLite with canonical categories, blocked issuers logged as WARNING

## Task Commits

Each task was committed atomically:

1. **Task 1: Rewrite main.py and delete Phase 2 seed scripts** - `ed45e33` (feat)
2. **Deviation fix: improve crawl4ai extraction and fix Anthropic tool-use call** - `e76296f` (fix)
3. **Deviation fix: add is_rotating column to earn_rates, wire through extractor** - `a5564ef` (feat)
4. **Task 2: Human verify end-to-end pipeline** - approved (no code commit)

## Files Created/Modified

- `main.py` - Rewritten entry point: argparse CLI, load_aliases, ensure_schema, iterate cards via llm_extractor.process_card
- `db.py` - Added is_rotating column to earn_rates schema
- `llm_extractor.py` - Fixed Anthropic tool-use call; improved crawl4ai extraction; is_rotating wired through process_card output

## Decisions Made

- Used Anthropic tools API (structured tool-use) instead of raw JSON prompting for more reliable extraction output
- Added is_rotating boolean to earn_rates to support Discover 5% rotating category and similar cards
- Entry point (main.py) is intentionally thin — all issuer logic lives in llm_extractor

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed Anthropic tool-use API call format**
- **Found during:** Task 1 checkpoint resolution (pipeline verification)
- **Issue:** Anthropic API call was not using the tools parameter correctly, causing extraction failures
- **Fix:** Rewrote extract_rates_from_html to use proper tool-use format with tools/tool_choice parameters
- **Files modified:** llm_extractor.py
- **Verification:** Claude Haiku returned structured earn rate JSON correctly
- **Committed in:** e76296f

**2. [Rule 2 - Missing Critical] Added is_rotating column to earn_rates**
- **Found during:** Task 1 checkpoint resolution (pipeline verification)
- **Issue:** Rotating-category cards (Discover, some Amex) have a boolean property not captured in schema
- **Fix:** Added is_rotating BOOLEAN DEFAULT 0 column to db.py schema; wired through llm_extractor output dicts
- **Files modified:** db.py, llm_extractor.py
- **Verification:** earn_rates table created with is_rotating column; seed_amex.py rows include is_rotating values
- **Committed in:** a5564ef

---

**Total deviations:** 2 auto-fixed (1 bug, 1 missing critical)
**Impact on plan:** Both fixes required for correct pipeline operation. No scope creep.

## Issues Encountered

- crawl4ai HTML extraction initially returned minimal content for some issuer pages; improved by adjusting extraction parameters (handled in e76296f fix commit)

## User Setup Required

None — ANTHROPIC_API_KEY must be set in environment before running `python main.py`, but no new external service configuration was introduced in this plan.

## Next Phase Readiness

- Phase 3 complete: full LLM extraction pipeline operational end-to-end
- main.py is the stable entry point; no per-issuer parser code remains
- earn_rates schema now includes is_rotating for rotating-category support
- Ready for Phase 4 (any downstream consumer or catalog expansion)

---
*Phase: 03-llm-powered-earn-rate-extraction*
*Completed: 2026-03-14*
