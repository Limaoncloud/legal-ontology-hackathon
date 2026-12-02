# Knowledge data

Every CSV in this folder is extracted from the know-how PDFs in `documents/` by [`tools/extract_knowhow.py`](../../tools/extract_knowhow.py). None is written directly by the data generator.

The same extractor writes the reference extractions (terms of engagement, precedent clause positions, clause uses and lessons) to [`evaluation/reference_extractions`](../../evaluation/reference_extractions). They are not inputs to the knowledge Lakehouse: participants extract those tables from the PDFs themselves in notebook 02, and use the reference extractions to check their rows or, if they get stuck, load them instead. This README covers both sets of files.

| File | Rows | Extracted from |
|---|---|---|
| `knowhow_documents.csv` | 74 | Every PDF: its title, the client and matter it names, the names of the sector, work type and jurisdiction it states, its owner and review date, plus its library folder, file name, page count and checksum. Notebook 01 adds the NOSLegal codes: see [NOSLegal codes for the documents](#noslegal-codes-for-the-documents) |
| `sector_mappings.csv` | 34 | Appendix A of the sector tagging guide, `KH-PN-005` |
| `market_place_map.csv` | 8 | Appendix B of the sector tagging guide |
| `market_sector_map.csv` | 8 | Appendix B of the sector tagging guide |

## Where each value comes from

* **The document text.** Amounts, dates, positions, notes, lessons, owners and review dates, as printed.
* **The file.** Document id (the start of the file name), library (the folder it sits in), page count and SHA-256 checksum.
* **Lookups.** Client names and matter numbers become IDs through `data/finance/clients.csv` and `matters.csv`. NOSLegal sector, work type and place names are checked against the official v4.02 files in `data/noslegal-taxonomy/v4` and written with the taxonomy's spelling: as names in `knowhow_documents.csv`, and as codes in the reference extractions. The extractor stops if a name or number is not found.
* **Library settings,** set once per library as SharePoint would hold them:

| Library | Document type | Owner if the document names none |
|---|---|---|
| Terms of Engagement | Terms of engagement | Risk and Compliance |
| Precedent Clauses | Precedent clause | Knowledge team |
| Practice Notes | Practice note | Knowledge team |
| Matter Close-out Notes | Matter close-out note | Matter team |

`status` is `Current` for every document. `sharepoint_url` opens the file on the KnowHow SharePoint site: the site's document library, `https://microsofteur.sharepoint.com/sites/knowhow-8cae1c/Shared%20Documents`, then the folder and the file name. The links open only for people who have access to that site.

A value a document does not state is left blank:

* Engagement letters carry no sector tag, so `sector_name` is blank for them. Reach the sector through the client.
* Precedents and practice notes that apply to all sectors, work types or jurisdictions leave that name blank.
* An engagement letter's `effective_from` and `last_reviewed_on` are the date of the letter.
* Close-out notes have no review date.

## NOSLegal codes for the documents

`knowhow_documents.csv` holds names, as SharePoint library columns would. Notebook 01 turns them into the NOSLegal codes the ontology joins on, and writes `lh_knowledge.knowhow_documents` with the codes in place of the names:

| In the CSV | In the table | How notebook 01 sets it |
|---|---|---|
| `sector_name` | `sector_code` | Looked up in the NOSLegal sectors (facet 5) |
| `work_type_name` | `work_type_code` | Looked up in the NOSLegal work types (facet 1) |
| `jurisdiction_name` | `jurisdiction_code` | Looked up in the NOSLegal places (facet 6), which include the England and Wales, Scotland and Northern Ireland jurisdictions |
| `library` | `info_type_code` | The NOSLegal information type (facet 8) set for the library, below |

Names are matched ignoring case. A name used at two levels takes the more specific code (v4.02 has *Education* as a sector and as its only sub-sector). A blank name leaves the code blank. The notebook stops and lists any name it cannot match, for example one that a later taxonomy release has renamed.

| Library | NOSLegal information type | Why |
|---|---|---|
| Terms of Engagement | `inf-5` Administrative material | NOSLegal lists engagement letters as an example |
| Precedent Clauses | `inf-1` Legal document | Wording intended to have legal effect; NOSLegal's worked examples class an approved template as a legal document |
| Practice Notes | `inf-2` Legal analysis | Material describing or applying the law |
| Matter Close-out Notes | `inf-4` Process material | A record of how the work was done: positions agreed and lessons learned |

The information type is set per library, as a SharePoint library or content type would hold it. Some practice notes, such as the due-diligence checklist `KH-PN-002`, are closer to process material. To classify documents one by one, add a column to the CSV and use it in notebook 01 in place of the library setting.

## The sector and market mappings

The finance system records each matter under one of the firm's own 12 sectors (the business development pick-list used when a matter is opened) and, for some matters, a matter market. The ontology joins everything on NOSLegal codes. These three files, read from the appendices of the sector tagging guide `KH-PN-005`, say which NOSLegal sector or place each firm sector and market corresponds to. Challenge 3, *One sector language* (optional), is built on them.

| File | What it maps | Used by |
|---|---|---|
| `sector_mappings.csv` | The firm's sectors to NOSLegal sectors: the knowledge team's crosswalk (Appendix A) | The `SectorMapping` entity type and the `MappingFromFirmSector` and `MappingToSector` relationships. Notebook 03, which scores its AI-proposed mappings against the Approved rows. Questions Q302 and Q305 (rule R6) |
| `market_place_map.csv` | The six place markets, such as Scotland and Middle East, to NOSLegal places (Appendix B) | The `MarketIsPlace` relationship. Question Q306 (rule R7) |
| `market_sector_map.csv` | The other five markets (three sectors, a client segment and a theme), such as Renewables and Data Centres, to NOSLegal sectors (Appendix B) | The `MarketIsSector` relationship (rule R7) |

Notebook 01 loads all three into `lh_knowledge` and checks that every firm sector, NOSLegal sector and place code in them exists (4 of its 23 reference checks). Questions that report by NOSLegal sector, such as Q301, Q304 and Q307, do not use these files: they use the NOSLegal sectors recorded against each matter in `data/finance/matter_sectors.csv`.

### Columns in `sector_mappings.csv`

| Column | Meaning |
|---|---|
| `mapping_id` | Row reference in Appendix A, `SM001` to `SM034` |
| `firm_sector_code` | The firm sector, from `data/finance/firm_sectors.csv`. `FS99` General / Unassigned is not a sector and has no rows |
| `noslegal_sector_code` | The NOSLegal sector it maps to, top level or sub-sector |
| `match_type` | How the two scopes compare. **Exact**: the same scope (3 rows, such as Real Estate and NOSLegal Real estate). **Includes**: the NOSLegal sector sits within the firm sector, which is broader (26 rows, such as Telecoms within TMT). **Overlaps**: the NOSLegal sector is shared with another firm sector, so this firm sector covers only part of it (5 rows, such as hotels, which both Consumer & Retail and Sport & Leisure claim) |
| `is_primary` | `True` for the main NOSLegal sector of the firm sector, exactly one per firm sector (11 rows). Every Exact row is primary and no Overlaps row is. Use it when a firm sector has to be shown as a single NOSLegal sector. It is not the same as `is_primary` in `matter_sectors.csv`, which marks the one sector a matter's fees and hours are reported under (rule R5) |
| `confidence` | The reviewers' confidence, from 0 to 1, that the mapping is right. It tracks the match type: 0.90 to 0.95 for Exact rows, 0.75 to 0.95 for Approved Includes rows, 0.60 for Approved Overlaps rows and 0.50 for the two Proposed rows. It is for reviewers only: no business rule or question filters on it |
| `status` | `Approved` (32 rows) or `Proposed` (2 rows). Report from Approved rows only (rule R6) |
| `rationale` | Why the mapping exists, as written in the guide |
| `proposed_by`, `reviewed_by`, `reviewed_on` | Who proposed the row, who reviewed it and when. The review columns are blank for the Proposed rows |

Notebook 03 writes its AI proposals to `sector_mappings_ai_proposed` with the same columns. There, `match_type` and `confidence` are the model's judgement, `is_primary` is always `False`, `status` is `Proposed`, and a `similarity` score is added.

### Columns in the market maps

| File | Columns |
|---|---|
| `market_place_map.csv` | `market_code`, from `data/finance/firm_markets.csv`, and `place_code`, a NOSLegal place |
| `market_sector_map.csv` | `market_code` and `sector_code`, a NOSLegal sector |

A market can map to more than one code: Middle East maps to AE, QA and SA, and Data Centres to three sectors. Each market's kind (`Place`, `Sector`, `Client segment` or `Theme`) is in `firm_markets.csv`. As the guide puts it, markets that are places map to NOSLegal places, and the rest map to NOSLegal sectors. Never report a market as if it were a sector (rule R7).

## Checks and review status

The extractor checks each document as it reads it, and stops with the file name and the reason on anything it cannot read:

* Every NOSLegal name or code resolves, and every code printed beside a name matches it.
* The client and matter a document names match the finance lists. Each matter belongs to that client, and the matter name matches.
* Each precedent has a standard, fallback and walk-away position.
* Every precedent position used in a close-out note exists in the precedent library.
* Every crosswalk row names a known firm sector and a known NOSLegal sector.

The reference extractions it writes are marked `Reviewed`. In notebook 02, participants do the same extraction with Fabric AI functions; their rows are marked `Provisional` and scored against the reference extractions.

The extractor is rule-based. It knows the layout of the firm's templates, so it is exact on these documents but will stop on a document in a different layout. For documents in other layouts, use AI extraction (notebook 02).

## Rebuilding

From `tools`, run `python extract_knowhow.py`. Options:

* `--documents`, `--taxonomy`, `--finance`, `--out` and `--reference-out` change the folders. `--reference-out` defaults to `evaluation/reference_extractions`.
* `--site-url` sets the address that every `sharepoint_url` starts with. The default is the KnowHow site's document library. If you put the PDFs on another site, keep the four folder names and pass that site's library address, for example `--site-url https://<tenant>.sharepoint.com/sites/<site>/Shared%20Documents`.
