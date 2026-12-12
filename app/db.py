"""SQLite persistence layer for the Mini Ticket Tracker starter repo.

All SQL queries live in this file so `app/main.py` (FastAPI) and `ui/streamlit_app.py`
(Streamlit) stay clean and never write raw SQL directly.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _connect(db_path: Path) -> sqlite3.Connection:
    """Open a connection to the SQLite `.db` file (creates it if it does not exist yet)."""
    conn = sqlite3.connect(db_path)
    # Lets rows be read by column name and converted with dict().
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    """Create the `tickets` table if it does not exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'open',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_ticket(
    db_path: Path,
    title: str,
    description: str = "",
    priority: str = "medium",
) -> dict[str, Any]:
    """Insert a ticket using parameterized `?` SQL and return the created row."""
    created_at = datetime.now(timezone.utc).isoformat()
    with _connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO tickets (title, description, priority, status, created_at)
            VALUES (?, ?, ?, 'open', ?)
            """,
            (title.strip(), description.strip(), priority, created_at),
        )
        conn.commit()
        ticket_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row)


def list_tickets(db_path: Path) -> list[dict[str, Any]]:
    """Return all tickets ordered newest first."""
    with _connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


def get_ticket(db_path: Path, ticket_id: int) -> dict[str, Any] | None:
    """Return a single ticket by ID, or None if not found."""
    with _connect(db_path) as conn:
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row) if row is not None else None


def update_ticket(
    db_path: Path,
    ticket_id: int,
    status: str | None = None,
    priority: str | None = None,
) -> dict[str, Any] | None:
    """Update status and/or priority. Return None if the ticket does not exist."""
    ticket = get_ticket(db_path, ticket_id)
    if ticket is None:
        return None

    # A field that was not sent keeps its current value.
    with _connect(db_path) as conn:
        conn.execute(
            "UPDATE tickets SET status = ?, priority = ? WHERE id = ?",
            (status or ticket["status"], priority or ticket["priority"], ticket_id),
        )
    return get_ticket(db_path, ticket_id)
