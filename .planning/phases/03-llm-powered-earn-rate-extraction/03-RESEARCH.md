# Phase 3: LLM-Powered Earn Rate Extraction - Research

**Researched:** 2026-03-14
**Domain:** crawl4ai async web crawling + Anthropic Python SDK structured extraction
**Confidence:** HIGH

## Summary

Phase 3 replaces the Playwright-based `main.py` with a crawl4ai + Claude Haiku pipeline. crawl4ai handles JS-rendered page fetching with stealth; Claude Haiku extracts earn rates from the page HTML via structured JSON output; the existing `normalizer.py` and `db.py` interfaces are unchanged. The PARSERS dispatch table and Chase CSS parser are deleted. `seed_amex.py` stays as an auto-invoked fallback when crawl4ai detects a block.

The key architectural question — whether to pre-strip HTML before sending to Haiku — has a clear answer: yes, strip `<script>`, `<style>`, `<nav>`, `<header>`, `<footer>`, and `<aside>` tags with BeautifulSoup before passing to the LLM. Raw financial product pages commonly exceed 50k tokens; stripping boilerplate reduces this by 70-90% and keeps Haiku calls fast and cheap.

**Primary recommendation:** Use `crawl4ai.AsyncWebCrawler` with `BrowserConfig(enable_stealth=True)`, check `result.success` to detect blocks, then call `anthropic.Anthropic().messages.create()` with `output_config` JSON schema to extract `[{category, multiplier, caveats}]` tuples. Feed output through the existing `normalize()` pipeline before writing via `upsert_earn_rate()`.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- `main.py` is rewritten as the LLM extractor — same entry point (`python main.py`), same `cards.yaml` config
- Users don't change how they run the pipeline
- The Chase CSS parser (`parse_chase()`) and `PARSERS` dispatch table are deleted — clean break
- General fallback pattern: try crawl4ai first; if blocked or returns no rates AND a `seed_*.py` exists for that issuer, run it automatically
- Fallback is logged as a warning, not silently swallowed
- Applies to any issuer with a seed script, not just Amex
- crawl4ai attempts Amex first; if blocked, auto-runs `seed_amex.py` as fallback
- `seed_amex.py` is kept as-is — it is the active fallback, not dead code
- `seed_capitalone.py`, `seed_citi.py`, `seed_discover.py` are deleted — these were Phase 2 bridges
- LLM extractor handles Capital One, Citi, and Discover via crawl4ai
- Card IDs in `cards.yaml` are real (backfill was completed in Phase 2) — no cleanup needed

### Claude's Discretion
- Prompt design for Claude Haiku (how HTML is passed, output format, structured JSON schema)
- crawl4ai configuration (stealth headers, wait selectors, JS rendering settings)
- Error handling for malformed LLM responses
- Whether to pre-process HTML before passing to Haiku (e.g., strip scripts/nav) or pass full page

### Deferred Ideas (OUT OF SCOPE)
- None — discussion stayed within phase scope
</user_constraints>

<phase_requirements>
## Phase Requirements

Note: LLM-01/LLM-02/LLM-03 are referenced in ROADMAP.md but not yet formally defined in REQUIREMENTS.md. Based on the phase success criteria, the implied requirements are:

| ID | Description | Research Support |
|----|-------------|-----------------|
| LLM-01 | Single command extracts and stores earn rates for all cards using Claude Haiku | crawl4ai `AsyncWebCrawler` + Anthropic SDK `messages.create()` with JSON schema |
| LLM-02 | crawl4ai renders each card page and passes HTML to Claude Haiku; no per-issuer parser code required | crawl4ai `result.html` field; `BrowserConfig(enable_stealth=True)` handles JS rendering generically |
| LLM-03 | Extracted categories are normalized through the existing canonical category system | LLM returns raw category strings; existing `normalize()` call handles mapping to canonical names |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| crawl4ai | 0.8.x (latest) | Async JS-rendered web crawling with stealth | Purpose-built for LLM pipelines; handles Playwright internally; `enable_stealth` reduces bot detection |
| anthropic | latest (0.49+) | Claude Haiku API client | Official SDK; auto-reads `ANTHROPIC_API_KEY`; `output_config` JSON schema guarantees valid response structure |
| beautifulsoup4 | already in requirements.txt | Pre-strip HTML before sending to LLM | Already a project dependency; decompose() removes scripts/nav/footer to reduce token count 70-90% |
| pyyaml | already in requirements.txt | Read cards.yaml | Already in use |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| asyncio | stdlib | Drive `AsyncWebCrawler.arun()` | Required since crawl4ai is async-only |
| subprocess | stdlib | Invoke `seed_amex.py` fallback | Already used in test_seed_*.py pattern |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| crawl4ai | Playwright directly (existing) | Playwright already in requirements.txt but main.py is being rewritten; crawl4ai wraps Playwright + adds stealth/block detection built-in |
| anthropic SDK `output_config` | Tool use / function calling for JSON | `output_config` with JSON schema is simpler — no tool loop, guaranteed schema, one round-trip |
| BeautifulSoup HTML strip | Pass full HTML to Haiku | Full pages can be 100k+ tokens; stripping cuts 70-90%; Haiku context is 200k but cost scales with input tokens |

