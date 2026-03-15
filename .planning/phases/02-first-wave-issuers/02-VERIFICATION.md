---
phase: 02-first-wave-issuers
verified: 2026-03-14T00:00:00Z
status: gaps_found
score: 4/9 must-haves verified
re_verification: false
gaps:
  - truth: "cards.yaml contains a Capital One Venture X entry with issuer: capitalone and a real 32-char cardId from the upstream API"
    status: failed
    reason: "cards.yaml line 30 has id: 'FETCH_FROM_API' — upstream API was unreachable at execution time, placeholder was never replaced"
    artifacts:
      - path: "cards.yaml"
        issue: "id field is 'FETCH_FROM_API' (literal string), not a 32-char hex ID from the upstream API"
      - path: "seed_capitalone.py"
        issue: "CARD_ID = 'FETCH_FROM_API' — earn rates are written to SQLite under the placeholder string, not a real card ID"
    missing:
      - "Start upstream API (localhost:8080) and run: curl -s 'localhost:8080/api/cards?issuer=CAPITAL_ONE'"
      - "Replace 'FETCH_FROM_API' in cards.yaml (line 30) with real 32-char hex cardId"
      - "Replace CARD_ID = 'FETCH_FROM_API' in seed_capitalone.py (line 18) with the real cardId"
      - "Re-run python3 seed_capitalone.py to write rows under the real card ID"

  - truth: "cards.yaml contains a Citi Double Cash entry with issuer: citi and a real 32-char cardId from the upstream API"
    status: failed
    reason: "cards.yaml line 36 has id: 'FETCH_FROM_API' — upstream API was unreachable at execution time, placeholder was never replaced"
    artifacts:
      - path: "cards.yaml"
        issue: "id field is 'FETCH_FROM_API' (literal string), not a 32-char hex ID from the upstream API"
      - path: "seed_citi.py"
        issue: "CARD_ID = 'FETCH_FROM_API' — earn rates are written to SQLite under the placeholder string, not a real card ID"
    missing:
      - "Start upstream API (localhost:8080) and run: curl -s 'localhost:8080/api/cards?issuer=CITI'"
      - "Replace 'FETCH_FROM_API' in cards.yaml (line 36) with real 32-char hex cardId"
      - "Replace CARD_ID = 'FETCH_FROM_API' in seed_citi.py (line 19) with the real cardId"
      - "Re-run python3 seed_citi.py to write rows under the real card ID"

  - truth: "cards.yaml contains a Discover it Cash Back entry with issuer: discover and a real 32-char cardId from the upstream API"
    status: failed
    reason: "cards.yaml line 42 has id: 'FETCH_FROM_API' — upstream API was unreachable at execution time, placeholder was never replaced"
    artifacts:
      - path: "cards.yaml"
        issue: "id field is 'FETCH_FROM_API' (literal string), not a 32-char hex ID from the upstream API"
      - path: "seed_discover.py"
        issue: "CARD_ID = 'FETCH_FROM_API' — earn rates are written to SQLite under the placeholder string, not a real card ID"
    missing:
      - "Start upstream API (localhost:8080) and run: curl -s 'localhost:8080/api/cards?issuer=DISCOVER'"
      - "Replace 'FETCH_FROM_API' in cards.yaml (line 42) with real 32-char hex cardId"
      - "Replace CARD_ID = 'FETCH_FROM_API' in seed_discover.py (line 26) with the real cardId"
      - "Re-run python3 seed_discover.py to write rows under the real card ID"

  - truth: "UNIQUE(card_id, category) constraint means all three issuers share rows when using the same placeholder card_id — earn rates in SQLite are not properly attributed"
    status: failed
    reason: "All three seed scripts use CARD_ID='FETCH_FROM_API'. When run against the same database, the UNIQUE(card_id, category) constraint causes later scripts to overwrite earlier ones. Running all three produces only 2 rows instead of 5 — Capital One's 10x travel and 2x other rows are silently overwritten."
    artifacts:
      - path: "seed_capitalone.py"
        issue: "CARD_ID = 'FETCH_FROM_API' collides with citi and discover"
      - path: "seed_citi.py"
        issue: "CARD_ID = 'FETCH_FROM_API' collides with capitalone and discover"
      - path: "seed_discover.py"
        issue: "CARD_ID = 'FETCH_FROM_API' collides with capitalone and citi"
    missing:
      - "All three card IDs must be replaced with real distinct values before the DB contains correctly attributed rows for all three issuers"
