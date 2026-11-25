# Knowledge data

Every CSV in this folder is extracted from the know-how PDFs in `documents/` by [`tools/extract_knowhow.py`](../../tools/extract_knowhow.py). None is written directly by the data generator.

| File | Rows | Extracted from |
|---|---|---|
| `knowhow_documents.csv` | 74 | Every PDF: its title and the client, matter, sector, work type, jurisdiction, owner and review date it states, plus its library folder, file name, page count and checksum |
| `reference_extractions/engagement_terms.csv` | 38 | Sections 3 to 6 of each engagement letter: fee arrangement and amount, billing, payment terms, liability cap, governing law, and the fee clause word for word |
| `reference_extractions/precedent_clauses.csv` | 36 | The standard, fallback and walk-away positions in each of the 12 precedents |
| `reference_extractions/clause_uses.csv` | 22 | The "Precedent clauses used" bullets in the matter close-out notes |
| `reference_extractions/matter_lessons.csv` | 38 | The "Lessons learned" bullets in the 18 matter close-out notes |
| `sector_mappings.csv` | 34 | Appendix A of the sector tagging guide, `KH-PN-005` |
| `market_place_map.csv` | 8 | Appendix B of the sector tagging guide |
| `market_sector_map.csv` | 8 | Appendix B of the sector tagging guide |

## Where each value comes from

* **The document text.** Amounts, dates, positions, notes, lessons, owners and review dates, as printed.
* **The file.** Document id (the start of the file name), library (the folder it sits in), page count and SHA-256 checksum.
* **Lookups.** NOSLegal names printed in a document become codes through the official v4.02 files in `data/noslegal-taxonomy/v4`. Client names and matter numbers become IDs through `data/finance/clients.csv` and `matters.csv`. The extractor stops if a name or number is not found.
* **Library settings,** set once per library as SharePoint would hold them:

| Library | Document type | NOSLegal information type | Owner if the document names none |
|---|---|---|---|
| Terms of Engagement | Terms of engagement | inf-5 | Risk and Compliance |
| Precedent Clauses | Precedent clause | inf-1 | Knowledge team |
| Practice Notes | Practice note | inf-2 | Knowledge team |
| Matter Close-out Notes | Matter close-out note | inf-4 | Matter team |

`status` is `Current` for every document. `sharepoint_url` opens the file on the KnowHow SharePoint site: the site's document library, `https://microsofteur.sharepoint.com/sites/knowhow-8cae1c/Shared%20Documents`, then the folder and the file name. The links open only for people who have access to that site.

A value a document does not state is left blank:

* Engagement letters carry no sector tag, so `sector_code` is blank for them. Reach the sector through the client.
* An engagement letter's `effective_from` and `last_reviewed_on` are the date of the letter.
* Close-out notes have no review date.

## Checks and review status

The extractor checks each document as it reads it, and stops with the file name and the reason on anything it cannot read:

* Every NOSLegal name or code resolves, and every code printed beside a name matches it.
* The client and matter a document names match the finance lists. Each matter belongs to that client, and the matter name matches.
* Each precedent has a standard, fallback and walk-away position.
* Every precedent position used in a close-out note exists in the precedent library.
* Every crosswalk row names a known firm sector and a known NOSLegal sector.

Rows it writes are marked `Reviewed`. Notebook 02 does the same extraction with Fabric AI functions, marks its rows `Provisional` and scores them against these files.

The extractor is rule-based. It knows the layout of the firm's templates, so it is exact on these documents but will stop on a document in a different layout. For documents in other layouts, use AI extraction (notebook 02).

## Rebuilding

From `tools`, run `python extract_knowhow.py`. Options:

* `--documents`, `--taxonomy`, `--finance` and `--out` change the folders.
* `--site-url` sets the address that every `sharepoint_url` starts with. The default is the KnowHow site's document library. If you put the PDFs on another site, keep the four folder names and pass that site's library address, for example `--site-url https://<tenant>.sharepoint.com/sites/<site>/Shared%20Documents`.
