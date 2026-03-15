#!/usr/bin/env python3
"""Extract credit card earn rates via LLM and write to SQLite."""
from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))

from normalizer import load_aliases  # noqa: E402
from db import ensure_schema, DB_PATH  # noqa: E402
import llm_extractor  # noqa: E402

log = logging.getLogger(__name__)


async def _run(args: argparse.Namespace) -> None:
    load_aliases()
    ensure_schema(args.db)

    cards = yaml.safe_load(args.cards.read_text()).get("cards", [])

    async def _process(card: dict) -> int:
        try:
            return await llm_extractor.process_card(card, args.db)
        except Exception:
            log.exception("Unexpected error processing %s", card.get("name", card.get("url")))
            return 0

    results = await asyncio.gather(*(_process(card) for card in cards))
    total = sum(results)

    log.info("Done — %d earn rate rows upserted.", total)


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract credit card earn rates into SQLite")
    ap.add_argument("--cards", default=Path(__file__).parent / "cards.yaml", type=Path)
    ap.add_argument("--db", default=DB_PATH, type=Path)
    ap.add_argument("--verbose", "-v", action="store_true")
    args = ap.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s  %(message)s",
    )

    asyncio.run(_run(args))


if __name__ == "__main__":
    main()
