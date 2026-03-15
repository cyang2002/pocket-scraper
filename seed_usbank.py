#!/usr/bin/env python3
"""Seed US Bank Cash+ Visa Signature earn rates manually.

Run directly to populate earn_rates while card_id is FETCH_FROM_API:
    python seed_usbank.py --db path/to/earn_rates.db

Earn rate structure (confirmed from html_dumps/usbank.html):
- 5% cash back: 2 cardholder-chosen categories per quarter (rotating),
  capped at first $2,000 combined purchases per quarter then 1%.
  Hardcoding dining (fast food) and home_improvement (home utilities)
  as representative distinct canonical categories.
- 2% cash back: 1 cardholder-chosen everyday category per quarter (rotating).
  Hardcoding gas (gas stations/EV charging).
- 1% cash back: all other eligible purchases.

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
    # 5% rotating categories (cardholder chooses 2 per quarter from ~12 options)
    (CARD_ID, "dining",           5.0, True,  "Fast food — one of two 5% categories chosen by cardholder each quarter; capped at first $2,000 combined purchases per quarter then 1%"),
    (CARD_ID, "home_improvement", 5.0, True,  "Home utilities — one of two 5% categories chosen by cardholder each quarter; capped at first $2,000 combined purchases per quarter then 1%"),
    # 2% everyday category (cardholder chooses 1 per quarter)
    (CARD_ID, "gas",              2.0, True,  "Gas stations/EV charging — 2% everyday category chosen by cardholder each quarter"),
    # 1% base rate
    (CARD_ID, "other",            1.0, False, None),
]


def main() -> None:
    ap = argparse.ArgumentParser(description="Seed US Bank Cash+ earn rates")
    ap.add_argument("--db", default=DB_PATH, type=Path)
    args = ap.parse_args()
    ensure_schema(args.db)
    for card_id, category, multiplier, is_rotating, caveats in RATES:
        upsert_earn_rate(card_id, category, multiplier, is_rotating, caveats, args.db)
        print(f"  {multiplier}x  {category:<20s}  rotating={is_rotating}")
    print(f"\nSeeded {len(RATES)} rows into {args.db}")


if __name__ == "__main__":
    main()