**Installation:**
```bash
pip install crawl4ai anthropic
# crawl4ai requires a one-time browser install after pip install:
crawl4ai-setup
# or:
python -m crawl4ai.setup
```

## Architecture Patterns

### Recommended Project Structure
```
pocket-scraper/
├── main.py              # Rewritten: crawl4ai + Haiku extractor entry point
├── normalizer.py        # Unchanged
├── db.py                # Unchanged
├── cards.yaml           # Unchanged
├── categories.yaml      # Unchanged
├── seed_amex.py         # Kept: auto-invoked fallback when Amex blocks crawl4ai
├── tests/
│   ├── test_llm_extractor.py   # New: unit tests for extractor logic
│   └── ...existing tests...
```

Files to delete: `seed_capitalone.py`, `seed_citi.py`, `seed_discover.py`

### Pattern 1: crawl4ai Async Fetch
**What:** Use `AsyncWebCrawler` with stealth to fetch JS-rendered page HTML
**When to use:** All card URLs — generic, no issuer-specific configuration

```python
# Source: https://docs.crawl4ai.com/core/quickstart/
import asyncio
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

async def fetch_card_html(url: str) -> tuple[bool, str]:
    browser_conf = BrowserConfig(headless=True, enable_stealth=True)
    run_conf = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)
    async with AsyncWebCrawler(config=browser_conf) as crawler:
        result = await crawler.arun(url=url, config=run_conf)
    return result.success, result.html
```

Key fields on `CrawlResult`:
- `result.success` — False when site blocks (403/429/challenge page detected)
- `result.html` — original page HTML (use this, not `cleaned_html`, so BeautifulSoup can do targeted stripping)
- `result.status_code` — HTTP status

### Pattern 2: HTML Pre-Processing Before LLM
**What:** Strip boilerplate tags with BeautifulSoup before sending HTML to Haiku
**When to use:** Always — reduces token usage 70-90% on financial product pages

```python
# Source: https://www.geeksforgeeks.org/python/remove-all-style-scripts-and-html-tags-using-beautifulsoup/
from bs4 import BeautifulSoup

def strip_boilerplate(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "svg"]):
        tag.decompose()
    return str(soup)
```

### Pattern 3: Claude Haiku Structured Extraction
**What:** Call Haiku with JSON schema via `output_config`; response guaranteed to match schema
**When to use:** After HTML is stripped; pass the earn-rate-relevant section of the page

```python
# Source: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
import anthropic

SCHEMA = {
    "type": "object",
    "properties": {
        "earn_rates": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                    "multiplier": {"type": "number"},
                    "caveats": {"type": ["string", "null"]}
                },
                "required": ["category", "multiplier", "caveats"],
                "additionalProperties": False
            }
        }
    },
    "required": ["earn_rates"],
    "additionalProperties": False
}

def extract_earn_rates(html_snippet: str, card_name: str) -> list[dict]:
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": (
                f"Extract the earn rates for the {card_name} credit card from the HTML below. "
                "For each earn rate, output the spending category (as a short label like 'dining', "
                "'travel', 'groceries', 'gas', 'streaming', etc.), the multiplier (e.g. 3.0 for 3x), "
                "and any caveats (spending caps, restrictions). If no caveats, use null.\n\n"
                f"<html>{html_snippet}</html>"
            )
        }],
        output_config={
            "format": {
                "type": "json_schema",
                "schema": SCHEMA
            }
        }
    )
    import json
    return json.loads(response.content[0].text)["earn_rates"]
```

