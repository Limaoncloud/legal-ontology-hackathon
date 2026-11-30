# Ontology hackathon: joining legal know-how and finance data with NOSLegal and Fabric IQ

| | |
|---|---|
| **Audience** | A law firm data team (with knowledge team guests) |
| **Format** | Virtual, one day, 10:00-16:00. Morning: ontology introduction and best practices. Afternoon: hack. Each participant works independently in their own workspace. |
| **Scenario** | Contoso Legal LLP, a fictional UK-headquartered law firm, keeps know-how (engagement letters, precedent clauses, practice notes, close-out notes) in SharePoint and time recording and billing in its practice management system. Nobody can join the two. |
| **Taxonomy** | NOSLegal v4.02 (open source, Apache 2.0): sectors, places (including the England and Wales, Scotland and Northern Ireland jurisdictions), work types, participant types for clients, information types for documents |
| **Status** | Draft for rehearsal. Ontology, data agent and AI functions features used here are in preview and can change. |

All client, matter, people and financial data is fictional. Client names are Microsoft fictitious company names or invented.

## Why this scenario

Law firms typically have two silos. Matters, time recording and fees billed are structured data that the data team reports on. Know-how, such as the terms of engagement agreed with each client, precedent clauses and lessons from past matters, sits in SharePoint with the knowledge team, and the data team has no visibility of it. The firm also has its own sector and "matter market" pick-lists, which are used interchangeably and drift over time.

The hackathon shows how an ontology, built on an open-source taxonomy, becomes the shared business language that joins the silos:

* **One sector language:** map the firm's own sectors to NOSLegal and report on the open-source definitions.
* **Know-how as data:** extract exactly what is needed from engagement letters (fee caps, discounts, billing frequency, liability caps, governing law) and add it as attributes.
* **Learn from past matters:** when a new matter comes in, find similar matters with their hours, fees, agreed clause positions and lessons.
* **Prove it:** measure whether the ontology and business rules make a data agent's answers more accurate.

## What is in the pack

| Folder | Contents |
|---|---|
| `data/finance` | 26 clients, 62 matters, 89 matter-sector tags, 35 fee earners, 8,895 time entries, 414 bills, 36 financial periods (FY = 1 May to 30 April), 538 matter x period financial rows, the firm's 12 sectors and 11 matter markets |
| `data/knowledge` | `documents/` with the 74 know-how PDFs in four libraries, and the CSVs extracted from them: SharePoint manifest, sector crosswalk (34 rows) and market maps |
| `data/noslegal-taxonomy/v4` | The published NOSLegal v4.02 CSVs (see the README in that folder); the notebooks read them as they are |
| `ontology` | `contoso-legal-full.rdf` (15 entity types, 33 relationship types) and one smaller RDF per challenge, `bindings.md`, `business-rules.md` |
| `notebooks` | `01_load_lakehouses`, `02_extract_knowhow_ai_functions`, `03_sector_mapping_ai`, `04_evaluate_agents` |
| `agent` | Agent and data source instructions, example queries |
| `evaluation` | `question_bank.csv` (19 questions with expected answers), `expected_answers.md`, and `reference_extractions/`: the reviewed answer key for the know-how you extract from the PDFs (38 engagement terms, 36 precedent clause positions, 22 clause uses, 38 lessons). Notebook 02 scores your extraction against it and can load it if you get stuck |

## Part 0 - Setup (facilitators before the day; participants can rerun)

