# Roadmap: Pocket Scraper — Issuer Expansion

## Overview

Expand the existing Chase + Amex pipeline to cover five new issuers (Capital One, Citi, Discover, US Bank, Bilt). Infrastructure comes first to ensure category aliases and HTML reference files are in place before parser work begins. Issuers are then added in two batches. Each issuer may be scrapeable or blocked — test first, hardcode if needed, following the established pattern.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Infrastructure** - Extend category aliases and collect HTML reference files for all new issuers (completed 2026-03-15)
- [ ] **Phase 2: First Wave Issuers** - Add Capital One, Citi, and Discover (parser or seed script per issuer)
- [ ] **Phase 3: Second Wave Issuers** - Add US Bank and Bilt (parser or seed script per issuer)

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

### Phase 3: Second Wave Issuers
**Goal**: US Bank and Bilt each have at least one card with earn rates stored in SQLite using the correct canonical categories
**Depends on**: Phase 2
**Requirements**: USB-01, USB-02, USB-03, BILT-01, BILT-02, BILT-03
**Success Criteria** (what must be TRUE):
  1. Running main.py (or the appropriate seed script) writes at least one earn rate row per US Bank card in SQLite with a valid canonical category
  2. Running main.py (or the appropriate seed script) writes at least one earn rate row per Bilt card in SQLite with a valid canonical category
  3. Each new issuer's implementation follows the established pattern (PARSERS entry or seed_*.py file)
  4. cards.yaml contains a valid entry for each new card using the cardId from the upstream API
**Plans**: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Infrastructure | 1/1 | Complete   | 2026-03-15 |
| 2. First Wave Issuers | 0/4 | Not started | - |
| 3. Second Wave Issuers | 0/? | Not started | - |
