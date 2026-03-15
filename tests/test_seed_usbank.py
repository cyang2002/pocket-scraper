"""Tests for seed_usbank.py — fails RED until seed_usbank.py exists."""
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import seed_usbank  # ImportError RED until plan 02 ships  # noqa: E402

from db import ensure_schema


def _run_seed(db_path: Path) -> list[tuple]:
    ensure_schema(db_path)
    original_argv = sys.argv
    sys.argv = ["seed_usbank.py", "--db", str(db_path)]
    try:
        seed_usbank.main()
    finally:
        sys.argv = original_argv
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        "SELECT card_id, category, multiplier, is_rotating FROM earn_rates"
    ).fetchall()
    conn.close()
    return rows


def test_seed_usbank_writes_rows():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    assert len(rows) >= 3, f"Expected at least 3 earn rate rows, got {len(rows)}"


def test_seed_usbank_has_5pct_rotating_rows():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    five_pct_rows = [r for r in rows if r[2] == 5.0]
    assert len(five_pct_rows) >= 1, "Expected at least one 5% row"
    for row in five_pct_rows:
        assert row[3] == 1, f"5% row {row[1]} should have is_rotating=True"


def test_seed_usbank_has_base_rate():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    categories = [r[1] for r in rows]
    assert "other" in categories, "Expected 'other' base rate row"
    other_row = next(r for r in rows if r[1] == "other")
    assert other_row[2] == 1.0, f"Base rate should be 1.0x, got {other_row[2]}"


def test_seed_usbank_no_duplicate_categories():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=True) as f:
        db_path = Path(f.name)
    rows = _run_seed(db_path)
    categories = [r[1] for r in rows]
    assert len(categories) == len(set(categories)), (
        f"Duplicate categories found: {categories}"
    )
