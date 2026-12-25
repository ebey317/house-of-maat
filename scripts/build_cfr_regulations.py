"""Build the federal CFR (executive branch) store from the CC0 dataset.

Source: HuggingFace docketx/us-regulations (license CC0-1.0; the CFR itself is
a U.S. Government work in the public domain, 17 U.S.C. 105). One JSONL.gz per
CFR title (49 titles; no title-35), one JSON object per section.

Outputs data/cfr-regulations.sqlite (bulk, gitignored) and
data/cfr-manifest.json (committed: per-title counts, file sha256, totals,
snapshot date). Reproducible via:
    python3 scripts/build_cfr_regulations.py
"""

from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"
RAW = DATA / "raw" / "cfr"
DB = DATA / "cfr-regulations.sqlite"
MANIFEST = DATA / "cfr-manifest.json"

DATASET = "docketx/us-regulations"
DATASET_URL = f"https://huggingface.co/datasets/{DATASET}/resolve/main/data/title-"
LICENSE = "CC0-1.0 + federal public domain (17 U.S.C. 105)"
BRANCH = "executive"  # federal regulations = executive branch
SNAPSHOT_DATE = "2026-09-11"  # dataset pull date (GPO bulk XML)

SCHEMA = """CREATE TABLE IF NOT EXISTS sections(
  id TEXT PRIMARY KEY, jurisdiction TEXT, code TEXT, section TEXT, citation TEXT,
  title TEXT, text TEXT, source TEXT, retrieved_at TEXT, license TEXT, extra TEXT,
  title_number INTEGER)"""


def _download(title: int) -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    out = RAW / f"title-{title}.jsonl.gz"
    if out.exists() and out.stat().st_size > 0:
        return out
    url = f"{DATASET_URL}{title}/regulations.jsonl.gz"
    print(f"downloading {url}")
    subprocess.run(["curl", "-s", "-L", "-o", str(out), url], check=True)
    return out


def build() -> dict:
    if DB.exists():
        DB.unlink()
    db = sqlite3.connect(DB)
    db.execute(SCHEMA)
    db.execute("CREATE INDEX IF NOT EXISTS ix_cite ON sections(citation)")
    db.execute("CREATE INDEX IF NOT EXISTS ix_juris ON sections(jurisdiction)")
    db.execute("CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT)")
    for k, v in {
        "dataset": DATASET, "license": LICENSE, "branch": BRANCH,
        "snapshot_date": SNAPSHOT_DATE,
    }.items():
        db.execute("INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)", (k, v))

    manifest = {
        "dataset": DATASET,
        "license": LICENSE,
        "branch": BRANCH,
        "snapshot_date": SNAPSHOT_DATE,
        "source_url": f"https://huggingface.co/datasets/{DATASET}",
        "titles": {},
    }
    total = 0
    for title in range(1, 51):  # 49 present; no title-35
        if title == 35:
            continue
        path = RAW / f"title-{title}.jsonl.gz"
        if not path.exists():
            path = _download(title)
        n = 0
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                db.execute(
                    "INSERT OR REPLACE INTO sections VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        r.get("id"), r.get("jurisdiction"), r.get("code"),
                        r.get("section"), r.get("citation"), r.get("title"),
                        r.get("text"), r.get("source"), str(r.get("retrieved_at")),
                        r.get("license"), json.dumps(r.get("extra") or {}), title,
                    ),
                )
                n += 1
        db.commit()
        total += n
        manifest["titles"][str(title)] = {
            "records": n,
            "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        print(f"  title {title}: {n} records")
    manifest["total_sections"] = db.execute("SELECT COUNT(*) FROM sections").fetchone()[0]
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"built {DB} with {manifest['total_sections']} sections across {len(manifest['titles'])} titles")
    return manifest


if __name__ == "__main__":
    build()
