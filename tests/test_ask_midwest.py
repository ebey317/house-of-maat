"""Tests for the ask-mode Midwest wiring (offline; skips if the store is absent)."""

import pytest

from maat.connectors import midwest_statutes
from maat.modes.ask import ask_mode


def _have_store():
    return midwest_statutes.counts() is not None


def test_midwest_standalone_returns_digest():
    if not _have_store():
        pytest.skip("midwest store not built")
    out = ask_mode("tenant", sources="midwest")
    assert "State statutes" in out
    assert "Research aid only" in out


def test_midwest_no_match_is_honest():
    if not _have_store():
        pytest.skip("midwest store not built")
    out = ask_mode("zzqxgvqq nonewnotarealterm", sources="midwest")
    assert "No section matched" in out
    assert "Research aid only" in out
