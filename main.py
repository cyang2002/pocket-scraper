#!/usr/bin/env python3
"""
Credit card earn rate scraper.

Fetches category earn rates from issuer pages (JS-rendered) and writes to SQLite.
Usage: python scraper/main.py [--cards scraper/cards.yaml] [--db data/cardoptimizer.db] [-v]
"""
from __future__ import annotations

import argparse
import logging
import re
import sys
from pathlib import Path

import yaml
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

# Allow running from project root or from scraper/
_SCRAPER_DIR = Path(__file__).parent
sys.path.insert(0, str(_SCRAPER_DIR))

from normalizer import load_aliases, normalize  # noqa: E402
from db import ensure_schema, upsert_earn_rate, DB_PATH  # noqa: E402

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Chase parser
# ---------------------------------------------------------------------------

_CHASE_MULTIPLIER_RE = re.compile(r"[Ee]arn\s+(\d+(?:\.\d+)?)\s*[xX%]")
_CHASE_1PPD_RE = re.compile(r"[Ee]arn\s+(\d+)\s+point")
_CHASE_CAT_RE = re.compile(r"\bon\s+(.+?)(?:[,.(]|$)", re.IGNORECASE)


def _parse_chase_sentence(text: str) -> tuple[float, str, str | None] | None:
    """Parse one Chase earn rate sentence. Returns (multiplier, raw_category, caveat) or None."""
    text = text.strip()
    if not text.lower().startswith("earn"):
        return None

    m = _CHASE_MULTIPLIER_RE.search(text)
    if m:
        multiplier = float(m.group(1))
    else:
        m2 = _CHASE_1PPD_RE.search(text)
        if m2:
            multiplier = float(m2.group(1))
        else:
            return None

    cat_m = _CHASE_CAT_RE.search(text)
    if not cat_m:
        return None
    raw_category = cat_m.group(1).strip()

    caveat_m = re.search(r",\s*(.+)$", text, re.DOTALL)
    caveat = caveat_m.group(1).strip() if caveat_m else None

    return multiplier, raw_category, caveat


def parse_chase(soup: BeautifulSoup) -> list[tuple[float, str, str | None]]:
    """Extract earn rates from a Chase card page."""
    results = []

    # Primary: find the EARN REWARDS rewards-benefit section
    for benefit_div in soup.select("div.rewards-benefit"):
        h3 = benefit_div.find("h3")
        if h3 and "EARN REWARDS" in h3.get_text(strip=True).upper():
            for p in benefit_div.select("div.wysiwyg p"):
                parsed = _parse_chase_sentence(p.get_text(separator=" ", strip=True))
                if parsed:
                    results.append(parsed)
            if results:
                return results

    # Fallback: "At A Glance" hero section (prose paragraph)
    for feature_div in soup.select("div.product-hero-feature"):
        h2 = feature_div.find("h2")
        if h2 and "AT A GLANCE" in h2.get_text(strip=True).upper():
            for p in feature_div.select("div.wysiwyg p"):
                text = p.get_text(separator=" ", strip=True)
                for sentence in re.split(r"\.\s+(?=[Ee]arn)", text):
                    parsed = _parse_chase_sentence(sentence)
                    if parsed:
                        results.append(parsed)

    return results


# ---------------------------------------------------------------------------
# Amex parser
# ---------------------------------------------------------------------------

_AMEX_HIDDEN_RE = re.compile(
    r"(\d+(?:\.\d+)?)[X%]\s+(?:POINTS|CASH BACK)\s+(.+)", re.IGNORECASE
)


def parse_amex(soup: BeautifulSoup) -> list[tuple[float, str, str | None]]:
    """Extract earn rates from an Amex card page."""
    results = []

    # Amex uses CSS modules — class names like _listItem_yfqh8_29 change on deploy.
    # Match any <li> whose class contains "_listItem_".
    for li in soup.find_all("li", class_=lambda c: c and any("_listItem_" in cls for cls in c)):
        hidden = li.find("div", class_=lambda c: c and any("visuallyHidden" in cls or "sc_visuallyHidden" in cls for cls in (c if isinstance(c, list) else [c])))
        if not hidden:
            continue
        text = hidden.get_text(strip=True)
        m = _AMEX_HIDDEN_RE.match(text)
        if not m:
            continue

        multiplier = float(m.group(1))
        raw_category = m.group(2).strip()

        caveat_el = li.find("span", class_=lambda c: c and any("textBody" in cls for cls in (c if isinstance(c, list) else [c])))
        caveat = caveat_el.get_text(strip=True) if caveat_el else None

        results.append((multiplier, raw_category, caveat))

    return results


