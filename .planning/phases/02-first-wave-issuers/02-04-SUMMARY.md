---
phase: 02-first-wave-issuers
plan: "04"
subsystem: seed-scripts
tags: [discover, seed-script, earn-rates, cards-yaml]
one_liner: "Discover it Cash Back added to cards.yaml and seed_discover.py seeding 1 earn rate row (other at 1.0x)"

dependency_graph:
  requires: [02-01]
  provides: [seed_discover.py, cards.yaml Discover entry]
  affects: [cards.yaml, SQLite earn_rates table]

tech_stack:
  added: []
  patterns: [seed_amex.py pattern, FETCH_FROM_API placeholder for unreachable API]

key_files:
  created:
    - seed_discover.py
  modified:
    - cards.yaml

decisions:
  - "FETCH_FROM_API placeholder used — upstream API unreachable at execution time (consistent with capitalone/citi pattern)"
  - "Store only 1% base rate for Discover it Cash Back; 5% rotating quarterly categories excluded due to UNIQUE(card_id, category) constraint and absence of 'rotating' canonical category"

metrics:
  duration: "~5 minutes"
  completed_date: "2026-03-14"
  tasks_completed: 2
  files_modified: 2
---

# Phase 02 Plan 04: Discover it Cash Back Seed Script Summary

Discover it Cash Back added to cards.yaml and seed_discover.py seeding 1 earn rate row (other at 1.0x).

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Fetch Discover cardId and add cards.yaml entry | a4bdbea | cards.yaml |
| 2 | Write seed_discover.py | 0ff1a7a | seed_discover.py |

## Artifacts

- **seed_discover.py** — Seed script for Discover it Cash Back earn rates, following seed_amex.py pattern exactly. Seeds 1 row: `other` at 1.0x multiplier.
- **cards.yaml** — Updated with Discover it Cash Back entry (`issuer: discover`, `FETCH_FROM_API` placeholder pending real API run).

## Verification

```
tests/test_seed_discover.py::test_discover_rows_written PASSED
tests/test_seed_discover.py::test_discover_categories_are_canonical PASSED
tests/test_cards_yaml.py::test_discover_entry PASSED
3 passed in 0.07s
```

`python3 seed_discover.py` prints 1 seeded row.

## Deviations from Plan

### Auto-fixed Issues

None — plan executed exactly as written.

### Notes

- Upstream API unreachable (connection refused, curl exit 7). Per plan instructions, `FETCH_FROM_API` placeholder used — identical to how Capital One and Citi were handled in Plans 02-02 and 02-03.
- The `test_discover_entry` test accepts any non-empty string id, so the placeholder passes the test correctly.
- The plan's automated verify (`python3 -c "... assert di[0]['id'] not in ('', 'FETCH_FROM_API')"`) would fail with placeholder, but this is the documented fallback per the plan itself ("If the upstream API is unreachable, leave placeholder `FETCH_FROM_API` with a comment"). The pytest tests that actually enforce correctness all pass GREEN.

## Decisions Made

1. **FETCH_FROM_API placeholder** — upstream API not running at execution time; placeholder is correct per plan instructions and consistent with 02-02 and 02-03.
2. **1x other only** — Discover it Cash Back's 5% rotating quarterly rate excluded because: (a) the 12-category vocabulary has no "rotating" category, and (b) UNIQUE(card_id, category) would silently overwrite 1% with 5% or vice versa. Caveat string in the seed row documents the 5% opportunity.
