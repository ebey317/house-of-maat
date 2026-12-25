"""Review-gate filing: prepare -> human review -> submit.

Every filing lands in the Drive matter folder and passes through a human
review queue before anything is submitted.

Flow:
  1. Build the packet locally (draft + rule check + signature page +
     deadline calendar + warning sheet when fringe keywords appear).
  2. Upload the packet and a REVIEW_MANIFEST.md into 02_Review/ with
     status PENDING_REVIEW, checksums, and a checklist a human confirms.
  3. Gate: filing requires an explicit approval — the caller passes
     approve=True (the human said submit in chat), or a human places an
     APPROVED marker. Nothing files without one.
  4. On approval: upload the packet plus FILED_MANIFEST.md (with the
     approval record) to 03_Filed/.

The tool never signs and never files without an explicit human approval.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from maat.filing.packet import assemble_packet
from maat.translate import plain_english_to_legal

APPROVED_MARKER = "APPROVED"
REVIEW_MANIFEST = "REVIEW_MANIFEST.md"
FILED_MANIFEST = "FILED_MANIFEST.md"

_EVIDENCE_SUFFIXES = {".txt", ".md", ".text"}


class DriveLike(Protocol):
    def upload(self, local_path: Path, parent_id: str, name: str | None = None) -> str: ...
    def exists(self, parent_id: str, name: str) -> bool: ...


@dataclass
class ReviewResult:
    matter: str
    packet_dir: Path
    review_manifest: Path
    status: str  # PENDING_REVIEW | FILED
    approval_source: str | None = None
    filed_manifest: Path | None = None
    notes: list[str] = field(default_factory=list)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_evidence(evidence_path: Path) -> tuple[str, list[str]]:
    if not evidence_path.exists():
        return "", []
    files = sorted(
        p for p in evidence_path.iterdir()
        if p.is_file() and p.suffix.lower() in _EVIDENCE_SUFFIXES
    )
    text = "\n\n".join(p.read_text(encoding="utf-8", errors="replace") for p in files)
    return text.strip(), [p.name for p in files]


def prepare_packet(
    case_type: str,
    evidence_path: str | Path,
    packet_dir: str | Path,
    *,
    court_id: str | None = None,
    jurisdiction: str = "Indiana",
    filing_type: str | None = None,
) -> dict:
    """Build the filing packet into packet_dir. Returns prep metadata."""
    from maat.filing.warning import detect_fringe_theories

    out = Path(packet_dir)
    out.mkdir(parents=True, exist_ok=True)

    from maat.templates.loader import load_template

    template_text = Path(load_template(case_type)).read_text(encoding="utf-8", errors="replace")
    evidence_text, evidence_files = _read_evidence(Path(evidence_path))
    doc_type = "complaint" if "complaint" in case_type.lower() else "motion"
    translated = plain_english_to_legal(evidence_text, doc_type=doc_type)
    fringe = detect_fringe_theories(evidence_text)

    packet = assemble_packet(
        template_text=template_text,
        translated_evidence=translated,
        output_path=out,
        doc_type=doc_type,
        fringe_hits=fringe,
        citation_note="Citation check skipped in drive mode; verify every citation yourself before filing.",
    )
    return {
        "packet": packet,
        "evidence_files": evidence_files,
        "fringe": fringe,
        "doc_type": doc_type,
    }


def _review_manifest_body(matter: str, prep: dict, packet_dir: Path) -> str:
    files = sorted(p.name for p in packet_dir.iterdir() if p.is_file())
    checksums = "\n".join(
        f"- `{n}`  sha256 `{_sha256(packet_dir / n)[:16]}…`" for n in files
    )
    return f"""# Review required — {matter}

Status: **PENDING_REVIEW**
Prepared: {time.strftime('%Y-%m-%d %H:%M:%S')}

This packet is a draft. Nothing has been filed and nothing has been charged.
A human must review the documents below and place an `APPROVED` marker in
this folder (or tell the assistant to submit) before filing proceeds.

