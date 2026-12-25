"""Query the federal CFR (executive branch) store.

Reads data/cfr-regulations.sqlite (built by scripts/build_cfr_regulations.py
from the CC0 docketx/us-regulations dataset; the CFR is a U.S. Government work
in the public domain, 17 U.S.C. 105). If the store is absent, says so plainly.

Public functions:
  counts()                -> total + per-title counts, or None
  get(citation)           -> one section, or None
  search(query, title, limit) -> sections matching citation/title, then text
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DB = REPO / "data" / "cfr-regulations.sqlite"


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
        total = db.execute("SELECT COUNT(*) FROM sections").fetchone()[0]
        by_title = {
            int(k): v
            for k, v in db.execute(
                "SELECT title_number, COUNT(*) FROM sections "
                "GROUP BY title_number ORDER BY title_number"
            ).fetchall()
        }
        return {"total": total, "by_title_number": by_title}
    finally:
        db.close()


def get(citation: str, db_path: Path | None = None) -> dict | None:
    db = _connect(db_path)
    if db is None:
        return None
    try:
        row = db.execute(
            "SELECT id,citation,title,text,source,license FROM sections "
            "WHERE citation=? LIMIT 1",
            (citation,),
        ).fetchone()
        if row is None:
            row = db.execute(
                "SELECT id,citation,title,text,source,license FROM sections "
                "WHERE citation LIKE ? LIMIT 1",
                (f"%{citation}%",),
            ).fetchone()
        if row is None:
            return None
        return {
            "id": row[0], "citation": row[1], "title": row[2],
            "text": row[3], "source": row[4], "license": row[5],
        }
    finally:
        db.close()


def search(query: str, limit: int = 10, title: str | None = None,
           db_path: Path | None = None) -> list[dict]:
    db = _connect(db_path)
    if db is None:
        return []
    try:
        q = f"%{query}%"
        sql = ("SELECT id,citation,title,source,license FROM sections "
               "WHERE (citation LIKE ? OR title LIKE ?)")
        params: list = [q, q]
        if title:
            sql += " AND code = ?"
            params.append(title)
        sql += " ORDER BY citation LIMIT ?"
        params.append(limit)
        rows = db.execute(sql, params).fetchall()
        if rows:
            return [{"id": r[0], "citation": r[1], "title": r[2],
                     "source": r[3], "license": r[4]} for r in rows]
        rows = db.execute(
            "SELECT id,citation,title,source,license FROM sections "
            "WHERE text LIKE ? ORDER BY citation LIMIT ?",
            (q, limit),
        ).fetchall()
        return [{"id": r[0], "citation": r[1], "title": r[2],
                 "source": r[3], "license": r[4]} for r in rows]
    finally:
        db.close()


def missing_store_message() -> str:
    return (
        "CFR store not built. Run: python3 scripts/build_cfr_regulations.py "
        "(downloads the CC0 docketx/us-regulations title files and builds "
        "data/cfr-regulations.sqlite)."
    )
