---
phase: 3
slug: llm-powered-earn-rate-extraction
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-14
---

# Phase 3 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest (already configured) |
| **Config file** | `pytest.ini` |
| **Quick run command** | `pytest tests/test_llm_extractor.py -x` |
| **Full suite command** | `pytest tests/ -x` |
| **Estimated runtime** | ~5 seconds (unit tests only; integration manual) |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/test_llm_extractor.py -x`
- **After every plan wave:** Run `pytest tests/ -x`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** ~5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 3-W0-01 | 01 | 0 | LLM-01, LLM-02, LLM-03 | unit stubs | `pytest tests/test_llm_extractor.py -x` | ❌ W0 | ⬜ pending |
| 3-01-01 | 01 | 1 | LLM-02 | unit | `pytest tests/test_llm_extractor.py::test_strip_html -x` | ❌ W0 | ⬜ pending |
| 3-01-02 | 01 | 1 | LLM-02 | unit | `pytest tests/test_llm_extractor.py::test_fetch_html_returns_tuple -x` | ❌ W0 | ⬜ pending |
| 3-01-03 | 01 | 1 | LLM-03 | unit (mock) | `pytest tests/test_llm_extractor.py::test_normalize_haiku_output -x` | ❌ W0 | ⬜ pending |
| 3-01-04 | 01 | 1 | LLM-01 | unit (mock) | `pytest tests/test_llm_extractor.py::test_fallback_triggered_on_block -x` | ❌ W0 | ⬜ pending |
| 3-01-05 | 01 | 1 | LLM-03 | unit | `pytest tests/test_llm_extractor.py::test_unmappable_category_skipped -x` | ❌ W0 | ⬜ pending |
| 3-02-01 | 02 | 2 | LLM-01 | integration (manual) | manual — `python main.py` | N/A | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_llm_extractor.py` — stubs for LLM-01, LLM-02, LLM-03 with mocked crawl4ai and Haiku responses

*Existing infrastructure: pytest.ini present, no separate conftest.py needed (tmp_path fixtures sufficient).*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| `python main.py` extracts and stores earn rates for all cards in cards.yaml | LLM-01 | Requires live ANTHROPIC_API_KEY and network access to issuer pages | Run `python main.py`, inspect SQLite DB to confirm earn_rates rows for all 5 issuers (Capital One, Citi, Discover, Chase, Amex) |
| crawl4ai successfully renders Angular SPA pages (Capital One, Citi, Discover) | LLM-02 | Live network test; bot detection is non-deterministic | Run `python main.py` and confirm rows populated without falling back to seed scripts for these issuers |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 10s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