### Pattern 4: Blocked Issuer Fallback
**What:** When crawl4ai returns `success=False` or LLM finds no rates, check for `seed_{issuer}.py` and run it
**When to use:** After crawl4ai attempt fails; applies to any issuer with a seed script

```python
import subprocess, sys
from pathlib import Path

_DIR = Path(__file__).parent

def run_seed_fallback(issuer: str, db_path: Path) -> bool:
    seed_script = _DIR / f"seed_{issuer}.py"
    if not seed_script.exists():
        return False
    log.warning("crawl4ai blocked for '%s' — falling back to %s", issuer, seed_script.name)
    result = subprocess.run(
        [sys.executable, str(seed_script), "--db", str(db_path)],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        log.error("Seed fallback failed for '%s': %s", issuer, result.stderr)
        return False
    return True
```

### Pattern 5: Main Orchestration Loop
**What:** Per-card async fetch → strip → extract → normalize → upsert; sync outer loop
**When to use:** In `main()` replacing the Playwright loop

```python
# Pseudocode — actual code in main.py
for card in cards:
    html_ok, html = await fetch_card_html(card["url"])
    if not html_ok or not html:
        if not run_seed_fallback(card["issuer"], db_path):
            log.warning("Skipping %s — no HTML and no fallback", card["name"])
        continue
    stripped = strip_boilerplate(html)
    raw_rates = extract_earn_rates(stripped, card["name"])
    if not raw_rates:
        run_seed_fallback(card["issuer"], db_path)
        continue
    for rate in raw_rates:
        canonical = normalize(rate["category"])
        if canonical is None:
            log.warning("[%s] Cannot normalize '%s' — skipping", card["name"], rate["category"])
            continue
        upsert_earn_rate(card["id"], canonical, rate["multiplier"], rate["caveats"], db_path)
```

Note: `asyncio.run()` wraps the async fetch; the outer card loop can remain sync and call `asyncio.run(fetch_card_html(url))` per card, or the entire main can be async. Either works since there's no concurrency requirement in the phase.

### Anti-Patterns to Avoid
- **Passing full raw HTML to Haiku:** Financial product pages have large navigation, tracking scripts, and legal disclaimers. Strip first with BeautifulSoup; always.
- **Silently swallowing fallback:** The locked decision requires logging as WARNING before running seed script.
- **Hard-coding issuer names for fallback check:** Use `Path(f"seed_{issuer}.py").exists()` — the fallback is generic, not Amex-specific.
- **Inventing card IDs:** The "REPLACE" / "FETCH_FROM_API" guard from Phase 2 should be retained in the rewritten main.py.
- **Keeping Playwright dependency:** After rewrite, `playwright` can be removed from `requirements.txt` since crawl4ai bundles its own browser management. Verify crawl4ai's dependency tree before removing.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| JS-rendered page fetching with stealth | Custom Playwright stealth setup | `crawl4ai.AsyncWebCrawler` with `BrowserConfig(enable_stealth=True)` | playwright-stealth integration, block detection, fallback chain already built |
| Block detection | Check for empty body or specific strings | `result.success == False` from crawl4ai | crawl4ai inspects HTTP status + challenge page markers (Cloudflare, Akamai, PerimeterX, Imperva) |
| JSON schema enforcement for LLM output | Parse with try/except, retry on failure | `output_config` with `json_schema` in Anthropic SDK | Schema compiled into grammar; model cannot produce tokens violating schema — no parse errors |
| Category normalization | Map in the prompt or post-process with custom logic | Existing `normalize()` from `normalizer.py` | Already tested; handles case, underscore/hyphen/space normalization; aliases cover known strings |

**Key insight:** The value of this phase is replacing custom per-issuer parser code with a generic pipeline. Any hand-rolled solution that adds issuer-specific logic defeats the purpose.

## Common Pitfalls