---

# Phase 2: First Wave Issuers Verification Report

**Phase Goal:** Capital One, Citi, and Discover each have at least one card with earn rates stored in SQLite using the correct canonical categories
**Verified:** 2026-03-14
**Status:** GAPS FOUND
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Capital One Venture X has a real API-sourced cardId in cards.yaml | FAILED | cards.yaml line 30: `id: "FETCH_FROM_API"` — placeholder never replaced |
| 2 | Capital One earn rates (travel 10x, other 2x) are in SQLite under the correct card_id | FAILED | seed_capitalone.py CARD_ID = "FETCH_FROM_API"; rows written under placeholder, not a real ID |
| 3 | seed_capitalone.py follows the seed_amex.py pattern (CAPONE-03) | VERIFIED | File structure, argparse, sys.path.insert, upsert_earn_rate — exact pattern match |
| 4 | Citi Double Cash has a real API-sourced cardId in cards.yaml | FAILED | cards.yaml line 36: `id: "FETCH_FROM_API"` — placeholder never replaced |
| 5 | Citi earn rates (other 2x, travel 5x) are in SQLite under the correct card_id | FAILED | seed_citi.py CARD_ID = "FETCH_FROM_API"; rows written under placeholder, not a real ID |
| 6 | seed_citi.py follows the seed_amex.py pattern (CITI-03) | VERIFIED | File structure, argparse, sys.path.insert, upsert_earn_rate — exact pattern match |
| 7 | Discover it Cash Back has a real API-sourced cardId in cards.yaml | FAILED | cards.yaml line 42: `id: "FETCH_FROM_API"` — placeholder never replaced |
| 8 | Discover earn rates (other 1x) are in SQLite under the correct card_id | FAILED | seed_discover.py CARD_ID = "FETCH_FROM_API"; rows written under placeholder |
| 9 | seed_discover.py follows the seed_amex.py pattern (DISC-03) | VERIFIED | File structure, argparse, sys.path.insert, upsert_earn_rate — exact pattern match |

**Score:** 3/9 truths verified (3 pattern-compliance truths pass; 6 data-correctness truths fail)

### Additional Blocker: Shared Placeholder Causes UNIQUE Constraint Collision

All three issuers use the same literal string `"FETCH_FROM_API"` as their card_id. The `earn_rates` table has a `UNIQUE(card_id, category)` constraint. When all three seed scripts are run against the same database:

- Capital One seeds: `(FETCH_FROM_API, travel, 10.0)` and `(FETCH_FROM_API, other, 2.0)`
- Citi seeds: `(FETCH_FROM_API, other, 2.0)` overwrites Capital One, `(FETCH_FROM_API, travel, 5.0)` overwrites Capital One travel
- Discover seeds: `(FETCH_FROM_API, other, 1.0)` overwrites Citi/Capital One other

