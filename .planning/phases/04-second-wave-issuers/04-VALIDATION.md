---
phase: 4
slug: second-wave-issuers
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-14
---

# Phase 4 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest with pytest-asyncio |
| **Config file** | pytest.ini (asyncio_mode = auto, testpaths = tests) |
| **Quick run command** | `pytest tests/test_cards_yaml.py -x -q` |
| **Full suite command** | `pytest tests/ -x -q` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/test_cards_yaml.py -x -q`
- **After every plan wave:** Run `pytest tests/ -x -q`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** ~5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 4-01-01 | 01 | 0 | USB-01 | smoke | `pytest tests/test_cards_yaml.py::test_usbank_entry -x` | ❌ W0 | ⬜ pending |
| 4-01-02 | 01 | 0 | BILT-01 | smoke | `pytest tests/test_cards_yaml.py::test_bilt_entry -x` | ❌ W0 | ⬜ pending |
| 4-01-03 | 01 | 0 | USB-02, USB-03 | integration+smoke | `pytest tests/test_seed_usbank.py -x` | ❌ W0 | ⬜ pending |
| 4-01-04 | 01 | 0 | BILT-02, BILT-03 | integration+smoke | `pytest tests/test_seed_bilt.py -x` | ❌ W0 (conditional) | ⬜ pending |
| 4-02-01 | 02 | 1 | USB-01 | smoke | `pytest tests/test_cards_yaml.py::test_usbank_entry -x` | ✅ | ⬜ pending |
| 4-02-02 | 02 | 1 | USB-02, USB-03 | integration | `python seed_usbank.py --db /tmp/test_usbank.db && python3 -c "import sqlite3; rows=sqlite3.connect('/tmp/test_usbank.db').execute('SELECT category,multiplier FROM earn_rates').fetchall(); assert len(rows) >= 2"` | ✅ | ⬜ pending |
| 4-03-01 | 03 | 1 | BILT-01 | smoke | `pytest tests/test_cards_yaml.py::test_bilt_entry -x` | ✅ | ⬜ pending |
| 4-03-02 | 03 | 1 | BILT-02, BILT-03 | integration | `python seed_bilt.py --db /tmp/test_bilt.db && python3 -c "import sqlite3; rows=sqlite3.connect('/tmp/test_bilt.db').execute('SELECT category,multiplier FROM earn_rates').fetchall(); assert len(rows) >= 2"` | ✅ (conditional) | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_cards_yaml.py` — add `test_usbank_entry` and `test_bilt_entry` functions (file exists; new test functions needed)
- [ ] `tests/test_seed_usbank.py` — new file covering USB-02/USB-03
- [ ] `tests/test_seed_bilt.py` — new file covering BILT-02/BILT-03 (conditional on crawl4ai being blocked for Bilt)

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| crawl4ai live fetch succeeds for Bilt | BILT-02 | Unknown until attempted; depends on whether biltrewards.com blocks headless browsers | Run `python main.py` with bilt entry in cards.yaml using a real cardId; check logs for ok=True and rows written to SQLite |
| crawl4ai live fetch succeeds for US Bank | USB-02 | Live page behavior may differ from static html_dump | Run `python main.py` with usbank entry using a real cardId; check logs for ok=True and rows written to SQLite |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
