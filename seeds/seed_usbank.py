#!/usr/bin/env python3
"""Seed US Bank Cash+ Visa Signature earn rates. Update CARD_ID once the upstream API is running."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from db import DB_PATH, ensure_schema, upsert_earn_rate

CARD_ID = "78726438553c1f6b63383f3bac6df57b"

RATES = [
    (CARD_ID, "dining",           5.0, True,  "One of two 5% categories chosen by cardholder each quarter; capped at $2,000 combined per quarter then 1%"),
    (CARD_ID, "home_improvement", 5.0, True,  "One of two 5% categories chosen by cardholder each quarter; capped at $2,000 combined per quarter then 1%"),
    (CARD_ID, "gas",              2.0, True,  "2% everyday category chosen by cardholder each quarter"),
    (CARD_ID, "other",            1.0, False, None),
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
