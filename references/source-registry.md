# Source Registry — which law sources the repo uses, and under what terms

This registry is the constraint ledger: for every source, what it covers
(branch), the license/terms, how it is stored, and how confident we are.
Rule: ingest full text only where the license is clear; otherwise keep a
source pointer + summary + elements, not full text.

Legend: Confidence = high (explicit license/official designation) ·
medium (official, but terms/public-domain statement not captured) ·
low (unofficial/unclear — do not ingest full text).

Verdicts: **clear-to-ingest-full-text** / **official-but-confirm-redistribution**
/ **do-not-ingest-full-text** (pointer + summary only).

## General rule — a third party's CC0 does not override a state's rights

A CC0 dedication (e.g. `docketx/us-statutes-full`) waives only what the
dedicator owns. It cannot release a state's asserted copyright (e.g. in
annotated codes or LRB-prepared annotations) and does not cover states
absent from the dataset. Each state's own terms govern that state's text.
For the seven CC0 states the safe combination is per-row
`public-domain-edict-of-government` + the dedicator's CC0. See
`state-constraints-audit.md` (f).

## Legislative — state statutes (the seven-state Midwest pilot, ingested)

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| HuggingFace `docketx/us-statutes-full` (`data/parquet/<st>-statutes.parquet`) | IA, MI, MN, MO, ND, NE, SD state codes (raw section text) + federal US Code in `usc-statutes.parquet` | CC0-1.0 (public-domain dedication); per-row `license: public-domain-edict-of-government`; each row carries the publisher URL, snapshot date, sha256 | `data/midwest-statutes.sqlite` (built by `scripts/build_midwest_statutes.py`); manifest in `data/midwest-manifest.json` | high |
| Same dataset, federal | U.S. Code (`usc-statutes.parquet`, ~60,202 sections) | CC0-1.0 | not yet ingested (next) | high |

Notes: point-in-time snapshot (`source_doc_date`, `retrieved_at` per row); raw
operative text, not annotated commentary. 241,154 unique sections stored
across the seven states (241,265 parquet rows; Missouri carries 109 duplicate
ids, deduplicated by id — the manifest records both counts).

## Legislative — remaining Midwest states (not in the CC0 dataset)

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| Illinois Compiled Statutes (ilga.gov) | IL code | Official; ILGA states it is "entirely in the public domain for purposes of federal copyright law. Anyone may publish…" | not yet ingested | high (explicit PD statement) |
| Indiana Code (in.gov/legislative/ic/code; iga.in.gov ZIP/PDF/HTML downloads) | IN code | Official; bulk ZIP of the whole Code offered for offline viewing. **No public-domain/copyright/redistribution statement found** (old IN.gov terms URL 404; nothing on iga.in.gov). Unannotated operative text; government-edict PD is the likely legal position. | not yet ingested (bulk ZIP available) | official-but-confirm-redistribution (medium) — confirm before ingest |
| Wisconsin Statutes (docs.legis.wisconsin.gov; certified under s. 35.18) | WI statutes | Official/certified (s. 35.18(1)(b)/(2)(b), prima facie under s. 889.01). **No copyright/redistribution statement found.** Publication includes LRB-prepared **annotations** (risk zone); take raw section text only, drop annotations. | not yet ingested | official-but-confirm-redistribution (medium) — confirm before ingest |
| Ohio Revised Code / Ohio Administrative Code (codes.ohio.gov) | OH ORC (legislative) + OAC (executive) | Official (LSC codifier, R.C. 103.05/103.131; UELMA R.C. 149.21–149.27). Publishes **without annotations**. **Bulk-redistribution terms not stated.** | not yet ingested | official high / redistribution medium — best candidate to ask LSC directly |

## Legislative — 50/51-jurisdiction access survey

See `state-access-audit.md` (full per-state table; machine-readable
`/tmp/state_access.csv`). How each jurisdiction's code can be obtained:

| Access class | Count | Examples |
|---|---|---|
| Bulk full-text (one-shot ZIP/CSV/XML) | 7 | CA (1.3 GB public-domain pubinfo ZIP), DC (law-xml GitHub), IN (ZIP+API), KS, NY, ND, VA |
| Open API with statute text | 5 | IN IGA Public API, KS Legislature REST, NY Open Legislation (free key), ND Legislative, Virginia LIS; Utah serves XML at API-like endpoints (no formal API/key) |
| Partial bulk (fixed chapter/title files, scriptable, no one-shot) | 24 | incl. IA & MI (per-chapter XML), OK (title PDF/RTF), HI (flat HTML), IL (FTP HTML tree) |
| Per-section-only | 20 | AL, AZ, AR, CO, KY, LA, MD, MA, MS, MO, NV, NH, NM, OH, RI, SD, TN, VT, WA, WY |

Caveat recorded there: several states state their web copies are **not**
official (IL, OR, NC, SC, VT, NH), and annotation copyright persists in
vendor-annotated states (GA, VA, MS, TN, AR, CO, MD, WY) even where statute
text is open. Ingest priority: the CC0 seven first, then the bulk/API states
for legislative; per-section states later, scripted.

## Executive — federal regulations

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| `docketx/us-regulations` (CFR, separate dataset) | federal CFR | **CC0-1.0 + federal PD (17 U.S.C. § 105):** README says CFR "is a work of the United States Government … in the public domain … No claim of copyright is made over this compilation." Per-row `license: public-domain-government-work`; GPO bulk XML (not eCFR robots-disallowed endpoints). 219,061 sections + 3,706 appendices, all 49 titles, pull date 2026-09-11. | not ingested (ready) | clear-to-ingest-full-text, high |
| eCFR (ecfr.gov API) | current CFR | U.S. government material | not ingested | high (gov) |

## Executive — state administrative codes

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| State admin codes (e.g., Ohio OAC at codes.ohio.gov) | state agency rules | per-state; Ohio OAC is official, published without annotations | not ingested | per-state |

## Judicial — case law and court rules

| Source | Covers | License / terms | Stored as | Confidence |
|---|---|---|---|---|
| CourtListener (Free Law Project) | federal + state opinions, RECAP dockets | **Opinions: clear-to-ingest-full-text (high)** — Terms (last modified 2026-08-05) state opinions/motions/filings "are generally in the public domain," redistribution contemplated with honest attribution; bans are FCRA-use and unlawful-use. Caveat: embedded attachments inside opinions may carry third-party copyright — screen per document. **RECAP dockets: official-but-confirm-redistribution (medium)** — separate from opinions; no explicit redistribution grant for docket entries/PACER-derived docs; embedded motion/attachment PDFs may be third-party copyrighted. Bulk docket metadata/text defensible; embedded documents only with screening. | not ingested | opinions high; RECAP medium |
| State court opinion sources | state cases | per-state | not ingested | per-state |

## Explicitly not used

| Source | Why |
|---|---|
| statestatutes.dev | Only six New England states (none Midwest); explicitly an "unofficial copy"; several states disclaim official status and Maine reserves copyright. Unclear rights — not a backbone. |
