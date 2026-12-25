"""Tests for the Midwest statute store and connector.

The big store is data/midwest-statutes.sqlite (built by
scripts/build_midwest_statutes.py, gitignored). Tests that need it skip when
absent; the missing-store and temp-DB tests always run.
"""

import json

import pytest

from maat.connectors import midwest_statutes as mw

MANIFEST = mw.REPO / "data" / "midwest-manifest.json"
DB = mw.REPO / "data" / "midwest-statutes.sqlite"


def _have_store():
    return DB.exists() and MANIFEST.exists()


def test_manifest_is_consistent_with_store():
    if not _have_store():
        pytest.skip("midwest store not built")
    manifest = json.loads(MANIFEST.read_text())
    counts = mw.counts()
    assert counts is not None
    assert counts["total"] == manifest["total_sections"]
    for code, meta in manifest["states"].items():
        assert counts["by_state"].get(code) == meta["sections"]


def test_get_returns_section_with_license():
    if not _have_store():
        pytest.skip("midwest store not built")
    # Iowa Code 1.1 ("State boundaries.") is the first row in the dataset.
    sec = mw.get("ia", "Iowa Code § 1.1")
    assert sec is not None
    assert sec["text"]
    assert "public-domain" in sec["license"] or sec["license"] == "CC0-1.0"


def test_search_by_title_returns_rows():
    if not _have_store():
        pytest.skip("midwest store not built")
    rows = mw.search("mi", "governor", limit=5)
    assert rows, "expected governor-related Michigan sections"
    assert all("governor" in (r["title"] or "").lower() or "governor" in (r["citation"] or "").lower() for r in rows)


def test_missing_store_is_honest():
    assert mw.counts(db_path=mw.REPO / "data" / "does-not-exist.sqlite") is None
    assert mw.get("ia", "Iowa Code § 1.1", db_path=mw.REPO / "data" / "does-not-exist.sqlite") is None
    assert mw.search("ia", "boundaries", db_path=mw.REPO / "data" / "does-not-exist.sqlite") == []
