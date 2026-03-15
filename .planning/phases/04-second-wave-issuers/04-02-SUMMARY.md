---
phase: 04-second-wave-issuers
plan: 02
subsystem: database
tags: [usbank, seed-script, earn-rates, sqlite, yaml]

requires:
  - phase: 04-second-wave-issuers/04-01
    provides: Failing test scaffolds for usbank cards.yaml entry and seed_usbank.py

provides:
  - cards.yaml US Bank Cash+ Visa Signature entry with issuer=usbank and id=FETCH_FROM_API
  - seed_usbank.py at project root: 4 earn rate rows (dining 5x rotating, home_improvement 5x rotating, gas 2x rotating, other 1x)
  - test_usbank_entry and all 4 test_seed_usbank.py tests now GREEN

affects:
  - 04-second-wave-issuers/04-03
  - llm_extractor (run_seed_fallback will resolve seed_usbank.py via naming convention)

tech-stack:
  added: []
  patterns:
    - 5-arg upsert_earn_rate call: (card_id, category, multiplier, is_rotating, caveats, db_path)
    - FETCH_FROM_API placeholder in cards.yaml until upstream API runs
    - seed script at project root with --db flag defaulting to DB_PATH

key-files:
  created:
    - seed_usbank.py
  modified:
    - cards.yaml

key-decisions:
  - "US Bank uses seed script pattern (not CSS parser) — consistent with Capital One, Citi, Discover approach"
  - "4 rows: dining+home_improvement at 5% rotating, gas at 2% rotating, other at 1% non-rotating — distinct canonical categories, no UNIQUE conflict"
  - "FETCH_FROM_API placeholder used — upstream API not running at execution time"

patterns-established:
  - "seed_usbank.py: RATES list of 5-tuples, main() parses --db, calls ensure_schema then upsert_earn_rate per row"

requirements-completed: [USB-01, USB-02, USB-03]

duration: 3min
completed: 2026-03-15
---

# Phase 4 Plan 02: US Bank Cash+ Visa Signature — cards.yaml Entry and Seed Script Summary

**seed_usbank.py with 4 earn rate rows (dining/home_improvement 5% rotating, gas 2% rotating, other 1%) satisfying USB-01/02/03; all 5 usbank tests GREEN**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-15T05:27:19Z
- **Completed:** 2026-03-15T05:30:00Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Added US Bank Cash+ Visa Signature entry to cards.yaml (id=FETCH_FROM_API, issuer=usbank)
- Created seed_usbank.py at project root with 4 earn rate rows using current 5-arg upsert_earn_rate signature
- All 40 tests in the suite pass GREEN (5 usbank tests newly GREEN, 35 existing unchanged)

## Task Commits

Each task was committed atomically:

1. **Task 1: Add US Bank entry to cards.yaml** - `28d17f1` (feat)
2. **Task 2: Write seed_usbank.py** - `e836849` (feat)

**Plan metadata:** TBD (docs: complete plan)

## Files Created/Modified

- `cards.yaml` - Added US Bank Cash+ Visa Signature entry with FETCH_FROM_API placeholder
- `seed_usbank.py` - Standalone seed script: CARD_ID, RATES list, main() with --db flag

## Decisions Made

- US Bank uses seed script pattern (not CSS parser) — consistent with decisions made for Capital One, Citi, and Discover
- 4 canonical category rows chosen to avoid UNIQUE(card_id, category) conflicts: dining, home_improvement, gas, other are all distinct
- FETCH_FROM_API placeholder used — upstream API not running at execution time per locked project decision

## Deviations from Plan

Note: The cards.yaml file contained a Bilt Mastercard entry (FETCH_FROM_API, issuer=bilt) when Task 1 was committed. This entry was already present in the working tree before the edit (likely carried over from a prior session or pre-staged state). It is correct content for plan 04-03 and caused no test failures — test_bilt_entry now also passes GREEN as a side effect. Plan 04-03 will not need to add this entry.

Other than the above observation: None — plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Plan 03 (seed_bilt.py) must: create seed_bilt.py with main() — test_seed_bilt.py tests will turn GREEN
- cards.yaml already has the Bilt entry (FETCH_FROM_API, issuer=bilt) — plan 03 can skip adding it
- llm_extractor.run_seed_fallback will resolve seed_usbank.py automatically via issuer=usbank naming convention

---
*Phase: 04-second-wave-issuers*
*Completed: 2026-03-15*
