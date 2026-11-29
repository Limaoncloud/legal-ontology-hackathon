# NOSLegal taxonomy v4.02 files

This folder holds the four files from the open-source [NOSLegal taxonomy](https://www.noslegal.org/resources/the-taxonomy/) (v4.02, May 2026 release) that notebook `01_load_lakehouses` reads. They are included unchanged, so there is nothing to download: upload all four to `lh_knowledge/Files/workshop/input/taxonomy/` before you run the notebook (lab guide, Part 0, step 4).

| File | Facet | Loaded into |
|---|---|---|
| `v4.02_1.0_work_types.csv` | 1 - Work types | `lh_knowledge.noslegal_work_types` (entity type `WorkType`) |
| `v4.02_5.0_sectors_core .csv` | 5 - Sectors (core). Note the space before `.csv` in the published file name | `lh_knowledge.noslegal_sectors` (entity type `Sector`) |
| `v4.02_6.0_places_core.csv` | 6 - Places (core) | `lh_knowledge.noslegal_places`: countries, plus the EMEA, APAC and AMER regions (entity type `Place`) |
| `v4.02_6.5_xp_legal_system_subdivisions.csv` | 6 - Places extension: legal system subdivisions | `lh_knowledge.noslegal_places`: jurisdictions such as England and Wales (`GB-EAW`), Scotland (`GB-SCT`) and Northern Ireland (`GB-NIR`) |

## Keep the files as published

The notebook finds each file by name pattern (`*1.0_work_types.csv`, `*5.0_sectors_core*.csv`, `*6.0_places_core.csv`, `*6.5_xp_legal_system_subdivisions.csv`) and expects exactly one match, so keep the names and don't put other versions of these files in the same folder. Don't open and re-save them in Excel either: that can change the encoding of accented place names and the quoting of fields that contain commas.

## Known issues in v4.02, handled by the notebook

The files are left as published; the notebook deals with these issues in memory when it loads them.

| File | Issue as published | What the notebook does |
|---|---|---|
| Sectors | `sec-wtw-2` (Waste disposal) has the parent code `sect-wtw` instead of `sec-wtw` | Corrects the parent and lists the fix in its output |
| Sectors | `sec-pro-1` (Lawyers) and `sec-pro-2` (Accountants) have an unquoted comma in the NACE code (`691,692` and `692,693`), which pushes the NACE name one column to the right | Rejoins the NACE code, moves the name back and lists the fix in its output |
| Legal system subdivisions | Two headings are misspelt: `Legal system subivision code` and `Leagl system subdivision name` | Accepts both the published and the correct spelling |
| Places | The `Alt code` headings contain line breaks | Treats line breaks and repeated spaces in headings as single spaces |

## Moving to a later release

Replace the four files with the new release's CSVs, keeping names that match the patterns above, and change `TAXONOMY_VERSION` in notebook `01`. Before it writes any tables, the notebook checks that every sector, work type and place code used by the hackathon data exists, and stops with the missing codes if any are not found. It also looks up the sector, work type and jurisdiction names in `data/knowledge/knowhow_documents.csv` to tag the know-how documents with codes, and stops with any name the new release does not contain.

## Information types

Facet 8, Information types, is not loaded from a file. Notebook `01` gives each know-how library its NOSLegal information type (`inf-1` Legal document, `inf-2` Legal analysis, `inf-4` Process material or `inf-5` Administrative material); see [`data/knowledge/README.md`](../../knowledge/README.md#noslegal-codes-for-the-documents).

## Source and licence

Published by noslegal at [github.com/noslegal/taxonomy](https://github.com/noslegal/taxonomy) (folder `2026.05 v4 noslegal release`, subfolder `v4 csv`). Copies are also in the starter repository, [fabric-ontology-hackathon](https://github.com/david-pizzi-msft/fabric-ontology-hackathon), folder `data/noslegal-taxonomy/v4`.

The NOSLegal taxonomy is open source under the Apache 2.0 licence. These files are redistributed unchanged.