# ---------------------------------------------------------------------------
# Category normalization
# ---------------------------------------------------------------------------

_LEADING_PREPOSITION_RE = re.compile(r"^(?:at|on|for|in)\s+", re.IGNORECASE)


def _normalize_category(raw: str) -> str | None:
    canonical = normalize(raw)
    if canonical is not None:
        return canonical
    stripped = _LEADING_PREPOSITION_RE.sub("", raw)
    return normalize(stripped)


# ---------------------------------------------------------------------------
# Core scraper
# ---------------------------------------------------------------------------

PARSERS = {
    "chase": parse_chase,
    "amex": parse_amex,
}

# Element to wait for before parsing — confirms JS has rendered earn rate content
WAIT_SELECTORS = {
    "chase": "div.product-hero-card-point",
    "amex": "li[class*='_listItem_']",
}


def fetch_html(page, url: str, wait_selector: str) -> str:
    """Load a URL with Playwright, wait for a key element, then return rendered HTML."""
    page.goto(url, wait_until="load", timeout=60_000)
    page.wait_for_selector(wait_selector, timeout=30_000)
    return page.content()


def scrape_card(card: dict, page, db_path: Path) -> int:
    """Scrape one card and upsert earn rates to DB. Returns number of rows written."""
    card_id = card["id"]
    url = card["url"]
    issuer = card["issuer"].lower()
    name = card.get("name", card_id)

    if card_id.startswith("REPLACE"):
        log.warning("Skipping '%s' — card id not configured in cards.yaml", name)
        return 0

    parser = PARSERS.get(issuer)
    if not parser:
        log.warning("No parser for issuer '%s' (%s) — skipping", issuer, name)
        return 0

    wait_selector = WAIT_SELECTORS.get(issuer, "body")
    log.info("Fetching %s ...", name)
    html = fetch_html(page, url, wait_selector)
    soup = BeautifulSoup(html, "html.parser")
    raw_rates = parser(soup)

    if not raw_rates:
        log.warning("No earn rates found for %s", name)
        return 0

    upserted = 0
    for multiplier, raw_category, caveat in raw_rates:
        canonical = _normalize_category(raw_category)
        if canonical is None:
            log.warning(
                "  [%s] Cannot normalize category '%s' (%.1fx) — skipping",
                name, raw_category, multiplier,
            )
            continue

        log.info("  %.1fx  %-20s  (raw: '%s')", multiplier, canonical, raw_category)
        upsert_earn_rate(card_id, canonical, multiplier, caveat, db_path)
        upserted += 1

    return upserted


def main() -> None:
    ap = argparse.ArgumentParser(description="Scrape credit card earn rates into SQLite")
    ap.add_argument(
        "--cards",
        default=_SCRAPER_DIR / "cards.yaml",
        type=Path,
        help="Path to cards config YAML (default: scraper/cards.yaml)",
    )
    ap.add_argument(
        "--db",
        default=DB_PATH,
        type=Path,
        help="Path to SQLite database (default: data/cardoptimizer.db)",
    )
    ap.add_argument("--verbose", "-v", action="store_true", help="Debug logging")
    args = ap.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s  %(message)s",
    )

    load_aliases()
    ensure_schema(args.db)

    config = yaml.safe_load(args.cards.read_text())
    cards = config.get("cards", [])

    total = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"],
        )
        ctx = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 900},
            locale="en-US",
        )
        # Hide headless/webdriver signals that trigger bot detection
        ctx.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        page = ctx.new_page()
        page.set_extra_http_headers({
            "Accept-Language": "en-US,en;q=0.9",
        })

        for card in cards:
            try:
                total += scrape_card(card, page, args.db)
            except Exception:
                log.exception("Unexpected error scraping %s", card.get("name", card.get("url")))

        browser.close()

    log.info("Done — %d earn rate rows upserted.", total)


if __name__ == "__main__":
    main()
