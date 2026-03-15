# Requirements: Pocket Scraper — Issuer Expansion

**Defined:** 2026-03-14
**Core Value:** Every card in the upstream API has accurate, normalized earn rate categories so the card optimization service can recommend the best card for any spend category.

## v1 Requirements

Requirements for the issuer expansion milestone.

### Infrastructure

- [x] **INFRA-01**: categories.yaml aliases extended to cover raw category strings from all new issuers (no new issuer category silently dropped)
- [x] **INFRA-02**: HTML example markdown files exist per new issuer as parser development reference (stored in project, e.g. `html_dumps/` or `docs/`)

### Capital One

- [x] **CAPONE-01**: At least one Capital One card entry in cards.yaml with valid cardId from upstream API
- [x] **CAPONE-02**: Capital One earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories
- [x] **CAPONE-03**: Capital One parser (or seed script) follows existing patterns — PARSERS table entry or seed_*.py file

### Citi

- [x] **CITI-01**: At least one Citi card entry in cards.yaml with valid cardId from upstream API
- [x] **CITI-02**: Citi earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories
- [x] **CITI-03**: Citi parser (or seed script) follows existing patterns

### Discover

- [x] **DISC-01**: At least one Discover card entry in cards.yaml with valid cardId from upstream API
- [x] **DISC-02**: Discover earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories
- [x] **DISC-03**: Discover parser (or seed script) follows existing patterns

### US Bank

- [x] **USB-01**: At least one US Bank card entry in cards.yaml with valid cardId from upstream API
- [x] **USB-02**: US Bank earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories
- [x] **USB-03**: US Bank parser (or seed script) follows existing patterns

### Bilt

- [x] **BILT-01**: At least one Bilt card entry in cards.yaml with valid cardId from upstream API
- [x] **BILT-02**: Bilt earn rates scraped live or seeded via script and stored in SQLite with correct canonical categories
- [x] **BILT-03**: Bilt parser (or seed script) follows existing patterns

## v2 Requirements

Deferred — expand after v1 issuers are working.

### Full Catalog

- **FULL-01**: All Chase cards from upstream API have earn rates scraped (currently only 2 of ~20+)
- **FULL-02**: All Amex cards from upstream API have earn rates seeded (currently only 2)
- **FULL-03**: All new issuer cards (beyond the initial one per issuer) covered

### Additional Issuers

- **ISSUER-01**: Any additional issuers beyond the initial 5 (e.g. Wells Fargo, Barclays, Bank of America)

## Out of Scope

| Feature | Reason |
|---------|--------|
| Scrape-then-fallback logic | Adds complexity; keep it simple — one approach per issuer |
| Real-time data freshness / scheduling | Script is run on-demand; no scheduler needed for v1 |
| New canonical categories | The existing 12-category vocabulary should cover new issuers; extend aliases, not the schema |
| Web UI or API layer | This is a CLI data pipeline, not a service |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| INFRA-01 | Phase 1 | Complete |
| INFRA-02 | Phase 1 | Complete |
| CAPONE-01 | Phase 2 | Complete |
| CAPONE-02 | Phase 2 | Complete |
| CAPONE-03 | Phase 2 | Complete |
| CITI-01 | Phase 2 | Complete |
| CITI-02 | Phase 2 | Complete |
| CITI-03 | Phase 2 | Complete |
| DISC-01 | Phase 2 | Complete |
| DISC-02 | Phase 2 | Complete |
| DISC-03 | Phase 2 | Complete |
| USB-01 | Phase 3 | Complete |
| USB-02 | Phase 3 | Complete |
| USB-03 | Phase 3 | Complete |
| BILT-01 | Phase 3 | Complete |
| BILT-02 | Phase 3 | Complete |
| BILT-03 | Phase 3 | Complete |

**Coverage:**
- v1 requirements: 17 total
- Mapped to phases: 17
- Unmapped: 0 (complete)

---
*Requirements defined: 2026-03-14*
*Last updated: 2026-03-14 after roadmap creation*
