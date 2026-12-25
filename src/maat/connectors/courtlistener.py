import os, requests
from dotenv import load_dotenv
from pathlib import Path

# CourtListener API token discovery (in order of preference):
#   1. Environment variable COURTLISTENER_API_TOKEN (shell, systemd, etc.)
#   2. ~/.config/house-of-maat/.env
#   3. The House of Ma'at checkout directory .env
# Tokens are never logged or printed.

_ENV_KEY = "COURTLISTENER_API_TOKEN"

# Prefer already-exported env var (highest precedence)
if not os.environ.get(_ENV_KEY):
    # Try the per-project config directory
    _config_env = Path.home() / ".config" / "house-of-maat" / ".env"
    if _config_env.is_file():
        load_dotenv(_config_env)
    # Fallback: repo-root .env
    _repo_root = Path(__file__).resolve().parent.parent.parent.parent
    if not os.environ.get(_ENV_KEY) and (_repo_root / ".env").is_file():
        load_dotenv(_repo_root / ".env")

BASE = "https://www.courtlistener.com/api/rest/v4/"
TOKEN = os.environ.get(_ENV_KEY)

def _headers():
    h = {'Accept': 'application/json'}
    if TOKEN:
        h['Authorization'] = f'Token {TOKEN}'
    return h

def _raise_for_status(r):
    if r.status_code == 401:
        if not TOKEN:
            raise RuntimeError(
                'CourtListener API requires a free API token and '
                'COURTLISTENER_API_TOKEN is not set. Create a token under '
                'your account at https://www.courtlistener.com/api/ and '
                'export COURTLISTENER_API_TOKEN before running live lookups.'
            )
        raise RuntimeError(
            'CourtListener API rejected the configured token (HTTP 401): '
            'COURTLISTENER_API_TOKEN is invalid or has been revoked.'
        )
    r.raise_for_status()


def search_cases(query: str, jurisdiction: str = '', year_min: int | None = None, year_max: int | None = None, limit: int = 10):
    params = {'type': 'o', 'q': query}
    if jurisdiction:
        params['court'] = jurisdiction
    if year_min:
        params['filed_after'] = f'{year_min}-01-01'
    if year_max:
        params['filed_before'] = f'{year_max}-12-31'
    params['page_size'] = min(limit, 100)
    r = requests.get(BASE + 'search/', params=params, headers=_headers(), timeout=30)
    _raise_for_status(r)
    return r.json().get('results', [])

def analyze_citations(text: str):
    r = requests.post(BASE + 'citation/verify/', json={'text': text}, headers=_headers(), timeout=30)
    _raise_for_status(r)
    return r.json()
