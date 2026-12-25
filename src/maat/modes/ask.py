"""Ask mode — plain-English answers grounded ONLY in live sources.

Every case name, court, date, and citation in the output comes from a live
CourtListener API response. Nothing is invented: if the APIs are unreachable,
the answer says so honestly instead of answering from nothing.
"""

from __future__ import annotations

from maat.connectors import cfr_regulations, midwest_statutes
from maat.connectors.courtlistener import search_cases
from maat.connectors.indiana_pests import indiana_pests_guidance
from maat.connectors.seeds import seed_context
from maat.connectors.supreme import supreme_law_answer

FOOTER = "Research aid only — not legal advice. Verify with a licensed attorney."

_ASK_LIMIT = 5
_SUPREME_SOURCES = ("all", "supreme")
_INDIANA_SOURCES = ("all", "indiana")
_CFR_SOURCES = ("all", "cfr")
_MIDWEST_SOURCES = ("all", "midwest")

_MIDWEST_STATES = {
    "ia": "Iowa", "mi": "Michigan", "mn": "Minnesota", "mo": "Missouri",
    "nd": "North Dakota", "ne": "Nebraska", "sd": "South Dakota",
}


def _case_label(case: dict) -> str:
    """One-line case description built purely from API-returned metadata."""
    name = case.get("caseName") or "Untitled case"
    court = case.get("court") or "court unknown"
    date = case.get("dateFiled") or "date unknown"
    citations = case.get("citation") or []
    cite_str = f" ({', '.join(citations)})" if citations else ""
    return f"{name}{cite_str} — {court}, filed {date}"


def _case_source_line(case: dict) -> str:
    """Numbered Sources entry with a verifiable link back to CourtListener."""
    url = case.get("absolute_url") or ""
    link = f"https://www.courtlistener.com{url}" if url else "URL not returned"
    status = case.get("status") or "status unknown"
    return f"{_case_label(case)} [{status}] — {link}"


def _cfr_digest(question: str, limit: int = 5) -> str:
    """Matching CFR sections from the local store, with short text excerpts."""
    try:
        rows = cfr_regulations.search(question, limit=limit)
    except Exception:
        return ""
    if not rows:
        return ""
    out = ["Federal regulations (CFR) — matching sections from the local store:"]
    for i, r in enumerate(rows, start=1):
        full = cfr_regulations.get(r["citation"]) or {}
        text = " ".join((full.get("text") or "").split())
        if len(text) > 400:
            text = text[:400].rstrip() + "…"
        out.append(f"{i}. {r['citation']} — {r.get('title') or ''}\n   {text}")
    return "\n\n".join(out)


def _midwest_digest(question: str, per_state: int = 2, max_total: int = 12) -> str:
    """Matching sections from the seven-state store, with short excerpts."""
    try:
        if midwest_statutes.counts() is None:
            return ""
        hits = []
        for code in _MIDWEST_STATES:
            for r in midwest_statutes.search(code, question, limit=per_state):
                hits.append((code, r))
            if len(hits) >= max_total:
                break
        if not hits:
            return ""
        out = ["State statutes (Midwest, CC0 dataset) — matching sections from the local store:"]
        for i, (code, r) in enumerate(hits[:max_total], start=1):
            full = midwest_statutes.get(code, r["citation"]) or {}
            text = " ".join((full.get("text") or "").split())
            if len(text) > 320:
                text = text[:320].rstrip() + "…"
            out.append(
                f"{i}. [{_MIDWEST_STATES[code]}] {r['citation']} — "
                f"{r.get('title') or ''}\n   {text}"
            )
        return "\n\n".join(out)
    except Exception:
        return ""


