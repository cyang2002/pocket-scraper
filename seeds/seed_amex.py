#!/usr/bin/env python3
"""Seed American Express earn rates. Amex blocks headless browsers so rates are hardcoded."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from db import ensure_schema, upsert_earn_rate, DB_PATH  # noqa: E402

# ── Personal cards ────────────────────────────────────────────────────────────
PLATINUM              = "ec1872dfd8a65491a33bae2da4dd487f"
PLATINUM_SCHWAB       = "7eb93f5f9ab64e1c12b82ec8822c25ef"
PLATINUM_MORGAN_STANLEY = "ab55a96910ffc7f31fc1605c99430ec5"
GOLD                  = "cafe43d37256bec116dff4be6cced2cf"
GREEN                 = "ad9a96ed5f730a79d0171f1f8ca92d0c"
CASH_MAGNET           = "27ebb66ce240c9dcf6e1d13d63e319b4"
EVERYDAY              = "54fddf9e59dfad730320eb65a04b7ea5"
EVERYDAY_PREFERRED    = "84c122e1077e2929b1f563bd143ce82e"
BLUE_CASH_EVERYDAY    = "6980c320c341292b63273e4362601aa8"
BLUE_CASH_PREFERRED   = "04abf9273e03fbe626fe80a9ffd53523"
BLUE_CASH_PREFERRED_MS = "b628058009b9f1a24093028750e18112"
SCHWAB_INVESTOR       = "a3b091353bd1a45ad58f75e5287f1fd6"

# ── Delta SkyMiles ────────────────────────────────────────────────────────────
DELTA_BLUE            = "90436ebe63417596fbc6cb5b7e5a2e8c"
DELTA_GOLD            = "99d4ec3c5bcd51b70b83b4b792af3ef6"
DELTA_GOLD_BIZ        = "509a09cbd31edd8df85928d044ef7802"
DELTA_PLATINUM        = "bdf4ae17ff6808592f785fff3ae81a2a"
DELTA_PLATINUM_BIZ    = "1e9c3dae029612a7a40adf6144bf43d4"
DELTA_RESERVE         = "2a3949c2232cf6646a59531728264a5c"
DELTA_RESERVE_BIZ     = "a8032dfcc9bc6af82eb1a0a487e710b5"

# ── Hilton Honors ─────────────────────────────────────────────────────────────
HILTON_HONORS         = "0710239dc6fbd92077bce7118572e217"
HILTON_SURPASS        = "f6c6aa50b533b758df7be5151d805571"
HILTON_ASPIRE         = "59c1e4c423d078c91e9b7c51d72e893d"
HILTON_BIZ            = "434df114291a974c876d58cf79158376"

# ── Marriott Bonvoy ───────────────────────────────────────────────────────────
MARRIOTT_BRILLIANT    = "4d2115812f09d194440ef99b1a5210cd"
MARRIOTT_BEVY         = "653b14a655f4edc9bfc0332e9370e139"
MARRIOTT_BIZ          = "1129280627d633940e575deabdaa105f"

# ── Business cards ────────────────────────────────────────────────────────────
BIZ_GOLD              = "191f603ca5af9306d5db0fb208e9a646"
BIZ_GREEN             = "aff8fcfdc6a69cef4936e1e474820516"
BIZ_PLATINUM          = "656a6a4296d40de4c62cc3ec888e5018"
BLUE_BIZ_CASH         = "a37efd1da4e7f0d468c87d3b6f021250"
BLUE_BIZ_PLUS         = "a851f08b98f839a01a7e8fa367d8b8be"
AMAZON_BIZ            = "15cc2b7c31596c0112cfba30180ab739"
RAKUTEN               = "6ca9fd6caab5364f72928dd5ba04bb58"
LOWES_BIZ             = "9bf8d331ae97a8ddc47ef3d22dcaf213"

# (card_id, category, multiplier, caveats)
RATES = [
    # ── Platinum ──────────────────────────────────────────────────────────────
    (PLATINUM, "travel", 5.0, "On flights booked directly with airlines or on amextravel.com; on prepaid hotels on amextravel.com"),
    (PLATINUM, "other",  1.0, None),

    (PLATINUM_SCHWAB, "travel", 5.0, "On flights booked directly with airlines or on amextravel.com; on prepaid hotels on amextravel.com"),
    (PLATINUM_SCHWAB, "other",  1.0, None),

    (PLATINUM_MORGAN_STANLEY, "travel", 5.0, "On flights booked directly with airlines or on amextravel.com; on prepaid hotels on amextravel.com"),
    (PLATINUM_MORGAN_STANLEY, "other",  1.0, None),

    # ── Gold ──────────────────────────────────────────────────────────────────
    (GOLD, "dining",    4.0, "At restaurants worldwide, plus takeout and delivery in the US"),
    (GOLD, "groceries", 4.0, "At US supermarkets, up to $25,000 per calendar year then 1x"),
    (GOLD, "travel",    3.0, "On flights booked directly with airlines or on amextravel.com"),
    (GOLD, "other",     1.0, None),

    # ── Green ─────────────────────────────────────────────────────────────────
    (GREEN, "travel",  3.0, "On transit including rideshare, parking, tolls, flights, and hotels"),
    (GREEN, "dining",  3.0, "At restaurants worldwide"),
    (GREEN, "other",   1.0, None),

    # ── Cash Magnet ───────────────────────────────────────────────────────────
    (CASH_MAGNET, "other", 1.5, "Unlimited 1.5% cash back on all purchases"),

    # ── EveryDay ──────────────────────────────────────────────────────────────
    (EVERYDAY, "groceries", 2.0, "At US supermarkets, up to $6,000 per year then 1x"),
    (EVERYDAY, "other",     1.0, None),

    # ── EveryDay Preferred ────────────────────────────────────────────────────
    (EVERYDAY_PREFERRED, "groceries", 3.0, "At US supermarkets, up to $6,000 per year then 1x"),
    (EVERYDAY_PREFERRED, "gas",       2.0, "At US gas stations, up to $6,000 per year then 1x"),
    (EVERYDAY_PREFERRED, "other",     1.0, None),

    # ── Blue Cash Everyday ────────────────────────────────────────────────────
    (BLUE_CASH_EVERYDAY, "groceries",      3.0, "At US supermarkets, up to $6,000 per year then 1%"),
    (BLUE_CASH_EVERYDAY, "online_shopping",3.0, "On US online retail purchases, up to $6,000 per year then 1%"),
    (BLUE_CASH_EVERYDAY, "gas",            2.0, "At US gas stations, up to $6,000 per year then 1%"),
    (BLUE_CASH_EVERYDAY, "other",          1.0, None),

    # ── Blue Cash Preferred ───────────────────────────────────────────────────
    (BLUE_CASH_PREFERRED, "groceries", 6.0, "At US supermarkets, up to $6,000 per year then 1%"),
    (BLUE_CASH_PREFERRED, "streaming", 6.0, "On select US streaming subscriptions"),
    (BLUE_CASH_PREFERRED, "transit",   3.0, "On US transit including taxis, rideshare, parking, tolls, trains, buses"),
    (BLUE_CASH_PREFERRED, "gas",       3.0, "At US gas stations"),
    (BLUE_CASH_PREFERRED, "other",     1.0, None),

    (BLUE_CASH_PREFERRED_MS, "groceries", 6.0, "At US supermarkets, up to $6,000 per year then 1%"),
    (BLUE_CASH_PREFERRED_MS, "streaming", 6.0, "On select US streaming subscriptions"),
    (BLUE_CASH_PREFERRED_MS, "transit",   3.0, "On US transit including taxis, rideshare, parking, tolls, trains, buses"),
    (BLUE_CASH_PREFERRED_MS, "gas",       3.0, "At US gas stations"),
    (BLUE_CASH_PREFERRED_MS, "other",     1.0, None),

    # ── Schwab Investor ───────────────────────────────────────────────────────
    (SCHWAB_INVESTOR, "other", 1.5, "Unlimited 1.5% cash back deposited into eligible Schwab account"),

    # ── Delta SkyMiles Blue ───────────────────────────────────────────────────
    (DELTA_BLUE, "travel", 2.0, "On Delta purchases"),
    (DELTA_BLUE, "dining", 2.0, "At restaurants including takeout and delivery in the US"),
    (DELTA_BLUE, "other",  1.0, None),

    # ── Delta SkyMiles Gold ───────────────────────────────────────────────────
    (DELTA_GOLD, "travel",    2.0, "On Delta purchases"),
    (DELTA_GOLD, "dining",    2.0, "At restaurants worldwide"),
    (DELTA_GOLD, "groceries", 2.0, "At US supermarkets"),
    (DELTA_GOLD, "other",     1.0, None),

    # ── Delta SkyMiles Gold Business ─────────────────────────────────────────
    (DELTA_GOLD_BIZ, "travel", 2.0, "On Delta purchases and hotels"),
    (DELTA_GOLD_BIZ, "dining", 2.0, "At restaurants in the US and abroad"),
    (DELTA_GOLD_BIZ, "other",  1.0, None),

    # ── Delta SkyMiles Platinum ───────────────────────────────────────────────
    (DELTA_PLATINUM, "travel",    3.0, "On Delta purchases"),
    (DELTA_PLATINUM, "dining",    2.0, "At restaurants including takeout and delivery in the US"),
    (DELTA_PLATINUM, "groceries", 2.0, "At US supermarkets"),
    (DELTA_PLATINUM, "other",     1.0, None),

    # ── Delta SkyMiles Platinum Business ─────────────────────────────────────
    (DELTA_PLATINUM_BIZ, "travel", 3.0, "On Delta purchases and hotels"),
    (DELTA_PLATINUM_BIZ, "dining", 2.0, "At restaurants in the US and abroad"),
    (DELTA_PLATINUM_BIZ, "other",  1.0, None),

    # ── Delta SkyMiles Reserve ────────────────────────────────────────────────
    (DELTA_RESERVE, "travel", 3.0, "On Delta purchases"),
    (DELTA_RESERVE, "other",  1.0, None),

    # ── Delta SkyMiles Reserve Business ──────────────────────────────────────
    (DELTA_RESERVE_BIZ, "travel", 3.0, "On Delta purchases and hotels"),
    (DELTA_RESERVE_BIZ, "other",  1.0, None),

    # ── Hilton Honors ─────────────────────────────────────────────────────────
    (HILTON_HONORS, "travel",    7.0, "At hotels and resorts in the Hilton portfolio"),
    (HILTON_HONORS, "dining",    5.0, "At US restaurants"),
    (HILTON_HONORS, "groceries", 5.0, "At US supermarkets"),
    (HILTON_HONORS, "gas",       5.0, "At US gas stations"),
    (HILTON_HONORS, "other",     3.0, None),

    # ── Hilton Honors Surpass ─────────────────────────────────────────────────
    (HILTON_SURPASS, "travel",    12.0, "At hotels and resorts in the Hilton portfolio"),
    (HILTON_SURPASS, "dining",     6.0, "At US restaurants"),
    (HILTON_SURPASS, "groceries",  6.0, "At US supermarkets"),
    (HILTON_SURPASS, "gas",        6.0, "At US gas stations"),
    (HILTON_SURPASS, "other",      3.0, None),

    # ── Hilton Honors Aspire ──────────────────────────────────────────────────
    (HILTON_ASPIRE, "travel", 14.0, "At hotels and resorts in the Hilton portfolio"),
    (HILTON_ASPIRE, "dining",  7.0, "At restaurants worldwide"),
    (HILTON_ASPIRE, "other",   3.0, None),

    # ── Hilton Honors Business ────────────────────────────────────────────────
    (HILTON_BIZ, "travel", 12.0, "At hotels and resorts in the Hilton portfolio"),
    (HILTON_BIZ, "dining",  5.0, "At US restaurants, US gas stations, US shipping, US wireless providers, and US media"),
    (HILTON_BIZ, "gas",     5.0, "At US gas stations"),
    (HILTON_BIZ, "other",   3.0, None),

    # ── Marriott Bonvoy Brilliant ─────────────────────────────────────────────
    (MARRIOTT_BRILLIANT, "travel", 6.0, "At hotels participating in Marriott Bonvoy"),
    (MARRIOTT_BRILLIANT, "dining", 3.0, "At restaurants worldwide"),
    (MARRIOTT_BRILLIANT, "other",  2.0, None),

    # ── Marriott Bonvoy Bevy ──────────────────────────────────────────────────
    (MARRIOTT_BEVY, "travel",    6.0, "At hotels participating in Marriott Bonvoy"),
    (MARRIOTT_BEVY, "dining",    4.0, "At restaurants worldwide"),
    (MARRIOTT_BEVY, "groceries", 4.0, "At US supermarkets; combined dining + groceries cap $15,000/year then 2x"),
    (MARRIOTT_BEVY, "other",     2.0, None),

    # ── Marriott Bonvoy Business ──────────────────────────────────────────────
    (MARRIOTT_BIZ, "travel", 6.0, "At hotels participating in Marriott Bonvoy"),
    (MARRIOTT_BIZ, "dining", 4.0, "At restaurants worldwide"),
    (MARRIOTT_BIZ, "gas",    4.0, "At US gas stations"),
    (MARRIOTT_BIZ, "other",  2.0, None),

    # ── Business Gold ─────────────────────────────────────────────────────────
    (BIZ_GOLD, "dining",         4.0, "One of the top 2 spending categories each billing cycle (eligible: US restaurants, US gas, US advertising, US computers/software/cloud, US shipping, airfare); capped at $150,000/year combined then 1x"),
    (BIZ_GOLD, "gas",            4.0, "One of the top 2 spending categories each billing cycle; capped at $150,000/year combined then 1x"),
    (BIZ_GOLD, "online_shopping",4.0, "One of the top 2 spending categories each billing cycle; capped at $150,000/year combined then 1x"),
    (BIZ_GOLD, "other",          1.0, None),

    # ── Business Green ────────────────────────────────────────────────────────
    (BIZ_GREEN, "travel", 2.0, "On flights and prepaid hotels booked on amextravel.com"),
    (BIZ_GREEN, "other",  1.0, None),

    # ── Business Platinum ─────────────────────────────────────────────────────
    (BIZ_PLATINUM, "travel", 5.0, "On flights booked directly with airlines or on amextravel.com; on prepaid hotels on amextravel.com"),
    (BIZ_PLATINUM, "other",  1.0, None),

    # ── Blue Business Cash ────────────────────────────────────────────────────
    (BLUE_BIZ_CASH, "other", 2.0, "2% cash back on all eligible purchases, up to $50,000 per calendar year then 1%"),

    # ── Blue Business Plus ────────────────────────────────────────────────────
    (BLUE_BIZ_PLUS, "other", 2.0, "2x Membership Rewards on all purchases, up to $50,000 per calendar year then 1x"),

    # ── Amazon Business Prime ─────────────────────────────────────────────────
    (AMAZON_BIZ, "business", 5.0, "At Amazon Business, Amazon.com, and AWS with eligible Prime membership"),
    (AMAZON_BIZ, "dining",   2.0, "At US restaurants"),
    (AMAZON_BIZ, "other",    1.0, None),

    # ── Rakuten ───────────────────────────────────────────────────────────────
    (RAKUTEN, "other", 1.0, "Base earn rate; bonus cash back earned through Rakuten shopping portal"),

    # ── Lowe's Business ───────────────────────────────────────────────────────
    (LOWES_BIZ, "home_improvement", 2.0, "On eligible Lowe's purchases"),
    (LOWES_BIZ, "other",            1.0, None),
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
