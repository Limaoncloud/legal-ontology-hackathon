# Ontology hackathon: joining legal know-how and finance data with NOSLegal and Fabric IQ

|                    |                                                                                                                                                                                                                                                            |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Audience** | A law firm data team (with knowledge team guests)                                                                                                                                                                                                          |
| **Format**   | Virtual, one day, 10:00-16:00. Morning: ontology introduction and best practices. Afternoon: hack. Each participant works independently in their own workspace.                                                                                            |
| **Scenario** | Contoso Legal LLP, a fictional UK-headquartered law firm, keeps know-how (engagement letters, precedent clauses, practice notes, close-out notes) in SharePoint and time recording and billing in its practice management system. Nobody can join the two. |
| **Taxonomy** | NOSLegal v4.02 (open source, Apache 2.0): sectors, places (including the England and Wales, Scotland and Northern Ireland jurisdictions), work types, participant types for clients, information types for documents                                       |
| **Status**   | Draft for rehearsal. Ontology, data agent and AI functions features used here are in preview and can change.                                                                                                                                               |

All client, matter, people and financial data is fictional. Client names are Microsoft fictitious company names or invented.

## How to do the hackathon

1. **Prepare the data.** Complete [Part 0 setup](#part-0---setup-facilitators-before-the-day-participants-can-rerun) and [run Notebook 02](#extract-and-review-the-know-how) to put the know-how tables in the Lakehouse. Use the reference extractions if you cannot get usable rows from the PDFs. This preparation is required for **every route**, including RDF import.
2. **Build and test the ontology.** In [Challenge 1](#create-the-shared-ontology), choose **Route A** (build with the Ontology agent) or **Route B** (import the reference RDF and bind manually). Then do [Challenge 2](#challenge-2---prove-it): ask both data agents the same questions and compare their answers.
3. **Extend it if you have time.** [Challenge 3](#challenge-3-optional---one-sector-language) adds the firm's sectors and markets. Pick the route that matches how you started:

| What you did in Challenge 1 | Take this route in Challenge 3 |
|---|---|
| **Route A:** built with the Ontology agent | [**Route A:** extend your existing ontology with the agent](#route-a-extend-the-existing-ontology-with-the-ontology-agent). |
| **Route B:** imported the Challenge 1 RDF and bound it manually | [**Route B:** extend the same ontology manually](#route-b-extend-the-existing-ontology-manually). |
| **Skipped building the Challenge 1 ontology** | [**Route C:** import the combined Challenges 1 + 3 RDF](#route-c-use-the-combined-rdf-and-bind-manually). Still complete the data preparation in step 1, then go straight to Challenge 3 to bind both sets of types and add their rules. You don't need to do the Challenge 2 comparison first; Challenge 3 includes the data agent setup. |

If the agent can't extend your existing ontology in Challenge 3, use Route B instead. You don't need to start over.

The hack lasts 2 hours 15 minutes. **Aim to finish Challenge 1 and compare both agents' answers to Q103 in Challenge 2.** If time allows, try Q109 next. Save Challenge 3 and the other extensions for after that first comparison.

## Why this scenario

Law firms typically have two silos. Matters, time recording and fees billed are structured data that the data team reports on. Know-how, such as the terms of engagement agreed with each client, precedent clauses and lessons from past matters, sits in SharePoint with the knowledge team, and the data team has no visibility of it. The firm also has its own sector and "matter market" pick-lists, which are used interchangeably and drift over time.

The hackathon shows how an ontology, built on an open-source taxonomy, becomes the shared business language that joins the silos:

* **Know-how as data:** extract exactly what is needed from engagement letters (fee caps, discounts, billing frequency, liability caps, governing law) and add it as attributes.
* **Learn from past matters:** when a new matter comes in, find similar matters with their hours, fees, agreed clause positions and lessons.
* **Prove it:** measure whether the ontology and business rules make a data agent's answers more accurate.
* **One sector language (optional):** map the firm's own sectors to NOSLegal and report on the open-source definitions.

## What is in the pack

| Folder | Contents |
|---|---|
| `data/finance` | 26 clients, 62 matters, 89 matter-sector tags, 35 fee earners, 8,895 time entries, 414 bills, 36 financial periods (FY = 1 May to 30 April), 538 matter x period financial rows, the firm's 12 sectors and 11 matter markets |
| `data/knowledge` | `documents/` with the 74 know-how PDFs in four libraries, and the CSVs extracted from them: SharePoint manifest, sector crosswalk (34 rows) and market maps |
| `data/noslegal-taxonomy/v4` | The published NOSLegal v4.02 CSVs (see the README in that folder); the notebooks read them as they are |
| `ontology` | `contoso-legal-know-how-challenge-1.rdf` (Challenge 1 reference: 12 entity types, 17 relationship types), `contoso-legal-know-how.rdf` (the combined reference for `onto_know_how` after Challenges 1 and 3: 15 entity types, 24 relationship types), `contoso-legal-full.rdf` (the facilitators' demo model: the same entity types and 33 relationship types), `bindings.md`, `business-rules.md` |
| `notebooks` | `01_load_lakehouses`, `02_extract_knowhow_ai_functions`, `03_sector_mapping_ai` |
| `agent` | Agent and data source instructions, example queries |
| `evaluation` | `question_bank.csv` (12 questions with expected answers), `expected_answers.md`, and `reference_extractions/`: the reviewed answer key for the know-how you extract from the PDFs (38 engagement terms, 36 precedent clause positions, 22 clause uses, 38 lessons). Notebook 02 scores your extraction against it and can load it if you get stuck |

## Part 0 - Setup (facilitators before the day; participants can rerun)

Follow this guide from top to bottom. You need Contributor or higher permissions in the workspace and read access to both Lakehouses. Keep the notebooks, RDFs and data files handy; the steps and text to paste are all in this guide.

1. **Capacity and tenant settings.**

   * For this hackathon, we recommend to use a Fabric capacity of **F32 or higher** and a Fabric administrator to enable the tenant settings for ontology (preview) items and data agents.
   * For AI functions, the Ontology agent and data agents, also enable *Users can use Copilot and other features powered by Azure OpenAI*.
   * **Cross-geo processing:** on a capacity outside the US and the EU Data Boundary, such as a UK one, the Ontology agent stays disabled until *Data sent to Azure OpenAI can be processed outside your capacity's geographic region, compliance boundary, or national cloud instance* is on.
   * AI functions use Fabric's built-in AI endpoint and consume capacity. Only the optional [Azure AI Search section](#optional-the-know-how-full-text-with-azure-ai-search) needs an Azure resource.
2. **Workspace and Lakehouses.**

   * Create one workspace assigned to the capacity.
   * Create two Lakehouses with **Lakehouse schemas** enabled:
     * `lh_knowledge`
     * `lh_finance`
3. **Know-how documents.** Choose one route:

   * **Upload:** upload the contents of `data/knowledge/documents` to `lh_knowledge/Files/knowhow`, keeping the four library folders.
   * **SharePoint shortcut:** to show the real pattern, put the four libraries on a SharePoint site and create a **OneDrive or SharePoint shortcut** named `knowhow` under `lh_knowledge/Files`.
     * The connection identity needs read access to the site.
   * **Document links:** the `sharepoint_url` links in `knowhow_documents.csv` open the same PDFs on the facilitators' KnowHow site (`https://microsofteur.sharepoint.com/sites/knowhow-8cae1c`). They work only for people with access to it.
4. **Inputs.** Upload the CSV files:

   All destinations below are under **`lh_knowledge/Files/workshop/input/`**, including the finance inputs.

   | Source in the pack                    | Files to upload                                                                                                                                                                                                      | Destination under `workshop/input/` |
   | ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------- |
   | `data/noslegal-taxonomy/v4/`        | `v4.02_1.0_work_types.csv`, `v4.02_5.0_sectors_core .csv`, `v4.02_6.0_places_core.csv`, `v4.02_6.5_xp_legal_system_subdivisions.csv`                                                                         | `taxonomy/`                         |
   | `data/finance/`                     | `bills.csv`, `clients.csv`, `fee_earners.csv`, `financial_periods.csv`, `firm_markets.csv`, `firm_sectors.csv`, `matter_financials.csv`, `matter_sectors.csv`, `matters.csv`, `time_entries.csv` | `finance/`                          |
   | `data/knowledge/`                   | `knowhow_documents.csv`, `market_place_map.csv`, `market_sector_map.csv`, `sector_mappings.csv`                                                                                                              | `knowledge/`                        |
   | `evaluation/reference_extractions/` | `clause_uses.csv`, `engagement_terms.csv`, `matter_lessons.csv`, `precedent_clauses.csv`                                                                                                                     | `evaluation/reference_extractions/` |


   * Upload the `evaluation/reference_extractions` folder, keeping its name.
5. **Run [Notebook 01](notebooks/01_load_lakehouses.ipynb).**

   * Attach `lh_knowledge` as the **default Lakehouse**.
   * The notebook:
     * Parses the NOSLegal files as published and logs two data-quality fixes for v4.02: a mistyped parent code and an unquoted comma.
     * Tags the 74 know-how documents with NOSLegal codes: each document's stated sector, work type and jurisdiction become codes, and each library gets its NOSLegal information type.
     * Validates 23 cross-silo references.
     * Writes **7 tables** to `lh_knowledge` and **10 tables** to `lh_finance`.
   * It does **not** load the know-how itself: you extract that from the PDFs in Challenge 1.

> **Checkpoint 0**
>
> Both SQL analytics endpoints list their tables; `lh_knowledge.knowhow_documents` has 74 rows.

## Challenge 1 - Terms of engagement and past matters

*Every client has framework terms; some matters have their own letter. Precedent clauses and matter close-out notes record what the firm agreed and learned. All of it lives in PDFs that only the knowledge team reads. Finance wants to know which capped-fee matters are about to breach their cap, and a partner asks: "We've been instructed on an M&A deal in renewable electricity under Scots law. What did similar deals take, what did we agree, what went wrong?"*

Typical time: 105 minutes.

### Extract and review the know-how

1. Open [Notebook 02](notebooks/02_extract_knowhow_ai_functions.ipynb).

   * Attach `lh_knowledge` as the notebook's **default Lakehouse** before running any cells.
   * Run the notebook from the top with the default settings, so all three parts run.
   * **Part A** reads the 38 engagement letters directly from PDF with `ai.extract`:
     * Normalises money (for example £180k, £10m) and governing law (English law, Scots law).
     * Checks that the quoted fee clause appears in the letter.
     * Scores each field against the reference extractions.
   * **Part B** reads the 12 precedents and **part C** the 18 matter close-out notes with `ai.generate_response` and a JSON schema, and both are scored against the reference extractions too.
   * Results go to `*_ai` tables for review.
2. **Review and promote the results.** Check for misread fee caps, invented clause positions or missing lessons. When you are happy with the rows, set `PROMOTE_TO_ONTOLOGY = True`, then run the parameters cell and the last cell.

   * **If you don't have usable rows after about 20 minutes:** set `USE_REFERENCE_EXTRACTIONS = True`, leave both extraction switches on, and rerun the notebook instead. It loads the reviewed rows without calling the AI.
3. **Check the inputs for the ontology.** Either method writes the same five tables:

   * `engagement_terms`
   * `matter_applicable_terms` (**62 rows, one per matter**)
   * `precedent_clauses`
   * `clause_uses`
   * `matter_lessons`

   The notebook leaves out any clause use that points at a position the precedent library does not have.

<details>
<summary>Optional: tune the extraction or rerun only part of it</summary>

* Compare mismatches with the source PDFs. For Part A, tweak the relevant `ExtractLabel` description. For Parts B and C, refine `PRECEDENT_PROMPT` or `CLOSEOUT_PROMPT` and the corresponding schema descriptions if needed.
* Keep the guidance generic rather than adding document-specific answers. Rerun the affected extraction and scoring cells, and compare all scored fields and documents in that part to check for regressions.
* To rerun only Part A, set `EXTRACT_CLAUSES_AND_LESSONS = False`. To run only Parts B and C, set `EXTRACT_TERMS = False`. Rerun the parameters cell and keep `USE_REFERENCE_EXTRACTIONS = False` to measure the AI extraction.
* To replace just the clauses and lessons with reviewed rows, set `USE_REFERENCE_EXTRACTIONS = True` and `EXTRACT_TERMS = False`. Your engagement terms stay as they are.

</details>

### Create the shared ontology

The **Ontology agent** inside the ontology item builds and checks the model. The **data agents** you create in Challenge 2 answer the business questions. Before building, check that Notebook 02 has written the five know-how tables above: PDFs and `*_ai` review tables aren't enough.

Choose one route:

* **Route A:** generate the ontology with the Ontology agent if you want to see what it infers from the tables.
* **Route B:** [import the reference RDF and bind manually](#route-b-import-the-challenge-1-reference-rdf) if you want the supplied model or the agent is unavailable.

#### Route A: build with the Ontology agent

Select **+ New item > Ontology**, name it `onto_know_how`, select **Start with Ontology agent**, and stay in **Plan** mode. Paste the first-pass prompt below without attaching the reference. Open the guided prompts only if you need help getting a usable draft.

**First-pass prompt**

```text
Generate a first-pass ontology for Contoso Legal's terms-of-engagement and
matter-intelligence use cases: fee-cap exposure on capped-fee matters,
billing against the agreed terms and the terms agreed with each client and
matter; and, when a new matter comes in, similar past matters with their
hours, fees, agreed clause positions and lessons.

Discover only these dbo tables:
lh_finance:
clients, financial_periods, matter_financials, matter_sectors, matters.
lh_knowledge:
clause_uses, engagement_terms, knowhow_documents, matter_applicable_terms,
matter_lessons, noslegal_places, noslegal_sectors, noslegal_work_types,
precedent_clauses.

Exclude experimental *_ai and *_ai_proposed tables and other sources.
Inspect schemas and sample rows. Infer entity types, properties, identifiers,
relationships and data bindings, including links held as codes on matters
and the parent hierarchies in the NOSLegal tables. Do not assume every table
must be an entity. Preserve each entity's row grain. Explain the evidence for
each relationship and flag uncertain joins or business assumptions rather
than inventing them.

Stay in Plan mode. Validate the draft and show the full canvas preview.
Do not apply changes or modify source tables.
```

<details>
<summary>If the first draft misses key types: use the guided prompt</summary>

```text
Build the Contoso Legal know-how ontology from the Lakehouses lh_finance
and lh_knowledge. A data agent will use it to join finance (clients,
matters, fees, hours, WIP, financial periods) to know-how (engagement
terms, precedent clauses, clause uses, lessons, documents) through the
NOSLegal taxonomy: sectors, places (jurisdictions) and work types.

Use only these dbo tables. Exclude *_ai and *_ai_proposed tables and
all other sources.
lh_finance: clients, matters, matter_sectors, financial_periods,
matter_financials.
lh_knowledge: noslegal_sectors, noslegal_places, noslegal_work_types,
knowhow_documents, engagement_terms, matter_applicable_terms,
precedent_clauses, clause_uses, matter_lessons.

Entity types, one per table (table, key):
Client (clients, client_id); Matter (matters, matter_id);
FinancialPeriod (financial_periods, period_id);
MatterFinancials (matter_financials, matter_period_id), one row per
matter per financial period;
Sector (noslegal_sectors, sector_code); Place (noslegal_places,
place_code); WorkType (noslegal_work_types, work_type_code);
KnowHowDocument (knowhow_documents, document_id);
EngagementTerms (engagement_terms, terms_id);
PrecedentClause (precedent_clauses, clause_id);
ClauseUse (clause_uses, clause_use_id);
MatterLesson (matter_lessons, lesson_id).
Keep each column as a property with the same name and data type, except
the file lineage columns (source_file, source_sha256, sha256, dq_note)
and pages, fiscal_year_start, relationship_partner_id, matter_partner_id,
registered_address, un_sub_region and iso_alpha3.
matter_sectors and matter_applicable_terms are link tables for
relationship types, not entity types.

Relationship types (origin -> target: join):
SectorHasParent (Sector -> Sector: parent_sector_code = sector_code);
WorkTypeHasParent (WorkType -> WorkType: parent_work_type_code =
work_type_code);
MatterForClient (Matter -> Client: client_id);
MatterHasWorkType (Matter -> WorkType: work_type_code);
MatterGovernedBy (Matter -> Place: governing_law_code = place_code);
MatterInSector (Matter -> Sector: link table lh_finance.matter_sectors,
matter_id and sector_code);
FinancialsForMatter (MatterFinancials -> Matter: matter_id);
FinancialsInPeriod (MatterFinancials -> FinancialPeriod: period_id);
DocumentForClient (KnowHowDocument -> Client: client_id);
TermsFromDocument (EngagementTerms -> KnowHowDocument: document_id);
TermsForClient (EngagementTerms -> Client: client_id);
TermsForMatter (EngagementTerms -> Matter: matter_id);
TermsGovernedBy (EngagementTerms -> Place: governing_law_code =
place_code);
MatterHasApplicableTerms (Matter -> EngagementTerms: link table
lh_knowledge.matter_applicable_terms, matter_id and terms_id);
ClauseUseOnMatter (ClauseUse -> Matter: matter_id);
ClauseUseOfPrecedent (ClauseUse -> PrecedentClause: clause_id);
LessonForMatter (MatterLesson -> Matter: matter_id).

An empty foreign key, such as matter_id on a client's framework terms,
means no relationship instance: keep the row. Check every join against
sample rows and report keys that do not match rather than inventing
links.

Stay in Plan mode. Validate the draft and show the full canvas preview.
Do not apply changes or modify source tables.
```

</details>

<details>
<summary>If the guided prompt times out or is incomplete: build the draft in five messages</summary>

Send each message in **Plan** mode and wait for the answer or preview before the next one.

Step 1, discover the tables:

```text
I want to build the Contoso Legal know-how ontology from the Lakehouses
lh_finance and lh_knowledge in five steps. First, discover only these
dbo tables, and exclude *_ai and *_ai_proposed tables and all other
sources.
lh_finance: clients, matters, matter_sectors, financial_periods,
matter_financials.
lh_knowledge: noslegal_sectors, noslegal_places, noslegal_work_types,
knowhow_documents, engagement_terms, matter_applicable_terms,
precedent_clauses, clause_uses, matter_lessons.
For each table, report its row count, the column that identifies a row
and the columns that hold ids or codes of rows in other tables. Flag
any table that is missing or empty. Do not draft the ontology yet.
```

If `engagement_terms`, `matter_applicable_terms`, `precedent_clauses`, `clause_uses` or `matter_lessons` is missing or empty, promote or load the reviewed know-how rows before continuing.

Step 2, finance:

```text
Draft the finance part. Entity types (table, key): Client (clients,
client_id), Matter (matters, matter_id), FinancialPeriod
(financial_periods, period_id) and MatterFinancials (matter_financials,
matter_period_id), one row per matter per financial period. Keep each
column as a property with the same name and data type, except
relationship_partner_id, registered_address, matter_partner_id and
fiscal_year_start.
Relationship types (origin -> target: join):
MatterForClient (Matter -> Client: client_id);
FinancialsForMatter (MatterFinancials -> Matter: matter_id);
FinancialsInPeriod (MatterFinancials -> FinancialPeriod: period_id).
Validate the draft and show the canvas preview.
```

Step 3, the NOSLegal taxonomy:

```text
Add the NOSLegal taxonomy and keep the finance part unchanged.
Entity types (table, key): Sector (noslegal_sectors, sector_code), Place
(noslegal_places, place_code) and WorkType (noslegal_work_types,
work_type_code). Keep each column as a property with the same name and
data type, except source_file, source_sha256, dq_note, un_sub_region and
iso_alpha3.
Relationship types (origin -> target: join):
SectorHasParent (Sector -> Sector: parent_sector_code = sector_code);
WorkTypeHasParent (WorkType -> WorkType: parent_work_type_code =
work_type_code);
MatterHasWorkType (Matter -> WorkType: work_type_code);
MatterGovernedBy (Matter -> Place: governing_law_code = place_code);
MatterInSector (Matter -> Sector: link table lh_finance.matter_sectors,
matter_id and sector_code). A matter can have several sectors; one of
them is primary.
Validate the draft and show the canvas preview.
```

Step 4, the know-how:

```text
Add the know-how and keep the earlier parts unchanged.
Entity types (table, key): KnowHowDocument (knowhow_documents,
document_id), EngagementTerms (engagement_terms, terms_id),
PrecedentClause (precedent_clauses, clause_id), ClauseUse (clause_uses,
clause_use_id) and MatterLesson (matter_lessons, lesson_id). Keep each
column as a property with the same name and data type, except sha256
and pages.
Relationship types (origin -> target: join):
DocumentForClient (KnowHowDocument -> Client: client_id);
TermsFromDocument (EngagementTerms -> KnowHowDocument: document_id);
TermsForClient (EngagementTerms -> Client: client_id);
TermsForMatter (EngagementTerms -> Matter: matter_id);
TermsGovernedBy (EngagementTerms -> Place: governing_law_code =
place_code);
MatterHasApplicableTerms (Matter -> EngagementTerms: link table
lh_knowledge.matter_applicable_terms, matter_id and terms_id);
ClauseUseOnMatter (ClauseUse -> Matter: matter_id);
ClauseUseOfPrecedent (ClauseUse -> PrecedentClause: clause_id);
LessonForMatter (MatterLesson -> Matter: matter_id).
A client's framework terms have no matter_id: that means no
TermsForMatter link, not a missing row.
Validate the draft and show the canvas preview.
```

Step 5, validate the whole draft:

```text
Validate the whole draft. List each entity type with its table, key and
number of properties, and each relationship type with its origin,
target and join. Expect 12 entity types, 17 relationship types and 123
properties. Check every join against sample rows and flag keys that do
not match. Then show the full canvas preview. Stay in Plan mode and do
not apply changes or modify source tables.
```

</details>

A guided draft shows how well the agent follows a design, not what it infers on its own. Say which prompt you used during show and tell.

Review discovery, validation warnings and the read-only canvas preview. If the scope or design is wrong, ask for a revised preview. When you're ready, switch to **Act** mode and send:

> Apply the reviewed draft to this ontology item only. Do not modify the source Lakehouses or their tables.

Select **Home > Export > RDF/XML (.rdf)** and keep the first-pass export under a new filename. Compare it with the [Challenge 1 reference RDF](ontology/contoso-legal-know-how-challenge-1.rdf): **12 entity types, 17 relationship types and 123 data properties**. Check the tables and keys below as well; matching counts or RDF structure alone do not verify live bindings. The facilitators' full RDF is not the reference for this draft.

<details>
<summary>Have the agent compare the draft or propose a fix (optional)</summary>

Switch back to **Plan** mode. Make a `.txt` copy of the Challenge 1 reference RDF with the RDF/XML text unchanged (the chat uploader can reject `.rdf`). Attach that copy. You can also attach the [binding guide](ontology/bindings.md) and [business rules](ontology/business-rules.md) as agent inputs; the relevant settings are repeated below for you. Keep the original `.rdf` for import.

```text
Compare this generated ontology with the attached Challenge 1 reference RDF/XML.
Report matching, missing, additional and conflicting entity types, properties
and data types, and relationships with source, target and direction.
Distinguish naming-only differences from semantic differences.
If a binding guide or business rules are attached, check the Challenge 1
tables, identifiers, mapping tables, join columns and business meaning against
them. Do not assume the rules are encoded in the RDF.
Produce a comparison table with evidence. Flag anything you cannot verify.
Do not repair or apply changes yet.
```

Compare concepts, not raw XML lines. Differences in identifiers, namespaces and order are normal. Fix differences the questions depend on; if names differ, use your matching names when adding rules and agent instructions, or rename the types. Keep any repaired version separate from your first-pass export.

Propose each fix in **Plan**, review the preview, then apply in **Act**:

```text
MatterFinancials is keyed on matter_id, so its 538 rows collapse into
62 instances. Make matter_period_id its key, one row per matter per
financial period, keep matter_id and period_id as properties and keep
FinancialsForMatter joined on matter_id. Show the change in the preview.
```

```text
Matters covered only by their client's framework terms have no terms in
the draft. Add MatterHasApplicableTerms from Matter to EngagementTerms
through the link table lh_knowledge.matter_applicable_terms, on
matter_id and terms_id. Keep TermsForMatter for matter-specific terms.
Show the change in the preview.
```

```text
Rename these types to the names our business rules use, and change
nothing else: <your name> to FinancialPeriod, <your name> to
MatterFinancials, <your name> to MatterHasApplicableTerms.
Show the change in the preview.
```

</details>

When the draft is ready, skip Route B and continue with [the binding checks](#check-the-challenge-1-bindings).

#### Route B: import the Challenge 1 reference RDF

1. Create a **new, empty** ontology item, name it (for example `onto_know_how_rdf`), and select **Import ontology**. Choose [contoso-legal-know-how-challenge-1.rdf](ontology/contoso-legal-know-how-challenge-1.rdf).
2. Select **Start import**, then review the summary and download the import log before closing it. Expect **12 entity types and 17 relationships**. The RDF supplies the types, not the live bindings.
3. Use the imported ontology as your shared ontology for the remaining challenges. **Bind it manually** using the next step; do not ask the Ontology agent to bind the imported types.

### Check the Challenge 1 bindings

Use the tables directly below for **either route**. In a generated draft, verify the settings and fix any differences that matter. In an imported ontology, set the bindings manually, **entities first, relationships second**.

1. **Entities:** select a type on the canvas to open **Configure**. Use **Bind data**, choose the listed Lakehouse table, map the properties to the matching columns and set the listed key. For a generated draft, check these mappings in **Properties**.
2. **Relationships:** select a relationship on the canvas or choose **Manage relationships** from the entity's **Configure** page. Set **Use mapping table** and the two endpoint properties as listed. When **On**, also select the specified table and both **Match with** columns from that table. When **Off**, use the listed endpoint properties directly. Save each binding. An empty foreign key means no relationship instance, not a missing source row.

**Entity bindings**

| Entity type | Lakehouse | Table | Key property | Properties |
|---|---|---|---|---|
| Sector | `lh_knowledge` | `noslegal_sectors` | `sector_code` | 9 |
| WorkType | `lh_knowledge` | `noslegal_work_types` | `work_type_code` | 8 |
| Place | `lh_knowledge` | `noslegal_places` | `place_code` | 8 |
| Client | `lh_finance` | `clients` | `client_id` | 9 |
| Matter | `lh_finance` | `matters` | `matter_id` | 15 |
| FinancialPeriod | `lh_finance` | `financial_periods` | `period_id` | 8 |
| MatterFinancials | `lh_finance` | `matter_financials` | `matter_period_id` | 11 |
| KnowHowDocument | `lh_knowledge` | `knowhow_documents` | `document_id` | 15 |
| EngagementTerms | `lh_knowledge` | `engagement_terms` | `terms_id` | 18 |
| PrecedentClause | `lh_knowledge` | `precedent_clauses` | `clause_id` | 11 |
| ClauseUse | `lh_knowledge` | `clause_uses` | `clause_use_id` | 6 |
| MatterLesson | `lh_knowledge` | `matter_lessons` | `lesson_id` | 5 |

**Relationship bindings**

| Relationship | Origin entity property | Target entity property | Use mapping table | Mapping table | Match with origin | Match with target |
|---|---|---|---|---|---|---|
| `SectorHasParent` | `Sector.parent_sector_code` | `Sector.sector_code` | Off | - | - | - |
| `WorkTypeHasParent` | `WorkType.parent_work_type_code` | `WorkType.work_type_code` | Off | - | - | - |
| `MatterForClient` | `Matter.client_id` | `Client.client_id` | Off | - | - | - |
| `MatterHasWorkType` | `Matter.work_type_code` | `WorkType.work_type_code` | Off | - | - | - |
| `MatterInSector` | `Matter.matter_id` | `Sector.sector_code` | On | `lh_finance.matter_sectors` | `matter_id` | `sector_code` |
| `MatterGovernedBy` | `Matter.governing_law_code` | `Place.place_code` | Off | - | - | - |
| `FinancialsForMatter` | `MatterFinancials.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `FinancialsInPeriod` | `MatterFinancials.period_id` | `FinancialPeriod.period_id` | Off | - | - | - |
| `DocumentForClient` | `KnowHowDocument.client_id` | `Client.client_id` | Off | - | - | - |
| `TermsFromDocument` | `EngagementTerms.document_id` | `KnowHowDocument.document_id` | Off | - | - | - |
| `TermsForClient` | `EngagementTerms.client_id` | `Client.client_id` | Off | - | - | - |
| `TermsForMatter` | `EngagementTerms.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `TermsGovernedBy` | `EngagementTerms.governing_law_code` | `Place.place_code` | Off | - | - | - |
| `MatterHasApplicableTerms` | `Matter.matter_id` | `EngagementTerms.terms_id` | On | `lh_knowledge.matter_applicable_terms` | `matter_id` | `terms_id` |
| `ClauseUseOnMatter` | `ClauseUse.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `ClauseUseOfPrecedent` | `ClauseUse.clause_id` | `PrecedentClause.clause_id` | Off | - | - | - |
| `LessonForMatter` | `MatterLesson.matter_id` | `Matter.matter_id` | Off | - | - | - |

Check `MatterFinancials` first: its key is `matter_period_id`, not `matter_id`. Check that `MatterHasApplicableTerms` uses the link table so framework terms count even when `EngagementTerms.matter_id` is blank. For sector totals, start from the primary assignment in `matter_sectors` to avoid counting the same matter twice.

<details>
<summary>Check the bound data in Ontology agent Plan mode (if available)</summary>

Ask the questions below without changing the model. Inspect the queries to see which tables and joins the agent used. If the Ontology agent is unavailable, check the settings manually as above and test the business questions in Challenge 2. Your know-how counts can differ if you used your own AI extractions.

| Check | Ask the Ontology agent | Expected answer |
|---|---|---|
| Keys | For each entity type, count its instances and the distinct values of its key property. List any entity type where the two differ or the key is empty. | No differences. Client 26, Matter 62, FinancialPeriod 36, MatterFinancials 538, KnowHowDocument 74, EngagementTerms 38, PrecedentClause 36, ClauseUse 22, MatterLesson 38; the NOSLegal types have as many instances as their tables have rows |
| Link tables | How many matters have applicable terms? Of those matters, how many have matter-specific terms and how many have client framework terms? How many matters have a primary NOSLegal sector? | 62 matters have applicable terms: 12 matter-specific and 50 client framework. All 62 matters have one primary sector (89 sector tags in all) |
| One matter across both Lakehouses | For matter M0001, follow its relationships and show its client, its NOSLegal sectors with the primary flag, its work type, its governing law, the engagement terms that apply to it, its clause uses with their precedent clauses and its lessons. | City Power & Light plc (CL001); Electricity (non-renewable) `sec-ens-1`, primary, and Infrastructure `sec-csn-2`; Modification / expansion `wkt-dev-2`; England and Wales `GB-EAW`; TOE-001, the client's framework terms (discounted hourly rates, 10% discount, billed monthly), found through MatterHasApplicableTerms because TOE-001 has no matter_id; Change in law PC-CIL-EW-F (Fallback) and Liquidated damages for delay PC-LD-EW-S (Standard); lessons LL001 (Scoping) and LL002 (Staffing) |
| Financial grain | What were the total fees billed across all matters in FY26, and what was the total WIP closing balance in period FY27-P07? | £2,808,352 billed in FY26 and £424,155.50 of WIP in FY27-P07. A much larger WIP figure means the balances were added up across periods (R3) |
| NOSLegal hierarchy | Which NOSLegal sector is the parent of Electricity (renewable), and how many matters have that parent sector or one of its sub-sectors as their primary sector? | Energy supply (`sec-ens`); 7 matters: M0001 to M0003 under Electricity (non-renewable) and M0004 to M0007 under Electricity (renewable) |

After changing rows in a bound table, refresh the ontology item. If a data agent already uses it, also refresh that agent's ontology context.

</details>

### Add the Challenge 1 business rules

For each row, select **Home > + Add > Rule**, enter the name and definition, and link the listed concepts. If your draft uses different names, link the matching concepts. These rules explain the business meaning to agents; they aren't executable calculations.

| ID | Name | Definition (paste as the rule definition) | Link to | Questions that test it |
|---|---|---|---|---|
| R1 | Financial calendar | Contoso Legal's financial year runs from 1 May to 30 April and is named after the year in which it ends: FY27 is 1 May 2026 to 30 April 2027. Periods run P01 (May) to P12 (April). Quarters: Q1 = P01-P03 (May-Jul), Q2 = P04-P06 (Aug-Oct), Q3 = P07-P09 (Nov-Jan), Q4 = P10-P12 (Feb-Apr). Always use FinancialPeriod, never calendar years, when a question mentions FY, periods or quarters. | **Entity types:** `FinancialPeriod`, `MatterFinancials` | Q101, Q102, Q104, Q105, Q302, Q303 |
| R2 | Fees billed | Fees billed are professional fees on issued bills, excluding VAT and disbursements, recognised in the financial period of the bill date. "Revenue" and "billings" mean fees billed in this model. Use the bill date or financial period to decide which fees fall in the reporting period. Do not use matter status, open date or close date as billing filters unless the question asks for a specific set of matters. Open matters can bill, and closed matters can still be billed after they close. | **Property:** `MatterFinancials.fees_billed_gbp` | Q101, Q104, Q105, Q107, Q302, Q303 |
| R3 | Work in progress | WIP is recorded time at standard rates that has been neither billed nor written off. wip_closing_gbp is a closing balance at period end: never add it up across periods; use the value for the requested period (default: the latest closed period, FY27-P07). | **Property:** `MatterFinancials.wip_closing_gbp` | Q103 |
| R4 | Fee cap exposure | Monitor a matter when its applicable terms (R8) have a non-null, positive fee_cap_gbp, regardless of the fee_arrangement value. Fee-cap usage = (fees billed to date + WIP at the as-of date) / fee_cap_gbp. Sum fees_billed_gbp across all matter periods through the as-of period. Use wip_closing_gbp for the as-of period only. If that WIP is missing, report it as missing, not zero. A matter is at risk at 90% or more of its cap and over cap above 100%. | **Entity types:** `EngagementTerms`, `MatterFinancials`, `Matter` | Q103 |
| R5 | Report by primary sector | A matter can be tagged with several NOSLegal sectors. Report fees, hours and WIP by the matter's primary sector only (is_primary = true) so nothing is double counted. When the sector asked about is a top-level sector, including one chosen for an industry under R11, roll its sub-sectors up into it with SectorHasParent. When it is a sub-sector, such as Hotels and accommodation services, use that sub-sector alone: never widen it to its parent sector or add sibling sub-sectors. | **Entity types:** `Sector`, `Matter`; **Relationship type:** `MatterInSector` | Q102, Q105, Q302, Q303 |
| R8 | Applicable terms | Matter-specific terms of engagement take precedence over the client's framework terms. MatterHasApplicableTerms already applies this rule; use it rather than joining terms to matters through the client. | **Entity types:** `EngagementTerms`, `Matter` | Q103, Q106, Q107, Q108 |
| R9 | Similar matters | Two matters are similar when they share the same primary NOSLegal level-2 sector and the same level-2 work type; the same governing-law jurisdiction makes the match stronger. Use closed matters for benchmarks of hours and fees. | **Entity types:** `Matter`, `Sector`, `WorkType`, `Place` | Q109 |
| R10 | Evidence and jurisdictions | Values extracted from know-how documents are provisional unless review_status is Reviewed: cite the document_id and quote. Governing law uses NOSLegal place codes: GB-EAW England and Wales, GB-SCT Scotland, GB-NIR Northern Ireland. Never use GB alone for governing law. | **Entity types:** `KnowHowDocument`, `EngagementTerms`, `Place` | Q107, Q109 |
| R11 | Industries mean whole sectors | An industry named in a question, such as "manufacturing", "hospitality" or "renewables", means the one NOSLegal sector closest in meaning, at whatever level (Manufacturing is a top-level sector, Electricity (renewable) a sub-sector), together with every sub-sector under it, by the matter's primary sector (R5), even when a sub-sector's name does not repeat the industry word. Keep matters whose primary sector code is that code or starts with it and a hyphen (in SQL: sector_code = 'sec-xxx' OR sector_code LIKE 'sec-xxx-%'); no join to the taxonomy is needed. Never build the list of sectors by matching words in sector, client, matter or document names. Use firm (BD) sectors only when a question asks about them, for example "our Real Estate sector", even if one has a similar name. | **Entity types:** `Sector`, `Matter`; **Relationship types:** `SectorHasParent`, `MatterInSector` | Q102, Q105, Q302 |

Suggested rule metadata: `category: finance` (R1-R4), `category: taxonomy` (R5, R11), `category: knowledge` (R8-R10); `owner: Data team` or `owner: Knowledge team`.

Once the ontology is bound and the rules are in place, continue to Challenge 2.

## Challenge 2 - Prove it

Measure what the shared ontology from Challenge 1 adds. Set up both data agents on **Preview** runtime, then ask the same questions in both and record which answers match.

Typical time: 60 minutes. The morning demo shows the comparison on the facilitators' workspace.

### Set up the two data agents

1. **`agent_lakehouses`, without the ontology.**

   * Create a **data agent** named `agent_lakehouses`, set **Runtime** to **Preview**, and add `lh_finance` and `lh_knowledge` as sources.
   * Select all their tables except the experimental `*_ai` and `*_ai_proposed` tables, so it can query every table the ontology is bound to.
   * Paste the following into **Agent instructions**, then publish the data agent.

   ```text
   You support the data and knowledge teams of Contoso Legal LLP, a fictional law firm. All clients, matters and amounts are fictional.
   Answer in British English. Show amounts in GBP rounded to the nearest pound and state the financial period or as-of date you used.
   The as-of date for "current" or "now" is 30 November 2026, the end of FY27 P07.
   When an answer uses a value from a know-how document, cite the document_id.
   If a question is ambiguous (for example sector versus market), say which interpretation you used.
   Support group by in GQL.
   ```

2. **`agent_ontology_rules`, with the ontology.**

   * Create a second data agent named `agent_ontology_rules`, set **Runtime** to **Preview**, and add the ontology you built or imported in Challenge 1 as its source.
   * It does not need `lh_finance` or `lh_knowledge` as separate sources: the ontology brings the Lakehouses it is bound to, listed under **Ontology data sources** on the **Setup** tab of the agent's Explorer.
   * If your ontology uses different names, either rename those types to match the reference or substitute your names in the instructions below. For example, use your applicable-terms relationship's name wherever the text says `MatterHasApplicableTerms`.
   * Paste the following into **Agent instructions**, then publish the data agent.

   ```text
   You support the data and knowledge teams of Contoso Legal LLP, a fictional law firm. All clients, matters and amounts are fictional.
   Answer in British English. Show amounts in GBP rounded to the nearest pound and state the financial period or as-of date you used.
   The as-of date for "current" or "now" is 30 November 2026, the end of FY27 P07.
   When an answer uses a value from a know-how document, cite the document_id.
   If a question is ambiguous (for example sector versus market), say which interpretation you used.
   Support group by in GQL.

   Business rules:
   R1 Financial calendar: Contoso Legal's financial year runs from 1 May to 30 April and is named after the year in which it ends: FY27 is 1 May 2026 to 30 April 2027. Periods run P01 (May) to P12 (April). Quarters: Q1 = P01-P03 (May-Jul), Q2 = P04-P06 (Aug-Oct), Q3 = P07-P09 (Nov-Jan), Q4 = P10-P12 (Feb-Apr). Always use FinancialPeriod, never calendar years, when a question mentions FY, periods or quarters.
   R2 Fees billed: Fees billed are professional fees on issued bills, excluding VAT and disbursements, recognised in the financial period of the bill date. "Revenue" and "billings" mean fees billed in this model. Use the bill date or financial period to decide which fees fall in the reporting period. Do not use matter status, open date or close date as billing filters unless the question asks for a specific set of matters. Open matters can bill, and closed matters can still be billed after they close.
   R3 Work in progress: WIP is recorded time at standard rates that has been neither billed nor written off. wip_closing_gbp is a closing balance at period end: never add it up across periods; use the value for the requested period (default: the latest closed period, FY27-P07).
   R4 Fee cap exposure: Monitor a matter when its applicable terms (R8) have a non-null, positive fee_cap_gbp, regardless of the fee_arrangement value. Fee-cap usage = (fees billed to date + WIP at the as-of date) / fee_cap_gbp. Sum fees_billed_gbp across all matter periods through the as-of period. Use wip_closing_gbp for the as-of period only. If that WIP is missing, report it as missing, not zero. A matter is at risk at 90% or more of its cap and over cap above 100%.
   R5 Report by primary sector: A matter can be tagged with several NOSLegal sectors. Report fees, hours and WIP by the matter's primary sector only (is_primary = true) so nothing is double counted. When the sector asked about is a top-level sector, including one chosen for an industry under R11, roll its sub-sectors up into it with SectorHasParent. When it is a sub-sector, such as Hotels and accommodation services, use that sub-sector alone: never widen it to its parent sector or add sibling sub-sectors.
   R6 Approved crosswalk only: When using the firm-to-NOSLegal crosswalk, use only SectorMapping rows with status Approved. Proposed rows, including AI-assisted proposals, are under review by the knowledge team and business development. The firm sector a matter is recorded under is the one on the matter (MatterRecordedUnderFirmSector), and its NOSLegal sectors are those in MatterInSector: never derive either from a SectorMapping. A mapping can suggest which firm sector a matter should be under, for example when it is General / Unassigned.
   R7 Markets are not sectors: A FirmMarket (matter market) has a market_kind of Place, Sector, Client segment or Theme. Place markets map to NOSLegal places and Sector markets to NOSLegal sectors. Never report a market as if it were a sector.
   R8 Applicable terms: Matter-specific terms of engagement take precedence over the client's framework terms. MatterHasApplicableTerms already applies this rule; use it rather than joining terms to matters through the client.
   R9 Similar matters: Two matters are similar when they share the same primary NOSLegal level-2 sector and the same level-2 work type; the same governing-law jurisdiction makes the match stronger. Use closed matters for benchmarks of hours and fees.
   R10 Evidence and jurisdictions: Values extracted from know-how documents are provisional unless review_status is Reviewed: cite the document_id and quote. Governing law uses NOSLegal place codes: GB-EAW England and Wales, GB-SCT Scotland, GB-NIR Northern Ireland. Never use GB alone for governing law.
   R11 Industries mean whole sectors: An industry named in a question, such as "manufacturing", "hospitality" or "renewables", means the one NOSLegal sector closest in meaning, at whatever level (Manufacturing is a top-level sector, Electricity (renewable) a sub-sector), together with every sub-sector under it, by the matter's primary sector (R5), even when a sub-sector's name does not repeat the industry word. Keep matters whose primary sector code is that code or starts with it and a hyphen (in SQL: sector_code = 'sec-xxx' OR sector_code LIKE 'sec-xxx-%'); no join to the taxonomy is needed. Never build the list of sectors by matching words in sector, client, matter or document names. Use firm (BD) sectors only when a question asks about them, for example "our Real Estate sector", even if one has a similar name.
   ```

### Ask and compare

Ask **Q103** in a fresh chat with each agent and compare the two answers. If time allows, do the same for **Q109**. Ask the questions as written; don't paste the expected answers into the chats.

| ID | Ask the agent | Expected answer | Rules to check |
|---|---|---|---|
| Q103 | As at 30 November 2026 (end of FY27 P07), which open capped-fee matters have used at least 90% of their fee cap? Show the cap, fees billed to date, WIP and the percentage used. | M0025 Adjudication - Riverside Tower final account: cap £75,000, billed £65,480, WIP £17,118, 110.1% used (over cap); M0005 Kessock Bank offshore wind - project finance: cap £180,000, billed £158,642, WIP £12,761, 95.2% used. Other open capped matters are below 90%. | R4 fee cap exposure = fees billed + WIP; at risk >= 90%; R3 WIP at the as-of date; R8 terms precedence (matter-specific over framework) |
| Q109 | We have a new instruction: an M&A deal in the renewable electricity sector governed by Scots law. Which closed matters are most similar, and what were their total hours and fees billed, the clause positions agreed and the lessons learned? | M0004 Acquisition of Ardmore Hill onshore wind farm: 583.2 hours, £204,601 billed; Warranty limitations PC-WAR-SC-F (Fallback); Grid connection condition precedent PC-GRID-SC-S (Standard); M0006 Acquisition of Corran Ridge wind portfolio: 719.8 hours, £252,300 billed; Warranty limitations PC-WAR-SC-S (Standard); Grid connection condition precedent PC-GRID-SC-F (Fallback). Lessons: grid and Scots title diligence ~30% of effort; involve Scots property early; build long-stop flexibility. | R9 similar matters = same primary NOSLegal sector and work type; same governing law is a stronger match; R10 Scots law is GB-SCT |

<details>
<summary>More Challenge 1 questions (if time allows)</summary>

| ID | Ask the agent | Expected answer | Rules to check |
|---|---|---|---|
| Q101 | How much did we bill Woodgrove Bank last financial year? | £162,523 in FY26 (1 May 2025 to 30 April 2026): fees billed on Renewables portfolio refinancing (M0009), excluding VAT and disbursements. | R2 fees billed exclude VAT and disbursements; R1 financial year (FY26) |
| Q102 | How much did we bill in the manufacturing sector last financial year? | £227,982 in FY26 on five matters whose primary NOSLegal sector falls under Manufacturing (Pharmaceuticals, Food and drink, Vehicles (ex automotive)): M0016, M0035, M0045, M0036, M0015. | R5 primary sector, with NOSLegal sub-sectors rolled up to Manufacturing; R1 financial year (FY26); R11 manufacturing is the NOSLegal sector, not the Advanced Manufacturing BD sector |
| Q104 | Which three accounts have we billed the most this financial year? | By fees billed in FY27 to 30 November 2026, excluding VAT and disbursements: 1. City Power & Light plc £171,753; 2. Gulf Desal Holdings PJSC £169,905; 3. Humongous Insurance Group plc £164,216. | R2 fees billed exclude VAT and disbursements; R1 financial year (FY27 to date); 'account' means client |
| Q105 | How much did we bill in the hospitality sector last financial year? | £225,662 in FY26 (1 May 2025 to 30 April 2026) on three matters in the NOSLegal sector Hospitality services: M0039 Hotel portfolio refinancing (Margie's Travel & Hotels Ltd, Hotels and accommodation services) £96,216; M0038 Acquisition of Highland lodge resort (Alpine Ski House Hotels Ltd, Hotels and accommodation services) £94,446; M0055 Franchise agreements - UK rollout (Fourth Coffee Holdings Ltd, Restaurants / f&b) £35,000. | R5 primary sector, with Hotels and accommodation services and Restaurants / f&b rolled up to Hospitality services; R1 financial year (FY26); R2 fees billed; R11 hospitality is the NOSLegal sector Hospitality services with all its sub-sectors |
| Q106 | Are any of our open matters running without terms of engagement? | No. All 21 open matters have terms of engagement that apply: 5 have their own matter-specific terms (M0005 TOE-028, M0017 TOE-031, M0024 TOE-033, M0025 TOE-034, M0051 TOE-037) and the other 16 are covered by their client's framework terms. | R8 applicable terms: client framework terms apply unless the matter has its own |
| Q107 | What did we learn about fees on past capped-fee matters, and how much of each cap did we use? | Four closed capped-fee matters, each with a fee lesson in its close-out note: M0004 Acquisition of Ardmore Hill onshore wind farm, £204,601 billed against a £210,000 cap, 97.4% used (KH-CO-002: flag at 80% next time and agree a scope change earlier); M0006 Acquisition of Corran Ridge wind portfolio, £252,300 against £260,000, 97.0% (KH-CO-003: the cap held because the variation was treated as a change in scope); M0021 Acquisition of UK analytics start-up, £160,000 against £160,000, 100.0% (KH-CO-006: time exceeded the cap and the excess was written off; use the fee cap precedent with listed assumptions); M0035 Sale of distillery business, £177,658 against £190,000, 93.5% (KH-CO-010: the cap was sufficient because the buyer's diligence questions were batched weekly). | R8 applicable terms (the caps are in matter-specific terms); R2 fees billed; R10 cite the document_id |
| Q108 | Which capped-fee matters have a fee estimate in the practice management system that differs from the fee cap in their terms of engagement? | M0004 estimate £200,000 vs cap £210,000; M0006 estimate £250,000 vs cap £260,000; M0021 estimate £150,000 vs cap £160,000; M0025 estimate £60,000 vs cap £75,000. | R8 applicable terms; data quality across knowledge and finance |

</details>

1. **Record what matches.** Check the figures, items and period used against the expected answer, not the wording. Note the question ID and any differences. AI-extracted values may differ from the reference extractions used for the answer key.
2. **Investigate any differences.** Look at the query each agent ran and the rules listed with the question. Typical patterns:

   * Quarters taken from the calendar year rather than the May to April financial year (R1).
   * WIP added up across periods (R3).
   * Fee cap exposure without WIP (R4).
   * The client's framework terms used where the matter has its own (R8).
   * Similar matters not matched on sector and work type (R9).
   * Industry totals that miss a sub-sector whose name does not repeat the industry word (R11) or a matter that is still open (R2).

3. **Compare the results.** If time allows, ask the remaining questions above the same way. Count matches over the same questions for both agents. The comparison shows how the ontology and business rules work together, not the separate effect of each.

Tip: if `agent_ontology_rules` says there is no data straight after you add or change the ontology, wait a few minutes and ask again. The data agent picks up ontology changes within 10 minutes, or straight away when you refresh its ontology context (see [Use Ontology as context in Fabric data agent](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ontology-sources)).

<details>
<summary>After the first comparison: add matching source instructions and example queries (optional)</summary>

Give both agents the same source settings, or leave the defaults on both, so the comparison stays fair. The settings are saved in the data agent, not in the ontology.

1. In `agent_ontology_rules`, open **Explorer > Setup**, find **Ontology data sources**, and select **+** beside each Lakehouse to mount it. If a Lakehouse is missing, refresh the ontology context. In `agent_lakehouses`, open the two Lakehouse sources you added.
2. For each source, put the text below into **Data source description** and **Data source instructions**.
3. On `lh_finance`, select **Example queries > Add example** and add the natural-language question and SQL for each example below. Start a fresh chat to test.

If you're comparing the published agents, publish both again after updating their source settings.

**lh_finance** - description
```
Contoso Legal practice management and finance data: clients, matters, fee earners, time entries, bills, and matter
financials by financial period (hours, fees billed, WIP, write-downs and write-offs). Use for questions about money,
hours, periods, or matter and client details.
```

**lh_finance** - instructions
```
Practice management and finance data. matter_financials has one row per matter and financial period with hours_recorded,
time_value_recorded_gbp, fees_billed_gbp, write_down_gbp, write_off_gbp, wip_closing_gbp (a balance, never summed across
periods) and bills_issued. financial_periods maps period_id (for example FY27-P07) to fiscal_year, fiscal_quarter and dates.
matter_sectors holds one or more NOSLegal sectors per matter; is_primary marks the one to report by. time_entries and bills are
the transaction-level detail behind matter_financials. firm_sectors and firm_markets are internal pick-lists, not NOSLegal.
```

**lh_knowledge** - description
```
Know-how extracted from Contoso Legal's SharePoint documents, plus the NOSLegal taxonomy: engagement terms, precedent
clauses, clause uses, matter lessons, sector mappings, and NOSLegal sectors, work types and places. Use for questions
about terms, clauses, lessons, taxonomy codes and the documents behind them.
```

**lh_knowledge** - instructions
```
Knowledge team data. noslegal_sectors, noslegal_work_types and noslegal_places are the open-source NOSLegal v4.02 taxonomy
(parent_* columns give the hierarchy). sector_mappings is the firm-sector to NOSLegal crosswalk (use status = 'Approved').
engagement_terms holds terms extracted from engagement letters; matter_applicable_terms gives the terms that apply to each matter.
precedent_clauses is the clause library (Standard, Fallback, Walk-away positions); clause_uses and matter_lessons come from
matter close-out notes. knowhow_documents lists the SharePoint documents behind all of these.
```

**Example queries for lh_finance**

**Fees billed by financial year**
```sql
SELECT p.fiscal_year, SUM(f.fees_billed_gbp) AS fees_billed_gbp
FROM dbo.matter_financials AS f
JOIN dbo.financial_periods AS p ON p.period_id = f.period_id
GROUP BY p.fiscal_year
ORDER BY p.fiscal_year;
```

**WIP by matter at the end of FY27 P07 (a balance: filter to one period, never sum across periods)**
```sql
SELECT f.matter_id, m.matter_name, f.wip_closing_gbp
FROM dbo.matter_financials AS f
JOIN dbo.matters AS m ON m.matter_id = f.matter_id
WHERE f.period_id = 'FY27-P07' AND f.wip_closing_gbp > 0
ORDER BY f.wip_closing_gbp DESC;
```

**Fees billed in FY26 by primary NOSLegal sector (no double counting)**
```sql
SELECT s.sector_code, SUM(f.fees_billed_gbp) AS fees_billed_gbp
FROM dbo.matter_financials AS f
JOIN dbo.financial_periods AS p ON p.period_id = f.period_id
JOIN dbo.matter_sectors AS s ON s.matter_id = f.matter_id AND s.is_primary = 1
WHERE p.fiscal_year = 'FY26'
GROUP BY s.sector_code
ORDER BY fees_billed_gbp DESC;
```

**Matter-related hours by work type and quarter in FY27**
```sql
SELECT m.work_type_code, p.fiscal_quarter, SUM(f.hours_recorded) AS hours
FROM dbo.matter_financials AS f
JOIN dbo.financial_periods AS p ON p.period_id = f.period_id
JOIN dbo.matters AS m ON m.matter_id = f.matter_id
WHERE p.fiscal_year = 'FY27'
GROUP BY m.work_type_code, p.fiscal_quarter;
```

</details>

<details>
<summary>After the first comparison: try another question or compare against the reference ontology (optional)</summary>

* Rephrase Q109 in the partner's own words, for example "onshore wind acquisition in Scotland". Look at how each agent uses the NOSLegal hierarchy: Electricity (renewable) sits under Energy supply, and Q102 and Q105 roll sub-sectors up to Manufacturing and Hospitality services.
* If you built the ontology with the agent, you can compare it with the supplied model. Repeat [the reference RDF import and manual binding](#route-b-import-the-challenge-1-reference-rdf) in a new item. Create `agent_ontology_reference` with the same data, rules, settings and instructions as `agent_ontology_rules`, then ask both agents the same questions.

</details>

## Challenge 3 (optional) - One sector language

*Firm sectors were defined by business development and consolidated over time. Hotels sit in two firm sectors, Transport & Logistics was merged into Infrastructure & Projects, and some matters were opened as General / Unassigned. Matter markets mix places, sectors and client segments.*

This challenge adds the firm's own sectors and matter markets to the shared ontology:

* Complete Part 0 and prepare the know-how tables with Notebook 02. Routes A and B extend an existing Challenge 1 ontology. If you skipped building that ontology, use Route C; it supplies the base types as well as the extension.
* You'll ask the new questions in `agent_ontology_rules`. If you skipped Challenge 2, setup for that agent is included below. Part 0 loads the five additional tables.

Typical time: 60 minutes.

<details>
<summary>Optional: explore AI-proposed sector mappings with Notebook 03</summary>

You do not need to run this notebook to extend the ontology. All routes use the approved crosswalk loaded in Part 0.

1. Run [Notebook 03](notebooks/03_sector_mapping_ai.ipynb). It:

   * Scores every firm sector against every NOSLegal sector with `ai.similarity`.
   * Asks the model to judge the top candidates (Exact, Includes, Overlaps, Not related) with `ai.generate_response`.
   * Compares the proposals with the knowledge team's approved crosswalk.
   * Classifies the matter markets with `ai.classify`.
   * Proposals are saved as `sector_mappings_ai_proposed` with status Proposed.
2. Discuss the differences: which mappings would you approve? Where is the open-source description better than the firm's?

</details>

### Choose your ontology route

All three routes use the approved `sector_mappings` table, not the experimental `sector_mappings_ai_proposed` table. Choose the route that matches your starting point:

| What you did in Challenge 1 | Recommended route | What to do |
|---|---|---|
| Built with the Ontology agent (Route A) | **A — Extend with the Ontology agent** | Add the Challenge 3 types to your existing ontology and verify the bindings. |
| Imported the Challenge 1 RDF and bound it manually (Route B) | [**B — Extend manually**](#route-b-extend-the-existing-ontology-manually) | Keep the same ontology. Add and bind the new types manually. |
| Skipped building the ontology | [**C — Import the combined RDF**](#route-c-use-the-combined-rdf-and-bind-manually) | Start in a new item. Bind the types and add the rules for both challenges. |

If the agent cannot extend the ontology on Route A, switch to Route B and finish manually in the same item.

#### Route A: extend the existing ontology with the Ontology agent

Open the ontology you used in Challenge 1. Select **Home > Ontology agent**, stay in **Plan** mode and paste the prompt below. Do not create a new ontology or import an RDF on this route.

```text
Extend this ontology for Contoso Legal's sector alignment and financial
reporting use case: how the firm's own sectors and matter markets map to
the NOSLegal taxonomy, and fees reported on the NOSLegal sectors.

Discover only these additional dbo tables:
lh_finance:
firm_markets, firm_sectors.
lh_knowledge:
market_place_map, market_sector_map, sector_mappings.

Keep the existing entity types, identifiers and bindings. Add entity types,
properties, relationships and data bindings for the new tables, including
links from existing entity types, such as the firm sector and market codes
held on matters and the primary sector code held on clients.
Exclude experimental *_ai and *_ai_proposed tables and other sources.
Inspect schemas and sample rows. Do not assume every table must be an entity.
Preserve each entity's row grain. Explain the evidence for each relationship
and flag uncertain joins or business assumptions rather than inventing them.

Stay in Plan mode. Validate the change and show the canvas preview.
Do not apply changes or modify source tables.
```

<details>
<summary>Guided extension prompt (alternative)</summary>

```text
Extend this ontology with the firm's own sectors and matter markets.
Keep the existing entity types, identifiers and bindings. Use only
these additional dbo tables, and exclude *_ai and *_ai_proposed tables
and all other sources.
lh_finance: firm_sectors, firm_markets.
lh_knowledge: sector_mappings, market_place_map, market_sector_map.

Entity types (table, key): FirmSector (firm_sectors, firm_sector_code),
FirmMarket (firm_markets, market_code) and SectorMapping
(sector_mappings, mapping_id). Keep each column as a property with the
same name and data type. market_place_map and market_sector_map are
link tables for relationship types, not entity types.

Relationship types (origin -> target: join):
MappingFromFirmSector (SectorMapping -> FirmSector: firm_sector_code);
MappingToSector (SectorMapping -> Sector: noslegal_sector_code =
sector_code);
MarketIsPlace (FirmMarket -> Place: link table
lh_knowledge.market_place_map, market_code and place_code);
MarketIsSector (FirmMarket -> Sector: link table
lh_knowledge.market_sector_map, market_code and sector_code);
ClientPrimarySector (Client -> Sector: primary_sector_code =
sector_code);
MatterRecordedUnderFirmSector (Matter -> FirmSector: firm_sector_code);
MatterInMarket (Matter -> FirmMarket: market_code).
A matter without a market_code has no MatterInMarket link: keep it.

Stay in Plan mode. Validate the change and show the canvas preview.
Do not apply changes or modify source tables.
```

</details>

Review the preview to make sure the Challenge 1 types and bindings are unchanged. Switch to **Act** mode, apply the reviewed change to this ontology only, and export a copy via **Home > Export > RDF/XML (.rdf)**. Compare it with the [combined reference RDF](ontology/contoso-legal-know-how.rdf): **15 entity types, 24 relationship types and 144 data properties**. To have the agent help compare in **Plan** mode, attach a `.txt` copy with the RDF/XML text unchanged and ask it to list differences without applying changes. If it needs a fix, review it in **Plan** before applying it in **Act**.

Skip Routes B and C and continue with [the Challenge 3 bindings](#finish-the-challenge-3-bindings).

#### Route B: extend the existing ontology manually

Open the ontology you used in Challenge 1. Keep its types, bindings and rules. Do not import another RDF or use the Ontology agent on this route.

Skip Route C and go straight to [the Challenge 3 bindings](#finish-the-challenge-3-bindings) to create and bind the new entity types, then create and bind the new relationships.

#### Route C: use the combined RDF and bind manually

Use this route to start with the combined model instead of building the Challenge 1 ontology first. It does not replace Part 0 or Notebook 02: the bindings still need those Lakehouse tables.

1. Select **+ New item > Ontology** to create a new, empty item. Select **Import ontology**, choose the [combined reference RDF](ontology/contoso-legal-know-how.rdf), and select **Start import**. Expect **15 entity types and 24 relationship types**. Download the import log before closing the summary. The RDF contains the types, not their live bindings or business rules.
2. Manually configure the Challenge 1 bindings and rules using the panel below. Then continue with **Finish the Challenge 3 bindings**. Do not use the Ontology agent to bind the imported types.

<details>
<summary>Route C only (required): add the Challenge 1 bindings and rules</summary>

1. For each entity below, select it on the canvas and open **Bind data**. Choose the listed Lakehouse table, map the properties to the matching columns and set the listed key.
2. For each relationship below, select it on the canvas and set **Use mapping table** and both endpoint properties as listed. When **On**, select the listed table and both **Match with** columns. When **Off**, use the endpoint properties directly. Save each binding.
3. Select **Home > + Add > Rule** and add the listed rules with their definitions and concept links.

**Entity bindings**

| Entity type | Lakehouse | Table | Key property | Properties |
|---|---|---|---|---|
| Sector | `lh_knowledge` | `noslegal_sectors` | `sector_code` | 9 |
| WorkType | `lh_knowledge` | `noslegal_work_types` | `work_type_code` | 8 |
| Place | `lh_knowledge` | `noslegal_places` | `place_code` | 8 |
| Client | `lh_finance` | `clients` | `client_id` | 9 |
| Matter | `lh_finance` | `matters` | `matter_id` | 15 |
| FinancialPeriod | `lh_finance` | `financial_periods` | `period_id` | 8 |
| MatterFinancials | `lh_finance` | `matter_financials` | `matter_period_id` | 11 |
| KnowHowDocument | `lh_knowledge` | `knowhow_documents` | `document_id` | 15 |
| EngagementTerms | `lh_knowledge` | `engagement_terms` | `terms_id` | 18 |
| PrecedentClause | `lh_knowledge` | `precedent_clauses` | `clause_id` | 11 |
| ClauseUse | `lh_knowledge` | `clause_uses` | `clause_use_id` | 6 |
| MatterLesson | `lh_knowledge` | `matter_lessons` | `lesson_id` | 5 |

**Relationship bindings**

| Relationship | Origin entity property | Target entity property | Use mapping table | Mapping table | Match with origin | Match with target |
|---|---|---|---|---|---|---|
| `SectorHasParent` | `Sector.parent_sector_code` | `Sector.sector_code` | Off | - | - | - |
| `WorkTypeHasParent` | `WorkType.parent_work_type_code` | `WorkType.work_type_code` | Off | - | - | - |
| `MatterForClient` | `Matter.client_id` | `Client.client_id` | Off | - | - | - |
| `MatterHasWorkType` | `Matter.work_type_code` | `WorkType.work_type_code` | Off | - | - | - |
| `MatterInSector` | `Matter.matter_id` | `Sector.sector_code` | On | `lh_finance.matter_sectors` | `matter_id` | `sector_code` |
| `MatterGovernedBy` | `Matter.governing_law_code` | `Place.place_code` | Off | - | - | - |
| `FinancialsForMatter` | `MatterFinancials.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `FinancialsInPeriod` | `MatterFinancials.period_id` | `FinancialPeriod.period_id` | Off | - | - | - |
| `DocumentForClient` | `KnowHowDocument.client_id` | `Client.client_id` | Off | - | - | - |
| `TermsFromDocument` | `EngagementTerms.document_id` | `KnowHowDocument.document_id` | Off | - | - | - |
| `TermsForClient` | `EngagementTerms.client_id` | `Client.client_id` | Off | - | - | - |
| `TermsForMatter` | `EngagementTerms.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `TermsGovernedBy` | `EngagementTerms.governing_law_code` | `Place.place_code` | Off | - | - | - |
| `MatterHasApplicableTerms` | `Matter.matter_id` | `EngagementTerms.terms_id` | On | `lh_knowledge.matter_applicable_terms` | `matter_id` | `terms_id` |
| `ClauseUseOnMatter` | `ClauseUse.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `ClauseUseOfPrecedent` | `ClauseUse.clause_id` | `PrecedentClause.clause_id` | Off | - | - | - |
| `LessonForMatter` | `MatterLesson.matter_id` | `Matter.matter_id` | Off | - | - | - |

**Business rules**

| ID | Name | Definition (paste as the rule definition) | Link to | Questions that test it |
|---|---|---|---|---|
| R1 | Financial calendar | Contoso Legal's financial year runs from 1 May to 30 April and is named after the year in which it ends: FY27 is 1 May 2026 to 30 April 2027. Periods run P01 (May) to P12 (April). Quarters: Q1 = P01-P03 (May-Jul), Q2 = P04-P06 (Aug-Oct), Q3 = P07-P09 (Nov-Jan), Q4 = P10-P12 (Feb-Apr). Always use FinancialPeriod, never calendar years, when a question mentions FY, periods or quarters. | **Entity types:** `FinancialPeriod`, `MatterFinancials` | Q101, Q102, Q104, Q105, Q302, Q303 |
| R2 | Fees billed | Fees billed are professional fees on issued bills, excluding VAT and disbursements, recognised in the financial period of the bill date. "Revenue" and "billings" mean fees billed in this model. Use the bill date or financial period to decide which fees fall in the reporting period. Do not use matter status, open date or close date as billing filters unless the question asks for a specific set of matters. Open matters can bill, and closed matters can still be billed after they close. | **Property:** `MatterFinancials.fees_billed_gbp` | Q101, Q104, Q105, Q107, Q302, Q303 |
| R3 | Work in progress | WIP is recorded time at standard rates that has been neither billed nor written off. wip_closing_gbp is a closing balance at period end: never add it up across periods; use the value for the requested period (default: the latest closed period, FY27-P07). | **Property:** `MatterFinancials.wip_closing_gbp` | Q103 |
| R4 | Fee cap exposure | Monitor a matter when its applicable terms (R8) have a non-null, positive fee_cap_gbp, regardless of the fee_arrangement value. Fee-cap usage = (fees billed to date + WIP at the as-of date) / fee_cap_gbp. Sum fees_billed_gbp across all matter periods through the as-of period. Use wip_closing_gbp for the as-of period only. If that WIP is missing, report it as missing, not zero. A matter is at risk at 90% or more of its cap and over cap above 100%. | **Entity types:** `EngagementTerms`, `MatterFinancials`, `Matter` | Q103 |
| R5 | Report by primary sector | A matter can be tagged with several NOSLegal sectors. Report fees, hours and WIP by the matter's primary sector only (is_primary = true) so nothing is double counted. When the sector asked about is a top-level sector, including one chosen for an industry under R11, roll its sub-sectors up into it with SectorHasParent. When it is a sub-sector, such as Hotels and accommodation services, use that sub-sector alone: never widen it to its parent sector or add sibling sub-sectors. | **Entity types:** `Sector`, `Matter`; **Relationship type:** `MatterInSector` | Q102, Q105, Q302, Q303 |
| R8 | Applicable terms | Matter-specific terms of engagement take precedence over the client's framework terms. MatterHasApplicableTerms already applies this rule; use it rather than joining terms to matters through the client. | **Entity types:** `EngagementTerms`, `Matter` | Q103, Q106, Q107, Q108 |
| R9 | Similar matters | Two matters are similar when they share the same primary NOSLegal level-2 sector and the same level-2 work type; the same governing-law jurisdiction makes the match stronger. Use closed matters for benchmarks of hours and fees. | **Entity types:** `Matter`, `Sector`, `WorkType`, `Place` | Q109 |
| R10 | Evidence and jurisdictions | Values extracted from know-how documents are provisional unless review_status is Reviewed: cite the document_id and quote. Governing law uses NOSLegal place codes: GB-EAW England and Wales, GB-SCT Scotland, GB-NIR Northern Ireland. Never use GB alone for governing law. | **Entity types:** `KnowHowDocument`, `EngagementTerms`, `Place` | Q107, Q109 |
| R11 | Industries mean whole sectors | An industry named in a question, such as "manufacturing", "hospitality" or "renewables", means the one NOSLegal sector closest in meaning, at whatever level (Manufacturing is a top-level sector, Electricity (renewable) a sub-sector), together with every sub-sector under it, by the matter's primary sector (R5), even when a sub-sector's name does not repeat the industry word. Keep matters whose primary sector code is that code or starts with it and a hyphen (in SQL: sector_code = 'sec-xxx' OR sector_code LIKE 'sec-xxx-%'); no join to the taxonomy is needed. Never build the list of sectors by matching words in sector, client, matter or document names. Use firm (BD) sectors only when a question asks about them, for example "our Real Estate sector", even if one has a similar name. | **Entity types:** `Sector`, `Matter`; **Relationship types:** `SectorHasParent`, `MatterInSector` | Q102, Q105, Q302 |

</details>

### Finish the Challenge 3 bindings

All three routes continue here. Expect **15 entity types and 24 relationship types** across the two challenges.

* **Route A:** check that the agent's extension uses the settings below. Correct any differences before moving on.
* **Route B:** create and bind the new types manually as described below. Keep your Challenge 1 setup.
* **Route C:** the import already created the types. Bind them manually using the tables below.

1. **Entities:** on Route B, create each missing type from the entity table with **Home > + Add > Entity type**. Select the type and open **Bind data** (or **Add properties from data** for a new type). Choose the listed Lakehouse table, map matching columns to its properties and set the listed key. For an existing binding, verify it in **Configure > Properties**.
2. **Relationships:** on Route B, create each missing relationship with **Home > + Add > Relationship type**. The origin and target types are the names before the dots in the endpoint property columns. Select the relationship on the canvas, set **Use mapping table**, and select both endpoint properties. When **On**, also select the listed table and both **Match with** columns. When **Off**, use the listed endpoint properties directly. Save each binding you add or change. A missing market code means no `MatterInMarket` link, not a missing matter.

**Entity bindings**

| Entity type | Lakehouse | Table | Key property | Properties |
|---|---|---|---|---|
| FirmSector | `lh_finance` | `firm_sectors` | `firm_sector_code` | 6 |
| FirmMarket | `lh_finance` | `firm_markets` | `market_code` | 4 |
| SectorMapping | `lh_knowledge` | `sector_mappings` | `mapping_id` | 11 |

**Relationship bindings**

| Relationship | Origin entity property | Target entity property | Use mapping table | Mapping table | Match with origin | Match with target |
|---|---|---|---|---|---|---|
| `MappingFromFirmSector` | `SectorMapping.firm_sector_code` | `FirmSector.firm_sector_code` | Off | - | - | - |
| `MappingToSector` | `SectorMapping.noslegal_sector_code` | `Sector.sector_code` | Off | - | - | - |
| `MarketIsPlace` | `FirmMarket.market_code` | `Place.place_code` | On | `lh_knowledge.market_place_map` | `market_code` | `place_code` |
| `MarketIsSector` | `FirmMarket.market_code` | `Sector.sector_code` | On | `lh_knowledge.market_sector_map` | `market_code` | `sector_code` |
| `ClientPrimarySector` | `Client.primary_sector_code` | `Sector.sector_code` | Off | - | - | - |
| `MatterRecordedUnderFirmSector` | `Matter.firm_sector_code` | `FirmSector.firm_sector_code` | Off | - | - | - |
| `MatterInMarket` | `Matter.market_code` | `FirmMarket.market_code` | Off | - | - | - |

### Add the new rules and test the extension

Once the Challenge 3 bindings are in place, select **Home > + Add > Rule** and add the two rules below, linking the listed concepts. Keep the Challenge 1 rules; R1, R2, R5 and R11 still apply.

| ID | Name | Definition (paste as the rule definition) | Link to | Questions that test it |
|---|---|---|---|---|
| R6 | Approved crosswalk only | When using the firm-to-NOSLegal crosswalk, use only SectorMapping rows with status Approved. Proposed rows, including AI-assisted proposals, are under review by the knowledge team and business development. The firm sector a matter is recorded under is the one on the matter (MatterRecordedUnderFirmSector), and its NOSLegal sectors are those in MatterInSector: never derive either from a SectorMapping. A mapping can suggest which firm sector a matter should be under, for example when it is General / Unassigned. | **Entity types:** `SectorMapping`, `FirmSector`, `Matter`; **Relationship type:** `MatterRecordedUnderFirmSector` | Q301, Q303 |
| R7 | Markets are not sectors | A FirmMarket (matter market) has a market_kind of Place, Sector, Client segment or Theme. Place markets map to NOSLegal places and Sector markets to NOSLegal sectors. Never report a market as if it were a sector. | **Entity types:** `FirmMarket`, `Place`, `Sector` | - |

Suggested rule metadata: `category: taxonomy`; `owner: Data team` or `owner: Knowledge team`.

<details>
<summary>Set up agent_ontology_rules if you skipped Challenge 2</summary>

Create a **data agent** named `agent_ontology_rules`, set **Runtime** to **Preview** and add your extended ontology as its source. Do not add the Lakehouses separately; the ontology brings them as data sources. If your types have different names, substitute your names in the text below before pasting it into **Agent instructions**. Then publish the data agent.

```text
You support the data and knowledge teams of Contoso Legal LLP, a fictional law firm. All clients, matters and amounts are fictional.
Answer in British English. Show amounts in GBP rounded to the nearest pound and state the financial period or as-of date you used.
The as-of date for "current" or "now" is 30 November 2026, the end of FY27 P07.
When an answer uses a value from a know-how document, cite the document_id.
If a question is ambiguous (for example sector versus market), say which interpretation you used.
Support group by in GQL.

Business rules:
R1 Financial calendar: Contoso Legal's financial year runs from 1 May to 30 April and is named after the year in which it ends: FY27 is 1 May 2026 to 30 April 2027. Periods run P01 (May) to P12 (April). Quarters: Q1 = P01-P03 (May-Jul), Q2 = P04-P06 (Aug-Oct), Q3 = P07-P09 (Nov-Jan), Q4 = P10-P12 (Feb-Apr). Always use FinancialPeriod, never calendar years, when a question mentions FY, periods or quarters.
R2 Fees billed: Fees billed are professional fees on issued bills, excluding VAT and disbursements, recognised in the financial period of the bill date. "Revenue" and "billings" mean fees billed in this model. Use the bill date or financial period to decide which fees fall in the reporting period. Do not use matter status, open date or close date as billing filters unless the question asks for a specific set of matters. Open matters can bill, and closed matters can still be billed after they close.
R3 Work in progress: WIP is recorded time at standard rates that has been neither billed nor written off. wip_closing_gbp is a closing balance at period end: never add it up across periods; use the value for the requested period (default: the latest closed period, FY27-P07).
R4 Fee cap exposure: Monitor a matter when its applicable terms (R8) have a non-null, positive fee_cap_gbp, regardless of the fee_arrangement value. Fee-cap usage = (fees billed to date + WIP at the as-of date) / fee_cap_gbp. Sum fees_billed_gbp across all matter periods through the as-of period. Use wip_closing_gbp for the as-of period only. If that WIP is missing, report it as missing, not zero. A matter is at risk at 90% or more of its cap and over cap above 100%.
R5 Report by primary sector: A matter can be tagged with several NOSLegal sectors. Report fees, hours and WIP by the matter's primary sector only (is_primary = true) so nothing is double counted. When the sector asked about is a top-level sector, including one chosen for an industry under R11, roll its sub-sectors up into it with SectorHasParent. When it is a sub-sector, such as Hotels and accommodation services, use that sub-sector alone: never widen it to its parent sector or add sibling sub-sectors.
R6 Approved crosswalk only: When using the firm-to-NOSLegal crosswalk, use only SectorMapping rows with status Approved. Proposed rows, including AI-assisted proposals, are under review by the knowledge team and business development. The firm sector a matter is recorded under is the one on the matter (MatterRecordedUnderFirmSector), and its NOSLegal sectors are those in MatterInSector: never derive either from a SectorMapping. A mapping can suggest which firm sector a matter should be under, for example when it is General / Unassigned.
R7 Markets are not sectors: A FirmMarket (matter market) has a market_kind of Place, Sector, Client segment or Theme. Place markets map to NOSLegal places and Sector markets to NOSLegal sectors. Never report a market as if it were a sector.
R8 Applicable terms: Matter-specific terms of engagement take precedence over the client's framework terms. MatterHasApplicableTerms already applies this rule; use it rather than joining terms to matters through the client.
R9 Similar matters: Two matters are similar when they share the same primary NOSLegal level-2 sector and the same level-2 work type; the same governing-law jurisdiction makes the match stronger. Use closed matters for benchmarks of hours and fees.
R10 Evidence and jurisdictions: Values extracted from know-how documents are provisional unless review_status is Reviewed: cite the document_id and quote. Governing law uses NOSLegal place codes: GB-EAW England and Wales, GB-SCT Scotland, GB-NIR Northern Ireland. Never use GB alone for governing law.
R11 Industries mean whole sectors: An industry named in a question, such as "manufacturing", "hospitality" or "renewables", means the one NOSLegal sector closest in meaning, at whatever level (Manufacturing is a top-level sector, Electricity (renewable) a sub-sector), together with every sub-sector under it, by the matter's primary sector (R5), even when a sub-sector's name does not repeat the industry word. Keep matters whose primary sector code is that code or starts with it and a hyphen (in SQL: sector_code = 'sec-xxx' OR sector_code LIKE 'sec-xxx-%'); no join to the taxonomy is needed. Never build the list of sectors by matching words in sector, client, matter or document names. Use firm (BD) sectors only when a question asks about them, for example "our Real Estate sector", even if one has a similar name.
```

</details>

If you're reusing `agent_ontology_rules`, refresh its ontology context. If you imported the combined RDF into a new item, make sure the agent uses that item rather than the earlier one.

Ask these questions in fresh chats and compare with the expected answers:

| ID | Ask the agent | Expected answer | Rules to check |
|---|---|---|---|
| Q301 | Which industries does our Sport & Leisure sector cover? | Sports, Gambling, and Hotels and accommodation services | R6 approved crosswalk only: Arts and culture is only proposed |
| Q302 | How much transport and logistics work did we bill last financial year? | £241,583 in FY26: M0060 £176,796 and M0042 £64,787, both now under Infrastructure & Projects | R11 transport and logistics is NOSLegal Transportation and storage with all its sub-sectors; R2 billing by bill date, including open matters; R5 primary sector; R1 financial year (FY26) |
| Q303 | How much did we bill in FY26 for matters whose primary NOSLegal sector is Hotels and accommodation services, and under which firm sectors were those matters recorded? | £190,662 in total, split Consumer & Retail £96,216 and Sport & Leisure £94,446 - the same NOSLegal sector is recorded under two different firm sectors. | R1 financial year; R5 primary sector, the sub-sector alone; R6 the firm sector recorded on the matter |

**Optional regression check:** Re-ask the same Challenge 1 questions you tested earlier in fresh chats with `agent_ontology_rules`. Compare with the expected answers and your earlier results: did adding the firm's sectors and markets change any answers?

## Show and tell (5 minutes each)

* Three questions where your two agents' answers differed, and how you checked them.
* What made the difference: the taxonomy, a relationship, a rule, a synonym or the extraction.
* What the Ontology agent inferred on its own and what needed your input.
* What the firm would need to do for real: data owners, SharePoint access, review workflow for extracted terms, who approves the sector crosswalk.

## Optional: the know-how full text with Azure AI Search

*The ontology holds the facts extracted from the PDFs, so the agent can count and total them. An Azure AI Search index holds the full text, so the same agent can also quote what the documents say and show which one it used, including the six practice notes that no notebook extracts. This is the only part of the hackathon that needs an Azure resource: the facilitators demo it, and teams with an Azure subscription can add it after scoring `agent_ontology_rules` in Challenge 2.*

You need an Azure AI Search service on the Basic tier or higher, in the same Microsoft Entra tenant as your Fabric workspace, Owner rights on it to assign roles, and the Admin or Member role in the Fabric workspace. Typical time: 30 minutes, once the search service exists.

1. **Set up the Foundry IQ (Azure AI search service)** in the Azure portal:
   * **Security + networking > Identity:** turn **System assigned** on and save.
   * **Security + networking > Keys:** set **API access control** to **Both**: the data agent uses role-based access and the indexing cell uses the admin key. Copy the **Primary admin key**, and the **Url** from **Overview**.
   * **Settings > Semantic ranker:** select the **Free** plan.
   * **Access control (IAM):** assign **Search Index Data Contributor** and **Search Index Data Reader** to yourself and to everyone who will ask the agent questions. The data agent searches the index as the person asking.
2. **Let the search service read the Lakehouse.** In the Fabric workspace, select **Manage access > Add people or groups**, search for the search service's name and add it as **Contributor**. The Fabric setting *Users can access data stored in OneLake with apps external to Fabric* must be on; it is on by default.
3. **Index the PDFs.** Create a notebook, attach `lh_knowledge` as the default Lakehouse, and paste the code directly below. Set `SEARCH_ENDPOINT` and `SEARCH_ADMIN_KEY`, then run it. The cell copies the PDFs to `Files/knowhow_index` because the indexer cannot read SharePoint shortcuts. It creates and runs the indexer, then tests search. Expect 74 documents and `KH-PN-002.pdf` (the onshore wind practice note) at the top of the test results.

   <details>
   <summary>Copy the indexing cell</summary>

   ```python
   # Index the know-how PDFs in Azure AI Search. Attach lh_knowledge as the default Lakehouse.
   SEARCH_ENDPOINT = "https://<your-search-service>.search.windows.net"
   SEARCH_ADMIN_KEY = ""            # Keys > Primary admin key (or read it from Azure Key Vault)
   INDEX_NAME = "knowhow-fulltext"
   INDEX_FOLDER = "knowhow_index"   # an ordinary folder: the indexer cannot read a SharePoint shortcut
   API_VERSION = "2026-10-01"

   import glob, os, shutil, time
   import requests, notebookutils

   if not SEARCH_ADMIN_KEY or "<" in SEARCH_ENDPOINT:
       raise ValueError("Set SEARCH_ENDPOINT and SEARCH_ADMIN_KEY first.")
   ctx = notebookutils.runtime.context
   if ctx.get("defaultLakehouseName") != "lh_knowledge":
       raise ValueError("Attach lh_knowledge as the notebook's default Lakehouse, then rerun.")
   WORKSPACE_ID, LAKEHOUSE_ID = ctx["currentWorkspaceId"], ctx["defaultLakehouseId"]

   # 1. Copy the PDFs from Files/knowhow into the ordinary folder
   src, dst = "/lakehouse/default/Files/knowhow", f"/lakehouse/default/Files/{INDEX_FOLDER}"
   pdfs = sorted(glob.glob(f"{src}/*/*.pdf"))
   if not pdfs:
       raise FileNotFoundError(f"No PDFs in {src}: finish Part 0 step 3 first.")
   for path in pdfs:
       target = os.path.join(dst, os.path.relpath(path, src))
       os.makedirs(os.path.dirname(target), exist_ok=True)
       shutil.copyfile(path, target)
   print(f"Copied {len(pdfs)} PDFs to Files/{INDEX_FOLDER}")   # expect 74

   # 2. Create the data source, index and indexer, and run the indexer
   DATASOURCE, INDEXER = f"{INDEX_NAME}-ds", f"{INDEX_NAME}-indexer"
   HEADERS = {"api-key": SEARCH_ADMIN_KEY, "Content-Type": "application/json"}

   def call(method, path, body=None, ok=(200, 201, 204)):
       r = requests.request(method, f"{SEARCH_ENDPOINT.rstrip('/')}/{path}",
                            params={"api-version": API_VERSION}, headers=HEADERS, json=body)
       if r.status_code not in ok:
           raise RuntimeError(f"{method} {path} returned {r.status_code}: {r.text[:500]}")
       return r.json() if r.content else None

   INDEX = {
       "name": INDEX_NAME,
       "fields": [
           {"name": "id", "type": "Edm.String", "key": True, "searchable": False},
           {"name": "title", "type": "Edm.String", "searchable": True, "filterable": True},
           {"name": "content", "type": "Edm.String", "searchable": True},
           {"name": "filePath", "type": "Edm.String", "searchable": False, "filterable": True},
       ],
       "semantic": {"defaultConfiguration": "default", "configurations": [{
           "name": "default",
           "prioritizedFields": {"titleField": {"fieldName": "title"},
                                 "prioritizedContentFields": [{"fieldName": "content"}]}}]},
   }
   INDEXER_DEFINITION = {
       "name": INDEXER, "dataSourceName": DATASOURCE, "targetIndexName": INDEX_NAME,
       "parameters": {"configuration": {"indexedFileNameExtensions": ".pdf",
                                        "dataToExtract": "contentAndMetadata"}},
       "fieldMappings": [
           {"sourceFieldName": "metadata_storage_path", "targetFieldName": "id",
            "mappingFunction": {"name": "base64Encode"}},
           {"sourceFieldName": "metadata_storage_name", "targetFieldName": "title"},
           {"sourceFieldName": "metadata_storage_path", "targetFieldName": "filePath"},
       ],
   }

   def build(folder):
       """Recreate the data source, index and indexer for one folder, wait for the run and count the documents."""
       call("DELETE", f"indexers/{INDEXER}", ok=(204, 404))
       call("DELETE", f"indexes/{INDEX_NAME}", ok=(204, 404))
       call("PUT", f"datasources/{DATASOURCE}", {
           "name": DATASOURCE, "type": "onelake",
           "credentials": {"connectionString": f"ResourceId={WORKSPACE_ID}"},
           "container": {"name": LAKEHOUSE_ID, "query": folder}})
       call("PUT", f"indexes/{INDEX_NAME}", INDEX)
       call("PUT", f"indexers/{INDEXER}", INDEXER_DEFINITION)   # a new indexer runs straight away
       last = {}
       for _ in range(60):
           time.sleep(10)
           last = call("GET", f"indexers/{INDEXER}/status").get("lastResult") or {}
           if last.get("status") not in (None, "inProgress"):
               break
       time.sleep(5)
       found = call("POST", f"indexes/{INDEX_NAME}/docs/search", {"search": "*", "count": True, "top": 0})
       return last, found["@odata.count"]

   # Microsoft's guide does not say whether the folder is relative to Files, so try both forms
   for folder in (INDEX_FOLDER, f"Files/{INDEX_FOLDER}"):
       try:
           last, documents = build(folder)
       except RuntimeError as e:
           print(f"Folder {folder}: {e}")
           continue
       print(f"Folder {folder}: indexer {last.get('status')}, {last.get('itemsProcessed')} processed, "
             f"{last.get('itemsFailed')} failed, {documents} documents in the index")
       for error in (last.get("errors") or [])[:3]:
           print("   ", error.get("errorMessage"))
       if documents:
           break
   else:
       raise RuntimeError("Nothing was indexed: see the errors above and 'If something goes wrong' in the guide.")

   # 3. Test search: KH-PN-002.pdf, the onshore wind practice note, should come first
   query = {"search": "effort on onshore wind acquisitions in Scotland", "select": "title,filePath", "top": 3}
   try:
       hits = call("POST", f"indexes/{INDEX_NAME}/docs/search", {**query, "queryType": "semantic"})
   except RuntimeError as e:
       print("Semantic search failed (is the semantic ranker on?), so this test uses keyword search:", e)
       hits = call("POST", f"indexes/{INDEX_NAME}/docs/search", query)
   for hit in hits["value"]:
       print(hit["title"], "|", hit["filePath"])
   ```

   </details>

4. **Ask before you add.** In a fresh chat with `agent_ontology_rules`, ask the fee-cap question and then the follow-up. Keep the answers:

   > As at 30 November 2026 (end of FY27 P07), which open capped-fee matters have used at least 90% of their fee cap? Show the cap, fees billed to date, WIP and the percentage used.

   > What does our practice note say we should do about these matters?
5. **Add the index to `agent_ontology_rules`.** Go to the **Data** tab and select **Add AI Search Index**, paste the search service URL and choose `knowhow-fulltext`. Set **Search type** to **Semantic** and **Number of documents** to 5. Paste this as the context, then publish the data agent again:

   ```text
   Full text of Contoso Legal's know-how documents: engagement letters, precedent clauses, practice notes and matter close-out notes.
   Use it for wording, guidance and narrative. Use the ontology for numbers, lists and anything that must be counted or totalled.
   ```
6. **Ask the same two questions again** in a fresh chat and compare:
   * With the index, the agent quotes the capped-fee practice note (KH-PN-001): an early warning to the client at 80% of the cap, escalation to the matter partner at 90%, and no billing for time recorded after the cap is reached unless the client agrees a change in scope.

   Check that each narrative answer names its source document.

If something goes wrong:

* **No PDFs found:** finish Part 0 step 3, so that `Files/knowhow` holds the four libraries.
* **Nothing indexed:** check that the search service is a Contributor in the workspace (step 2) and that its identity is on (step 1). The cell prints the indexer's errors. It gives the folder first as `knowhow_index` and then as `Files/knowhow_index`, because Microsoft's guide does not say which form the indexer expects.
* **The agent cannot search the index:** check your two **Search Index Data** roles and that **API access control** is **Both** or **Role-based access control**.
* **No sources under the answer:** the index needs a field named `url`, `sourceUrl`, `filePath`, `path` or `folderPath`; the cell adds `filePath`.

Connecting a data agent to an Azure AI Search index is in preview. See Microsoft's [data agent guide](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ai-search-index) and [OneLake indexer guide](https://learn.microsoft.com/en-us/azure/search/search-how-to-index-onelake-files).

## Known issues and tips

* Ontology import works only into an empty ontology item. Review the import summary before closing it.
* The Ontology agent's conversation lives in your browser tab: refreshing or closing the page ends it, and the agent starts afresh next time. Applying a change has no undo in the conversation; restore an earlier definition from the ontology's version history.
* If the Ontology agent is unavailable, ask the Fabric administrator to check the Copilot and cross-geo processing settings in Part 0. Meanwhile, use [Route B in Challenge 1](#route-b-import-the-challenge-1-reference-rdf) or [Route B in Challenge 3](#route-b-extend-the-existing-ontology-manually) to continue without the agent.
* A data agent does not currently work with an ontology that uses semantic models for binding: bind to Lakehouse tables, as here.
* Add "Support group by in GQL" to agent instructions to help aggregation.
* Multimodal AI functions read PDF, images and text files, not Word: convert .docx to PDF or extract text first.
* AI functions consume capacity: notebook 02 reads up to 68 PDFs. The progress bar's stats mode estimates CU use; `USE_REFERENCE_EXTRACTIONS = True` skips the AI calls entirely.
* If notebook 02 raises `RuntimeError: This event loop is already running`, rerun its setup cells: the installation cell includes `nest_asyncio`, and the imports cell calls `nest_asyncio.apply()` before importing the pandas AI functions. Installing packages can restart Python, so rerun the notebook from the top after installation. See the [pandas AI functions runtime compatibility guidance](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/runtime-2-0-workarounds#configure-pandas-ai-functions).
* If notebook 02 raises `DeploymentConfigNotFound` from `/openai/responses`, rerun its imports/setup cell: it explicitly selects `gpt-5-mini` and the Responses API using the [Fabric Runtime 2.0 compatibility settings](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/runtime-2-0-workarounds#configure-pandas-ai-functions). Older runtime defaults can select an unavailable deployment such as `gpt-4.1-mini`. Keep `api_type="responses"` for `column_type="path"`: file-based PDF input does not support `chat_completions`. If the error persists with these settings, ask the Fabric administrator to check AI endpoint availability and tenant settings.
* Why AI functions? They need no Azure resources, so everyone can run them in their own workspace. For production, the firm should consider Azure Content Understanding, which reads Word files and returns a confidence score and source location for every field: see `docs/extraction-options.md`.
* Stuck generating the data from the PDFs? Set `USE_REFERENCE_EXTRACTIONS = True` in Notebook 02 and rerun it to load the reviewed rows without AI.
