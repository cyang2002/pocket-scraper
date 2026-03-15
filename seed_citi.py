#!/usr/bin/env python3
"""
Seed Citi Double Cash earn rates manually — Citi uses an Angular SPA so live scraping is
fragile (_ngcontent-* attribute selectors change on every Angular build deployment). The earn
rate structure is simple and fixed — a seed script is lower maintenance than a CSS parser.
Rates are hardcoded from published card terms. Run when Citi data needs refreshing.

Usage: python seed_citi.py [--db data/cardoptimizer.db]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from db import ensure_schema, upsert_earn_rate, DB_PATH  # noqa: E402

# TODO: replace with real ID from: curl -s "localhost:8080/api/cards?issuer=CITI"
CARD_ID = "FETCH_FROM_API"

RATES = [
    (CARD_ID, "other",  2.0, "1% when you buy + 1% as you pay on every purchase"),
    (CARD_ID, "travel", 5.0, "Hotels, car rentals, and attractions booked through Citi Travel portal"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH, type=Path)
    args = ap.parse_args()

    ensure_schema(args.db)
    for card_id, category, multiplier, caveats in RATES:
        upsert_earn_rate(card_id, category, multiplier, caveats, args.db)
        print(f"  {multiplier}x  {category:<20s}  ({card_id[:8]}...)")

    print(f"\nSeeded {len(RATES)} rows into {args.db}")


if __name__ == "__main__":
    main()
