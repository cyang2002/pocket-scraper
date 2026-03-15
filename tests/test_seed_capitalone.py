"""Integration test for seed_capitalone.py — runs script, verifies earn rates written to SQLite."""
import subprocess
import sys
from pathlib import Path
import pytest
from db import get_conn, ensure_schema

ROOT = Path(__file__).parent.parent


@pytest.fixture
def tmp_db(tmp_path):
    db_path = tmp_path / "test.db"
    ensure_schema(db_path)
    return db_path


def test_capitalone_rows_written(tmp_db):
    result = subprocess.run(
        [sys.executable, str(ROOT / "seed_capitalone.py"), "--db", str(tmp_db)],
        capture_output=True, text=True
    )
    assert result.returncode == 0, f"seed script failed: {result.stderr}"
    with get_conn(tmp_db) as conn:
        count = conn.execute("SELECT COUNT(*) FROM earn_rates").fetchone()[0]
    assert count >= 1, f"Expected at least 1 earn rate row, got {count}"


def test_capitalone_categories_are_canonical(tmp_db):
    result = subprocess.run(
        [sys.executable, str(ROOT / "seed_capitalone.py"), "--db", str(tmp_db)],
        capture_output=True, text=True
    )
    assert result.returncode == 0
    VALID_CATEGORIES = {
        "dining", "travel", "groceries", "gas", "streaming",
        "drugstore", "entertainment", "online_shopping", "transit",
        "home_improvement", "business", "other"
    }
    with get_conn(tmp_db) as conn:
        rows = conn.execute("SELECT category FROM earn_rates").fetchall()
    for row in rows:
        assert row["category"] in VALID_CATEGORIES, \
            f"Non-canonical category: {row['category']!r}"
