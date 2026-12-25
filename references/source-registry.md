# Source Registry — which law sources the repo uses, and under what terms

This registry is the constraint ledger: for every source, what it covers
(branch), the license/terms, how it is stored, and how confident we are.
Rule: ingest full text only where the license is clear; otherwise keep a
source pointer + summary + elements, not full text.

Legend: Confidence = high (explicit license/official designation) ·
medium (official, but terms/public-domain statement not yet captured) ·
low (unofficial/unclear — do not ingest full text).

## Legislative — state statutes (the seven-state Midwest pilot)

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| HuggingFace `docketx/us-statutes-full` (data/parquet/<st>-statutes.parquet) | IA, MI, MN, MO, ND, NE, SD state codes (raw section text) + federal US Code in `usc-statutes.parquet` | CC0-1.0 (public-domain dedication); per-row `license: public-domain-edict-of-government`; each row carries the publisher URL, snapshot date, sha256 | `data/midwest-statutes.sqlite` (built by `scripts/build_midwest_statutes.py`); manifest in `data/midwest-manifest.json` | high |
| Same dataset, federal | U.S. Code (`usc-statutes.parquet`, ~60,202 sections) | CC0-1.0 | not yet ingested (next) | high |

Notes: point-in-time snapshot (`source_doc_date`, `retrieved_at` per row); raw
operative text, not annotated commentary. That is the safer use. 241,265 sections
across the seven states at build time.

## Legislative — remaining Midwest states (not in the CC0 dataset)

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| Illinois Compiled Statutes (ilga.gov) | IL code | Official state compilation; the ILGA states it is "entirely in the public domain for purposes of federal copyright law. Anyone may publish..." | not yet ingested (official chapters; bulk via chapters/downloads) | high (explicit PD statement) |
| Indiana Code (in.gov/legislative/ic/code; iga.in.gov downloads: PDF/HTML/ZIP) | IN code | Official state code; downloadable ZIP for offline viewing. Explicit public-domain/terms statement NOT captured in this check. | not yet ingested | medium — confirm terms before bulk ingest |
| Wisconsin Statutes (docs.legis.wisconsin.gov; certified under stat. 35.18) | WI statutes | Official, certified electronic publication. Explicit PD/terms statement NOT captured in this check. | not yet ingested | medium — confirm terms before bulk ingest |
| Ohio Revised Code / Ohio Administrative Code (codes.ohio.gov) | OH code (ORC, legislative) + OAC (executive) | Official publications: LSC designated codifier (R.C. 103.05/103.131); UELMA (R.C. 149.21–149.27) makes LSC electronic versions official. Bulk-redistribution terms not explicitly stated. | not yet ingested | high (official designation); medium for bulk redistribution |

## Executive — federal regulations

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| `docketx/us-regulations` (CFR, separate dataset) | federal CFR | license not yet verified | not ingested | to verify |
| eCFR (ecfr.gov API) | current CFR | U.S. government material | not ingested | high (gov) |

## Executive — state administrative codes

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| State admin codes (e.g., Ohio OAC at codes.ohio.gov) | state agency rules | per-state; Ohio OAC is official | not ingested | per-state |

## Judicial — case law and court rules

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| CourtListener (Free Law Project) | federal + state opinions, RECAP dockets | opinions generally public; RECAP dockets have separate terms; terms page not retrieved during this check | not ingested | medium — confirm terms before bulk ingest |
| State court opinion sources | state cases | per-state | not ingested | per-state |

## Explicitly not used

| Source | Why |
|---|---|
| statestatutes.dev | Only six New England states (none Midwest); explicitly an "unofficial copy"; several states disclaim official status and Maine reserves copyright. Unclear rights — not a backbone. |
