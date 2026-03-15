"""Tests for seed_bilt.py — fails RED until seed_bilt.py exists."""
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import seed_bilt  # ImportError RED until plan 03 ships  # noqa: E402

from db import ensure_schema


def _run_seed(db_path: Path) -> list[tuple]:
    ensure_schema(db_path)
    original_argv = sys.argv
    sys.argv = ["seed_bilt.py", "--db", str(db_path)]
    try:
        seed_bilt.main()
    finally:
        sys.argv = original_argv
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        "SELECT card_id, category, multiplier, is_rotating FROM earn_rates"
    ).fetchall()
    conn.close()
    return rows


def test_seed_bilt_writes_rows():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    assert len(rows) == 3, f"Expected exactly 3 earn rate rows (dining, travel, other), got {len(rows)}"


def test_seed_bilt_correct_multipliers():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    by_cat = {r[1]: r[2] for r in rows}
    assert by_cat.get("dining") == 3.0, f"dining should be 3.0x, got {by_cat.get('dining')}"
    assert by_cat.get("travel") == 2.0, f"travel should be 2.0x, got {by_cat.get('travel')}"
    assert by_cat.get("other") == 1.0, f"other should be 1.0x, got {by_cat.get('other')}"


def test_seed_bilt_no_rotating_rows():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    rotating = [r for r in rows if r[3] == 1]
    assert len(rotating) == 0, f"Bilt has no rotating categories, found: {rotating}"


def test_seed_bilt_no_duplicate_categories():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    categories = [r[1] for r in rows]
    assert len(categories) == len(set(categories)), (
        f"Duplicate categories found: {categories}"
    )
