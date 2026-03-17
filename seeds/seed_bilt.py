#!/usr/bin/env python3
"""Seed Bilt Mastercard earn rates. Update CARD_ID once the upstream API is running."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from db import DB_PATH, ensure_schema, upsert_earn_rate

CARD_ID = "c077a47639c7b47d1895200c72588ee3"

RATES = [
    (CARD_ID, "dining",  3.0, False, "At restaurants"),
    (CARD_ID, "travel",  2.0, False, "On travel purchases"),
    (CARD_ID, "other",   1.0, False, None),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_PATH, type=Path)
    args = ap.parse_args()
    ensure_schema(args.db)
    for card_id, category, multiplier, is_rotating, caveats in RATES:
        upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, args.db)
        print(f"  {multiplier}x  {category:<20s}  rotating={is_rotating}")
    print(f"\nSeeded {len(RATES)} rows into {args.db}")


if __name__ == "__main__":
    main()
