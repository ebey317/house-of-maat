# State / Source Constraints Audit — 2026-12-25

Read-only audit of license/terms constraints for pending legal sources.
Machine-readable companion: `/tmp/state_constraints.csv`.
Verdict scale: **clear-to-ingest-full-text** / **official-but-confirm-redistribution** /
**do-not-ingest-full-text** (pointer + summary only).

## (a) CourtListener / Free Law Project — RESOLVED

Terms page retrieved: https://courtlistener.com/terms (redirects to
wiki.free.law mirror; "Last modified: August 5, 2026").

- **Opinions: clear-to-ingest-full-text.** The Terms acknowledge "judicial
  opinions, motions, and other filings are generally in the public domain."
  Redistribution is contemplated, not prohibited: "Attribute honestly. If
  you republish or display our data, do not present it in a way that suggests
  Free Law Project produced, endorsed, or verified an AI-generated analysis
  of it." Binding restrictions: no FCRA use (credit, insurance, employment,
  housing eligibility), no unlawful use, keep attribution honest. Bulk data
  is published openly. Caveat: the Terms warn some *filings* contain
  "third-party copyrighted works, such as books and articles, that may
  retain copyright protection" — so opinion text is fine, but embedded
  attachments inside opinions need per-document care.
- **RECAP dockets: official-but-confirm-redistribution.** Yes, the dockets are
  a separate matter from opinions. The Terms contain **no explicit license or
  redistribution grant for docket entries or PACER-derived documents**; FLP
  only requires submitters to warrant they had the legal right to upload.
  Docket sheets themselves are factual court records (safe under the
  government-edicts principle), but embedded motion/attachment PDFs may carry
  third-party copyright. Bulk-ingesting RECAP docket metadata/text is
  defensible; bulk-ingesting embedded documents without screening is not.
  Confidence: medium — no explicit redistribution statement for RECAP
  content on the terms page.

## (b) docketx/us-regulations (CFR) — RESOLVED, clear-to-ingest-full-text

Dataset page and README retrieved:
https://huggingface.co/datasets/docketx/us-regulations

- `license: cc0-1.0` in dataset metadata; README: "The Code of Federal
  Regulations is a work of the **United States Government** … and is **in the
  public domain** in the United States. Every row carries
  `license: public-domain-government-work`. No claim of copyright is made
  over this compilation."
- Source is GPO bulk XML (govinfo.gov/bulkdata/ECFR), not the eCFR's
  robots-disallowed endpoints. Raw operative text, 219,061 sections +
  3,706 appendices, all 49 titles, pull date 2026-09-11.
- This is sound twice over: CC0 from the dedicator **and** the underlying
  work is federal government public domain (17 U.S.C. § 105). Confidence:
  high. Update registry row from "to verify" → CC0-1.0 / public-domain.

## (c) Indiana Code — official-but-confirm-redistribution (still)

- Official sources confirmed: in.gov/legislative/ic/code (browse) and
  iga.in.gov/laws/ic/downloads — bulk ZIP of the whole Code in PDF+HTML is
  publicly offered ("The ZIP file, suitable for off-line viewing, contains
  documents in both HTML and PDF formats"), so bulk access is clearly
  intended.
- **No public-domain, copyright, or redistribution statement could be
  found.** The old IN.gov portal terms URL (in.gov/portal/terms_of_use.htm)
  is now 404; no terms/legal notice page on iga.in.gov was discoverable.
  The Indiana Code is unannotated operative text (government-edict public
  domain is the likely legal position), but per the repo rule "do not ingest
  where rights are unclear," full-text ingest stays **blocked pending an
  explicit statement** — try contacting LSA/IGA HelpDesk (HelpDesk@iga.in.gov)
  or capturing any ZIP-embedded notice. Verdict: official, bulk offered,
  rights statement NOT captured → confirm redistribution first.

## (d) Wisconsin Statutes — official-but-confirm-redistribution (still)

- Official/certified status confirmed (prefaces page,
  docs.legis.wisconsin.gov/statutes/prefaces): "The Wisconsin Statutes and
  Annotations on this website are published under s. 35.18 (1) (b), stats.;
  are certified under s. 35.18 (2) (b), stats.; and are prima facie
  evidence that they are the Wisconsin Statutes 'as they purport to be'
  under s. 889.01, stats." Published by the Legislative Reference Bureau.
- **No copyright or redistribution statement found** anywhere on the statutes
  site (about-the-statutes help page likewise silent). Note the publication
  includes LRB-prepared **annotations** ("section histories,
  cross-references, interpretative notes…") — LRB-prepared annotation text
  is the risk zone; the statute text itself is operative law. If ingested,
  take raw section text only, drop annotations. Verdict: official, terms NOT
  captured → confirm redistribution first.

## (e) Ohio Revised Code / Administrative Code — official-but-confirm-redistribution (still)

- About page retrieved (https://codes.ohio.gov/about): "Ohio law designates
  the Director of the Legislative Service Commission as the codifier… (R.C.
  103.05 and 103.131). … LSC's electronic publication of the Revised Code
  and the Administrative Code are official publications (R.C. 149.21 and
  149.22)." Useful finding: "This website publishes the Revised Code
  **without annotations**" and the OAC "without annotations" — so the
  third-party-annotation copyright concern does not apply to LSC's own
  publication.
- **Bulk-redistribution terms still not stated.** The About page says nothing
  about copyright or permitted reuse; no disclaimers/terms page found on
  codes.ohio.gov. Verdict: official (high confidence on officialness),
  medium on redistribution → confirm bulk redistribution before ingest. Ohio
  is the strongest candidate to ask LSC directly (or check their bulk-data /
  vendor licensing terms) since annotations are already absent.

## (f) General rule — does a third party's CC0 dataset cover other states?

**No.** A CC0 dedication (like `docketx/us-statutes-full`) is effective only
to the extent *the dedicator holds rights* — it waives the dedicator's own
compilation/selection rights, if any, and that is all ("No claim of copyright
is made over this compilation"). It cannot:
- release a **state's** asserted copyright in text the third party never
  owned (e.g., a state claiming copyright in annotated codes or
  LRB-prepared annotations), nor
- extend to **states not included in the dataset** at all.

So each state's own terms govern that state's text. For the seven states in
the docketx statutes dataset, the operative section text is
`public-domain-edict-of-government` and CC0 from the dedicator — the
combination is what makes it safe. For IN / WI / OH, the state's own silence
or unstated terms is the controlling fact and no third-party label cures it.

## Verdict summary

| Item | Verdict | Confidence |
|---|---|---|
| CourtListener opinions | clear-to-ingest-full-text | high |
| CourtListener RECAP dockets (embedded docs) | official-but-confirm-redistribution | medium |
| docketx/us-regulations (CFR) | clear-to-ingest-full-text | high |
| Indiana Code | official-but-confirm-redistribution | medium |
| Wisconsin Statutes | official-but-confirm-redistribution | medium |
| Ohio ORC/OAC | official-but-confirm-redistribution | medium-high |
| States not in a CC0 dataset | governed by each state's own terms — do not rely on third-party CC0 | high |
