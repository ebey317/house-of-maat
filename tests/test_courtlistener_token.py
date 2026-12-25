"""Verify CourtListener token discovery without touching the real API.

To exercise live behavior, set a real token in any of these places:
    export COURTLISTENER_API_TOKEN=...
    ~/.config/house-of-maat/.env
    ~/workspace/house-of-maat/.env

Reload discipline: each test sets/restores its own environment and reloads
the connector, and each finally-block reloads the module against the real
environment again, so the module always ends a test in its production state.
"""

import importlib
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

from maat.connectors import courtlistener

_ENV_KEY = "COURTLISTENER_API_TOKEN"


def _restore_env(var: str, prior: str | None) -> None:
    if prior is None:
        os.environ.pop(var, None)
    else:
        os.environ[var] = prior


def test_token_found_in_repo_env():
    """When a .env exists at the repo root, the module finds the token.

    The connector probes Path(__file__).parents — src/maat/connectors/x.py
    rises four levels to the repo root — so the temp copy must keep that
    depth or the probe never sees the temp .env.
    """
    prior = os.environ.pop(_ENV_KEY, None)
    try:
        with tempfile.TemporaryDirectory() as td:
            env_path = Path(td) / ".env"
            env_path.write_text(f"{_ENV_KEY}=dummy-from-repo\n")

            src_orig = (
                Path(__file__).resolve().parent.parent
                / "src" / "maat" / "connectors" / "courtlistener.py"
            )
            connector = Path(td) / "src" / "maat" / "connectors" / "courtlistener.py"
            connector.parent.mkdir(parents=True)
            connector.write_text(src_orig.read_text())

            spec = importlib.util.spec_from_file_location("courtlistener_temp", connector)
            mod = importlib.util.module_from_spec(spec)
            sys.modules["courtlistener_temp"] = mod
            try:
                spec.loader.exec_module(mod)
                assert mod.TOKEN == "dummy-from-repo"
            finally:
                sys.modules.pop("courtlistener_temp", None)
    finally:
        if prior is not None:
            os.environ[_ENV_KEY] = prior


def test_token_prefers_shell_env():
    """An already-exported env var wins over any .env file."""
    prior = os.environ.get(_ENV_KEY)
    os.environ[_ENV_KEY] = "from-shell"
    try:
        importlib.reload(courtlistener)
        assert courtlistener.TOKEN == "from-shell"
    finally:
        _restore_env(_ENV_KEY, prior)
        importlib.reload(courtlistener)  # back to production state


def test_live_lookup_requires_real_token():
    """Without any token, search_cases raises with a clear message; with the
    real .env token in place this test skips its negative assertion."""
    prior = os.environ.pop(_ENV_KEY, None)
    try:
        importlib.reload(courtlistener)
        if not courtlistener.TOKEN or courtlistener.TOKEN == "paste-your-token-here":
            try:
                courtlistener.search_cases("adverse possession", limit=1)
            except RuntimeError as e:
                assert _ENV_KEY in str(e)
                return
            raise AssertionError("Expected RuntimeError when token is missing/invalid")
        # Real token configured: the negative path does not apply.
    finally:
        _restore_env(_ENV_KEY, prior)
        importlib.reload(courtlistener)  # back to production state
