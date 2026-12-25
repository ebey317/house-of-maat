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
import re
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


def _tokenize(query: str) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9]+", query.lower()) if t]


def _score_row(citation, title, text, terms) -> float:
    t = (title or "").lower()
    c = (citation or "").lower()
    full = (text or "").lower()
    phrase = " ".join(terms)
    score = 0.0
    if phrase and phrase in t:
        score += 100
    if phrase and phrase in c:
        score += 80
    score += 30 * sum(1 for w in terms if w in t)
    score += 15 * sum(1 for w in terms if w in c)
    score += 4 * sum(1 for w in terms if w in full)
    if terms and all(w in (t + " " + c) for w in terms):
        score += 50
    return score


def search_ranked(question: str, limit: int = 12, per_term: int = 25,
                 db_path: Path | None = None) -> list[dict]:
    """Candidate sections per term, scored and globally ranked by relevance.

    Mirrors the Midwest ranking: per-term pools, a minimum-terms filter
    (2+ terms or the phrase for multi-word queries), then phrase >
    title/citation > text scoring, de-duplicated and capped at `limit`.
    """
    db = _connect(db_path)
    if db is None:
        return []
    try:
        terms = _tokenize(question)
        if not terms:
            return []
        collected: dict[str, tuple] = {}
        for w in terms:
            for rid, citation, title, text, license in db.execute(
                "SELECT id, citation, title, text, license FROM sections "
                "WHERE (citation LIKE ? OR title LIKE ?) LIMIT ?",
                [f"%{w}%", f"%{w}%", per_term],
            ).fetchall():
                collected.setdefault(rid, (rid, citation, title, text, license))
            for rid, citation, title, text, license in db.execute(
                "SELECT id, citation, title, text, license FROM sections "
                "WHERE text LIKE ? LIMIT ?",
                [f"%{w}%", per_term],
            ).fetchall():
                collected.setdefault(rid, (rid, citation, title, text, license))
        min_terms = 2 if len(terms) >= 2 else 1
        scored = []
        for rid, citation, title, text, license in collected.values():
            blob = ((title or "") + " " + (citation or "") + " " + (text or "")).lower()
            if sum(1 for w in terms if w in blob) < min_terms:
                continue
            scored.append((
                _score_row(citation, title, text, terms),
                rid, citation, title, text, license,
            ))
        scored.sort(key=lambda x: (-x[0], x[2]))
        return [
            {
                "id": rid, "citation": citation, "title": title,
                "score": round(sc, 1), "text": text, "license": license,
            }
            for sc, rid, citation, title, text, license in scored[:limit]
        ]
    finally:
        db.close()


def missing_store_message() -> str:
    return (
        "CFR store not built. Run: python3 scripts/build_cfr_regulations.py "
        "(downloads the CC0 docketx/us-regulations title files and builds "
        "data/cfr-regulations.sqlite)."
    )
