"""
LLM-powered earn rate extractor.

Public API:
  strip_html(html)                     -> str
  fetch_html(url)                      -> tuple[bool, str]   (async)
  extract_rates_from_html(html, name)  -> list[dict]         (async)
  run_seed_fallback(issuer, db_path)   -> bool               (sync)
  process_card(card, db_path)          -> int                (async)
"""
from __future__ import annotations

import asyncio
import logging
import subprocess
import sys
from pathlib import Path

import anthropic
from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig

from db import upsert_earn_rate
from normalizer import load_aliases, normalize

log = logging.getLogger(__name__)

# Ensure normalizer aliases are loaded when this module is imported.
load_aliases()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CANONICAL_CATEGORIES = [
    "dining",
    "travel",
    "groceries",
    "gas",
    "streaming",
    "drugstore",
    "entertainment",
    "online_shopping",
    "transit",
    "home_improvement",
    "business",
    "other",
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
                    "is_rotating": {"type": "boolean"},
                    "caveats": {"type": ["string", "null"]},
                },
                "required": ["category", "multiplier", "is_rotating", "caveats"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["earn_rates"],
    "additionalProperties": False,
}

# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------


def strip_html(html: str) -> str:
    """Remove boilerplate tags from HTML. Returns serialized soup string."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "svg"]):
        tag.decompose()
    return str(soup)


async def fetch_html(url: str) -> tuple[bool, str]:
    """Fetch a JS-rendered page via crawl4ai. Returns (success, text_content).

    Prefers fit_markdown > markdown > html so the LLM receives clean prose
    rather than raw markup.  For JS-heavy SPAs a small scroll is injected to
    trigger lazy-loading, and a generous page_timeout is set.
    """
    browser_conf = BrowserConfig(headless=True)
    run_conf = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        page_timeout=30000,
        word_count_threshold=50,
        js_code="window.scrollTo(0, document.body.scrollHeight);",
    )
    async with AsyncWebCrawler(config=browser_conf) as crawler:
        result = await crawler.arun(url=url, config=run_conf)

    # Prefer the cleanest representation available.
    content = result.fit_markdown or result.markdown or result.html or ""
    # markdown_v2 is a MarkdownGenerationResult object — extract its raw_markdown if needed.
    if not isinstance(content, str):
        content = getattr(content, "raw_markdown", "") or ""
    return result.success, content


async def extract_rates_from_html(html: str, card_name: str) -> list[dict]:
    """Call Claude Haiku via tool-use to enforce JSON schema; return list of
    {category, multiplier, is_rotating, caveats}."""
    category_list = ", ".join(CANONICAL_CATEGORIES)
    client = anthropic.Anthropic()

    tools = [
        {
            "name": "extract_earn_rates",
            "description": "Extract earn rates from credit card page content",
            "input_schema": EARN_RATE_SCHEMA,
        }
    ]

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        tools=tools,
        tool_choice={"type": "tool", "name": "extract_earn_rates"},
        messages=[
            {
                "role": "user",
                "content": (
                    f"Extract earn rates for the {card_name} credit card from the page "
                    f"content below.\n"
                    f"Use ONLY these category names: {category_list}.\n"
                    "For each earn rate return:\n"
                    "  - category (string from the canonical list)\n"
                    "  - multiplier (number, e.g. 3.0 for 3x or 3%)\n"
                    "  - is_rotating (boolean — true if this rate applies to categories that "
                    "rotate on a quarterly or periodic schedule, false otherwise)\n"
                    "  - caveats (string with spending caps/restrictions/activation notes, or null)\n"
                    "If multiple rates exist for the same category, return only the headline/base "
                    "rate.\n\n"
                    f"{html}"
                ),
            }
        ],
    )

    # Tool-use response: first content block is a ToolUseBlock with .input dict.
    return response.content[0].input["earn_rates"]


def run_seed_fallback(issuer: str, db_path: Path) -> bool:
    """Run seed_{issuer}.py if it exists. Logs WARNING before execution. Returns True on success."""
    seed_script = Path(__file__).parent / f"seed_{issuer}.py"
    if not seed_script.exists():
        return False
    log.warning("crawl4ai blocked for '%s' — falling back to seed_%s.py", issuer, issuer)
    result = subprocess.run(
        [sys.executable, str(seed_script), "--db", str(db_path)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        log.error("Seed fallback failed for '%s': %s", issuer, result.stderr)
        return False
    return True


async def process_card(card: dict, db_path: Path) -> int:
    """
    Orchestrate fetch -> extract -> normalize -> upsert for one card.
    Returns number of rows upserted.
    """
    card_id: str = card["id"]
    card_name: str = card["name"]
    issuer: str = card["issuer"]
    url: str = card["url"]

    # Guard: skip placeholder card IDs from cards.yaml
    if card_id.startswith("REPLACE") or card_id.startswith("FETCH_FROM_API"):
        log.warning("[%s] Placeholder card_id '%s' — skipping", card_name, card_id)
        return 0

    ok, content = await fetch_html(url)
    if not ok:
        log.warning(
            "crawl4ai blocked for issuer '%s' (%s) — attempting seed fallback",
            issuer,
            card_name,
        )
        run_seed_fallback(issuer, db_path)
        return 0

    rates = await extract_rates_from_html(content, card_name)

    upserted = 0
    for rate in rates:
        canonical = normalize(rate["category"])
        if canonical is None:
            log.warning(
                "[%s] Cannot normalize category '%s' — skipping",
                card_name,
                rate["category"],
            )
            continue
        upsert_earn_rate(
            card_id,
            canonical,
            rate["multiplier"],
            rate.get("is_rotating", False),
            rate["caveats"],
            db_path,
        )
        upserted += 1

    return upserted
