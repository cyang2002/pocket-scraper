"""SQLite read/write layer. WAL mode enabled for concurrent access."""
from __future__ import annotations
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

# Default DB within this repo's data/ directory.
# Pass --db to point at an external database (e.g. the card-api project's SQLite file).
DB_PATH = Path(__file__).parent / "data" / "cardoptimizer.db"

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS earn_rates (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id       TEXT    NOT NULL,
    category      TEXT    NOT NULL,
    multiplier    REAL    NOT NULL,
    is_rotating   INTEGER NOT NULL DEFAULT 0,
    caveats       TEXT,
    last_verified TEXT,
    UNIQUE (card_id, category)
);
CREATE INDEX IF NOT EXISTS idx_earn_rates_card_id ON earn_rates(card_id);
"""

# Applied in order on every ensure_schema call; silently ignored if column already exists.
_MIGRATIONS = [
    "ALTER TABLE earn_rates ADD COLUMN is_rotating INTEGER NOT NULL DEFAULT 0",
]


def get_conn(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    """Open a WAL-mode SQLite connection. Caller owns the connection lifecycle."""
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.row_factory = sqlite3.Row
    return conn


def ensure_schema(db_path: str | Path = DB_PATH) -> None:
    """Create earn_rates table and apply migrations. Safe to call repeatedly."""
    with get_conn(db_path) as conn:
        conn.executescript(_CREATE_TABLE_SQL)
        for migration in _MIGRATIONS:
            try:
                conn.execute(migration)
            except sqlite3.OperationalError:
                pass  # column already exists


def upsert_earn_rate(
    card_id: str,
    category: str,
    multiplier: float,
    is_rotating: bool,
    caveats: str | None,
    db_path: str | Path = DB_PATH,
) -> None:
    """
    Insert or update a single earn rate record.
    Sets last_verified to current UTC timestamp on every call.
    On conflict (card_id, category), updates multiplier, is_rotating, caveats, last_verified.
    """
    now = datetime.now(timezone.utc).isoformat()
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO earn_rates (card_id, category, multiplier, is_rotating, caveats, last_verified)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT (card_id, category) DO UPDATE SET
                multiplier    = excluded.multiplier,
                is_rotating   = excluded.is_rotating,
                caveats       = excluded.caveats,
                last_verified = excluded.last_verified
            """,
            (card_id, category, multiplier, int(is_rotating), caveats, now),
        )
