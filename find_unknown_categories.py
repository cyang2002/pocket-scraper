#!/usr/bin/env python3
"""
Discovery script — find raw category strings in in-scope issuer HTML files
that the two-pass normalize logic in main.py would drop to None.

Usage:
    python3 find_unknown_categories.py

Output: unrecognized category strings grouped by issuer, plus a summary total.

In-scope issuers: capitalone, citi, discover, usbank
Out-of-scope (skipped): wellsfargo, barclays
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

# Must call load_aliases() before using normalize()
from normalizer import load_aliases, normalize, _normalize_key

# --- Constants ---------------------------------------------------------------

HTML_DIR = Path(__file__).parent / "html_dumps"

IN_SCOPE = {
    "capitalone": HTML_DIR / "capitalone.html",
    "citi":       HTML_DIR / "citi.html",
    "discover":   HTML_DIR / "discover.html",
    "usbank":     HTML_DIR / "usbank.html",
}

# Matches elements likely to contain earn rate information
# (mirrors analyze_html.py EARN_KEYWORDS to avoid marketing/legal false positives)
EARN_KEYWORDS = re.compile(
    r"\d+[x%]|\beach\b|earn|cash.?back|miles|points|reward",
    re.IGNORECASE,
)

# Replicates _LEADING_PREPOSITION_RE from main.py exactly
_LEADING_PREPOSITION_RE = re.compile(r"^(?:at|on|for|in)\s+", re.IGNORECASE)


# --- Core logic --------------------------------------------------------------

def _normalize_category(raw: str) -> str | None:
    """Two-pass lookup mirroring main.py._normalize_category exactly."""
    canonical = normalize(raw)
    if canonical is not None:
        return canonical
    return normalize(_LEADING_PREPOSITION_RE.sub("", raw))


def extract_category_candidates(html: str) -> list[str]:
    """
    Extract text from li/p/div/span/td elements that contain earn-rate keywords.
    Deduplicates per call; mirrors analyze_html.py extract_category_candidates().

    Max-length cap (200 chars) eliminates navigation/legal blocks that incidentally
    contain words like "rewards" or "cash back" — category labels are always short.
    """
    soup = BeautifulSoup(html, "html.parser")
    seen: set[str] = set()
    results: list[str] = []
    for el in soup.find_all(["li", "p", "div", "span", "td"], limit=2000):
        text = el.get_text(separator=" ", strip=True)
        if len(text) > 100:
            continue  # skip navigation/legal blocks; real category labels are short
        if EARN_KEYWORDS.search(text) and text not in seen:
            seen.add(text)
            results.append(text)
    return results


def find_unknowns(issuer: str, html_path: Path) -> list[tuple[str, str]]:
    """
    Return list of (raw_text, normalized_key) pairs that the two-pass lookup
    cannot resolve for the given issuer's HTML file.
    """
    html = html_path.read_text(encoding="utf-8", errors="replace")
    candidates = extract_category_candidates(html)

    seen_keys: set[str] = set()
    unknowns: list[tuple[str, str]] = []

    for raw in candidates:
        if _normalize_category(raw) is None:
            key = _normalize_key(raw)
            if key not in seen_keys:
                seen_keys.add(key)
                unknowns.append((raw, key))

    return unknowns


# --- Entry point -------------------------------------------------------------

def main() -> None:
    load_aliases()

    total_unrecognized = 0

    for issuer, html_path in IN_SCOPE.items():
        if not html_path.exists():
            print(f"=== {issuer} — FILE NOT FOUND: {html_path} ===\n")
            continue

        unknowns = find_unknowns(issuer, html_path)
        count = len(unknowns)
        total_unrecognized += count

        print(f"=== {issuer} ({count} unrecognized) ===")
        if unknowns:
            for raw, key in unknowns:
                # Truncate very long raw strings for readability
                display_raw = raw if len(raw) <= 80 else raw[:77] + "..."
                print(f'  raw: {display_raw!r:90s}  key: {key}')
        else:
            print("  (none)")
        print()

    print(f"Total unrecognized across all in-scope issuers: {total_unrecognized}")


if __name__ == "__main__":
    main()
