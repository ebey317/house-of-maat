# State Statutes Access Audit — 50 States + DC

**Survey date:** 2026-12-25 · **Method:** official portals verified via web search/extract; 19 states + DC cross-checked against Vaquill's Oct 2026 verified guide ("State Statutes in Bulk: Which States Publish XML, JSON or an API?"). Read-only survey; nothing ingested.

**Column key (bulk_feasible):**
- `yes` — a single or few downloads/API pulls yield the whole code in structured or machine-usable form.
- `partial` — no one-shot bulk file, but fixed per-chapter/per-title files (XML/PDF/RTF/HTML) at predictable URLs covering the entire code; scriptable without page-scraping an app UI.
- `no` — per-section pages only (scraping required).

**Officiality warnings:** IL, OR, NC, SC, VT, NH (and others per notes) state their web copies are *not* official. Annotations are often the state's asserted copyright even where statute text is open (GA, VA, MS, TN via LexisNexis; see source-registry.md rules).

## Headline counts (51 jurisdictions)

| Category | Count | States |
|---|---|---|
| Bulk full-text (`yes`) | 7 | CA, DC, IN, KS, NY, ND, VA |
| Partial / chapter-file bulk (`partial`) | 24 | AK, CT, DE, FL, GA, HI, ID, IL, IA, ME, MI, MN, MT, NE, NJ, NC, OK, OR, PA, SC, TX, UT, WV, WI |
| Per-section only (`no`) | 20 | AL, AZ, AR, CO, KY, LA, MD, MA, MS, MO, NV, NH, NM, OH, RI, SD, TN, VT, WA, WY |
| Open API with statute text | 5 | IN (IGA Public API), KS (Kansas Legislature API), NY (Open Legislation API), ND (Legislative API), VA (LIS API). Utah serves official XML at API-like endpoints without a formal API. |

## Per-state table

