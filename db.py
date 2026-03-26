"""SQLite read/write layer for earn rates."""
from __future__ import annotations
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).parent / "data" / "cardoptimizer.db"

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS earn_rates (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id       TEXT    NOT NULL,
    category      TEXT    NOT NULL,
    multiplier    REAL    NOT NULL,
    is_rotating   INTEGER NOT NULL DEFAULT 0,
    caveats       TEXT,
    last_verified TEXT
);
CREATE INDEX IF NOT EXISTS idx_earn_rates_card_id ON earn_rates(card_id);
"""


def get_conn(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.row_factory = sqlite3.Row
    return conn


def _has_unique_constraint(conn: sqlite3.Connection) -> bool:
    """Returns True if the old UNIQUE(card_id, category) constraint still exists."""
    row = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type='index' AND name='sqlite_autoindex_earn_rates_1'"
    ).fetchone()
    return row[0] > 0


def ensure_schema(db_path: str | Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.executescript(_CREATE_TABLE_SQL)

        # V1 migration: add is_rotating column if missing
        try:
            conn.execute("ALTER TABLE earn_rates ADD COLUMN is_rotating INTEGER NOT NULL DEFAULT 0")
        except sqlite3.OperationalError:
            pass

        # V2 migration: drop UNIQUE(card_id, category) to allow multiple rates per category
        if _has_unique_constraint(conn):
            conn.executescript("""
                CREATE TABLE earn_rates_new (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    card_id       TEXT    NOT NULL,
                    category      TEXT    NOT NULL,
                    multiplier    REAL    NOT NULL,
                    is_rotating   INTEGER NOT NULL DEFAULT 0,
                    caveats       TEXT,
                    last_verified TEXT
                );
                INSERT INTO earn_rates_new
                    SELECT id, card_id, category, multiplier, is_rotating, caveats, last_verified
                    FROM earn_rates;
                DROP TABLE earn_rates;
                ALTER TABLE earn_rates_new RENAME TO earn_rates;
                CREATE INDEX IF NOT EXISTS idx_earn_rates_card_id ON earn_rates(card_id);
            """)


def delete_card_rates(card_id: str, db_path: str | Path = DB_PATH) -> None:
    """Delete all earn rates for a card before re-inserting fresh scraped data."""
    with get_conn(db_path) as conn:
        conn.execute("DELETE FROM earn_rates WHERE card_id = ?", (card_id,))


def upsert_earn_rate(
    card_id: str,
    category: str,
    multiplier: float,
    is_rotating: bool,
    caveats: str | None,
    db_path: str | Path = DB_PATH,
) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO earn_rates (card_id, category, multiplier, is_rotating, caveats, last_verified)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (card_id, category, multiplier, int(is_rotating), caveats, now),
        )
