"""Tests for the review gate: prepare -> PENDING_REVIEW -> approval -> FILED.

The Drive dependency is faked; nothing here touches the real API.
"""

import pytest

from maat.filing.review_gate import (
    APPROVED_MARKER,
    FILED_MANIFEST,
    REVIEW_MANIFEST,
    file_review,
)


class FakeDrive:
    def __init__(self):
        self.uploaded = []  # (name, parent_id)
        self.files = {}  # (parent_id, name) -> id

    def upload(self, local_path, parent_id, name=None):
        self.uploaded.append((name or local_path.name, parent_id))
        fid = "fake-id-" + (name or local_path.name)
        self.files[(parent_id, name or local_path.name)] = fid
        return fid

    def exists(self, parent_id, name):
        return (parent_id, name) in self.files


@pytest.fixture
def evidence(tmp_path):
    ev = tmp_path / "evidence"
    ev.mkdir()
    (ev / "facts.txt").write_text(
        "My landlord refused to treat bedbugs in my unit for two weeks.\n"
    )
    return ev


@pytest.fixture
def packet_dir(tmp_path):
    return tmp_path / "packet"


def test_pending_review_when_not_approved(evidence, packet_dir):
    drive = FakeDrive()
    result = file_review(
        "Test Matter",
        review_dir="rev-1",
        filed_dir="filed-1",
        drive=drive,
        evidence_path=evidence,
        packet_dir=packet_dir,
        approve=False,
    )
    assert result.status == "PENDING_REVIEW"
    assert result.approval_source is None
    assert (packet_dir / REVIEW_MANIFEST).exists()
    # manifest says pending
    body = (packet_dir / REVIEW_MANIFEST).read_text()
    assert "PENDING_REVIEW" in body
    # packet uploaded to review folder
    assert any(n == REVIEW_MANIFEST for n, _ in drive.uploaded)
    # nothing uploaded to filed folder
    assert all(parent != "filed-1" for _, parent in drive.uploaded)


def test_filed_when_approved_by_instruction(evidence, packet_dir):
    drive = FakeDrive()
    result = file_review(
        "Test Matter",
        review_dir="rev-1",
        filed_dir="filed-1",
        drive=drive,
        evidence_path=evidence,
        packet_dir=packet_dir,
        approve=True,
        approver="Lijah",
    )
    assert result.status == "FILED"
    assert result.approval_source == "assistant_instruction"
    assert (packet_dir / FILED_MANIFEST).exists()
    body = (packet_dir / FILED_MANIFEST).read_text()
    assert "FILED" in body and "Lijah" in body
    # manifest + packet files uploaded to filed folder
    parents = {p for _, p in drive.uploaded}
    assert "filed-1" in parents
    assert any(n == FILED_MANIFEST for n, _ in drive.uploaded)


def test_filed_when_human_marker_present(evidence, packet_dir):
    packet_dir.mkdir(parents=True, exist_ok=True)
    (packet_dir / APPROVED_MARKER).write_text("approved by reviewer")
    drive = FakeDrive()
    result = file_review(
        "Test Matter",
        review_dir="rev-1",
        filed_dir="filed-1",
        drive=drive,
        evidence_path=evidence,
        packet_dir=packet_dir,
        approve=False,
    )
    assert result.status == "FILED"
    assert result.approval_source == "human_marker"


def test_marker_does_not_auto_filed_without_packet(evidence, packet_dir):
    # Marker present but packet not yet built: still must prepare first,
    # then file (marker gates filing, not preparation).
    packet_dir.mkdir(parents=True, exist_ok=True)
    (packet_dir / APPROVED_MARKER).write_text("ok")
    drive = FakeDrive()
    result = file_review(
        "M",
        review_dir="rev",
        filed_dir="fil",
        drive=drive,
        evidence_path=evidence,
        packet_dir=packet_dir,
    )
    assert result.status == "FILED"
    assert result.approval_source == "human_marker"


def test_review_manifest_includes_checksums_and_evidence_count(evidence, packet_dir):
    drive = FakeDrive()
    result = file_review(
        "M",
        review_dir="rev",
        filed_dir="fil",
        drive=drive,
        evidence_path=evidence,
        packet_dir=packet_dir,
    )
    body = (packet_dir / REVIEW_MANIFEST).read_text()
    assert "sha256" in body
    assert "facts.txt" in body  # evidence filename surfaced
    assert "PENDING_REVIEW" in body


def test_never_files_without_approval_even_if_uploaded_to_review(evidence, packet_dir):
    drive = FakeDrive()
    file_review(
        "M",
        review_dir="rev",
        filed_dir="fil",
        drive=drive,
        evidence_path=evidence,
        packet_dir=packet_dir,
        approve=False,
    )
    filed_uploads = [n for n, p in drive.uploaded if p == "fil"]
    assert filed_uploads == []


def test_human_marker_in_drive_review_folder_approves(evidence, packet_dir):
    drive = FakeDrive()
    # First pass queues for review (no marker anywhere).
    r1 = file_review(
        "M", review_dir="rev", filed_dir="fil", drive=drive,
        evidence_path=evidence, packet_dir=packet_dir,
    )
    assert r1.status == "PENDING_REVIEW"
    # Human places the APPROVED marker in the review folder (Drive-side).
    drive.upload(packet_dir / APPROVED_MARKER, "rev", name=APPROVED_MARKER)
    r2 = file_review(
        "M", review_dir="rev", filed_dir="fil", drive=drive,
        evidence_path=evidence, packet_dir=packet_dir,
    )
    assert r2.status == "FILED"
    assert r2.approval_source == "human_marker_drive"