Result: the shared production database contains **2 rows** attributed to `FETCH_FROM_API`, not 5 rows attributed to three distinct cards. Capital One's 10x travel rate is silently gone.

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `cards.yaml` | capitalone entry with real 32-char cardId | STUB | `id: "FETCH_FROM_API"` — not a real ID |
| `cards.yaml` | citi entry with real 32-char cardId | STUB | `id: "FETCH_FROM_API"` — not a real ID |
| `cards.yaml` | discover entry with real 32-char cardId | STUB | `id: "FETCH_FROM_API"` — not a real ID |
| `seed_capitalone.py` | Functional seed script with real CARD_ID | PARTIAL | Script structure correct; CARD_ID = "FETCH_FROM_API" — not a real ID |
| `seed_citi.py` | Functional seed script with real CARD_ID | PARTIAL | Script structure correct; CARD_ID = "FETCH_FROM_API" — not a real ID |
| `seed_discover.py` | Functional seed script with real CARD_ID | PARTIAL | Script structure correct; CARD_ID = "FETCH_FROM_API" — not a real ID |
| `tests/test_cards_yaml.py` | Smoke tests for issuer entries in cards.yaml | VERIFIED | 3 test functions exist; checks issuer key, required fields, non-empty id string |
| `tests/test_seed_capitalone.py` | Integration test for seed_capitalone.py | VERIFIED | 2 test functions: rows_written + categories_are_canonical |
| `tests/test_seed_citi.py` | Integration test for seed_citi.py | VERIFIED | 2 test functions: rows_written + categories_are_canonical |
| `tests/test_seed_discover.py` | Integration test for seed_discover.py | VERIFIED | 2 test functions: rows_written + categories_are_canonical |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `seed_capitalone.py` | `db.upsert_earn_rate` | `from db import ensure_schema, upsert_earn_rate, DB_PATH` | VERIFIED | Pattern present at line 15; called in main() loop |
| `seed_citi.py` | `db.upsert_earn_rate` | `from db import ensure_schema, upsert_earn_rate, DB_PATH` | VERIFIED | Pattern present at line 16; called in main() loop |
| `seed_discover.py` | `db.upsert_earn_rate` | `from db import ensure_schema, upsert_earn_rate, DB_PATH` | VERIFIED | Pattern present at line 23; called in main() loop |
| `cards.yaml` | upstream API | `id` field sourced from `curl localhost:8080/api/cards` | NOT WIRED | All three entries have `id: "FETCH_FROM_API"` — API was never reached |
| `tests/test_seed_capitalone.py` | `seed_capitalone.py` | `subprocess.run([sys.executable, ROOT / 'seed_capitalone.py', '--db', ...])` | VERIFIED | Pattern at line 19-23 |
| `tests/test_cards_yaml.py` | `cards.yaml` | `yaml.safe_load(open(CARDS_YAML))` | VERIFIED | CARDS_YAML resolved via Path(__file__).parent.parent / "cards.yaml" |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| CAPONE-01 | 02-02-PLAN.md | At least one Capital One card in cards.yaml with valid cardId from upstream API | BLOCKED | cards.yaml has `id: "FETCH_FROM_API"` — ROADMAP defines "valid cardId from upstream API" which this is not |
| CAPONE-02 | 02-02-PLAN.md | Capital One earn rates stored in SQLite with correct canonical categories | PARTIAL | Rows written (travel, other), categories are canonical, but card_id is placeholder — data is not linked to a real card |
| CAPONE-03 | 02-02-PLAN.md | seed_capitalone.py follows established seed_*.py pattern | SATISFIED | Script structure, argparse --db, upsert_earn_rate, RATES list — exact pattern match |
| CITI-01 | 02-03-PLAN.md | At least one Citi card in cards.yaml with valid cardId from upstream API | BLOCKED | cards.yaml has `id: "FETCH_FROM_API"` |
| CITI-02 | 02-03-PLAN.md | Citi earn rates stored in SQLite with correct canonical categories | PARTIAL | Rows written (other, travel), categories canonical, but card_id is placeholder |
| CITI-03 | 02-03-PLAN.md | seed_citi.py follows established seed_*.py pattern | SATISFIED | Exact pattern match confirmed |
| DISC-01 | 02-04-PLAN.md | At least one Discover card in cards.yaml with valid cardId from upstream API | BLOCKED | cards.yaml has `id: "FETCH_FROM_API"` |
| DISC-02 | 02-04-PLAN.md | Discover earn rates stored in SQLite with correct canonical categories | PARTIAL | Row written (other 1x), category canonical, but card_id is placeholder |
| DISC-03 | 02-04-PLAN.md | seed_discover.py follows established seed_*.py pattern | SATISFIED | Exact pattern match confirmed |