### Pitfall 1: HTML Too Large for Cost-Efficient Haiku Call
**What goes wrong:** Raw card pages can be 200k+ characters / 50k+ tokens. Haiku costs $1/MTok input — 50k tokens per card across 7 cards is non-trivial for repeated runs.
**Why it happens:** Financial issuer pages have massive nav, footer, tracking scripts, and legal copy.
**How to avoid:** Always call `strip_boilerplate()` before passing HTML to Haiku. Consider also passing only `soup.find("main")` or `soup.find("body")` inner text if the full stripped page is still large.
**Warning signs:** Slow Haiku responses; high API cost per run.

### Pitfall 2: crawl4ai `crawl4ai-setup` Not Run After Install
**What goes wrong:** `AsyncWebCrawler` raises an error about missing browser binaries.
**Why it happens:** crawl4ai bundles Playwright browsers but requires a separate `crawl4ai-setup` (or `python -m crawl4ai.setup`) step after `pip install`.
**How to avoid:** Document in README and/or run in Wave 0 setup task. Add to requirements as a post-install note.
**Warning signs:** `BrowserNotInstalledException` or similar on first `async with AsyncWebCrawler()`.

### Pitfall 3: asyncio.run() in Sync Context
**What goes wrong:** If `main()` is sync and calls `asyncio.run()` per card inside a loop, there's no issue. But if tests import and call async functions without `asyncio.run()`, tests hang.
**Why it happens:** pytest-asyncio is already configured with `asyncio_mode = auto` in pytest.ini — async test functions work. But mixing sync and async callers is fragile.
**How to avoid:** Either make the entire main pipeline async (use `asyncio.run(main())` at entry point) or keep `fetch_card_html` as a sync wrapper around `asyncio.run()`. Pick one pattern and use it consistently.
**Warning signs:** `RuntimeError: This event loop is already running`.

### Pitfall 4: LLM Returns Unmappable Category Strings
**What goes wrong:** Haiku invents category names not in `categories.yaml` aliases (e.g. "supermarkets and grocery stores" instead of "groceries"). `normalize()` returns None; row is skipped with a warning.
**Why it happens:** LLM output is natural-language; aliases only cover known strings.
**How to avoid:** Prompt Haiku to use the exact 12 canonical category names from `categories.yaml` as its vocabulary. Include the list in the system/user prompt. The fallback `normalize()` path still catches common aliases, but constraining the output first reduces misses.
**Warning signs:** Many "Cannot normalize category" warnings in output.

### Pitfall 5: Duplicate Category per Card (UNIQUE Constraint)
**What goes wrong:** Haiku returns two entries for "travel" (e.g. "3x on flights" and "5x through portal") — SQLite raises a UNIQUE(card_id, category) constraint violation.
**Why it happens:** The DB schema enforces one row per (card_id, category). `upsert_earn_rate` uses ON CONFLICT DO UPDATE, so the second write silently overwrites the first.
**How to avoid:** This is handled by the existing upsert — later rows win. Document in the prompt that only the headline/base rate for a category should be returned when multiple rates exist for the same category (consistent with Phase 2 pattern: Capital One Venture X stores 10x travel, not 5x flights).
**Warning signs:** Fewer DB rows than expected; last-write-wins silently dropping a rate.

### Pitfall 6: Amex Fallback Loop
**What goes wrong:** crawl4ai returns `success=False` for Amex, fallback runs `seed_amex.py`, then main loop continues to the next card — correct. But if `seed_amex.py` fails (e.g. DB path wrong), error is logged but execution continues without raising, potentially leaving Amex with zero rows.
**Why it happens:** `subprocess.run()` doesn't raise on non-zero exit unless `check=True` is used.
**How to avoid:** Log `ERROR` when seed fallback exits non-zero. Consider a final summary log of cards that produced zero rows.

## Code Examples

### Complete Fetch + Strip + Extract Flow