| State | Official portal | Formats | Open API | Bulk | Notes |
|---|---|---|---|---|---|
| Alabama | https://alaleg.gov/code-of-alabama | per-section HTML | no | no | New official legislature site (alaleg.gov); no bulk or API found; Code of Alabama previously Michie/Lexis-hosted. |
| Alaska | https://www.akleg.gov/basis/statutes.asp | HTML per section; PDF per title (akleg.gov/statutesPDF/) | no | partial | Fixed per-title PDFs make scripted fetch feasible; no structured format. |
| Arizona | https://www.azleg.gov/ars | per-title/section HTML | no | no | ARS browsable/searchable only; no bulk or API found. |
| Arkansas | https://www.arkleg.state.ar.us/ (legislature; code search via portal.arkansas.gov) + LexisNexis free public access (hottopics/arcode) | per-section HTML (Lexis-hosted) | no | no | Arkansas Code of 1987 Annotated free access via LexisNexis; no bulk. |
| California | https://leginfo.legislature.ca.gov/ | yearly database dump ZIP (downloads.leginfo.legislature.ca.gov/pubinfo_YYYY.zip, ~1.3GB; tab-delimited + XML in .lob); per-section HTML | no | yes | Gov. Code s.10248.5: public domain. Annual pubinfo zip holds code tables; daily archives do not. |
| Colorado | https://legis.colorado.gov/ (links to LexisNexis-hosted C.R.S.) | per-section HTML (LexisNexis) | no | no | Official site links out to LexisNexis; no download on the state page. |
| Connecticut | https://www.cga.ct.gov/ (General Statutes) | per-chapter/section HTML; 2026 Supplement | no | partial | Revised to 1 Jan 2025 + Supplement; no structured bulk. |
| Delaware | https://delcode.delaware.gov/ | HTML per chapter; authenticated PDF per title | no | partial | Site 'considered an official version' of the code. |
| District of Columbia | https://code.dccouncil.us/ | bulk XML on GitHub (github.com/DCCouncil/law-xml, law-xml-codified); HTML | no (bulk XML repo instead) | yes | Council publishes full codified code as XML in public Git repos; strongest bulk source surveyed. |
| Florida | https://www.flsenate.gov/laws/statutes | per-chapter HTML/PDF; annual ZIP is an installer+Folio .nxt library (legals installer) | no | partial | Legislature-copyrighted; the 'download' is a Windows search program, not clean data files. |
| Georgia | https://legis.ga.gov/ (Laws / O.C.G.A.) | per-title HTML; PDF code volumes via legis.ga.gov document library | no | partial | O.C.G.A. annotations are LexisNexis-copyrighted; official printed volumes posted as PDFs. |
| Hawaii | https://capitol.hawaii.gov/hrscurrent | flat directory of per-section HTML files (data.capitol.hawaii.gov/hrscurrent/) | no | partial | Open directory listing of every HRS section as .htm files; scripted fetch easy, no zip. |
| Idaho | https://legislature.idaho.gov/statutesrules/idstat/ | per-chapter HTML; chapter PDFs | no | partial | Updated July 1 after session; no structured bulk. |
| Illinois | https://www.ilga.gov/legislation/ilcs/ ; FTP: ftp.ilga.gov/ILCS/ | static HTML per section (FTP tree) | no | partial | FTP copy updated ~annually (fall); 'the only official copy is the printed copy'. |
| Indiana | https://iga.in.gov/laws/ic/ ; downloads: iga.in.gov/laws/ic/downloads | ZIP containing full Indiana Code in HTML+PDF; per-section HTML | yes - IGA Public API (docs.api.iga.in.gov) | yes | Free-key public API covering laws/legislation; full-code ZIP download. |
| Iowa | https://legis.iowa.gov/law/iowacode | XML per chapter; PDF/RTF per chapter; volume PDFs ('Official Version'); archive 1839-current (legis.iowa.gov/archives/code) | no | partial | Structured XML per chapter but no label on XML links; volume PDFs are the official version. |
| Kansas | https://kslegislature.gov/laws | per-chapter/section HTML | yes - Kansas Legislature REST API (kslegislature.gov/b2025_26/api/docs, statutes endpoints) | yes | Read-only public API covering statutes by chapter/article/section, no key required. |
| Kentucky | https://apps.legislature.ky.gov/law/statutes/ | per-chapter/section HTML | no | no | LRC site; reuse restrictions noted; no bulk. |
| Louisiana | https://www.legis.la.gov/legis/lawsearch.aspx | per-section HTML | no | no | Provisions + annotations for information only; no bulk. |
| Maine | https://legislature.maine.gov/statutes/ | PDF/Word per title; HTML per section | no | partial | Current through Oct 2026; no reuse terms found on pages read. |
| Maryland | https://mgaleg.maryland.gov/ (Maryland Code Online, Lexis-hosted) | per-section HTML | no (bill data only: 'Open Legislative Data' CSV/JSON) | no | Good bulk BILL data updated hourly, but codified law is Lexis-hosted pages only. |
| Massachusetts | https://malegislature.gov/laws/ | per-section HTML | no | no | General Laws browsable/searchable; no official bulk. |
| Michigan | https://www.legislature.mi.gov/ (MCL; XML dir) ; C-SPAN style dir of chapter XML | XML per chapter (open directory); PDFs; dated archive folder | no | partial | Real law data, uneven freshness per chapter; 'not intended to replace official versions'; automated collection allowed within policy. |
| Minnesota | https://www.revisor.mn.gov/statutes/ | per-chapter HTML; per-chapter PDF | no | partial | Fixed URLs per chapter (cite/N/pdf); no API for statutes (mncjss service is criminal-justice scoped SOAP). |
| Mississippi | https://lexisnexis.com/hottopics/mscode/ (official publisher per MS SOS) | per-section HTML | no | no | Code of 1972 maintained by LexisNexis; free public access site; no bulk. |
| Missouri | https://revisor.mo.gov/ | per-title/chapter/section HTML | no | no | New official Revisor site; no chapter-level bulk file; one request per chapter needed. |
| Montana | https://www.legmt.gov/statute/ | MCA per title/chapter; title-level PDFs | no | partial | MCA browsable with PDFs per title; no structured bulk. |
| Nebraska | https://nebraskalegislature.gov/laws/ | per-chapter/section HTML; full-chapter view | no | partial | Revised Statutes browsable; no bulk files found. |
| Nevada | https://www.leg.state.nv.us/nrs/ | per-chapter HTML (NRS) | no | no | NRS table of titles/chapters browsable; no bulk. |
| New Hampshire | https://gc.nh.gov/rsa/html/ | per-title/chapter HTML | no | no | 'Consult bound volumes for the official version'; no bulk. |
| New Jersey | https://lis.njleg.state.nj.us/ ; bulk dir: njleg.state.nj.us/Statutes/ | per-title HTML; FOLIO infobase ZIPs (e.g. LCTOC-FOLIO.zip) in open /Statutes/ directory | no | partial | Bulk ZIPs use proprietary FOLIO infobase format, not plain XML/HTML. |
| New Mexico | https://nmcompcomm.us/ / NMOneSource.com (laws.nmonesource.com) | per-section HTML (search/browse) | no | no | Compilation Commission is official publisher; NMOneSource is free master-database access; no public API. |
| New York | https://www.nysenate.gov/legislation/laws ; API: nysenate.gov Open Legislation API | JSON API (free key) incl. as-of dates; per-section HTML | yes - NY Senate Open Legislation API (docs at nysenate.gov) | yes | Raw files from Legislative Bill Drafting Commission; free key; 2.0-alpha docs. |
| North Carolina | https://www.ncleg.gov/ (Statutes/Chaptered Statutes) | per-chapter HTML/PDF at fixed paths | no | partial | Site carries 'Not Official' notice; State Library agrees digital is not official. |
| North Dakota | https://ndlegis.gov/general-information/north-dakota-century-code | per-title/chapter HTML; Century Code in API | yes - ND Legislative API (ndlegis.gov/legislative-api-documentation, includes Century Code) | yes | Website text is 'the official version' of the Century Code; API covers bills, members, and code. |
| Ohio | https://codes.ohio.gov/ | per-chapter/section HTML | no | no | ORC published without annotations; no bulk or API found. |
| Oklahoma | https://www.oklegislature.gov/ ; bulk dir: oklegislature.gov/OK_Statutes/CompleteTitles/ | per-title PDF and RTF in open directory | no | partial | Whole statutes as title-level PDF/RTF files; large 2025-latest update cadence. |
| Oregon | https://www.oregonlegislature.gov/ (ORS 2025 edition) | per-chapter HTML | no | partial | 'The text in the database is not the official text of Oregon law'; next online edition ~2028. |
| Pennsylvania | https://www.legis.state.pa.us/ (statutes: consolidated + unconsolidated) | per-title HTML/PDF | no | partial | No officially codified 'Pa. Code of Statutes' vendor-neutral set; Purdon's (West) is the annotated commercial code. |
| Rhode Island | http://webserver.rilin.state.ri.us/Statutes/ | per-title/chapter HTML | no | no | General Assembly site; no bulk. |
| South Carolina | https://www.scstatehouse.gov/code/ (Code of Laws) | HTML per chapter; Word (.docx) per chapter | no | partial | Copying permitted without permission but web version 'is not official'. |
| South Dakota | https://sdlegislature.gov/Statutes/ | per-section HTML | no | no | Codified Laws browsable per section; no bulk or API. |
| Tennessee | https://lexisnexis.com/hottopics/tncode/ (TN Code Unannotated - Free Public Access) | per-section HTML | no | no | TCA is annotated only by LexisNexis (official publisher); free unannotated public access site. |
| Texas | https://statutes.capitol.texas.gov/ | per-chapter HTML (fixed URLs; app-shell main site) | no | partial | Bulk via enumerated chapter HTML; Vaquill verified fixed chapter files on tcss host. |
| Utah | https://le.utah.gov/xcode/code.html ; data: le.utah.gov/data/developer.htm | official XML per title/chapter/section; bills JSON back to 2016 | no formal API (official XML endpoints, no key, ~daily-check limit) | partial | Utah Code XML is 'the current and official electronic record'; asks caching, blocks abuse. |
| Vermont | https://legislature.vermont.gov/statutes | per-section HTML | no | no | 'Vermont Statutes Online is an unofficial copy of the VSA'; no bulk. |
| Virginia | https://law.lis.virginia.gov/vacode ; LIS Developers Portal: lis.virginia.gov/developers | JSON/XML/CSV web service incl. section text; per-section HTML; CSV per title | yes - LIS/Law API (register key; JSON+XML+CSV) | yes | Most developer-friendly: titles/chapters/sections + text via web service; online code excludes Michie-copyrighted annotations. |
| Washington | https://app.leg.wa.gov/rcw/ | per-section HTML | no (free Legislative Web Services cover bills/RCW-affected sections, not full RCW text) | no | RCW text only on web pages; bulk feasible only by scraping. |
| West Virginia | https://code.wvlegislature.gov/ | per-chapter HTML; chapter PDFs; 'Code Entire' single listing | no | partial | Fixed chapter PDF/HTML URLs; no structured bulk. |
| Wisconsin | https://docs.legis.wisconsin.gov/statutes | per-chapter HTML and PDF | no | partial | Chapters published Oct 1 annually, certified under s.35.18; no API. |
| Wyoming | https://statutes.wyoleg.gov/ (via wyoleg.gov; LexisNexis Free Public Access) | per-section HTML | no | no | W.S.A. online provided for non-commercial use by LexisNexis; no bulk. |

## Ingest guidance (House of Ma'at rules applied)

- **Ingest full text where license is clear:** CA (public domain by Gov. Code s.10248.5), DC (Council-published XML), UT (official XML record; respect ~daily cache guidance), IA/Mi (per-chapter XML), VA (web service; excludes Michie-copyrighted annotations), IN/KS/NY/ND (API terms permitting).
- **Pointer + summary + elements instead:** states whose annotations are vendor-copyrighted (GA, MS, TN, WY, AR, CO, MD via LexisNexis) or that assert copyright in the compiled web copy (FL).
- **License caution:** a third-party CC0 dataset label (e.g. docketx/us-statutes-full) does not waive a state's asserted copyright in annotations — continue applying the source-registry rules.
- **Freshness varies wildly:** Michigan per-chapter XML dates range 2021–2026; Illinois FTP updates ~annually (fall); Oregon is edition-based (next ~2028). Record a read date per state.

Sources: each state's official legislature/agency site listed above; Vaquill verified 19-state guide (Oct 2026); MayaClerk Open Law collection (Dec 2026) used only as corroboration for ND and CA download URLs.
