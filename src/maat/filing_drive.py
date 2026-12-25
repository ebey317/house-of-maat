"""Create the Ma'at court-files folder tree in Google Drive.

Reuses ~/.hermes/google_token.json (never a second OAuth client). Idempotent:
existing folders are found and reused, not duplicated.

Tree:
  <root>/⚖️ Ma'at Court Files
    00_Cover                     logo, README card, design notes
    01_Matters/<matter>/
        01_Packet                draft packet (auto-generated)
        02_Review                human review queue (eyes on the doc)
        03_Filed                 submitted + approvals
        04_Certified-Mail        envelope, tracking, receipts
"""

from __future__ import annotations

import json
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

TOKEN_PATH = Path.home() / ".hermes" / "google_token.json"
ROOT_NAME = "⚖️ Ma'at Court Files"
COVER = "00_Cover"
MATTERS = "01_Matters"
PACKET = "01_Packet"
REVIEW = "02_Review"
FILED = "03_Filed"
CERTIFIED = "04_Certified-Mail"

_FOLDER_MIME = "application/vnd.google-apps.folder"


def _service():
    token = json.loads(TOKEN_PATH.read_text())
    creds = Credentials(
        token=token["token"],
        refresh_token=token.get("refresh_token"),
        token_uri=token.get("token_uri", "https://oauth2.googleapis.com/token"),
        client_id=token["client_id"],
        client_secret=token["client_secret"],
        scopes=token.get("scopes"),
    )
    return build("drive", "v3", credentials=creds, cache_discovery=False)


def _find(service, name: str, parent: str | None = None) -> str | None:
    # Drive's q language single-quotes strings; escape embedded quotes.
    safe = name.replace("\\", "\\\\").replace("'", "\\'")
    q = f"name = '{safe}' and trashed = false"
    if parent:
        q += f" and '{parent}' in parents"
    res = service.files().list(
        q=q, fields="files(id,name,mimeType)", pageSize=10
    ).execute()
    for f in res.get("files", []):
        if f["mimeType"] == _FOLDER_MIME:
            return f["id"]
    return None


def _create(service, name: str, parent: str | None = None) -> str:
    body = {"name": name, "mimeType": _FOLDER_MIME}
    if parent:
        body["parents"] = [parent]
    return service.files().create(body=body, fields="id").execute()["id"]


def _ensure(service, name: str, parent: str | None) -> str:
    return _find(service, name, parent) or _create(service, name, parent)


class DriveUploader:
    """Real Drive adapter: upload a local file into a folder by id."""

    def __init__(self, service=None):
        self._svc = service or _service()

    def upload(self, local_path: Path, parent_id: str, name: str | None = None) -> str:
        from googleapiclient.http import MediaFileUpload

        media = MediaFileUpload(str(local_path), resumable=False)
        body = {"name": name or local_path.name, "parents": [parent_id]}
        created = (
            self._svc.files()
            .create(body=body, media_body=media, fields="id")
            .execute()
        )
        return created["id"]

    def exists(self, parent_id: str, name: str) -> bool:
        safe = name.replace("\\", "\\\\").replace("'", "\\'")
        q = f"name = '{safe}' and '{parent_id}' in parents and trashed = false"
        res = self._svc.files().list(
            q=q, fields="files(id)", pageSize=5
        ).execute()
        return bool(res.get("files"))


def ensure_tree(root_name: str = ROOT_NAME) -> dict:
    """Create the tree if missing; return ids for each level."""
    svc = _service()
    root_id = _ensure(svc, root_name, None)
    cover_id = _ensure(svc, COVER, root_id)
    matters_id = _ensure(svc, MATTERS, root_id)
    return {"root": root_id, "cover": cover_id, "matters": matters_id}


def matter_tree(matter_name: str, matters_root: str | None = None) -> dict:
    """Ensure a matter's subfolders exist; return their ids plus the matter id."""
    svc = _service()
    if matters_root is None:
        matters_root = ensure_tree()["matters"]
    mid = _ensure(svc, matter_name, matters_root)
    return {
        "matter": mid,
        "packet": _ensure(svc, PACKET, mid),
        "review": _ensure(svc, REVIEW, mid),
        "filed": _ensure(svc, FILED, mid),
        "certified": _ensure(svc, CERTIFIED, mid),
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "matter":
        if len(sys.argv) < 3:
            print("usage: filing_drive.py matter <matter-name>", file=sys.stderr)
            raise SystemExit(2)
        print(json.dumps(matter_tree(sys.argv[2]), indent=2))
    else:
        print(json.dumps(ensure_tree(), indent=2))
