# Roadmap: Pocket Scraper — Issuer Expansion

## Overview

Expand the existing Chase + Amex pipeline to cover all issuers using LLM-powered extraction. Infrastructure comes first, then LLM extraction replaces the manual seed/parser approach entirely, then remaining issuers are added on top of the new system.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3, 4): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Infrastructure** - Extend category aliases and collect HTML reference files for all new issuers (completed 2026-03-15)
- [ ] **Phase 2: First Wave Issuers** - Add Capital One, Citi, and Discover (seed scripts, to be replaced by Phase 3)
- [x] **Phase 3: LLM-Powered Earn Rate Extraction** - Replace seed scripts and CSS parsers with Claude Haiku + crawl4ai; zero per-card maintenance (completed 2026-03-15)
- [x] **Phase 4: Second Wave Issuers** - Add US Bank and Bilt using the new LLM extraction system (completed 2026-03-15)

## Phase Details

### Phase 1: Infrastructure
**Goal**: The pipeline is ready to accept new issuers — aliases cover their raw category strings and HTML reference files exist for parser development
**Depends on**: Nothing (first phase)
**Requirements**: INFRA-01, INFRA-02
**Success Criteria** (what must be TRUE):
  1. Running main.py with a card from any new issuer produces no "unknown category dropped" warnings for expected earn rate categories
  2. An HTML example markdown file exists in the project (e.g. `html_dumps/`) for each of the five new issuers, showing the rendered earn rate section used by parser development
  3. categories.yaml aliases map every raw category string found in the new-issuer HTML dumps to a canonical category
**Plans**: 1 plan

Plans:
- [ ] 01-01-PLAN.md — Verify INFRA-02 (analysis.md), write alias discovery script, run it, get human mappings, extend categories.yaml

### Phase 2: First Wave Issuers
**Goal**: Capital One, Citi, and Discover each have at least one card with earn rates stored in SQLite using the correct canonical categories
**Depends on**: Phase 1
**Requirements**: CAPONE-01, CAPONE-02, CAPONE-03, CITI-01, CITI-02, CITI-03, DISC-01, DISC-02, DISC-03
**Success Criteria** (what must be TRUE):
  1. Running main.py (or the appropriate seed script) writes at least one earn rate row per Capital One card in SQLite with a valid canonical category
  2. Running main.py (or the appropriate seed script) writes at least one earn rate row per Citi card in SQLite with a valid canonical category
  3. Running main.py (or the appropriate seed script) writes at least one earn rate row per Discover card in SQLite with a valid canonical category
  4. Each new issuer's implementation is either a PARSERS table entry in main.py (scrapeable) or a seed_*.py file (blocked) — not a one-off approach
  5. cards.yaml contains a valid entry for each new card using the cardId from the upstream API
**Plans**: 4 plans

Plans:
- [ ] 02-01-PLAN.md — Wave 0: create test scaffolds (test_cards_yaml.py, test_seed_capitalone.py, test_seed_citi.py, test_seed_discover.py) — fail RED until implementations exist
- [ ] 02-02-PLAN.md — Capital One: fetch cardId, add cards.yaml entry, write seed_capitalone.py
- [ ] 02-03-PLAN.md — Citi: fetch cardId, add cards.yaml entry, write seed_citi.py
- [ ] 02-04-PLAN.md — Discover: fetch cardId, add cards.yaml entry, write seed_discover.py

### Phase 3: LLM-Powered Earn Rate Extraction
**Goal**: Every card in cards.yaml has earn rates populated automatically by Claude Haiku — no seed scripts or CSS parsers required
**Depends on**: Phase 2
**Requirements**: LLM-01, LLM-02, LLM-03
**Success Criteria** (what must be TRUE):
  1. Running a single command extracts and stores earn rates for all cards in cards.yaml using Claude Haiku API
  2. crawl4ai renders each card page and passes HTML to Claude Haiku; no Playwright-specific parser code required per issuer
  3. Extracted categories are normalized through the existing canonical category system
  4. All existing Phase 2 cards (Capital One, Citi, Discover) plus Chase and Amex produce correct results
**Plans**: 3 plans

Plans:
- [ ] 03-01-PLAN.md — Wave 0: create failing test stubs for all LLM extractor behaviors
- [ ] 03-02-PLAN.md — Implement llm_extractor.py (fetch, strip, Haiku call, fallback); update requirements.txt
- [ ] 03-03-PLAN.md — Rewrite main.py, delete Phase 2 seed bridges, human-verify end-to-end

### Phase 4: Second Wave Issuers
**Goal**: US Bank and Bilt each have at least one card with earn rates stored in SQLite using the LLM extraction system
**Depends on**: Phase 3
**Requirements**: USB-01, USB-02, USB-03, BILT-01, BILT-02, BILT-03
**Success Criteria** (what must be TRUE):
  1. Adding a US Bank card to cards.yaml and running the extractor writes correct earn rate rows to SQLite
  2. Adding a Bilt card to cards.yaml and running the extractor writes correct earn rate rows to SQLite
  3. No issuer-specific code required — cards.yaml entry + run is sufficient
**Plans**: 3 plans

Plans:
- [ ] 04-01-PLAN.md — Wave 1: create failing test scaffolds (test_cards_yaml.py extensions, test_seed_usbank.py, test_seed_bilt.py) — fail RED until implementations exist
- [ ] 04-02-PLAN.md — US Bank: add cards.yaml entry, write seed_usbank.py (USB-01/02/03)
- [ ] 04-03-PLAN.md — Bilt: add cards.yaml entry, write seed_bilt.py (BILT-01/02/03)

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Infrastructure | 1/1 | Complete | 2026-03-15 |
| 2. First Wave Issuers | 4/4 | Complete | 2026-03-15 |
| 3. LLM-Powered Earn Rate Extraction | 3/3 | Complete   | 2026-03-15 |
| 4. Second Wave Issuers | 3/3 | Complete   | 2026-03-15 |
