#!/usr/bin/env python3
"""Seed Wells Fargo earn rates. WF blocks all headless scrapers so rates are hardcoded."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from db import ensure_schema, upsert_earn_rate, DB_PATH  # noqa: E402

ACTIVE_CASH          = "df2960b75b50536daa6e05a33479b198"
AUTOGRAPH            = "ce08e0bddd774433cb77be87f5d6af76"
AUTOGRAPH_JOURNEY    = "d1fcd95962c94d1b56d691fda30acead"
CHOICE_PRIVILEGES    = "2745fd62ecf1bba1056f7933b1ab285e"
CHOICE_PRIVILEGES_SEL= "c68bed03d88b439b70c905e490757271"
EXPEDIA_ONE_KEY      = "546dccf995e97f42d656d069c95efacf"
EXPEDIA_ONE_KEY_PLUS = "dfdf46ff6cbfcea7b738c7092e00af78"
SIGNIFY_BIZ          = "429640c66f9a2e3bd077978aa5a1f0aa"

RATES = [
    # ── Active Cash ───────────────────────────────────────────────────────────
    (ACTIVE_CASH, "other", 2.0, "Unlimited 2% cash rewards on purchases"),

    # ── Autograph ─────────────────────────────────────────────────────────────
    (AUTOGRAPH, "travel",        3.0, "On hotels, car rentals, and flights"),
    (AUTOGRAPH, "dining",        3.0, "At restaurants including takeout and delivery"),
    (AUTOGRAPH, "transit",       3.0, "On transit and commuting"),
    (AUTOGRAPH, "gas",           3.0, "At gas stations and EV charging"),
    (AUTOGRAPH, "streaming",     3.0, "On popular streaming services"),
    (AUTOGRAPH, "entertainment", 3.0, "On phone plans"),
    (AUTOGRAPH, "other",         1.0, None),

    # ── Autograph Journey ─────────────────────────────────────────────────────
    (AUTOGRAPH_JOURNEY, "travel",    5.0, "On hotels"),
    (AUTOGRAPH_JOURNEY, "travel",    4.0, "On airlines"),
    (AUTOGRAPH_JOURNEY, "dining",    3.0, "At restaurants"),
    (AUTOGRAPH_JOURNEY, "other",     1.0, "Plus $50 annual statement credit on qualifying airline purchases"),

    # ── Choice Privileges ─────────────────────────────────────────────────────
    (CHOICE_PRIVILEGES, "travel",  5.0, "At participating Choice Hotels properties"),
    (CHOICE_PRIVILEGES, "gas",     3.0, "At gas stations"),
    (CHOICE_PRIVILEGES, "groceries",3.0,"At grocery stores"),
    (CHOICE_PRIVILEGES, "dining",  3.0, "At home improvement stores and phone plans"),
    (CHOICE_PRIVILEGES, "other",   1.0, None),

    # ── Choice Privileges Select ──────────────────────────────────────────────
    (CHOICE_PRIVILEGES_SEL, "travel",    10.0, "At participating Choice Hotels properties"),
    (CHOICE_PRIVILEGES_SEL, "gas",        5.0, "At gas stations"),
    (CHOICE_PRIVILEGES_SEL, "groceries",  5.0, "At grocery stores"),
    (CHOICE_PRIVILEGES_SEL, "dining",     5.0, "At home improvement stores and phone plans"),
    (CHOICE_PRIVILEGES_SEL, "other",      1.0, None),

    # ── Expedia One Key ───────────────────────────────────────────────────────
    (EXPEDIA_ONE_KEY, "travel",  3.0, "On Expedia, Hotels.com, and VRBO purchases"),
    (EXPEDIA_ONE_KEY, "dining",  2.0, "At restaurants"),
    (EXPEDIA_ONE_KEY, "other",   1.0, None),

    # ── Expedia One Key+ ──────────────────────────────────────────────────────
    (EXPEDIA_ONE_KEY_PLUS, "travel",  6.0, "On Expedia, Hotels.com, and VRBO purchases"),
    (EXPEDIA_ONE_KEY_PLUS, "dining",  4.0, "At restaurants"),
    (EXPEDIA_ONE_KEY_PLUS, "other",   1.5, "On all other purchases"),

    # ── Signify Business Cash ─────────────────────────────────────────────────
    (SIGNIFY_BIZ, "other", 2.0, "Unlimited 2% cash rewards on purchases; $500 annual cash rewards bonus when you spend $50,000"),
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
