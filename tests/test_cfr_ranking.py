"""Tests for ranked CFR search (relevance ordering)."""

import pytest

from maat.connectors import cfr_regulations as cfr


def _have():
    return cfr.counts() is not None


def test_search_ranked_sorted_and_relevant():
    if not _have():
        pytest.skip("CFR store not built")
    rows = cfr.search_ranked("safety", limit=10)
    assert rows, "expected ranked safety hits"
    scores = [r["score"] for r in rows]
    assert scores == sorted(scores, reverse=True)
    blob = (rows[0]["title"] + " " + rows[0]["citation"]
            + " " + (rows[0]["text"] or "")).lower()
    assert "safety" in blob


def test_search_ranked_multi_term_requires_two():
    if not _have():
        pytest.skip("CFR store not built")
    terms = ["environmental", "protection"]
    rows = cfr.search_ranked("environmental protection", limit=10)
    assert rows, "expected ranked environmental-protection hits"
    for r in rows:
        blob = (r["title"] + " " + r["citation"] + " " + (r["text"] or "")).lower()
        assert sum(1 for w in terms if w in blob) >= 2


def test_search_ranked_limit_and_dedupes():
    if not _have():
        pytest.skip("CFR store not built")
    rows = cfr.search_ranked("environmental", limit=5)
    assert len(rows) <= 5
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))


def test_search_ranked_empty_query():
    if not _have():
        pytest.skip("CFR store not built")
    assert cfr.search_ranked("   ", limit=5) == []
