# CONCERNS.md — pocket-scraper

## Technical Debt

### 1. Dead-code Amex seeder
`seed_amex.py` is an untracked manual seeding script — indicates the Amex parser may not have been reliable enough to trust for automated runs. Creates confusion about which path is authoritative.

### 2. Fragile CSS class matching
`parse_amex()` matches CSS module class names by substring (`"_listItem_" in cls`). These hash suffixes change on every Amex deploy. The fallback strategy works but is inherently fragile and hard to detect when broken.

### 3. Unpinned dependencies
`requirements.txt` pins versions (good), but `playwright` browser binaries are managed separately via `playwright install`. No lockfile (`requirements.lock` or Poetry) means dependency drift is possible across environments.

### 4. Untracked dev scripts
`analyze_html.py`, `dump_html.py`, `diag_issuers.py`, `seed_amex.py` are untracked in git. These are clearly in active use (they exist in the working tree) but invisible to collaborators and version history.

### 5. `sys.path` manipulation
`main.py` uses `sys.path.insert(0, str(_DIR))` to import local modules. Works but is a code smell — proper packaging (`pyproject.toml`) would eliminate this.

### 6. Silent normalizer globals
`normalizer.py` module-level globals (`_ALIAS_MAP`, `_CANONICAL`) start empty. Calling `normalize()` before `load_aliases()` silently returns `None` for everything rather than raising an error.

## Known Bugs

### 1. Chase fallback sentence splitter edge case
In `parse_chase()`, the fallback splits on `r"\.\s+(?=[Ee]arn)"` — this will miss earn-rate sentences if the preceding sentence doesn't end with a period, or if sentences are separated by other punctuation.

### 2. Caveat regex over-captures
`re.search(r",\s*(.+)$", text, re.DOTALL)` in `_parse_chase_sentence` captures everything after the first comma as a caveat. Multi-part earn sentences with commas (e.g., "Earn 3x on dining, travel, and hotels") will have incorrect caveats.

## Security Considerations

### 1. Hardcoded user-agent fingerprint
`main.py` uses a hardcoded Chrome/124 user-agent string. This is shared across all requests and cards. Sites may flag or block stale/shared UA strings. The `--disable-blink-features=AutomationControlled` flag + `webdriver` property override is standard anti-detection but may be insufficient for more sophisticated bot detection.

### 2. No `robots.txt` compliance
No check for `robots.txt` before scraping. Not a security issue per se, but a legal/ToS risk depending on use case.

## Performance

### 1. Sequential scraping
Cards are scraped one at a time in a single-threaded loop. For a small card set this is fine, but doesn't scale. No parallelization or rate limiting is configurable.

### 2. Fixed `time.sleep()` waits
Dev scripts (`seed_amex.py`, `diag_issuers.py`) use fixed `time.sleep(5)` waits. The main scraper uses Playwright's `wait_for_selector()` which is smarter, but the pattern bleeds into dev tooling.

## Fragile Areas

### 1. Chase CSS selector coupling
`parse_chase()` depends on `div.rewards-benefit`, `div.product-hero-feature`, `div.wysiwyg`, `div.product-hero-card-point`. Any Chase site redesign silently breaks parsing (returns empty results, logs a warning). No committed HTML snapshot fixtures make regression testing impossible.

### 2. Silent `WAIT_SELECTORS` fallback
`WAIT_SELECTORS.get(issuer, "body")` falls back to `"body"` for unknown issuers. This means a new issuer with a missing wait selector will attempt to parse before JS renders, producing empty results with no clear error.

## Scaling Limits

### 1. Hard-coded `PARSERS` dict
Adding a new issuer requires editing `main.py`. No plugin architecture or auto-discovery. At ~5 issuers this is fine; at 20+ it becomes unwieldy.

### 2. Manual alias list
`categories.yaml` aliases must be manually maintained. No gap reporting — when a scraper returns a raw category string that doesn't normalize, it logs a warning but there's no aggregated report of unmapped categories.

## Test Coverage Gaps

- `parse_chase()` — **zero tests** (no HTML fixture files)
- `parse_amex()` — **zero tests**
- `scrape_card()` — **zero end-to-end tests**
- `fetch_html()` — **zero tests** (requires Playwright/network)
- `_normalize_category()` — **zero tests**
- `main.py` CLI — **zero tests**

Core scraping logic (the most likely to break) has no automated test coverage.