**Orphaned requirements:** None. All 9 requirement IDs from REQUIREMENTS.md Phase 2 are claimed by plans 02-02, 02-03, 02-04.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| `cards.yaml` | 30 | `id: "FETCH_FROM_API"` | BLOCKER | Capital One card has no valid upstream ID — CAPONE-01 unmet |
| `cards.yaml` | 36 | `id: "FETCH_FROM_API"` | BLOCKER | Citi card has no valid upstream ID — CITI-01 unmet |
| `cards.yaml` | 42 | `id: "FETCH_FROM_API"` | BLOCKER | Discover card has no valid upstream ID — DISC-01 unmet |
| `seed_capitalone.py` | 18 | `CARD_ID = "FETCH_FROM_API"` | BLOCKER | Earn rates stored under placeholder; UNIQUE collision with citi/discover |
| `seed_citi.py` | 19 | `CARD_ID = "FETCH_FROM_API"` | BLOCKER | Earn rates stored under placeholder; UNIQUE collision with capitalone/discover |
| `seed_discover.py` | 26 | `CARD_ID = "FETCH_FROM_API"` | BLOCKER | Earn rates stored under placeholder; UNIQUE collision with capitalone/citi |

### Test Suite Status (Automated Checks Passed — But Tests Accept Placeholders)

All 9 phase-2 tests pass GREEN:

```
tests/test_cards_yaml.py::test_capitalone_entry PASSED
tests/test_cards_yaml.py::test_citi_entry PASSED
tests/test_cards_yaml.py::test_discover_entry PASSED
tests/test_seed_capitalone.py::test_capitalone_rows_written PASSED
tests/test_seed_capitalone.py::test_capitalone_categories_are_canonical PASSED
tests/test_seed_citi.py::test_citi_rows_written PASSED
tests/test_seed_citi.py::test_citi_categories_are_canonical PASSED
tests/test_seed_discover.py::test_discover_rows_written PASSED
tests/test_seed_discover.py::test_discover_categories_are_canonical PASSED
```

**Why passing tests do not indicate goal achievement:** `test_cards_yaml.py` checks only that `id` is a non-empty string. `"FETCH_FROM_API"` is a non-empty string, so the test passes. The tests do not enforce that the ID is a valid 32-char hex value from the upstream API. The tests were designed as contracts for the seed scripts existing and writing canonical categories — they were not designed to enforce real card IDs.

### Gaps Summary

The phase goal requires each issuer to have "at least one card with earn rates stored in SQLite **using the correct canonical categories**." The canonical categories are correct. However, the ROADMAP success criterion #5 also requires "cards.yaml contains a valid entry for each new card **using the cardId from the upstream API**" — and all three entries use the literal placeholder `"FETCH_FROM_API"`.

The root cause is singular: the upstream API at `localhost:8080` was not running when Plans 02-02, 02-03, and 02-04 executed. All three plans included explicit fallback instructions to use a placeholder, which was correctly followed. The fix is entirely mechanical — start the upstream API, fetch the three real IDs, replace the placeholders in `cards.yaml` and the three seed scripts, then re-run the seed scripts.

There is a secondary consequence: because all three seed scripts use the same placeholder string as `card_id`, running them against the same database produces UNIQUE constraint collisions. Only 2 rows survive in a shared DB, representing the last-writer-wins values for `travel` (Citi 5x) and `other` (Discover 1x). Capital One's 10x travel rate is silently overwritten. This resolves automatically once real distinct card IDs are populated.

**What works correctly:**
- All three seed script files exist with correct structure, argparse interface, and canonical categories
- All four test files exist and provide complete coverage of the seed-script contract
- All existing tests (test_db.py, test_normalizer.py) remain green

**What does not work:**
- cards.yaml does not contain real upstream-API card IDs for any of the three new issuers
- SQLite earn_rates rows for all three issuers are attributed to the same fake card_id
- The UNIQUE constraint means a shared production database cannot correctly represent all three issuers simultaneously until real IDs are in place

---

_Verified: 2026-03-14_
_Verifier: Claude (gsd-verifier)_
