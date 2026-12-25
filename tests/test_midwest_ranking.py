"""Tests for ranked midwest search (relevance ordering)."""

import pytest

from maat.connectors import midwest_statutes as mw


def _have():
    return mw.counts() is not None


def test_search_ranked_sorted_and_relevant():
    if not _have():
        pytest.skip("midwest store not built")
    rows = mw.search_ranked("landlord", limit=10)
    assert rows, "expected ranked landlord hits"
    scores = [r["score"] for r in rows]
    assert scores == sorted(scores, reverse=True)
    top_blob = (rows[0]["title"] + " " + rows[0]["citation"] + " "
                + (rows[0]["text"] or "")).lower()
    assert "landlord" in top_blob


def test_search_ranked_limit_and_dedupes():
    if not _have():
        pytest.skip("midwest store not built")
    rows = mw.search_ranked("tenant", limit=5)
    assert len(rows) <= 5
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))


def test_search_ranked_empty_query():
    if not _have():
        pytest.skip("midwest store not built")
    assert mw.search_ranked("   ", limit=5) == []
