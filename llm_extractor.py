"""LLM-powered earn rate extractor using Claude Haiku and crawl4ai."""
from __future__ import annotations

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

load_aliases()

CANONICAL_CATEGORIES = [
    "dining", "travel", "groceries", "gas", "streaming", "drugstore",
    "entertainment", "online_shopping", "transit", "home_improvement",
    "business", "other",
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


def strip_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer", "aside", "svg"]):
        tag.decompose()
    return str(soup)


async def fetch_html(url: str) -> tuple[bool, str]:
    browser_conf = BrowserConfig(headless=True)
    run_conf = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        page_timeout=30000,
        word_count_threshold=50,
        js_code="window.scrollTo(0, document.body.scrollHeight);",
    )
    async with AsyncWebCrawler(config=browser_conf) as crawler:
        result = await crawler.arun(url=url, config=run_conf)

    content = result.fit_markdown or result.markdown or result.html or ""
    if not isinstance(content, str):
        content = getattr(content, "raw_markdown", "") or ""
    return result.success, content


async def extract_rates_from_html(html: str, card_name: str) -> list[dict]:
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
                    f"Extract earn rates for the {card_name} credit card from the page content below.\n"
                    f"Use ONLY these category names: {category_list}.\n"
                    "For each earn rate return:\n"
                    "  - category (string from the canonical list)\n"
                    "  - multiplier (number, e.g. 3.0 for 3x or 3%)\n"
                    "  - is_rotating (boolean — true if this rate rotates quarterly, false otherwise)\n"
                    "  - caveats (string with spending caps/restrictions, or null)\n"
                    "If multiple rates exist for the same category, return only the headline rate.\n\n"
                    f"{html}"
                ),
            }
        ],
    )

    return response.content[0].input["earn_rates"]


def run_seed_fallback(issuer: str, db_path: Path) -> bool:
    seed_script = Path(__file__).parent / "seeds" / f"seed_{issuer}.py"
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
    card_id: str = card["id"]
    card_name: str = card["name"]
    issuer: str = card["issuer"]
    url: str = card["url"]

    if card_id.startswith("REPLACE") or card_id.startswith("FETCH_FROM_API"):
        log.warning("[%s] Placeholder card_id — skipping", card_name)
        return 0

    ok, content = await fetch_html(url)
    if not ok:
        log.warning("crawl4ai blocked for issuer '%s' (%s) — attempting seed fallback", issuer, card_name)
        run_seed_fallback(issuer, db_path)
        return 0

    rates = await extract_rates_from_html(content, card_name)

    upserted = 0
    for rate in rates:
        canonical = normalize(rate["category"])
        if canonical is None:
            log.warning("[%s] Cannot normalize category '%s' — skipping", card_name, rate["category"])
            continue
        upsert_earn_rate(card_id, canonical, rate["multiplier"], rate.get("is_rotating", False), rate["caveats"], db_path)
        upserted += 1

    return upserted
