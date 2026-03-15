---
phase: 04-second-wave-issuers
plan: 01
subsystem: testing
tags: [pytest, tdd, usbank, bilt, earn-rates]

requires:
  - phase: 03-llm-powered-earn-rate-extraction
    provides: db.py with ensure_schema and upsert_earn_rate; earn_rates table with is_rotating column

provides:
  - Failing test scaffold for usbank cards.yaml entry (RED until plan 02)
  - Failing test scaffold for bilt cards.yaml entry (RED until plan 03)
  - Failing test scaffold for seed_usbank.py (ImportError RED until plan 02)
  - Failing test scaffold for seed_bilt.py (ImportError RED until plan 03)

affects:
  - 04-second-wave-issuers/04-02
  - 04-second-wave-issuers/04-03

tech-stack:
  added: []
  patterns:
    - Module-level import of seed script guarantees ImportError RED until implementation ships
    - tempfile.NamedTemporaryFile for isolated per-test DB instances

key-files:
  created:
    - tests/test_seed_usbank.py
    - tests/test_seed_bilt.py
  modified:
    - tests/test_cards_yaml.py

key-decisions:
  - "Wave 0 tests fail RED at commit time (Nyquist compliance) — implementations do not exist yet"
  - "Module-level import of seed_usbank/seed_bilt guarantees ImportError until plan 02/03 ships"
  - "US Bank seed tests assert 5% rotating row (is_rotating=True) as distinguishing characteristic"
  - "Bilt seed tests assert exactly 3 rows (dining 3x, travel 2x, other 1x) and zero rotating rows"

patterns-established:
  - "Test scaffold pattern: import at module level + _run_seed() helper + 4 targeted test functions"
  - "Isolated DB per test: tempfile.NamedTemporaryFile(suffix=.db) prevents test cross-contamination"

requirements-completed: [USB-01, USB-02, USB-03, BILT-01, BILT-02, BILT-03]

duration: 2min
completed: 2026-03-15
---

# Phase 4 Plan 01: Second Wave Issuers — Wave 0 Test Scaffolds Summary

**Failing test contracts for US Bank and Bilt seed scripts: ImportError RED guarantees plans 02/03 must satisfy these tests before passing**

## Performance

- **Duration:** 2 min
- **Started:** 2026-03-15T05:04:37Z
- **Completed:** 2026-03-15T05:06:17Z
- **Tasks:** 3
- **Files modified:** 3

## Accomplishments

- Extended tests/test_cards_yaml.py with test_usbank_entry and test_bilt_entry (AssertionError RED)
- Created tests/test_seed_usbank.py with 4 test functions covering rows, 5% rotating, base rate, and no-duplicates
- Created tests/test_seed_bilt.py with 4 test functions covering row count, multipliers, no-rotating, and no-duplicates
- Confirmed 3 existing cards.yaml tests still pass (capitalone, citi, discover unaffected)

## Task Commits

Each task was committed atomically:

1. **Task 1: Extend test_cards_yaml.py with usbank and bilt entries** - `b6f41b8` (test)
2. **Task 2: Create test_seed_usbank.py** - `2d2bb06` (test)
3. **Task 3: Create test_seed_bilt.py** - `48dbae7` (test)

## Files Created/Modified

- `tests/test_cards_yaml.py` - Appended test_usbank_entry and test_bilt_entry; existing functions untouched
- `tests/test_seed_usbank.py` - New scaffold: imports seed_usbank at module level, 4 tests for rows/rotating/base-rate/duplicates
- `tests/test_seed_bilt.py` - New scaffold: imports seed_bilt at module level, 4 tests for row-count/multipliers/no-rotating/duplicates

## Decisions Made

- Wave 0 tests commit RED intentionally (Nyquist compliance) — plans 02 and 03 must satisfy these contracts
- Module-level import pattern chosen over conditional import to guarantee hard ImportError failure at collection time
- US Bank distinguishing characteristic: 5% rotating category (is_rotating=True) tested explicitly
- Bilt distinguishing characteristic: exactly 3 rows, all non-rotating, exact multipliers tested

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 02 (seed_usbank.py) must: add usbank entry to cards.yaml + create seed_usbank.py with main() — 8 tests will turn GREEN
- Plan 03 (seed_bilt.py) must: add bilt entry to cards.yaml + create seed_bilt.py with main() — 8 tests will turn GREEN
- All 6 requirement IDs (USB-01..03, BILT-01..03) covered by test contracts

---
*Phase: 04-second-wave-issuers*
*Completed: 2026-03-15*

## Self-Check: PASSED

- tests/test_cards_yaml.py: FOUND
- tests/test_seed_usbank.py: FOUND
- tests/test_seed_bilt.py: FOUND
- 04-01-SUMMARY.md: FOUND
- Commit b6f41b8: FOUND
- Commit 2d2bb06: FOUND
- Commit 48dbae7: FOUND
