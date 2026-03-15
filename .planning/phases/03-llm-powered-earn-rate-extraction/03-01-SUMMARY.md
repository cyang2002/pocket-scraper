---
phase: 03-llm-powered-earn-rate-extraction
plan: 01
subsystem: testing
tags: [pytest, tdd, llm_extractor, crawl4ai, anthropic, unittest.mock]

requires:
  - phase: 02-first-wave-issuers
    provides: db.py upsert_earn_rate/ensure_schema interfaces and normalizer.py used by stubs

provides:
  - Five failing RED test stubs for llm_extractor.py covering strip_html, fetch_html, extract_rates_from_html, process_card (block fallback), process_card (unmappable category)

affects:
  - 03-llm-powered-earn-rate-extraction (plan 02 implements against these stubs)

tech-stack:
  added: []
  patterns:
    - "TDD RED phase: test file imports module that does not exist, exits non-zero on collection"
    - "AsyncMock with __aenter__/__aexit__ for async context manager mocking (crawl4ai.AsyncWebCrawler)"
    - "unittest.mock.patch for both crawl4ai and anthropic.Anthropic in same test"
    - "caplog fixture with at_level for WARNING log assertions"

key-files:
  created:
    - tests/test_llm_extractor.py
  modified: []

key-decisions:
  - "Test file imports llm_extractor at module level — guarantees ImportError RED until plan 02 ships"
  - "All five stubs use mocked crawl4ai and anthropic — no live network or API key needed"
  - "process_card receives db_path kwarg for tmp_db isolation (matches existing seed script pattern)"

patterns-established:
  - "AsyncWebCrawler mock: use AsyncMock with __aenter__/__aexit__ returning self, plus arun=AsyncMock"
  - "caplog.at_level(logging.WARNING) inside with-block alongside patch calls"

requirements-completed: [LLM-01, LLM-02, LLM-03]

duration: 5min
completed: 2026-03-14
---

# Phase 3 Plan 01: LLM Extractor Test Stubs Summary

**Five pytest stubs (RED) for llm_extractor.py covering HTML strip, fetch_html tuple return, Haiku response normalization, crawl-blocked fallback logging, and unmappable category skip**

## Performance

- **Duration:** ~5 min
- **Started:** 2026-03-14T00:00:00Z
- **Completed:** 2026-03-14
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments

- Created `tests/test_llm_extractor.py` with all five required stub functions
- Confirmed `pytest tests/test_llm_extractor.py -x` exits non-zero (exit code 2, ModuleNotFoundError)
- All stubs cover their assigned requirements: LLM-01, LLM-02, LLM-03

## Task Commits

1. **Task 1: TDD RED — five llm_extractor test stubs** — `0dfa406` (test)

**Plan metadata:** (this commit)

## Files Created/Modified

- `tests/test_llm_extractor.py` — Five pytest stubs for llm_extractor.py, all fail RED at import time

## Decisions Made

- Test file imports `llm_extractor` at module level (line 8) so the entire collection fails immediately with `ModuleNotFoundError` — no stubs can accidentally pass green
- `process_card` stubs use `db_path=tmp_db` kwarg to mirror existing seed script patterns and allow isolated SQLite assertions
- All network and LLM calls are mocked with `unittest.mock.patch` so no external dependencies are needed

## Deviations from Plan

None — plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- `tests/test_llm_extractor.py` is ready; plan 02 must implement `llm_extractor.py` to turn these stubs GREEN
- Expected public interface from stubs: `strip_html(html: str) -> str`, `async fetch_html(url: str) -> tuple[bool, str]`, `async extract_rates_from_html(html: str, card_name: str) -> list[dict]`, `async process_card(card: dict, db_path: Path) -> None`

---
*Phase: 03-llm-powered-earn-rate-extraction*
*Completed: 2026-03-14*
