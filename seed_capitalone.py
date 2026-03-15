#!/usr/bin/env python3
"""
Seed Capital One Venture X earn rates manually — Capital One uses Angular SSR so live scraping
is fragile (Angular-scoped _ngcontent-* attributes change on every deploy). Rates are hardcoded
from published card terms. Run when Capital One data needs refreshing.

Usage: python seed_capitalone.py [--db data/cardoptimizer.db]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from db import ensure_schema, upsert_earn_rate, DB_PATH  # noqa: E402

# TODO: replace with real ID from: curl -s "localhost:8080/api/cards?issuer=CAPITAL_ONE"
CARD_ID = "FETCH_FROM_API"

RATES = [
    # NOTE: 5x on flights also maps to 'travel' but UNIQUE(card_id, category) allows one row.
    # Storing 10x (hotels/rental cars) as the headline travel rate; 5x flights omitted.
    (CARD_ID, "travel", 10.0, "Hotels & rental cars booked through Capital One Travel"),
    (CARD_ID, "other",   2.0, None),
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
