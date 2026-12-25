"""Build the Midwest state-statutes store from the CC0 dataset.

Source: HuggingFace docketx/us-statutes-full (license CC0-1.0), raw operative
statute text per state, one parquet per jurisdiction. This script downloads
the seven covered Midwest states, builds data/midwest-statutes.sqlite, and
writes data/midwest-manifest.json (counts + source sha256).

The bulk data and raw parquets are gitignored; this script is the reproducible
way to regenerate them. Run: python3 scripts/build_midwest_statutes.py
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"
RAW = DATA / "raw"
DB = DATA / "midwest-statutes.sqlite"
MANIFEST = DATA / "midwest-manifest.json"

DATASET = "docketx/us-statutes-full"
DATASET_URL = f"https://huggingface.co/datasets/{DATASET}/resolve/main/data/parquet/"
LICENSE = "CC0-1.0"
BRANCH = "legislative"  # state statutes = legislative branch

# The seven Midwest states present in the dataset (IL, IN, OH, WI are not).
STATES = {
    "ia": "Iowa",
    "mi": "Michigan",
    "mn": "Minnesota",
    "mo": "Missouri",
    "nd": "North Dakota",
    "ne": "Nebraska",
    "sd": "South Dakota",
}

SCHEMA = """CREATE TABLE IF NOT EXISTS sections(
  id TEXT PRIMARY KEY, jurisdiction TEXT, code TEXT, citation TEXT, title TEXT,
  text TEXT, source TEXT, source_doc_date TEXT, retrieved_at TEXT, sha256 TEXT,
  license TEXT, cited_by_count INTEGER, path TEXT)"""


def _download(code: str) -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    out = RAW / f"{code}-statutes.parquet"
    if out.exists() and out.stat().st_size > 0:
        return out
    url = DATASET_URL + f"{code}-statutes.parquet"
    print(f"downloading {url}")
    subprocess.run(["curl", "-s", "-L", "-o", str(out), url], check=True)
    return out


def build() -> dict:
    import sqlite3

    if DB.exists():
        DB.unlink()
    db = sqlite3.connect(DB)
    db.execute(SCHEMA)
    db.execute("CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT)")
    db.execute("CREATE INDEX IF NOT EXISTS ix_cite ON sections(citation)")
    db.execute("CREATE INDEX IF NOT EXISTS ix_juris ON sections(jurisdiction)")
    db.execute("INSERT OR REPLACE INTO meta(key,value) VALUES('dataset',?)", (DATASET,))
    db.execute("INSERT OR REPLACE INTO meta(key,value) VALUES('license',?)", (LICENSE,))
    db.execute("INSERT OR REPLACE INTO meta(key,value) VALUES('branch',?)", (BRANCH,))

    manifest = {
        "dataset": DATASET,
        "license": LICENSE,
        "branch": BRANCH,
        "source_url": f"https://huggingface.co/datasets/{DATASET}",
        "states": {},
    }
    total = 0
    for code, name in STATES.items():
        path = _download(code)
        rows = pq.read_table(path).to_pylist()
        db.executemany(
            "INSERT OR REPLACE INTO sections VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [
                (
                    r["id"], r["jurisdiction"], r["code"], r["citation"], r["title"],
                    r["text"], r["source"], str(r["source_doc_date"]),
                    str(r["retrieved_at"]), r["sha256"], r["license"],
                    r["cited_by_count"], r["path"],
                )
                for r in rows
            ],
        )
        db.commit()
        n = db.execute(
            "SELECT COUNT(*) FROM sections WHERE jurisdiction=?",
            (rows[0]["jurisdiction"],),
        ).fetchone()[0]
        manifest["states"][code] = {
            "name": name,
            "sections": n,
            "rows_in_parquet": len(rows),
            "parquet_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "source_doc_date": str(rows[0]["source_doc_date"]) if rows else None,
        }
    manifest["total_sections"] = db.execute("SELECT COUNT(*) FROM sections").fetchone()[0]
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"built {DB} with {manifest['total_sections']} sections across {len(STATES)} states")
    return manifest


if __name__ == "__main__":
    build()
