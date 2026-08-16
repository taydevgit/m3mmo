"""
SQLite access for m3mmo.

Two separate database files, on purpose:
- m3mmory.db: data from natural-language commands. Schema not designed yet
  (that's a future piece) — this module just makes sure the file exists.
- d3v.db: token usage and other operational data that must survive even if
  m3mmory.db is wiped or reset during development. Keeping it in a fully
  separate file means nuking/rebuilding m3mmory.db can never touch it.

Uses the stdlib `sqlite3` module (synchronous, by choice). Every function
here opens a short-lived connection, does its work, and closes it — sqlite3
connections aren't safe to hold open and share across threads/callbacks by
default. Because these calls are synchronous, each one briefly blocks
bot.py's event loop while it runs; that's an accepted trade-off at this
bot's small, personal scale, but worth remembering if usage ever grows
enough that it becomes noticeable (aiosqlite would be the fix then).
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MEMORY_DB_PATH = BASE_DIR / "m3mmory.db"
DEV_DB_PATH = BASE_DIR / "d3v.db"


@contextmanager
def _connection(path: Path):
    """Open a connection, commit (or roll back) on exit, then always close
    it — sqlite3.Connection's own context manager only handles the
    transaction, not closing the connection, so this wraps both."""
    conn = sqlite3.connect(path)
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Create both database files and any missing tables. Safe to call on
    every startup — CREATE TABLE IF NOT EXISTS is a no-op once the table
    already exists."""
    with _connection(DEV_DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS token_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                model TEXT NOT NULL,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                total_tokens INTEGER NOT NULL
            )
            """
        )

    # m3mmory.db's schema isn't designed yet — just ensure the file exists
    # so the rest of the app can rely on it being there.
    with _connection(MEMORY_DB_PATH):
        pass


def record_token_usage(model: str, input_tokens: int, output_tokens: int) -> None:
    """Log one API call's token usage to d3v.db. Call this after every
    successful Anthropic API call that actually spends tokens."""
    total = input_tokens + output_tokens
    with _connection(DEV_DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO token_usage (timestamp, model, input_tokens, output_tokens, total_tokens)
            VALUES (?, ?, ?, ?, ?)
            """,
            (datetime.now(timezone.utc).isoformat(), model, input_tokens, output_tokens, total),
        )


def get_total_tokens_used() -> int:
    """All-time cumulative token total across every logged API call."""
    with _connection(DEV_DB_PATH) as conn:
        row = conn.execute("SELECT COALESCE(SUM(total_tokens), 0) FROM token_usage").fetchone()
    return row[0]


def reset_token_usage() -> None:
    """Wipe the token usage log, resetting the cumulative total back to 0.

    Not wired to a Discord command yet — this is here so it's ready for the
    owner-only server-side dev tools planned later. Calling this directly
    (e.g. from a one-off script) works today if you need to reset sooner.
    """
    with _connection(DEV_DB_PATH) as conn:
        conn.execute("DELETE FROM token_usage")
