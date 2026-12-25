"""Indiana pests/habitability offline reference connector.

Serves references/indiana-pests-habitability.md by keyword. Bundled text is
the only offline layer for state pest questions; live code enforcement and
court filings remain the user's next step (the tool points, it doesn't file).
"""

from __future__ import annotations

import re
from pathlib import Path

REFERENCE_PATH = (
    Path(__file__).resolve().parents[3] / "references" / "indiana-pests-habitability.md"
)

_BODY_CHAR_LIMIT = 900


def _parse_reference(text: str) -> list[dict]:
    """Parse the guide into {title, keywords, text} sections.

    Sections start with '## '; a 'Keywords:' line (which may wrap across
    lines) carries the trigger words; the body runs to the next heading or
    end of file.
    """
    sections: list[dict] = []
    current: dict | None = None
    in_keywords = False
    for line in text.splitlines():
        if line.startswith("## "):
            if current is not None and current["keywords"]:
                sections.append(current)
            current = {"title": line[3:].strip(), "keywords": [], "body": []}
            in_keywords = False
        elif current is not None and line.lower().startswith("keywords:"):
            raw = line.split(":", 1)[1]
            current["keywords"] = [k.strip() for k in raw.split(",") if k.strip()]
            in_keywords = True
        elif current is not None and in_keywords and line.strip():
            current["keywords"].extend(k.strip() for k in line.split(",") if k.strip())
        elif current is not None and in_keywords and not line.strip():
            in_keywords = False
        elif current is not None:
            current["body"].append(line)
    if current is not None:
        if current["keywords"]:  # skip the bibliography: no clause, no keywords
            sections.append(current)
        current = None
    for s in sections:
        s["text"] = re.sub(r"\s+", " ", "\n".join(s.pop("body"))).strip()
    return sections


def _sections() -> list[dict]:
    if not REFERENCE_PATH.is_file():
        return []
    return _parse_reference(REFERENCE_PATH.read_text())


def indiana_pests_hits(question: str) -> list[dict]:
    """Matching guide sections for a question; empty list if none or missing."""
    q = question.lower()
    hits = []
    for section in _sections():
        if any(kw in q for kw in section["keywords"]):
            hits.append(section)
    return hits


def indiana_pests_guidance(question: str) -> str:
    """Offline guidance for pest/habitability questions; '' if no match.

    Never invented: every word comes from the bundled reference file.
    """
    hits = indiana_pests_hits(question)
    if not hits:
        return ""
    lines: list[str] = ["Indiana pests / habitability (offline reference):"]
    for i, section in enumerate(hits, start=1):
        lines.append(f"  [{i}] {section['title']}")
        body = section["text"]
        if len(body) > _BODY_CHAR_LIMIT:
            body = body[: _BODY_CHAR_LIMIT - 3].rstrip() + "..."
        lines.append(f"      {body}")
    lines.append(
        "      Next step: written notice to the landlord, then a health/code "
        "enforcement inspection or a small claims filing. These are your "
        "actions, not something this tool files."
    )
    lines.append(
        "      General legal information, not legal advice. Verify with a "
        "licensed attorney or legal aid."
    )
    return "\n".join(lines)
