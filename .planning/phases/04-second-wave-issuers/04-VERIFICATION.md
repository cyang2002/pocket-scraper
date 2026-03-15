---
phase: 04-second-wave-issuers
verified: 2026-03-15T06:00:00Z
status: passed
score: 11/11 must-haves verified
re_verification: false
---

# Phase 4: Second Wave Issuers Verification Report

**Phase Goal:** Add US Bank and Bilt as supported card issuers with seed scripts and cards.yaml entries, following the same patterns as existing issuers (CapitalOne, Citi, Discover).
**Verified:** 2026-03-15
**Status:** PASSED
**Re-verification:** No — initial verification

---

## Goal Achievement

### Observable Truths

| #  | Truth | Status | Evidence |
|----|-------|--------|----------|
| 1  | cards.yaml contains a US Bank Cash+ Visa Signature entry with issuer=usbank | VERIFIED | Line 44-48 of cards.yaml: `id: "FETCH_FROM_API"`, `name: U.S. Bank Cash+ Visa Signature`, `issuer: usbank` |
| 2  | cards.yaml contains a Bilt Mastercard entry with issuer=bilt | VERIFIED | Line 49-53 of cards.yaml: `id: "FETCH_FROM_API"`, `name: Bilt Mastercard`, `issuer: bilt` |
| 3  | seed_usbank.py writes 4 earn rate rows with correct categories and multipliers | VERIFIED | RATES list: dining 5x rotating, home_improvement 5x rotating, gas 2x rotating, other 1x non-rotating |
| 4  | seed_usbank.py 5% rows have is_rotating=True | VERIFIED | dining and home_improvement rows: `True` as 4th tuple element |
| 5  | seed_bilt.py writes exactly 3 earn rate rows: dining 3x, travel 2x, other 1x | VERIFIED | RATES list has exactly 3 tuples with correct multipliers |
| 6  | seed_bilt.py has no rotating rows (all is_rotating=False) | VERIFIED | All 3 RATES tuples use `False` for is_rotating |
| 7  | seed_usbank.py uses the 5-arg upsert_earn_rate signature | VERIFIED | Call site line 45: `upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, args.db)` |
| 8  | seed_bilt.py uses the 5-arg upsert_earn_rate signature | VERIFIED | Call site line 38: `upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, args.db)` |
| 9  | Both seed scripts accept --db flag and follow existing project patterns | VERIFIED | Both scripts: argparse with `--db`, `ensure_schema`, CARD_ID/RATES/main() structure at project root |
| 10 | test_usbank_entry and test_bilt_entry pass GREEN in tests/test_cards_yaml.py | VERIFIED | Full suite: 40 passed in 0.80s |
| 11 | All test_seed_usbank.py and test_seed_bilt.py tests pass GREEN | VERIFIED | 40 passed — includes all 4 usbank tests and all 4 bilt tests |

**Score:** 11/11 truths verified

---

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `cards.yaml` | US Bank entry with issuer: usbank | VERIFIED | Lines 44-48, FETCH_FROM_API placeholder, all 4 required fields present |
| `cards.yaml` | Bilt entry with issuer: bilt | VERIFIED | Lines 49-53, FETCH_FROM_API placeholder, all 4 required fields present |
| `seed_usbank.py` | Standalone seed script with main, RATES, CARD_ID exports | VERIFIED | 52 lines, substantive implementation, exports main/RATES/CARD_ID |
| `seed_bilt.py` | Standalone seed script with main, RATES, CARD_ID exports | VERIFIED | 46 lines, substantive implementation, exports main/RATES/CARD_ID |
| `tests/test_cards_yaml.py` | Extended with test_usbank_entry and test_bilt_entry | VERIFIED | Lines 52-71, both functions present and passing |
| `tests/test_seed_usbank.py` | 4 test functions covering rows, 5% rotating, base rate, no-duplicates | VERIFIED | 4 functions: test_seed_usbank_writes_rows, test_seed_usbank_has_5pct_rotating_rows, test_seed_usbank_has_base_rate, test_seed_usbank_no_duplicate_categories |
| `tests/test_seed_bilt.py` | 4 test functions covering row count, multipliers, no-rotating, no-duplicates | VERIFIED | 4 functions: test_seed_bilt_writes_rows, test_seed_bilt_correct_multipliers, test_seed_bilt_no_rotating_rows, test_seed_bilt_no_duplicate_categories |

