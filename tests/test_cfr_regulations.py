"""Tests for the federal CFR store and connector.

The bulk store is data/cfr-regulations.sqlite (built by
scripts/build_cfr_regulations.py, gitignored). Tests needing it skip when
absent; the missing-store test always runs.
"""

import json

import pytest

from maat.connectors import cfr_regulations as cfr

MANIFEST = cfr.REPO / "data" / "cfr-manifest.json"
DB = cfr.REPO / "data" / "cfr-regulations.sqlite"


def _have_store():
    return DB.exists() and MANIFEST.exists()


def test_manifest_is_consistent_with_store():
    if not _have_store():
        pytest.skip("CFR store not built")
    manifest = json.loads(MANIFEST.read_text())
    counts = cfr.counts()
    assert counts is not None
    assert counts["total"] == manifest["total_sections"]
    assert len(counts["by_title_number"]) == len(manifest["titles"])
    for t_str, meta in manifest["titles"].items():
        assert counts["by_title_number"].get(int(t_str)) == meta["records"]


def test_get_returns_section_with_license():
    if not _have_store():
        pytest.skip("CFR store not built")
    sec = cfr.get("1 C.F.R. § 1.1")
    assert sec is not None
    assert sec["text"]
    lic = (sec["license"] or "").lower()
    assert "cc0" in lic or "public-domain" in lic or "government" in lic


def test_search_returns_rows():
    if not _have_store():
        pytest.skip("CFR store not built")
    rows = cfr.search("environmental quality", limit=5)
    assert rows, "expected CFR sections mentioning environmental quality"
    assert all(r["citation"] for r in rows)


def test_search_filters_by_title():
    if not _have_store():
        pytest.skip("CFR store not built")
    rows = cfr.search("safety", title="40", limit=5)
    assert rows, "expected 40 CFR (EPA) safety-related sections"


def test_missing_store_is_honest():
    assert cfr.counts(db_path=cfr.REPO / "data" / "nope.sqlite") is None
    assert cfr.get("1 C.F.R. § 1.1", db_path=cfr.REPO / "data" / "nope.sqlite") is None
    assert cfr.search("environment", db_path=cfr.REPO / "data" / "nope.sqlite") == []
