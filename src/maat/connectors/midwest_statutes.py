"""Query the Midwest state-statutes store (legislative branch, state codes).

Reads data/midwest-statutes.sqlite (built by scripts/build_midwest_statutes.py
from the CC0 docketx/us-statutes-full dataset). If the store is absent, says so
plainly rather than returning nothing.

Public functions:
  counts()            -> per-state section counts + total, or None
  get(state, citation) -> one section, or None
  search(state, q, limit) -> sections matching citation/title, then text
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DB = REPO / "data" / "midwest-statutes.sqlite"


def _connect(db_path: Path | None = None):
    p = db_path or DB
    if not p.exists():
        return None
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True)


def counts(db_path: Path | None = None) -> dict | None:
    db = _connect(db_path)
    if db is None:
        return None
    try:
        rows = db.execute(
            "SELECT jurisdiction, COUNT(*) FROM sections GROUP BY jurisdiction ORDER BY jurisdiction"
        ).fetchall()
        total = db.execute("SELECT COUNT(*) FROM sections").fetchone()[0]
        return {"total": total, "by_state": {r[0]: r[1] for r in rows}}
    finally:
        db.close()


def get(state: str, citation: str, db_path: Path | None = None) -> dict | None:
    db = _connect(db_path)
    if db is None:
        return None
    try:
        row = db.execute(
            "SELECT id,citation,title,text,source,license FROM sections "
            "WHERE jurisdiction=? AND (citation=? OR id=?) LIMIT 1",
            (state, citation, citation),
        ).fetchone()
        if row is None:  # fall back to a LIKE on citation
            row = db.execute(
                "SELECT id,citation,title,text,source,license FROM sections "
                "WHERE jurisdiction=? AND citation LIKE ? LIMIT 1",
                (state, f"%{citation}%"),
            ).fetchone()
        if row is None:
            return None
        return {
            "id": row[0], "citation": row[1], "title": row[2],
            "text": row[3], "source": row[4], "license": row[5],
        }
    finally:
        db.close()


def search(state: str, query: str, limit: int = 10, db_path: Path | None = None) -> list[dict]:
    db = _connect(db_path)
    if db is None:
        return []
    try:
        q = f"%{query}%"
        rows = db.execute(
            "SELECT id,citation,title,source,license FROM sections "
            "WHERE jurisdiction=? AND (citation LIKE ? OR title LIKE ?) "
            "ORDER BY citation LIMIT ?",
            (state, q, q, limit),
        ).fetchall()
        if rows:
            return [
                {"id": r[0], "citation": r[1], "title": r[2], "source": r[3], "license": r[4]}
                for r in rows
            ]
        # bounded full-text fallback (slower; capped by limit)
        rows = db.execute(
            "SELECT id,citation,title,source,license FROM sections "
            "WHERE jurisdiction=? AND text LIKE ? LIMIT ?",
            (state, q, limit),
        ).fetchall()
        return [
            {"id": r[0], "citation": r[1], "title": r[2], "source": r[3], "license": r[4]}
            for r in rows
        ]
    finally:
        db.close()


def missing_store_message() -> str:
    return (
        "Midwest statute store not built. Run: python3 scripts/build_midwest_statutes.py "
        "(downloads the CC0 docketx/us-statutes-full parquets and builds data/midwest-statutes.sqlite)."
    )
