#!/usr/bin/env python3
"""Seed Bilt Mastercard earn rates manually.

Run directly to populate earn_rates while card_id is FETCH_FROM_API:
    python seed_bilt.py --db path/to/earn_rates.db

Earn rate structure (confirmed from CONTEXT.md locked decision):
- 3x points on dining
- 2x points on travel
- 1x points on all other purchases

No rotating categories — Bilt has fixed earn rates (is_rotating=False for all rows).

Note: card_id will be "FETCH_FROM_API" until the upstream API is running.
Re-seed with the real cardId once cards.yaml is updated.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from db import DB_PATH, ensure_schema, upsert_earn_rate

CARD_ID = "FETCH_FROM_API"  # Replace when upstream API runs

RATES = [
    (CARD_ID, "dining",  3.0, False, "At restaurants"),
    (CARD_ID, "travel",  2.0, False, "On travel purchases"),
    (CARD_ID, "other",   1.0, False, None),
]


def main() -> None:
    ap = argparse.ArgumentParser(description="Seed Bilt Mastercard earn rates")
    ap.add_argument("--db", default=DB_PATH, type=Path)
    args = ap.parse_args()
    ensure_schema(args.db)
    for card_id, category, multiplier, is_rotating, caveats in RATES:
        upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, args.db)
        print(f"  {multiplier}x  {category:<20s}  rotating={is_rotating}")
    print(f"\nSeeded {len(RATES)} rows into {args.db}")


if __name__ == "__main__":
    main()
