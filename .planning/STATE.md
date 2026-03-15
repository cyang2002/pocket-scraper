---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
status: planning
stopped_at: Completed 04-second-wave-issuers/04-02-PLAN.md
last_updated: "2026-03-15T05:31:45.486Z"
last_activity: 2026-03-14 — Roadmap created; ready to begin Phase 1 planning
progress:
  total_phases: 4
  completed_phases: 4
  total_plans: 11
  completed_plans: 11
  percent: 0
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-03-14)

**Core value:** Every card in the upstream API has accurate, normalized earn rate categories so the card optimization service can recommend the best card for any spend category.
**Current focus:** Phase 1 — Infrastructure

## Current Position

Phase: 1 of 3 (Infrastructure)
Plan: 0 of ? in current phase
Status: Ready to plan
Last activity: 2026-03-14 — Roadmap created; ready to begin Phase 1 planning

Progress: [░░░░░░░░░░] 0%

## Performance Metrics

**Velocity:**
- Total plans completed: 0
- Average duration: —
- Total execution time: —

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| - | - | - | - |

**Recent Trend:**
- Last 5 plans: —
- Trend: —

*Updated after each plan completion*
| Phase 01-infrastructure P01 | 20 | 3 tasks | 1 files |
| Phase 02-first-wave-issuers P01 | 1 | 2 tasks | 4 files |
| Phase 02-first-wave-issuers P02 | 2 | 2 tasks | 2 files |
| Phase 02-first-wave-issuers P03 | 1 | 2 tasks | 2 files |
| Phase 02-first-wave-issuers P04 | 5 | 2 tasks | 2 files |
| Phase 03-llm-powered-earn-rate-extraction P01 | 5 | 1 tasks | 1 files |
| Phase 03-llm-powered-earn-rate-extraction P02 | 3 | 2 tasks | 2 files |
| Phase 03-llm-powered-earn-rate-extraction P03 | 45 | 2 tasks | 3 files |
| Phase 04-second-wave-issuers P01 | 2 | 3 tasks | 3 files |
| Phase 04-second-wave-issuers P03 | 1 | 2 tasks | 2 files |
| Phase 04-second-wave-issuers P02 | 3 | 2 tasks | 2 files |

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- Brownfield: Chase scraper and Amex seed script are working — do not touch existing behavior
- One card per issuer for v1 — validate approach before full catalog
- Hardcode blocked issuers (no fallback logic) — one approach per issuer
- Any non-Chase issuer may block headless browsers; test first, seed if needed
- [Phase 01-infrastructure]: All 189 candidate strings from find_unknown_categories.py are false positives (nav/marketing copy) — 0 aliases added; categories.yaml unchanged
- [Phase 01-infrastructure]: find_unknown_categories.py is a permanent re-run tool for after Phase 2 parsers are written
- [Phase 01-infrastructure]: Canonical category list locked at 12: dining, travel, groceries, gas, streaming, drugstore, entertainment, online_shopping, transit, home_improvement, business, other
- [Phase 02-first-wave-issuers]: Tests fail RED at creation time (Nyquist compliance) — implementations for capitalone/citi/discover seed scripts do not exist yet
- [Phase 02-first-wave-issuers]: Use FETCH_FROM_API placeholder in cards.yaml and seed_capitalone.py — upstream API not running at execution time; never invent a cardId
- [Phase 02-first-wave-issuers]: [Phase 02-first-wave-issuers]: Store 10x travel (hotels/rental cars) as headline rate for Capital One Venture X; 5x flights omitted due to UNIQUE(card_id, category) constraint
- [Phase 02-first-wave-issuers]: [Phase 02-first-wave-issuers]: Capital One uses seed script (not PARSERS parser) — Angular SSR with changing _ngcontent-* attributes makes scrapers fragile
- [Phase 02-first-wave-issuers]: Use FETCH_FROM_API placeholder in cards.yaml and seed_citi.py — upstream API not running at execution time; never invent a cardId
- [Phase 02-first-wave-issuers]: Citi uses Angular SPA — seed script more maintainable than CSS parser (_ngcontent-* attributes change on every build)
- [Phase 02-first-wave-issuers]: FETCH_FROM_API placeholder used for Discover — upstream API unreachable at execution time
- [Phase 02-first-wave-issuers]: Discover it Cash Back: store 1% base rate only; 5% rotating quarterly excluded due to UNIQUE(card_id, category) and no rotating canonical category
- [Phase 03-llm-powered-earn-rate-extraction]: Test file imports llm_extractor at module level — guarantees ImportError RED until plan 02 ships
- [Phase 03-llm-powered-earn-rate-extraction]: Used crawl4ai 0.4.248 (Python 3.9-compatible); 0.7.x requires Python 3.10+ for X|Y type union syntax
- [Phase 03-llm-powered-earn-rate-extraction]: fetch_html/extract_rates_from_html/process_card are async coroutines — test stubs use await on all three
- [Phase 03-llm-powered-earn-rate-extraction]: main.py contains zero issuer-specific logic — all dispatch handled inside llm_extractor
- [Phase 03-llm-powered-earn-rate-extraction]: is_rotating column added to earn_rates to capture rotating-category cards (Discover, Amex)
- [Phase 03-llm-powered-earn-rate-extraction]: Anthropic tool-use API (tools parameter) used instead of raw JSON prompting for structured extraction
- [Phase 04-second-wave-issuers]: Wave 0 tests commit RED intentionally (Nyquist compliance) — plans 02/03 must satisfy contracts
- [Phase 04-second-wave-issuers]: Module-level import of seed_usbank/seed_bilt guarantees ImportError until plan 02/03 ships
- [Phase 04-second-wave-issuers]: FETCH_FROM_API placeholder used for Bilt card_id — upstream API not running at execution time
- [Phase 04-second-wave-issuers]: All Bilt earn rates non-rotating (is_rotating=False) — fixed earn rate structure only
- [Phase 04-second-wave-issuers]: US Bank uses seed script pattern; 4 rows (dining+home_improvement 5% rotating, gas 2% rotating, other 1%) avoid UNIQUE conflicts; FETCH_FROM_API placeholder used

### Roadmap Evolution

- Phase 4 added: LLM-Powered Earn Rate Extraction — replace seed scripts and CSS parsers with Claude Haiku API extraction

### Pending Todos

None yet.

### Blockers/Concerns

- Whether Capital One, Citi, Discover, US Bank, or Bilt block headless browsers is unknown until tested — this affects which pattern (parser vs seed script) each issuer uses
- HTML example markdown files for new issuers must be provided by the user before parser development can begin (INFRA-02)

## Session Continuity

Last session: 2026-03-15T05:29:27.035Z
Stopped at: Completed 04-second-wave-issuers/04-02-PLAN.md
Resume file: None
