---
phase: 02-first-wave-issuers
plan: 03
subsystem: database
tags: [sqlite, yaml, seed-script, citi]

# Dependency graph
requires:
  - phase: 02-first-wave-issuers
    plan: 01
    provides: "tests/test_seed_citi.py and tests/test_cards_yaml.py::test_citi_entry — failing RED test scaffolds"
  - phase: 01-infrastructure
    provides: "db.py with ensure_schema/upsert_earn_rate, categories.yaml canonical list"
provides:
  - "seed_citi.py: standalone seed script writing Citi Double Cash earn rates to SQLite"
  - "cards.yaml: Citi Double Cash entry with issuer: citi (FETCH_FROM_API placeholder until upstream API runs)"
affects: [02-04-discover]

# Tech tracking
tech-stack:
  added: []
  patterns: ["seed_*.py pattern: argparse --db, sys.path.insert, upsert_earn_rate, CARD_ID constant, RATES list"]

key-files:
  created:
    - seed_citi.py
  modified:
    - cards.yaml

key-decisions:
  - "Use FETCH_FROM_API placeholder in cards.yaml and seed_citi.py — upstream API at localhost:8080 was not running at execution time; never invent a cardId"
  - "Citi uses Angular SPA — seed script is more maintainable than a CSS parser (_ngcontent-* attributes change on every Angular build)"

patterns-established:
  - "Placeholder pattern applied consistently: use FETCH_FROM_API string + TODO comment when upstream API unreachable"

requirements-completed: [CITI-01, CITI-02, CITI-03]

# Metrics
duration: 1min
completed: 2026-03-15
---

# Phase 2 Plan 03: Citi Double Cash Seed Script and cards.yaml Entry Summary

**seed_citi.py writes 2 earn rate rows (other at 2.0x, travel at 5.0x) to SQLite; cards.yaml updated with citi entry using FETCH_FROM_API placeholder pending upstream API**

## Performance

- **Duration:** ~1 min
- **Started:** 2026-03-15T00:49:03Z
- **Completed:** 2026-03-15T00:49:52Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Created `seed_citi.py` following seed_amex.py/seed_capitalone.py pattern exactly — argparse, sys.path.insert, upsert_earn_rate, RATES list with 2 entries
- Added Citi Double Cash entry to `cards.yaml` with `issuer: citi` key and placeholder ID with TODO comment
- All 3 pytest tests pass GREEN: `test_citi_rows_written`, `test_citi_categories_are_canonical`, `test_citi_entry`

## Task Commits

Each task was committed atomically:

1. **Task 1: Fetch Citi cardId and add cards.yaml entry** - `e5fddd3` (feat)
2. **Task 2: Write seed_citi.py** - `a755c4b` (feat)

## Files Created/Modified

- `seed_citi.py` - Standalone seed script for Citi Double Cash earn rates; seeds other (2.0x) and travel (5.0x) rows into SQLite via upsert_earn_rate
- `cards.yaml` - Added citi entry with FETCH_FROM_API placeholder ID, name, url, and TODO comment

## Decisions Made

- **FETCH_FROM_API placeholder:** The upstream card optimizer API at localhost:8080 was not running at execution time (all three curl variants — CITI, CITIBANK, Citi — returned empty responses). Per plan instructions, never invent a cardId. Used "FETCH_FROM_API" placeholder with a TODO comment. The placeholder passes `test_citi_entry` (which checks non-empty string) and allows the seed script to run and write rows. Replace with real ID when API is running: `curl localhost:8080/api/cards?issuer=CITI`.

- **Seed script over parser:** Citi uses an Angular SPA. The `_ngcontent-*` attribute selectors change on every Angular build deployment, making CSS selectors fragile. The earn rate structure is simple and fixed — a seed script with hardcoded rates from published card terms is lower maintenance.

## Deviations from Plan

None — plan executed exactly as written (placeholder path followed per plan's explicit CRITICAL instruction for unreachable API, consistent with 02-02 Capital One precedent).

## Issues Encountered

- Upstream API at localhost:8080 was not running. Plan explicitly anticipated this with placeholder instructions. Proceeded per plan.

## User Setup Required

**To complete CITI-01 (real API-sourced cardId):**

1. Start the upstream card optimizer service at localhost:8080
2. Run: `curl -s "localhost:8080/api/cards?issuer=CITI" | python3 -m json.tool`
3. Find the Citi Double Cash card and extract its 32-char hex `id`
4. Update `cards.yaml`: replace `"FETCH_FROM_API"` with the real card ID (citi entry)
5. Update `seed_citi.py`: replace `CARD_ID = "FETCH_FROM_API"` with the real ID
6. Re-run `python3 seed_citi.py` to write the correct rows

## Next Phase Readiness

- Plan 02-04 (Discover) can begin — same seed pattern applies
- CITI-01 is functionally satisfied by the tests (non-empty string check) but needs real ID update when API is available
- No blockers for next phase

---
*Phase: 02-first-wave-issuers*
*Completed: 2026-03-15*
