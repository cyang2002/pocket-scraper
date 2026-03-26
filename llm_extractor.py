"""LLM-powered earn rate extractor using Claude Haiku and crawl4ai."""
from __future__ import annotations

import asyncio
import logging
import os
import subprocess
import sys
from pathlib import Path

import anthropic
from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler, BrowserConfig, CacheMode, CrawlerRunConfig

from db import upsert_earn_rate, delete_card_rates
from normalizer import load_aliases, normalize

log = logging.getLogger(__name__)

load_aliases()

# Issuers whose pages reliably block crawl4ai — go straight to Firecrawl
# (amex removed: Tavily captures JS-rendered earn rates; Firecrawl gets nav-only)
FIRECRAWL_ISSUERS = {"usbank"}

MIN_CONTENT_CHARS = 500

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
        },
        "confidence": {
            "type": "number",
            "description": (
                "0.0–1.0 confidence that earn rates were accurately extracted. "
                "1.0 = explicit multipliers clearly stated on page. "
                "0.5 = rates implied or partially visible. "
                "0.0 = page had no earn rate content."
            ),
        },
    },
    "required": ["earn_rates", "confidence"],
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


def fetch_tavily(url: str) -> tuple[bool, str]:
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return False, ""
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=api_key)
        response = client.extract(urls=url)
        for r in response.get("results", []):
            content = r.get("raw_content", "")
            if content:
                return True, content
        return False, ""
    except Exception as e:
        log.warning("Tavily failed for %s: %s", url, e)
        return False, ""


def fetch_firecrawl(url: str) -> tuple[bool, str]:
    api_key = os.environ.get("FIRECRAWL_API_KEY")
    if not api_key:
        log.warning("FIRECRAWL_API_KEY not set — firecrawl unavailable")
        return False, ""
    try:
        from firecrawl import Firecrawl
        app = Firecrawl(api_key=api_key)
        data = app.scrape(url, only_main_content=False, max_age=172800000, formats=["markdown"])
        # Document is a Pydantic model — use attribute access, not .get()
        content = getattr(data, "markdown", None) or ""
        return bool(content), content
    except Exception as e:
        log.warning("Firecrawl failed for %s: %s", url, e)
        return False, ""


async def extract_rates_from_html(html: str, card_name: str) -> tuple[list[dict], float]:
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
                    "  - caveats (string describing where/how this rate applies, e.g. 'on flights booked direct', or null)\n"
                    "Return ALL distinct earn rates, including multiple rates for the same category at different multipliers or conditions.\n"
                    "For example, if a card earns 8x on Chase Travel portal AND 4x on flights booked direct AND 4x on hotels booked direct, return all three as separate rows.\n"
                    "Set confidence based on how clearly earn rates were stated on the page.\n\n"
                    f"{html}"
                ),
            }
        ],
    )

    result = response.content[0].input
    return result["earn_rates"], float(result.get("confidence", 0.0))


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

    content = ""

    if issuer in FIRECRAWL_ISSUERS:
        # amex/usbank block crawl4ai and Tavily — go straight to Firecrawl
        log.info("[%s] issuer=%s — using Firecrawl directly", card_name, issuer)
        ok, content = await asyncio.to_thread(fetch_firecrawl, url)
        if not ok or len(content) < MIN_CONTENT_CHARS:
            log.warning("[%s] Firecrawl failed — attempting seed fallback", card_name)
            run_seed_fallback(issuer, db_path)
            return 0
    else:
        # 1. crawl4ai
        ok, content = await fetch_html(url)
        if ok and len(content) >= MIN_CONTENT_CHARS:
            log.info("[%s] crawl4ai succeeded", card_name)
        else:
            log.warning("[%s] crawl4ai failed — trying Tavily", card_name)
            # 2. Tavily
            ok2, content2 = await asyncio.to_thread(fetch_tavily, url)
            if ok2 and len(content2) >= MIN_CONTENT_CHARS:
                log.info("[%s] Tavily succeeded", card_name)
                content = content2
            else:
                log.warning("[%s] Tavily failed — trying Firecrawl", card_name)
                # 3. Firecrawl
                ok3, content3 = await asyncio.to_thread(fetch_firecrawl, url)
                if ok3 and len(content3) >= MIN_CONTENT_CHARS:
                    log.info("[%s] Firecrawl succeeded", card_name)
                    content = content3
                else:
                    log.warning("[%s] All scrapers failed — attempting seed fallback", card_name)
                    run_seed_fallback(issuer, db_path)
                    return 0

    rates, confidence = await extract_rates_from_html(content, card_name)

    if not rates:
        log.warning("⚠️  [%s] 0 rates extracted — confidence %s", card_name, f"{confidence * 100:.0f}%")
        return 0

    delete_card_rates(card_id, db_path)
    upserted = 0
    for rate in rates:
        canonical = normalize(rate["category"])
        if canonical is None:
            log.warning("[%s] Cannot normalize category '%s' — skipping", card_name, rate["category"])
            continue
        upsert_earn_rate(card_id, canonical, rate["multiplier"], rate.get("is_rotating", False), rate["caveats"], db_path)
        upserted += 1

    log.info("✅ [%s] %d rate(s) upserted — confidence %s", card_name, upserted, f"{confidence * 100:.0f}%")
    return upserted