def ask_mode(question: str, sources: str = "all") -> str:
    """Answer a legal question in plain English from live sources.

    Structure: federal floor (supreme law tiers), short answer, key findings,
    seed sources, a numbered Sources section with inline citations, then the
    research-aid footer. Every citation is drawn from live API results or the
    bundled Constitution index; nothing is invented.
    """
    lines: list[str] = [f"Question: {question}", ""]

    use_courtlistener = sources in ("all", "courtlistener")
    use_supreme = sources in _SUPREME_SOURCES
    use_indiana = sources in _INDIANA_SOURCES
    use_cfr = sources in _CFR_SOURCES
    use_midwest = sources in _MIDWEST_SOURCES

    if sources == "indiana":
        # Offline-only answer: the bundled Indiana pest/habitability guide.
        # No live calls; never invents text, says so when nothing matches.
        guidance = indiana_pests_guidance(question)
        if guidance:
            return guidance + "\n\n" + FOOTER
        return (
            "Question: " + question + "\n\n"
            "No bundled Indiana pest/habitability section matched that "
            "question (index at references/indiana-pests-habitability.md).\n\n"
            + FOOTER
        )

    if sources == "cfr":
        # Offline-only answer: the local federal CFR store. No live calls.
        digest = _cfr_digest(question)
        if digest:
            return digest + "\n\n" + FOOTER
        return (
            "Question: " + question + "\n\n"
            "No CFR section matched that question in the local store "
            "(data/cfr-regulations.sqlite; built by "
            "scripts/build_cfr_regulations.py).\n\n" + FOOTER
        )

    if sources == "midwest":
        # Offline-only answer: the local seven-state store. No live calls.
        if midwest_statutes.counts() is None:
            return (
                "Question: " + question + "\n\n"
                "Cannot answer: the Midwest state-statute store is not built "
                "yet (data/midwest-statutes.sqlite). Run: "
                "python3 scripts/build_midwest_statutes.py\n\n" + FOOTER
            )
        digest = _midwest_digest(question)
        if digest:
            return digest + "\n\n" + FOOTER
        return (
            "Question: " + question + "\n\n"
            "No section matched that question in the seven-state store "
            "(IA MI MN MO ND NE SD).\n\n" + FOOTER
        )

    if use_supreme:
        try:
            lines += [supreme_law_answer(question, limit=_ASK_LIMIT), ""]
        except Exception as exc:
            # The supreme layer must never blank the rest of the answer.
            lines += [
                f"Federal floor (supreme law): unavailable "
                f"({type(exc).__name__}: {exc}) — case-law search below still runs.",
                "",
            ]

    if use_indiana and sources == "all":
        # 'all' also carries the offline Indiana pest/habitability layer.
        try:
            guidance = indiana_pests_guidance(question)
        except Exception as exc:
            guidance = ""
        if guidance:
            lines += [guidance, ""]

    if use_cfr and sources == "all":
        # 'all' also carries the offline federal CFR layer.
        try:
            digest = _cfr_digest(question)
        except Exception:
            digest = ""
        if digest:
            lines += [digest, ""]

    if use_midwest and sources == "all":
        # 'all' also carries the offline seven-state layer.
        try:
            digest = _midwest_digest(question)
        except Exception:
            digest = ""
        if digest:
            lines += [digest, ""]

    try:
        seed_text = seed_context(question, sources)
    except Exception as exc:  # seeds must never crash the answer
        seed_text = f"(seed sources unavailable: {exc})"

    cases: list[dict] = []
    fetch_error: Exception | None = None
    if use_courtlistener:
        try:
            cases = search_cases(question, limit=_ASK_LIMIT)
        except Exception as exc:
            fetch_error = exc

    if fetch_error is not None:
        lines += [
            "Short answer: I can't answer right now — the live case-law "
            "lookup (CourtListener API) could not be reached, and I won't "
            "answer legal questions from nothing.",
            "",
            f"Lookup error: {type(fetch_error).__name__}: {fetch_error}",
            "",
            "Seed sources:",
            seed_text,
            "",
            "Sources (live CourtListener): none — the lookup did not run "
            "this turn, so no case citations are claimed.",
            "",
            FOOTER,
        ]
        return "\n".join(lines)

    if not cases:
        lines += [
            "Short answer: no CourtListener cases were returned for this "
            "question and source selection, so there is nothing verified "
            "to answer from.",
            "",
            "Seed sources:",
            seed_text,
            "",
            "Sources (live CourtListener): none — the API returned no "
            "results this turn, so no case citations are claimed.",
            "",
            FOOTER,
        ]
        return "\n".join(lines)

    # --- Short answer + key findings, grounded in what the API returned ---
    courts = sorted({c.get("court") or "unknown court" for c in cases})
    dates = [c.get("dateFiled") or "" for c in cases if c.get("dateFiled")]
    newest = max(dates) if dates else "unknown date"
    top = cases[0]
    lines += [
        "Short answer (plain English, from live case law):",
        f"  CourtListener returned {len(cases)} opinion(s) matching this "
        f"question, from {', '.join(courts)}, newest filed {newest}. "
        f"CourtListener's top-ranked match is [1] {_case_label(top)}. "
        "Use this as a starting map of the case law — read the full "
        "opinions before relying on any of it.",
        "",
        "Key findings (each grounded in a live API result):",
    ]
    for i, case in enumerate(cases, start=1):
        lines.append(
            f"  [{i}] {_case_label(case)} "
            f"[{case.get('status') or 'status unknown'}]"
        )
    lines.append("")

    lines += ["Seed sources:", seed_text, ""]
    lines += ["Sources (every entry is a live CourtListener result):"]
    for i, case in enumerate(cases, start=1):
        lines.append(f"  [{i}] {_case_source_line(case)}")
    lines.append("")
    lines.append(FOOTER)
    return "\n".join(lines)