```python
# Source: crawl4ai docs (https://docs.crawl4ai.com/core/quickstart/) +
#         Anthropic structured outputs (https://platform.claude.com/docs/en/build-with-claude/structured-outputs)
import asyncio, json, logging
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from bs4 import BeautifulSoup
import anthropic

log = logging.getLogger(__name__)

CANONICAL_CATEGORIES = [
    "dining", "travel", "groceries", "gas", "streaming",
    "drugstore", "entertainment", "online_shopping", "transit",
    "home_improvement", "business", "other"
]

EARN_RATE_SCHEMA = {
    "type": "object",
    "properties": {
        "earn_rates": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                    "multiplier": {"type": "number"},
                    "caveats": {"type": ["string", "null"]}
                },
                "required": ["category", "multiplier", "caveats"],
                "additionalProperties": False
            }
        }
    },
    "required": ["earn_rates"],
    "additionalProperties": False
}

async def _fetch(url: str) -> tuple[bool, str]:
    browser_conf = BrowserConfig(headless=True, enable_stealth=True)
    run_conf = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)
    async with AsyncWebCrawler(config=browser_conf) as crawler:
        result = await crawler.arun(url=url, config=run_conf)
    return result.success, result.html or ""

def fetch_html(url: str) -> tuple[bool, str]:
    return asyncio.run(_fetch(url))

def strip_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "svg"]):
        tag.decompose()
    return str(soup)

def call_haiku(html_snippet: str, card_name: str) -> list[dict]:
    client = anthropic.Anthropic()
    category_list = ", ".join(CANONICAL_CATEGORIES)
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": (
                f"Extract earn rates for the {card_name} credit card from the HTML below.\n"
                f"Use ONLY these category names: {category_list}.\n"
                "For each earn rate return: category (string), multiplier (number, e.g. 3.0 for 3x or 3%), "
                "caveats (string with spending caps/restrictions, or null).\n"
                "If multiple rates exist for the same category, return only the headline/base rate.\n\n"
                f"<html>{html_snippet}</html>"
            )
        }],
        output_config={"format": {"type": "json_schema", "schema": EARN_RATE_SCHEMA}}
    )
    return json.loads(response.content[0].text)["earn_rates"]
```

### Detecting and Handling Blocks

