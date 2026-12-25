"""Offline tests for the supreme-law (federal floor) connector.

No network: every live layer is monkeypatched. Assertions are on real
returned text from the bundled Constitution index and on fake payloads.
"""

import pytest

import maat.modes.ask as ask_mod
from maat.connectors import courtlistener, supreme


# --- Tier 1: bundled Constitution matching (truly offline) ---


def test_constitution_matches_fourth_amendment_car_search():
    hits = supreme.constitutional_hits("can the police search my car?")
    titles = [h["title"] for h in hits]
    assert any("Fourth Amendment" in t for t in titles)
    text = hits[0]["text"]
    assert "unreasonable searches and seizures" in text


def test_constitution_matches_second_amendment_gun_question():
    hits = supreme.constitutional_hits("can I carry a gun in my state?")
    assert any("Second Amendment" in h["title"] for h in hits)


def test_constitution_matches_fourteenth_due_process():
    hits = supreme.constitutional_hits("is state law unfair? equal protection")
    assert any("Fourteenth Amendment" in h["title"] for h in hits)


def test_constitution_no_match_returns_empty():
    assert supreme.constitutional_hits("adverse possession in Indiana") == []


def test_constitution_index_parses_all_clauses():
    clauses = supreme._parse_constitution_index(
        supreme.CONSTITUTION_PATH.read_text()
    )
    assert len(clauses) >= 9
    for c in clauses:
        assert c["title"] and c["text"] and c["keywords"]


def test_wrapped_keyword_lines_never_bleed_into_clause_body():
    """The Fourth Amendment's Keywords: line wraps in the markdown file; its
    quoted text must start with the constitutional text, not keyword junk."""
    hits = supreme.constitutional_hits("car search by police")
    fourth = [h for h in hits if "Fourth Amendment" in h["title"]][0]
    assert fourth["text"].startswith("The right of the people")
    assert "pat down" not in fourth["text"]


def test_constitution_missing_index_returns_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(supreme, "CONSTITUTION_PATH", tmp_path / "gone.md")
    assert supreme.constitutional_hits("gun permit") == []


# --- Tier 2: SCOTUS scoping ---


def test_scotus_hits_scopes_query_to_supreme_court(monkeypatch):
    seen = {}

    def fake_search(query, jurisdiction="", year_min=None, year_max=None, limit=10):
        seen.update(jurisdiction=jurisdiction, query=query, limit=limit)
        return [{"caseName": "Roe v. Wade", "court": "Supreme Court of the United States"}]

    monkeypatch.setattr(supreme.courtlistener, "search_cases", fake_search)
    out = supreme.scotus_hits("abortion", limit=3)
    assert seen["jurisdiction"] == "scotus"
    assert seen["limit"] == 3
    assert out[0]["caseName"] == "Roe v. Wade"


# --- Full waterfall ---

_FAKE_CASE = {
    "caseName": "Example v. United States",
    "court": "Supreme Court of the United States",
    "dateFiled": "2020-05-01",
    "absolute_url": "/opinion/123/example/",
}
_FAKE_SECTION = {
    "title": "42 U.S.C. § 1983",
    "heading": "Civil action for deprivation of rights",
    "url": "https://www.govinfo.gov/app/details/USCODE-2023-title42/USCODE-2023-title42-sec1983",
}


def test_waterfall_labels_all_three_tiers(monkeypatch):
    monkeypatch.setattr(supreme, "scotus_hits", lambda q, limit=5: [_FAKE_CASE])
    monkeypatch.setattr(supreme, "uscode_hits", lambda q, limit=5: [_FAKE_SECTION])
    ans = supreme.supreme_law_answer("can police search my car?")
    assert "Federal floor (supreme law):" in ans
    assert "U.S. Constitution (bundled, offline):" in ans
    assert "Fourth Amendment" in ans
    assert "Supreme Court opinions (CourtListener, court=scotus):" in ans
    assert "Example v. United States" in ans
    assert "U.S. Code (GovInfo):" in ans
    assert "42 U.S.C." in ans


def test_waterfall_live_failures_are_announced_not_silent(monkeypatch):
    def boom(q, limit=5):
        raise ConnectionError("simulated outage")

    monkeypatch.setattr(supreme, "scotus_hits", boom)
    monkeypatch.setattr(supreme, "uscode_hits", boom)
    ans = supreme.supreme_law_answer("gun permit rules")
    assert "Second Amendment" in ans  # offline tier still answers
    assert ans.count("could not be reached") == 2
    assert "not skipping silently" in ans


def test_waterfall_states_state_layer_not_searched(monkeypatch):
    monkeypatch.setattr(supreme, "scotus_hits", lambda q, limit=5: [])
    monkeypatch.setattr(supreme, "uscode_hits", lambda q, limit=5: [])
    ans = supreme.supreme_law_answer("tenant deposit")
    assert "State-law layer: not searched here" in ans


# --- Ask-mode wiring ---


def test_ask_includes_federal_floor_when_sources_all(monkeypatch):
    monkeypatch.setattr(
        ask_mod, "supreme_law_answer", lambda q, limit=5: "FEDERAL-FLOOR-MARKER"
    )
    monkeypatch.setattr(ask_mod, "search_cases", lambda *a, **k: [_FAKE_CASE])
    ans = ask_mod.ask_mode("can police search my car?", sources="all")
    assert "FEDERAL-FLOOR-MARKER" in ans


def test_ask_skips_federal_floor_for_courtlistener_only(monkeypatch):
    monkeypatch.setattr(
        ask_mod, "supreme_law_answer", lambda q, limit=5: "FEDERAL-FLOOR-MARKER"
    )
    monkeypatch.setattr(ask_mod, "search_cases", lambda *a, **k: [_FAKE_CASE])
    ans = ask_mod.ask_mode("adverse possession", sources="courtlistener")
    assert "FEDERAL-FLOOR-MARKER" not in ans


def test_ask_survives_supreme_layer_crash(monkeypatch):
    def boom(q, limit=5):
        raise RuntimeError("supreme outage")

    monkeypatch.setattr(ask_mod, "supreme_law_answer", boom)
    monkeypatch.setattr(ask_mod, "search_cases", lambda *a, **k: [_FAKE_CASE])
    ans = ask_mod.ask_mode("adverse possession", sources="all")
    assert "Federal floor (supreme law): unavailable" in ans
    assert "case-law search below still runs" in ans
    assert "Example v. United States" in ans  # rest of answer intact
