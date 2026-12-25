"""Supreme-law connector: the federal floor under every state question.

A question about "Indiana landlord law" is really a stack:

    1. U.S. Constitution    (bundled at references/constitution-index.md — offline)
    2. Supreme Court rulings (CourtListener, court=scotus — live)
    3. Federal statutes      (GovInfo U.S. Code — live; DEMO_KEY until a key lands)
    4. State law             (handled by connectors/states/*)

This module runs the top three tiers and labels every hit with the layer it
came from. Bundled text is the only offline layer; live layers fail soft:
an unreachable API is reported in the output, never silently skipped or
answered around.
"""

from __future__ import annotations

import re
from pathlib import Path

from maat.connectors import courtlistener, govinfo

CONSTITUTION_PATH = (
    Path(__file__).resolve().parents[3] / "references" / "constitution-index.md"
)

_SCOTUS_COURT_ID = "scotus"
_DEFAULT_LIMIT = 5


def _parse_constitution_index(text: str) -> list[dict]:
    """Parse references/constitution-index.md into clause entries.

    Each entry: {title, keywords, text}. Sections begin with '## ', a
    'Keywords:' line carries the trigger words, and the remaining body is
    the public-domain constitutional text quoted for the answer.
    """
    clauses: list[dict] = []
    current: dict | None = None
    in_keywords = False
    for line in text.splitlines():
        if line.startswith("## "):
            if current is not None:
                clauses.append(current)
            current = {"title": line[3:].strip(), "keywords": [], "body": []}
            in_keywords = False
        elif current is not None and line.lower().startswith("keywords:"):
            raw = line.split(":", 1)[1]
            current["keywords"] = [k.strip() for k in raw.split(",") if k.strip()]
            in_keywords = True
        elif current is not None and in_keywords and line.strip():
            # A keyword list may wrap across lines; it ends at the first
            # blank line. Wrapped lines are keywords, never clause body.
            current["keywords"].extend(k.strip() for k in line.split(",") if k.strip())
        elif current is not None and in_keywords and not line.strip():
            in_keywords = False  # the terminating blank line is not body text
        elif current is not None:
            current["body"].append(line)
    if current is not None:
        clauses.append(current)
    for c in clauses:
        c["text"] = "\n".join(c.pop("body")).strip()
    return clauses


def constitutional_hits(question: str) -> list[dict]:
    """Match a question against the bundled Constitution (offline).

    Returns matching clauses as {title, text}; empty list if the index is
    missing or nothing matches. Never invents text — only quotes the file.
    """
    if not CONSTITUTION_PATH.is_file():
        return []
    q = question.lower()
    hits = []
    for clause in _parse_constitution_index(CONSTITUTION_PATH.read_text()):
        if any(kw in q for kw in clause["keywords"]):
            hits.append({"title": clause["title"], "text": clause["text"]})
    return hits


def scotus_hits(question: str, limit: int = _DEFAULT_LIMIT) -> list[dict]:
    """Supreme Court opinions matching the question, via live CourtListener."""
    return courtlistener.search_cases(
        question, jurisdiction=_SCOTUS_COURT_ID, limit=limit
    )


def uscode_hits(question: str, limit: int = _DEFAULT_LIMIT) -> list[dict]:
    """Federal statute sections matching the question, via live GovInfo."""
    return govinfo.search_uscode(question, limit=limit)


def supreme_law_answer(question: str, limit: int = _DEFAULT_LIMIT) -> str:
    """Run the federal waterfall and return a labeled, honest answer.

    Order: Constitution (offline) → SCOTUS (live) → U.S. Code (live).
    Each layer is attempted independently so one outage never blanks the
    others, and every layer's status is stated in the output — a failed
    layer says so instead of being skipped.
    """
    lines: list[str] = ["Federal floor (supreme law):"]

    # Tier 1 — bundled Constitution, always offline.
    clauses = constitutional_hits(question)
    if clauses:
        lines.append("  U.S. Constitution (bundled, offline):")
        for i, c in enumerate(clauses, start=1):
            lines.append(f"    [{i}] {c['title']}")
            excerpt = c["text"].replace("\n", " ").strip()
            excerpt = re.sub(r"\s+", " ", excerpt)
            if len(excerpt) > 400:
                excerpt = excerpt[:397].rstrip() + "..."
            lines.append(f"        {excerpt}")
    else:
        lines.append(
            "  U.S. Constitution: no bundled clause matched this question's "
            "keywords (index at references/constitution-index.md)."
        )
    lines.append("")

    # Tier 2 — live SCOTUS via CourtListener.
    try:
        cases = scotus_hits(question, limit=limit)
    except Exception as exc:
        lines.append(
            f"  Supreme Court opinions (CourtListener): could not be reached "
            f"({type(exc).__name__}: {exc}) — not skipping silently."
        )
        cases = []
    if cases:
        lines.append("  Supreme Court opinions (CourtListener, court=scotus):")
        for i, c in enumerate(cases, start=1):
            name = c.get("caseName") or "Untitled case"
            date = c.get("dateFiled") or "date unknown"
            url = c.get("absolute_url") or ""
            link = f"https://www.courtlistener.com{url}" if url else "URL not returned"
            lines.append(f"    [{i}] {name} — Supreme Court of the United States, filed {date}")
            lines.append(f"        {link}")
    lines.append("")

    # Tier 3 — live U.S. Code via GovInfo.
    try:
        sections = uscode_hits(question, limit=limit)
    except Exception as exc:
        lines.append(
            f"  U.S. Code (GovInfo): could not be reached "
            f"({type(exc).__name__}: {exc}) — not skipping silently."
        )
        sections = []
    if sections:
        lines.append("  U.S. Code (GovInfo):")
        for i, s in enumerate(sections, start=1):
            lines.append(f"    [{i}] {s.get('title', '')} — {s.get('heading', '')}")
            lines.append(f"        {s.get('url', '')}")
    lines.append("")

    lines.append(
        "State-law layer: not searched here — the tiers above are the floor "
        "under every state. Run a state source (e.g. Indiana) for the layer "
        "on top."
    )
    return "\n".join(lines)
