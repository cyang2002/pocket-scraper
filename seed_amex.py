#!/usr/bin/env python3
"""
Seed Amex earn rates manually — Amex blocks headless browsers so live scraping isn't viable.
Rates are hardcoded from published card terms. Run when Amex data needs refreshing.

Usage: python seed_amex.py [--db data/cardoptimizer.db]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from db import ensure_schema, upsert_earn_rate, DB_PATH  # noqa: E402

AMEX_GOLD_ID = "cafe43d37256bec116dff4be6cced2cf"
BLUE_CASH_PREFERRED_ID = "04abf9273e03fbe626fe80a9ffd53523"

RATES = [
    # Amex Gold Card
    (AMEX_GOLD_ID, "dining",    4.0, "At restaurants worldwide, plus takeout and delivery in the US"),
    (AMEX_GOLD_ID, "groceries", 4.0, "At US supermarkets, up to $25,000 per calendar year then 1x"),
    (AMEX_GOLD_ID, "travel",    3.0, "On flights booked directly with airlines or on amextravel.com"),
    (AMEX_GOLD_ID, "other",     1.0, None),

    # Blue Cash Preferred
    (BLUE_CASH_PREFERRED_ID, "groceries", 6.0, "At US supermarkets, up to $6,000 per year then 1%"),
    (BLUE_CASH_PREFERRED_ID, "streaming", 6.0, "On select US streaming subscriptions"),
    (BLUE_CASH_PREFERRED_ID, "transit",   3.0, "On US transit including taxis, rideshare, parking, tolls, trains, buses"),
    (BLUE_CASH_PREFERRED_ID, "gas",       3.0, "At US gas stations"),
    (BLUE_CASH_PREFERRED_ID, "other",     1.0, None),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH, type=Path)
    args = ap.parse_args()

    ensure_schema(args.db)
    for card_id, category, multiplier, caveats in RATES:
        upsert_earn_rate(card_id, category, multiplier, False, caveats, args.db)
        print(f"  {multiplier}x  {category:<20s}  ({card_id[:8]}...)")

    print(f"\nSeeded {len(RATES)} rows into {args.db}")


if __name__ == "__main__":
    main()