```python
# Source: https://docs.crawl4ai.com/advanced/anti-bot-and-fallback/
# result.success is False when crawl4ai detects 403/429 or challenge page
ok, html = fetch_html(card["url"])
if not ok:
    log.warning("crawl4ai blocked for issuer '%s' (%s)", card["issuer"], card["name"])
    # fallback to seed_*.py if it exists
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Playwright sync_playwright + custom stealth | crawl4ai AsyncWebCrawler with enable_stealth | Phase 3 rewrite | No per-issuer wait_selectors or CSS parsers needed |
| Per-issuer PARSERS dispatch table | Single `call_haiku()` for all issuers | Phase 3 rewrite | Adding a new issuer requires only a cards.yaml entry |
| `seed_*.py` for blocked issuers (Phase 2 bridges) | Auto-fallback via subprocess on block detection | Phase 3 rewrite | capitalone/citi/discover seeds deleted; amex seed stays |
| claude-3-haiku-20240307 (if anyone referenced it) | `claude-haiku-4-5` (alias) or `claude-haiku-4-5-20251001` | October 2025 | claude-3-haiku deprecated, retirement April 2026 |

**Deprecated/outdated:**
- `claude-3-haiku-20240307`: deprecated, retires April 19, 2026. Use `claude-haiku-4-5` (alias for `claude-haiku-4-5-20251001`).
- Playwright `sync_playwright` context: replaced by crawl4ai; `playwright` package may be removable from `requirements.txt` after migration (verify crawl4ai's own dep tree first).

## Open Questions

1. **Does crawl4ai require Playwright to be separately installed, or does it bundle its own?**
   - What we know: crawl4ai wraps Playwright internally; `crawl4ai-setup` installs browsers.
   - What's unclear: Whether `playwright` in `requirements.txt` is still needed or conflicts with crawl4ai's Playwright.
   - Recommendation: Keep `playwright` in requirements.txt for now; test after `crawl4ai-setup`. Remove if crawl4ai installs its own isolated browsers.

2. **Will crawl4ai successfully render Capital One, Citi, and Discover pages (Angular SPAs)?**
   - What we know: Phase 2 research found these use Angular SSR/SPA with changing `_ngcontent-*` attributes, which is why seed scripts were used. crawl4ai executes full JS.
   - What's unclear: Whether JS rendering + stealth is sufficient to get past Angular hydration and anti-bot checks at these issuers.
   - Recommendation: The fallback mechanism handles this case. If crawl4ai is blocked, the Phase 2 seeds are deleted — the fallback only covers issuers with a remaining `seed_*.py`. Since Capital One/Citi/Discover seeds are being deleted, if crawl4ai fails for them, there is no fallback. This is an accepted risk (blocked issuers have no seed). Plan task should verify at least one issuer works with crawl4ai before deleting all Phase 2 seeds.

3. **How large is the stripped HTML for a typical card page?**
   - What we know: Raw pages are 200k+ characters; stripping cuts 70-90%.
   - What's unclear: Post-strip size for specific issuers.
   - Recommendation: Log `len(stripped_html)` per card during initial run to calibrate. Haiku context limit is 200k tokens (~680k characters) so even unstripped pages should fit, but cost scales with tokens.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (already configured) |
| Config file | `/Users/christopher/Documents/code/pocket-scraper/pytest.ini` |
| Quick run command | `pytest tests/test_llm_extractor.py -x` |
| Full suite command | `pytest tests/ -x` |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| LLM-01 | `python main.py` writes earn rates for all non-blocked cards | integration (requires API key + network) | manual-only — network/API dependent | ❌ Wave 0 |
| LLM-02 | `strip_html()` reduces HTML size; `fetch_html()` returns `(success, html)` tuple | unit | `pytest tests/test_llm_extractor.py::test_strip_html -x` | ❌ Wave 0 |
| LLM-03 | `call_haiku()` output passes through `normalize()` and produces canonical categories | unit (mock Haiku response) | `pytest tests/test_llm_extractor.py::test_normalize_haiku_output -x` | ❌ Wave 0 |
| LLM-01 | Blocked issuer triggers seed fallback (logged as WARNING) | unit (mock crawl4ai block) | `pytest tests/test_llm_extractor.py::test_fallback_triggered_on_block -x` | ❌ Wave 0 |
| LLM-03 | Unmappable category is logged and skipped (not crashed) | unit | `pytest tests/test_llm_extractor.py::test_unmappable_category_skipped -x` | ❌ Wave 0 |

Note: End-to-end integration test (actual crawl4ai + actual Haiku) is manual-only. Unit tests mock the crawl and LLM response to stay fast and offline.

### Sampling Rate
- **Per task commit:** `pytest tests/test_llm_extractor.py -x`
- **Per wave merge:** `pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_llm_extractor.py` — covers LLM-01, LLM-02, LLM-03 with mocked dependencies

*(Existing test infrastructure: pytest.ini, conftest implicit via tmp_path fixtures in test_db.py — no separate conftest.py needed)*

## Sources

### Primary (HIGH confidence)
- https://docs.crawl4ai.com/core/quickstart/ — AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode usage
- https://docs.crawl4ai.com/api/parameters/ — BrowserConfig `enable_stealth`, `user_agent`, `headers`; CrawlerRunConfig `wait_for`, `cache_mode`
- https://docs.crawl4ai.com/core/crawler-result/ — `result.html`, `result.success`, `result.status_code` fields
- https://docs.crawl4ai.com/advanced/anti-bot-and-fallback/ — block detection mechanism (`success=False`, error_message)
- https://platform.claude.com/docs/en/build-with-claude/structured-outputs — `output_config.format.json_schema`, `messages.create()` API
- https://platform.claude.com/docs/en/about-claude/models/overview — `claude-haiku-4-5` (alias), `claude-haiku-4-5-20251001` (pinned), 200k context, $1/$5 per MTok

### Secondary (MEDIUM confidence)
- https://www.geeksforgeeks.org/python/remove-all-style-scripts-and-html-tags-using-beautifulsoup/ — BeautifulSoup `decompose()` pattern for stripping boilerplate tags
- https://webscraping.ai/faq/scraping-with-llms/what-is-the-token-limit-for-llms-and-how-does-it-impact-scraping-large-pages — 70-90% token reduction estimate from stripping

### Tertiary (LOW confidence)
- None

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — crawl4ai and anthropic SDKs verified via official docs; versions confirmed
- Architecture: HIGH — patterns derived from official docs examples and existing project code
- Pitfalls: MEDIUM — block detection and token cost pitfalls verified; Angular SPA crawlability is an open question

**Research date:** 2026-03-14
**Valid until:** 2026-04-14 (crawl4ai 0.8.x is active development; anthropic SDK stable)
