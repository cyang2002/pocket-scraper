---
phase: 2
slug: first-wave-issuers
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-14
---

# Phase 2 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest |
| **Config file** | `pytest.ini` |
| **Quick run command** | `pytest tests/ -x -q` |
| **Full suite command** | `pytest tests/ -v` |
| **Estimated runtime** | ~10 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/ -x -q`
- **After every plan wave:** Run `pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 10 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 2-01-01 | 01 | 0 | CAPONE-01, CITI-01, DISC-01 | smoke | `pytest tests/test_cards_yaml.py -x -q` | ❌ W0 | ⬜ pending |
| 2-01-02 | 01 | 0 | CAPONE-02 | integration | `pytest tests/test_seed_capitalone.py -x -q` | ❌ W0 | ⬜ pending |
| 2-01-03 | 01 | 0 | CITI-02 | integration | `pytest tests/test_seed_citi.py -x -q` | ❌ W0 | ⬜ pending |
| 2-01-04 | 01 | 0 | DISC-02 | integration | `pytest tests/test_seed_discover.py -x -q` | ❌ W0 | ⬜ pending |
| 2-02-01 | 02 | 1 | CAPONE-01, CAPONE-02, CAPONE-03 | integration | `pytest tests/test_seed_capitalone.py tests/test_cards_yaml.py -x -q` | ❌ W0 | ⬜ pending |
| 2-03-01 | 03 | 1 | CITI-01, CITI-02, CITI-03 | integration | `pytest tests/test_seed_citi.py tests/test_cards_yaml.py -x -q` | ❌ W0 | ⬜ pending |
| 2-04-01 | 04 | 1 | DISC-01, DISC-02, DISC-03 | integration | `pytest tests/test_seed_discover.py tests/test_cards_yaml.py -x -q` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_cards_yaml.py` — validates cards.yaml structure and required entries for Capital One, Citi, Discover (CAPONE-01, CITI-01, DISC-01)
- [ ] `tests/test_seed_capitalone.py` — integration test: run seed script, verify earn rate rows in tmp_db (CAPONE-02)
- [ ] `tests/test_seed_citi.py` — integration test: run seed script, verify earn rate rows in tmp_db (CITI-02)
- [ ] `tests/test_seed_discover.py` — integration test: run seed script, verify earn rate rows in tmp_db (DISC-02)

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Upstream API returns valid cardId for each issuer | CAPONE-01, CITI-01, DISC-01 | Requires live local server on port 8080 | Run `curl -s localhost:8080/api/cards?issuer=CAPITAL_ONE`, confirm non-empty array; repeat for CITI and DISCOVER |
| categories.yaml aliases produce 0 unknown categories | CAPONE-02, CITI-02, DISC-02 | Requires running against real DB output | Run `python find_unknown_categories.py` — should report 0 unknown strings |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 10s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
