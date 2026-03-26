"""
Holistic scraper coverage test.
Chain: crawl4ai → Tavily → Firecrawl for most issuers.
amex/usbank skip straight to Firecrawl.

Usage:
  TAVILY_API_KEY=tvly-xxx FIRECRAWL_API_KEY=fc-xxx python3 test_scrapers.py
"""
import asyncio
import os
import sys
import yaml
from pathlib import Path

from tavily import TavilyClient
from llm_extractor import fetch_html, fetch_tavily, fetch_firecrawl, FIRECRAWL_ISSUERS  # noqa: F401

CARDS_YAML = Path(__file__).parent / "cards.yaml"

# Minimum content length to consider a fetch successful
MIN_CHARS = 500

# These issuers are hardcoded seed scripts — skip all API fetching
SEED_ONLY = {"bofa", "synchrony", "fnbo", "wellsfargo"}


async def test_issuer(issuer: str, url: str) -> dict:
    result = {"issuer": issuer, "url": url, "crawl4ai": "—", "tavily": "—", "firecrawl": "—"}

    if issuer in SEED_ONLY:
        result["verdict"] = "seed"
        result["chars"] = 0
        return result

    if issuer in FIRECRAWL_ISSUERS:
        # Skip crawl4ai/Tavily for these issuers
        ok, content = await asyncio.to_thread(fetch_firecrawl, url)
        if ok and len(content) >= MIN_CHARS:
            result["firecrawl"] = "✅"
            result["verdict"] = "firecrawl"
            result["chars"] = len(content)
        else:
            result["firecrawl"] = f"❌ ({len(content)} chars)" if ok else "❌ blocked"
            result["verdict"] = "seed/manual"
            result["chars"] = 0
        return result

    # 1. crawl4ai
    ok, content = await fetch_html(url)
    if ok and len(content) >= MIN_CHARS:
        result["crawl4ai"] = "✅"
        result["verdict"] = "crawl4ai"
        result["chars"] = len(content)
        return result

    result["crawl4ai"] = f"❌ ({len(content)} chars)" if ok else "❌ blocked"

    # 2. Tavily
    ok2, content2 = await asyncio.to_thread(fetch_tavily, url)
    if ok2 and len(content2) >= MIN_CHARS:
        result["tavily"] = "✅"
        result["verdict"] = "tavily"
        result["chars"] = len(content2)
        return result

    result["tavily"] = f"❌ ({content2[:60]})" if not ok2 else f"❌ ({len(content2)} chars)"

    # 3. Firecrawl
    ok3, content3 = await asyncio.to_thread(fetch_firecrawl, url)
    if ok3 and len(content3) >= MIN_CHARS:
        result["firecrawl"] = "✅"
        result["verdict"] = "firecrawl"
        result["chars"] = len(content3)
    else:
        result["firecrawl"] = f"❌ ({len(content3)} chars)" if ok3 else "❌ blocked"
        result["verdict"] = "seed/manual"
        result["chars"] = 0

    return result


async def main():
    missing = []
    if not os.environ.get("TAVILY_API_KEY"):
        missing.append("TAVILY_API_KEY")
    if not os.environ.get("FIRECRAWL_API_KEY"):
        missing.append("FIRECRAWL_API_KEY")
    if missing:
        print(f"Warning: {', '.join(missing)} not set — those scrapers will be skipped\n")

    cards = yaml.safe_load(CARDS_YAML.read_text())["cards"]

    # One representative URL per issuer
    seen: dict[str, str] = {}
    for card in cards:
        if card["issuer"] not in seen:
            seen[card["issuer"]] = card["url"]

    print(f"Testing {len(seen)} issuers...\n")

    tasks = [test_issuer(issuer, url) for issuer, url in seen.items()]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Print table
    print(f"\n{'Issuer':<14} {'crawl4ai':<22} {'Tavily':<22} {'Firecrawl':<22} {'Verdict':<14} Chars")
    print("-" * 105)
    for r in results:
        if isinstance(r, Exception):
            print(f"ERROR: {r}")
            continue
        print(
            f"{r['issuer']:<14} {r['crawl4ai']:<22} {r['tavily']:<22} "
            f"{r['firecrawl']:<22} {r['verdict']:<14} {r.get('chars', 0)}"
        )

    # Summary
    verdicts = [r["verdict"] for r in results if isinstance(r, dict)]
    print(f"\nSummary:")
    print(f"  crawl4ai works:    {verdicts.count('crawl4ai')}/{len(verdicts)}")
    print(f"  Tavily fallback:   {verdicts.count('tavily')}/{len(verdicts)}")
    print(f"  Firecrawl fallback:{verdicts.count('firecrawl')}/{len(verdicts)}")
    print(f"  Seed scripts:      {verdicts.count('seed')}/{len(verdicts)}")
    print(f"  Needs seed/manual: {verdicts.count('seed/manual')}/{len(verdicts)}")


if __name__ == "__main__":
    asyncio.run(main())
