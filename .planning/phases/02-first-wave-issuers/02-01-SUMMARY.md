---
phase: 02-first-wave-issuers
plan: 01
subsystem: testing
tags: [pytest, yaml, sqlite, subprocess]

# Dependency graph
requires:
  - phase: 01-infrastructure
    provides: "db.py with ensure_schema/get_conn, categories.yaml canonical list, test_db.py fixture pattern"
provides:
  - "tests/test_cards_yaml.py: smoke tests asserting capitalone/citi/discover entries exist in cards.yaml"
  - "tests/test_seed_capitalone.py: integration test scaffold for seed_capitalone.py"
  - "tests/test_seed_citi.py: integration test scaffold for seed_citi.py"
  - "tests/test_seed_discover.py: integration test scaffold for seed_discover.py"
affects: [02-02-capitalone, 02-03-citi, 02-04-discover]

# Tech tracking
tech-stack:
  added: []
  patterns: ["subprocess integration test: run seed script against tmp_db, assert COUNT(*) >= 1", "canonical category set validation in test assertions"]

key-files:
  created:
    - tests/test_cards_yaml.py
    - tests/test_seed_capitalone.py
    - tests/test_seed_citi.py
    - tests/test_seed_discover.py
  modified: []

key-decisions:
  - "Tests fail RED at creation time (Nyquist compliance) — implementations do not exist yet"
  - "Seed integration tests use sys.executable to ensure same Python env as test runner"
  - "Query for row count simplified to SELECT COUNT(*) FROM earn_rates — no subquery needed"

patterns-established:
  - "Seed integration test pattern: subprocess.run([sys.executable, seed_script, --db, tmp_db]) + COUNT assertion"
  - "cards.yaml smoke test pattern: load file, build issuer dict, assert entry + required fields"

requirements-completed: [CAPONE-01, CAPONE-02, CAPONE-03, CITI-01, CITI-02, CITI-03, DISC-01, DISC-02, DISC-03]

# Metrics
duration: 1min
completed: 2026-03-15
---

# Phase 2 Plan 01: First Wave Issuers — Wave 0 Test Scaffolds Summary

**Four failing test files establishing Nyquist contracts for Capital One, Citi, Discover seed scripts and cards.yaml entries**

## Performance

- **Duration:** ~1 min
- **Started:** 2026-03-15T00:42:59Z
- **Completed:** 2026-03-15T00:43:58Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments

- Created `tests/test_cards_yaml.py` with three functions asserting capitalone/citi/discover entries in cards.yaml (all fail RED — no entries yet)
- Created three seed integration test scaffolds (`test_seed_capitalone.py`, `test_seed_citi.py`, `test_seed_discover.py`) each with rows_written and categories_are_canonical tests (all fail RED — seed scripts not yet created)
- All 30 tests in test suite collect without errors; existing `test_db.py` and `test_normalizer.py` remain green

## Task Commits

Each task was committed atomically:

1. **Task 1: Write test_cards_yaml.py smoke tests** - `be830a1` (test)
2. **Task 2: Write seed integration test scaffolds** - `baa05f9` (test)

## Files Created/Modified

- `tests/test_cards_yaml.py` - Smoke tests for cards.yaml; asserts capitalone/citi/discover entries exist with id/name/issuer/url fields
- `tests/test_seed_capitalone.py` - Integration test: runs seed_capitalone.py against tmp_db, asserts earn rate rows exist and categories are canonical
- `tests/test_seed_citi.py` - Integration test: runs seed_citi.py against tmp_db, asserts earn rate rows exist and categories are canonical
- `tests/test_seed_discover.py` - Integration test: runs seed_discover.py against tmp_db, asserts earn rate rows exist and categories are canonical

## Decisions Made

- Tests use `sys.executable` for subprocess calls to ensure the same Python interpreter as the test runner, avoiding path issues
- Simplified the rows_written query to `SELECT COUNT(*) FROM earn_rates` (no subquery) as the plan instructed
- Used `Path(__file__).parent.parent` in all test files so they resolve correctly regardless of cwd

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- All four test files are in place and failing RED
- Plans 02-02 (Capital One), 02-03 (Citi), 02-04 (Discover) can now be executed — each plan's automated verify command is pre-wired
- No blockers for next phase

---
*Phase: 02-first-wave-issuers*
*Completed: 2026-03-15*