---

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `seed_usbank.py` | `db.upsert_earn_rate` | 5-arg call with db_path | WIRED | Line 45: exact 6-arg form matching current signature |
| `seed_bilt.py` | `db.upsert_earn_rate` | 5-arg call with db_path | WIRED | Line 38: exact 6-arg form matching current signature |
| `llm_extractor.run_seed_fallback` | `seed_usbank.py` | `seed_{issuer}.py` naming convention | WIRED | `run_seed_fallback` at line 154 constructs `seed_usbank.py` path from issuer value in cards.yaml |
| `llm_extractor.run_seed_fallback` | `seed_bilt.py` | `seed_{issuer}.py` naming convention | WIRED | Same function resolves `seed_bilt.py` from issuer=bilt |
| `tests/test_seed_usbank.py` | `seed_usbank` | module-level import | WIRED | Line 10: `import seed_usbank` — now resolves (no longer ImportError) |
| `tests/test_seed_bilt.py` | `seed_bilt` | module-level import | WIRED | Line 10: `import seed_bilt` — now resolves (no longer ImportError) |

---

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| USB-01 | 04-01, 04-02 | At least one US Bank card entry in cards.yaml | SATISFIED | cards.yaml line 44-48, test_usbank_entry PASSED |
| USB-02 | 04-01, 04-02 | US Bank earn rates seeded via script, stored in SQLite with correct categories | SATISFIED | seed_usbank.py: dining/home_improvement/gas/other rows; test_seed_usbank.py 4/4 PASSED |
| USB-03 | 04-01, 04-02 | US Bank seed script follows existing patterns | SATISFIED | --db flag, upsert_earn_rate 5-arg, project root location, RATES/CARD_ID/main() structure |
| BILT-01 | 04-01, 04-03 | At least one Bilt card entry in cards.yaml | SATISFIED | cards.yaml line 49-53, test_bilt_entry PASSED |
| BILT-02 | 04-01, 04-03 | Bilt earn rates seeded via script, stored in SQLite with correct categories | SATISFIED | seed_bilt.py: dining 3x, travel 2x, other 1x; test_seed_bilt.py 4/4 PASSED |
| BILT-03 | 04-01, 04-03 | Bilt seed script follows existing patterns | SATISFIED | --db flag, upsert_earn_rate 5-arg, project root location, RATES/CARD_ID/main() structure |

**Note on traceability table:** REQUIREMENTS.md traceability table maps USB-* and BILT-* to "Phase 3" — this is a labelling error in the document (the requirements were planned during phase 3 roadmapping but implemented in phase 4). The requirement definitions themselves correctly describe phase 4 work, all plans explicitly list these IDs, and implementations exist. No functional gap.

---

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| `seed_usbank.py` | 26 | `CARD_ID = "FETCH_FROM_API"` | INFO | Intentional placeholder per locked project decision; comment explains re-seed workflow |
| `seed_bilt.py` | 24 | `CARD_ID = "FETCH_FROM_API"` | INFO | Same intentional placeholder pattern |
| `cards.yaml` | 44, 49 | `id: "FETCH_FROM_API"` (×2) | INFO | Intentional placeholder; main.py logs "Placeholder card_id — skipping" and continues |

No blockers or warnings. All three INFO items are documented design decisions in the phase context.

---

### Human Verification Required

None. All phase deliverables are data/logic artifacts verifiable programmatically. The test suite provides full coverage and passes 40/40.

---

### Commits Verified

All 7 phase commits confirmed in git log:

| Commit | Plan | Description |
|--------|------|-------------|
| `b6f41b8` | 04-01 | test(04-01): add failing test_usbank_entry and test_bilt_entry |
| `2d2bb06` | 04-01 | test(04-01): add failing test_seed_usbank.py scaffold |
| `48dbae7` | 04-01 | test(04-01): add failing test_seed_bilt.py scaffold |
| `28d17f1` | 04-02 | feat(04-02): add US Bank Cash+ Visa Signature entry to cards.yaml |
| `e836849` | 04-02 | feat(04-02): add seed_usbank.py with 4 earn rate rows |
| `554cfe3` | 04-03 | feat(04-03): add Bilt Mastercard entry to cards.yaml |
| `5879c7d` | 04-03 | feat(04-03): create seed_bilt.py with dining 3x, travel 2x, other 1x |

---

### Test Results

```
40 passed, 3 warnings in 0.80s
```

All 40 tests GREEN. The 3 warnings are unrelated Pydantic deprecation notices from the crawl4ai dependency.

---

## Summary

Phase 4 goal achieved in full. US Bank and Bilt are supported card issuers:

- Both have entries in cards.yaml with the FETCH_FROM_API placeholder (matching the locked project decision for issuers whose upstream API card IDs are not yet available).
- Both have seed scripts at project root that follow the same RATES/CARD_ID/main()/--db pattern as existing issuers.
- Both seed scripts correctly wire to `db.upsert_earn_rate` using the 5-argument signature.
- Both connect to `llm_extractor.run_seed_fallback` via the `seed_{issuer}.py` naming convention.
- All 6 requirement IDs (USB-01, USB-02, USB-03, BILT-01, BILT-02, BILT-03) are satisfied.
- No regressions: the 35 pre-existing tests all continue to pass.

---

_Verified: 2026-03-15_
_Verifier: Claude (gsd-verifier)_