1. **Capacity and tenant settings.** You need a Fabric capacity and a Fabric administrator to enable the tenant settings for ontology (preview) items and data agents. AI functions also need *Users can use Copilot and other features powered by Azure OpenAI* and, depending on region, cross-geo processing. No Azure AI resources are required: AI functions use Fabric's built-in AI endpoint and consume capacity.
2. **One workspace per participant**, assigned to the capacity. Create two Lakehouses with **Lakehouse schemas** enabled: `lh_knowledge` and `lh_finance`.
3. **Know-how documents.** Either upload `data/knowledge/documents` to `lh_knowledge/Files/knowhow`, or (to show the real pattern) put the four libraries on a SharePoint site and create a **OneDrive or SharePoint shortcut** named `knowhow` under `lh_knowledge/Files`. The shortcut needs read access to the site for the connection identity. The `sharepoint_url` links in `knowhow_documents.csv` open the same PDFs on the facilitators' KnowHow site (`https://microsofteur.sharepoint.com/sites/knowhow-8cae1c`), so they work only for people with access to it.
4. **Inputs.** Upload NOSLegal CSVs from `data/noslegal-taxonomy/v4` to `lh_knowledge/Files/workshop/input/`: `taxonomy/`, Upload data/finance/*.csv to `lh_knowledge/Files/workshop/input/`: `finance/`, upload `data/knowledge/*.csv` to `lh_knowledge/Files/workshop/input/`: `knowledge/` and upload  `evaluation/question_bank.csv` and the `evaluation/reference_extractions` folder, keeping its name to `lh_knowledge/Files/workshop/input/`: `evaluation/`.
5. **Run `01_load_lakehouses`** with `lh_knowledge` attached as the default Lakehouse. It parses the NOSLegal files as published (and logs two data-quality fixes it applies to v4.02: a mistyped parent code and an unquoted comma), tags the 74 know-how documents with NOSLegal codes (the sector, work type and jurisdiction names each document states become codes, and each library gets its NOSLegal information type), validates 23 cross-silo references and writes 7 tables to `lh_knowledge` and 10 to `lh_finance`. It does not load the know-how itself: you extract that from the PDFs in Challenges 2 and 3.

**Checkpoint 0:** both SQL analytics endpoints list their tables; `lh_knowledge.knowhow_documents` has 74 rows.

## Part 1 - Pick a challenge

Choose one challenge for the afternoon. Each starts from checkpoint 0, so nobody depends on anyone else. Challenge 4 can be added once you have an agent working.

| Challenge | Business question | You will use | Typical time |
|---|---|---|---|
| 1 One sector language | How do our sectors map to NOSLegal, and what do fees look like on the open-source definitions? | Notebook 03, slice 1 RDF, data agent | 90 min |
| 2 Terms of engagement as data | Which capped-fee matters are about to breach their cap? Which clients are billed behind their terms? | Notebook 02 part A, slice 2 RDF, data agent | 90 min |
| 3 Learn from past matters | A new matter comes in: what did similar matters take, what did we agree and what did we learn? | Notebook 02 parts B and C, slice 3 RDF, data agent, optional AI Search | 90 min |
| 4 Prove it | Does the ontology, with business rules, improve answers? | Notebook 04, three agents and all the know-how tables | 45 min |

### The know-how tables: you generate them from the PDFs

Notebook 01 does not load the terms of engagement, precedent clauses, clause uses or lessons. In Challenges 2 and 3 you extract them from the PDFs with notebook `02_extract_knowhow_ai_functions`: part A reads the engagement letters (Challenge 2), parts B and C the precedents and close-out notes (Challenge 3). Each part scores your rows against the reference extractions and saves them as a `*_ai` table for review. When you are happy with them, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell: it checks every reference and writes the tables the ontology binds to.

> **Struggling to generate the data from the PDFs?** Use the reference extractions in `evaluation/reference_extractions`. They are the reviewed answer key, extracted from the same PDFs: 38 engagement terms, 36 precedent clause positions, 22 clause uses and 38 lessons. Set `USE_REFERENCE_EXTRACTIONS = True` in notebook 02 and run it: it skips the AI and writes them to the same tables, so you can carry on with the ontology. You can also open the CSVs to compare them with your own rows.

## Common steps for challenges 1 to 3: build the ontology slice

1. In your workspace select **+ New item > Ontology**, name it (for example `onto_c1_sectors`) and select **Import ontology**. Browse to your challenge's RDF in `ontology/` and **Start import**. Download the import log before closing the summary. Import works only into an empty ontology.
2. For each entity type, open **Bind data**, choose the table from `bindings.md` and map the properties (names match the column names). Set the key property listed in `bindings.md`.
3. For each relationship type, turn **Use mapping table** on and use the mapping table and *Match with* columns from `bindings.md`.
4. Add the business rules your challenge needs from `business-rules.md` (**+ Add > Rule**) and link the concepts.
5. Test in the **Ontology agent** (Plan mode) with one of your hero questions and read the reasoning.
6. Create a **data agent**, switch **Runtime** to **Preview**, add the ontology as a source, and paste the instructions from `agent/agent-instructions.md` (Block A first; add Block B later to see the difference).

Tip: if the agent says there is no data straight after you add the ontology, wait a few minutes and ask again.

## Challenge 1 - One sector language

*Firm sectors were defined by business development and consolidated over time. Hotels sit in two firm sectors, Transport & Logistics was merged into Infrastructure & Projects, and some matters were opened as General / Unassigned. Matter markets mix places, sectors and client segments.*

1. Run **`03_sector_mapping_ai`**. It scores every firm sector against every NOSLegal sector with `ai.similarity`, asks the model to judge the top candidates (Exact, Includes, Overlaps, Not related) with `ai.generate_response`, compares the proposals with the knowledge team's approved crosswalk, and classifies the matter markets with `ai.classify`. Proposals are saved as `sector_mappings_ai_proposed` with status Proposed.
2. Discuss the differences: which mappings would you approve? Where is the open-source description better than the firm's?
3. Build the slice from `ontology/contoso-legal-challenge-1-sector-alignment.rdf` (9 entity types, 12 relationship types). Add rules R1, R2, R5, R6 and R7.
4. Ask the hero questions **Q101 to Q108** from `evaluation/question_bank.csv`. Compare with `evaluation/expected_answers.md`.

**Checkpoint 1 (Q104):** FY26 fees billed for matters whose primary NOSLegal sector is Hotels and accommodation services total **£190,662**, split between Consumer & Retail (£96,216) and Sport & Leisure (£94,446). One open-source sector, two firm sectors.

Stretch: bind `FirmMarket` and `Place` and ask Q106; add `ClientRecordedUnderFirmSector` from the full model and look for clients whose CRM sector disagrees with their matters.

## Challenge 2 - Terms of engagement as data

*Every client has framework terms; some matters have their own letter. The terms live in PDFs that only the knowledge team reads.*

1. Run **`02_extract_knowhow_ai_functions`** (part A; set `EXTRACT_CLAUSES_AND_LESSONS = False` if you are only doing this challenge). It reads the 38 engagement letters directly from PDF with `ai.extract`, normalises money (for example £180k, £10m) and governing law (English law, Scots law), checks that the quoted fee clause appears in the letter and scores each field against the reference extractions. Results go to `engagement_terms_ai`.
2. Review the mismatches. When you are happy with the rows, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell. It writes `engagement_terms` and `matter_applicable_terms`, which should have 62 rows. Struggling? Set `USE_REFERENCE_EXTRACTIONS = True` and run the notebook to use the reference extractions instead.
3. Build the slice from `ontology/contoso-legal-challenge-2-terms-of-engagement.rdf` (7 entity types, 9 relationship types). Add rules R1 to R4, R8 and R10.
4. Ask **Q201 to Q206**.

**Checkpoint 2 (Q201):** at 30 November 2026, two open capped-fee matters are at or above 90% of their cap: *Adjudication - Riverside Tower final account* (cap £75,000, billed £65,480, WIP £17,118, 110.1%: over cap) and *Kessock Bank offshore wind - project finance* (cap £180,000, billed £158,642, WIP £12,761, 95.2%). If your answer differs, compare your `engagement_terms` rows for those two matters with `evaluation/reference_extractions/engagement_terms.csv`.

Stretch: pick the field with the lowest accuracy in part A, improve its label description or its normalisation, run part A again and compare the scores.

## Challenge 3 - Learn from past matters

*A partner asks: "We've been instructed on an M&A deal in renewable electricity under Scots law. What did similar deals take, what did we agree, what went wrong?"*

1. Run **`02_extract_knowhow_ai_functions`** (parts B and C; set `EXTRACT_TERMS = False` if you are only doing this challenge). Part B reads the 12 precedents and part C the 18 matter close-out notes with `ai.generate_response` and a JSON schema, and each is scored against the reference extractions. Review the rows: did the model invent a clause position or miss a lesson? Then set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell to write `precedent_clauses`, `clause_uses` and `matter_lessons`. The last cell leaves out any clause use that points at a position the precedent library does not have. Struggling? Set `USE_REFERENCE_EXTRACTIONS = True` and run the notebook to use the reference extractions instead.
2. Build the slice from `ontology/contoso-legal-challenge-3-matter-intelligence.rdf` (9 entity types, 10 relationship types). Add rules R5 and R9.
3. Ask **Q301 to Q305**, starting with Q301. Then rephrase in the partner's own words, for example "onshore wind acquisition in Scotland".
4. Look at how the agent uses the NOSLegal hierarchy: Building and Infrastructure roll up to Construction (Q302), and Electricity (renewable) sits under Energy supply.

**Checkpoint 3 (Q301):** the two similar closed matters are *Acquisition of Ardmore Hill onshore wind farm* (583.2 hours, £204,601 billed; Scots warranty limitations at the fallback position, grid long-stop at the standard position) and *Acquisition of Corran Ridge wind portfolio* (719.8 hours, £252,300 billed; warranty standard, grid long-stop fallback).

Stretch: index `Files/knowhow` in Azure AI Search and add it to the same agent (see `agent/agent-instructions.md`), then ask a narrative question such as "What does our practice note say about effort on onshore wind acquisitions in Scotland?" alongside the numbers.

## Challenge 4 - Prove it

1. Make sure all five know-how tables are in `lh_knowledge`: run notebook 02 with all three parts and promote your rows, or run it with `USE_REFERENCE_EXTRACTIONS = True`. The expected answers are computed from the reference extractions.
2. Create and publish three agents as described in `agent/agent-instructions.md`: `agent_lakehouses`, `agent_ontology` and `agent_ontology_rules`.
3. Run **`04_evaluate_agents`**. It runs the question bank through the Fabric data agent evaluation SDK with a critic prompt tuned for amounts, codes and names, and shows accuracy per configuration.
4. Look at the failures and the `tests_business_rule` column. Typical patterns: the financial year treated as a calendar year (R1), WIP added up across periods (R3), multi-sector matters double counted (R5), markets reported as sectors (R7).

## Show and tell (5 minutes each)

* The three questions you answered and how you checked them.
* What made the difference: the taxonomy, a relationship, a rule, a synonym or the extraction.
* What the firm would need to do for real: data owners, SharePoint access, review workflow for extracted terms, who approves the sector crosswalk.

## Known issues and tips

* Ontology import works only into an empty ontology item. Review the import summary before closing it.
* A data agent does not currently work with an ontology that uses semantic models for binding: bind to Lakehouse tables, as here.
* Add "Support group by in GQL" to agent instructions to help aggregation.
* Multimodal AI functions read PDF, images and text files, not Word: convert .docx to PDF or extract text first.
* AI functions consume capacity: notebook 02 reads up to 68 PDFs. The progress bar's stats mode estimates CU use; `USE_REFERENCE_EXTRACTIONS = True` skips the AI calls entirely.
* If notebook 02 raises `RuntimeError: This event loop is already running`, rerun its setup cells: the installation cell includes `nest_asyncio`, and the imports cell calls `nest_asyncio.apply()` before importing the pandas AI functions. Installing packages can restart Python, so rerun the notebook from the top after installation. See the [pandas AI functions runtime compatibility guidance](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/runtime-2-0-workarounds#configure-pandas-ai-functions).
* If notebook 02 raises `DeploymentConfigNotFound` from `/openai/responses`, rerun its imports/setup cell: it explicitly selects `gpt-5-mini` and the Responses API using the [Fabric Runtime 2.0 compatibility settings](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/runtime-2-0-workarounds#configure-pandas-ai-functions). Older runtime defaults can select an unavailable deployment such as `gpt-4.1-mini`. Keep `api_type="responses"` for `column_type="path"`: file-based PDF input does not support `chat_completions`. If the error persists with these settings, ask the Fabric administrator to check AI endpoint availability and tenant settings.
* Why AI functions? They need no Azure resources, so everyone can run them in their own workspace. For production, the firm should consider Azure Content Understanding, which reads Word files and returns a confidence score and source location for every field: see `docs/extraction-options.md`.
* Stuck generating the data from the PDFs? Use the reference extractions in `evaluation/reference_extractions`, as described under Part 1.
