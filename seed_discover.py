#!/usr/bin/env python3
"""
Seed Discover earn rates manually — Discover blocks headless browsers so live scraping isn't viable.
Rates are hardcoded from published card terms. Run when Discover data needs refreshing.

Usage: python seed_discover.py [--db data/cardoptimizer.db]

Seed rationale — Discover it Cash Back:
  The Discover it Cash Back card has a 5% rotating quarterly category bonus
  (groceries, restaurants, gas, etc.) that changes every quarter. The 12-category
  vocabulary has no "rotating" concept, and storing both 5% and 1% under `other`
  would result in only one row due to the UNIQUE(card_id, category) constraint —
  the last write would win silently.
  Decision: store only the stable 1% base rate. The caveat string documents the 5%
  opportunity. Future enhancement could add quarterly category rows when activated.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from db import ensure_schema, upsert_earn_rate, DB_PATH  # noqa: E402

# TODO: replace with real 32-char hex from: curl localhost:8080/api/cards?issuer=DISCOVER
CARD_ID = "FETCH_FROM_API"

RATES = [
    # NOTE: Discover it Cash Back has 5% on rotating quarterly categories
    # (groceries, restaurants, gas, etc.) but these change every quarter and
    # cannot be accurately represented with a static canonical category.
    # Storing only the stable 1% base rate. The 5% rate requires quarterly
    # manual updates — out of scope for v1.
    (CARD_ID, "other", 1.0, "All other purchases; 5% on rotating quarterly categories when activated — see Discover's quarterly calendar"),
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
