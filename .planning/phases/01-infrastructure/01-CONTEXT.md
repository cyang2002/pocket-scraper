# Phase 1: Infrastructure - Context

**Gathered:** 2026-03-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Prepare the pipeline to accept new issuers: extend categories.yaml aliases to cover raw category strings from Capital One, Citi, Discover, and US Bank. HTML reference files must exist for those four issuers before Phase 2 parser development begins. Bilt is deferred to Phase 3 along with its HTML reference. No parser or seed script work in this phase.

</domain>

<decisions>
## Implementation Decisions

### HTML reference files (INFRA-02)
- The existing `html_dumps/analysis.md` (combined markdown, all issuers) is sufficient — no per-issuer .md files needed
- The existing file is considered done; no regeneration required
- Covers Capital One, Citi, Discover, Wells Fargo, US Bank, Barclays — adequate for Phase 2 parser development
- Bilt HTML reference is deferred to Phase 3 (when Bilt is actually implemented)
- Phase 1 success criteria should be tightened: "analysis.md exists with HTML reference for Capital One, Citi, Discover, and US Bank"

### Category alias discovery (INFRA-01)
- Write a Python script that scans the individual `.html` files in `html_dumps/` (not analysis.md — the raw files are more complete)
- Script extracts spend-category strings and prints unrecognized ones grouped by issuer
- Output is for human review: user decides which canonical category each unknown string maps to, then Claude writes the aliases into categories.yaml
- Script does NOT auto-add aliases; human decision is required before categories.yaml is updated

### Claude's Discretion
- Exact implementation of the alias-discovery script (parsing approach, deduplication logic)
- Whether to include a summary count alongside the per-issuer detail output
- How to normalize raw strings before alias lookup (lowercasing, stripping punctuation, etc.)

</decisions>

<specifics>
## Specific Ideas

- The alias-discovery script should use the `.html` files directly (not analysis.md) because analysis.md only captured 40 elements per issuer and may have filtered out some category-relevant strings
- Workflow: run script → review output → tell Claude which canonical category each unknown belongs to → Claude edits categories.yaml

</specifics>

<code_context>
## Existing Code Insights

### Reusable Assets
- `normalizer.py`: `load_aliases()` and `normalize()` — the alias lookup logic the discovery script should replicate to identify gaps
- `categories.yaml`: existing 12-category vocabulary + alias structure — the target file for alias additions
- `html_dumps/*.html`: raw browser HTML for Capital One, Citi, Discover, Wells Fargo, US Bank, Barclays — input for discovery script
- `html_dumps/analysis.md`: combined earn-rate element reference — satisfies INFRA-02 as-is

### Established Patterns
- Alias keys in categories.yaml are snake_case, lowercase (e.g., `dining_at_restaurants`, `us_supermarkets`)
- `normalizer.py` normalizes by lowercasing and stripping non-alphanumeric chars before lookup — discovery script must match this behavior
- Canonical categories are fixed at 12; no new top-level categories, only new aliases

### Integration Points
- categories.yaml is read at startup by `normalizer.load_aliases()` — changes take effect immediately on next run
- No code changes needed to add aliases; only YAML edits

</code_context>

<deferred>
## Deferred Ideas

- Bilt HTML reference — Phase 3 (when Bilt parser/seed work begins)
- Wells Fargo and Barclays HTML references exist in html_dumps/ but those issuers are not in the v1 roadmap — no action needed

</deferred>

---

*Phase: 01-infrastructure*
*Context gathered: 2026-03-14*
