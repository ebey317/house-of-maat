"""Offline tests for the Indiana pest/habitability reference layer.

No network: assertions use the bundled reference text and fake payloads.
"""

import pytest

import maat.modes.ask as ask_mod
from maat.connectors import indiana_pests


# --- Offline reference matching ---


def test_bedbug_question_matches_pest_sections():
    hits = indiana_pests.indiana_pests_hits("bedbugs in my apartment")
    titles = [h["title"] for h in hits]
    assert any("duty covers" in t for t in titles)
    assert any("notice gate" in t for t in titles)


def test_roach_question_matches_treatment_prep():
    hits = indiana_pests.indiana_pests_hits("roaches in the kitchen")
    assert any("Treatment prep" in h["title"] for h in hits)


def test_repair_deduct_question_matches_no_remedy_section():
    hits = indiana_pests.indiana_pests_hits("can I deduct the exterminator bill from rent")
    assert any("does not give you" in h["title"] for h in hits)


def test_unrelated_question_returns_no_hits():
    assert indiana_pests.indiana_pests_hits("adverse possession in Indiana") == []


def test_guidance_returns_empty_string_when_no_match():
    assert indiana_pests.indiana_pests_guidance("adverse possession") == ""


def test_guidance_contains_ic_section_and_no_remedy_warning():
    guidance = indiana_pests.indiana_pests_guidance("bedbugs in my apartment")
    assert "IC 32-31-8-5" in guidance
    assert "IC 32-31-8-6" in guidance
    assert "no general statutory repair-and-deduct" in guidance


def test_guidance_never_invents_case_names():
    guidance = indiana_pests.indiana_pests_guidance("bedbugs")
    assert " v. " not in guidance


def test_missing_reference_returns_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(indiana_pests, "REFERENCE_PATH", tmp_path / "gone.md")
    assert indiana_pests.indiana_pests_hits("bedbugs") == []
    assert indiana_pests.indiana_pests_guidance("bedbugs") == ""


def test_parse_sections_have_titles_keywords_and_text():
    sections = indiana_pests._parse_reference(
        indiana_pests.REFERENCE_PATH.read_text()
    )
    assert len(sections) >= 8
    for s in sections:
        assert s["title"] and s["text"] and s["keywords"]


# --- Ask-mode wiring ---


def test_ask_indiana_source_returns_offline_guidance_only(monkeypatch):
    called = {"court": 0}

    def fake_search(*a, **k):
        called["court"] += 1
        return []

    monkeypatch.setattr(ask_mod, "search_cases", fake_search)
    ans = ask_mod.ask_mode("bedbugs in my apartment", sources="indiana")
    assert called["court"] == 0  # offline-only: no live case-law call
    assert "Indiana pests / habitability (offline reference):" in ans
    assert "IC 32-31-8-6" in ans
    assert "Research aid only" in ans  # footer present


def test_ask_all_includes_indiana_layer_when_it_matches(monkeypatch):
    monkeypatch.setattr(
        ask_mod, "search_cases", lambda *a, **k: [{"caseName": "X", "absolute_url": "/u/"}]
    )
    ans = ask_mod.ask_mode("bedbugs in my apartment", sources="all")
    assert "Indiana pests / habitability (offline reference):" in ans
    assert "IC 32-31-8-6" in ans
    assert "Sources (every entry" in ans  # live layer still runs


def test_ask_all_stays_quiet_when_no_pest_match(monkeypatch):
    monkeypatch.setattr(
        ask_mod, "search_cases", lambda *a, **k: [{"caseName": "X", "absolute_url": "/u/"}]
    )
    ans = ask_mod.ask_mode("what is adverse possession", sources="all")
    assert "Indiana pests / habitability" not in ans
    assert "Sources (every entry" in ans


def test_ask_indiana_no_match_says_so(monkeypatch):
    ans = ask_mod.ask_mode("adverse possession", sources="indiana")
    assert "No bundled Indiana pest/habitability section matched" in ans
    assert "Research aid only" in ans