## Files under review

{chr(10).join('- `' + n + '`' for n in files)}

## Checksums (first 16 hex chars)

{checksums}

## What a reviewer must confirm

- [ ] Caption and court are correct for this matter
- [ ] Parties, case number, and jurisdiction are right
- [ ] Facts in the draft match the evidence (evidence files: {len(prep['evidence_files'])} — {', '.join(prep['evidence_files']) or 'none'})
- [ ] Fee shown: see the fee line in the packet — verify with the clerk before paying
- [ ] No fringe theories were missed (markers: {', '.join(prep['fringe']) or 'none'})
- [ ] Signature page is complete and signed by the filer

## Approval

To approve: place a file named `APPROVED` in this folder (any content) or
tell the assistant to submit. Anything else keeps this at PENDING_REVIEW.
"""


def file_review(
    matter: str,
    *,
    review_dir: str,
    filed_dir: str,
    drive: DriveLike,
    evidence_path: str | Path,
    packet_dir: str | Path,
    approve: bool = False,
    approver: str = "human",
    case_type: str = "motion-skeleton",
    court_id: str | None = None,
    jurisdiction: str = "Indiana",
    filing_type: str | None = None,
) -> ReviewResult:
    """Prepare the packet, enforce the gate, and file on explicit approval.

    Approval is never inferred: it comes from `approve=True` (the human
    instructed submission) or an `APPROVED` marker the human placed.
    """
    packet_dir = Path(packet_dir)
    packet_dir.mkdir(parents=True, exist_ok=True)

    prep = prepare_packet(
        case_type=case_type,
        evidence_path=evidence_path,
        packet_dir=packet_dir,
        court_id=court_id,
        jurisdiction=jurisdiction,
        filing_type=filing_type,
    )

    manifest_local = packet_dir / REVIEW_MANIFEST
    manifest_local.write_text(
        _review_manifest_body(matter, prep, packet_dir), encoding="utf-8"
    )

    # Upload the packet + manifest to the review queue so a human can open it.
    for f in sorted(packet_dir.iterdir()):
        if f.is_file() and f.name != APPROVED_MARKER:
            drive.upload(f, review_dir, name=f.name)

    approved = bool(approve)
    source = "assistant_instruction" if approve else None
    if not approved:
        # Human marker on disk, or the marker placed in the Drive review folder.
        if (packet_dir / APPROVED_MARKER).exists():
            approved = True
            source = "human_marker"
        elif hasattr(drive, "exists") and drive.exists(review_dir, APPROVED_MARKER):
            approved = True
            source = "human_marker_drive"

    if not approved:
        return ReviewResult(
            matter=matter,
            packet_dir=packet_dir,
            review_manifest=manifest_local,
            status="PENDING_REVIEW",
            approval_source=None,
            notes=[
                "Nothing filed. Review the packet in 02_Review, then place an "
                "APPROVED marker or instruct submission."
            ],
        )

    filed_manifest_local = packet_dir / FILED_MANIFEST
    filed_manifest_local.write_text(
        f"# Filed — {matter}\n\n"
        f"Status: FILED\n"
        f"Approved by: {approver}\n"
        f"Approved at: {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Source: {source}\n"
        f"Court: {court_id or 'unspecified'}\n"
        f"Packet: {packet_dir}\n",
        encoding="utf-8",
    )
    for f in sorted(packet_dir.iterdir()):
        if f.is_file() and f.name not in {APPROVED_MARKER, REVIEW_MANIFEST}:
            drive.upload(f, filed_dir, name=f.name)

    return ReviewResult(
        matter=matter,
        packet_dir=packet_dir,
        review_manifest=manifest_local,
        status="FILED",
        approval_source=source,
        filed_manifest=filed_manifest_local,
        notes=[
            "Packet copied to 03_Filed with the approval record. "
            "E-file handoff follows the portal flow (interactive-only portals "
            "are handed to the human with exact instructions; never faked)."
        ],
    )
