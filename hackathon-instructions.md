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
| `ontology` | `contoso-legal-full.rdf` (15 entity types, 33 relationship types), `contoso-legal-challenges-1-2-know-how.rdf` (the ontology Challenges 1 and 2 share), `contoso-legal-challenge-4-sector-alignment.rdf`, `bindings.md`, `business-rules.md` |
| `notebooks` | `01_load_lakehouses`, `02_extract_knowhow_ai_functions`, `03_sector_mapping_ai`, `04_evaluate_agents` |
| `agent` | Agent and data source instructions, example queries |
| `evaluation` | `question_bank.csv` (19 questions with expected answers), `expected_answers.md`, and `reference_extractions/`: the reviewed answer key for the know-how you extract from the PDFs (38 engagement terms, 36 precedent clause positions, 22 clause uses, 38 lessons). Notebook 02 scores your extraction against it and can load it if you get stuck |

## Part 0 - Setup (facilitators before the day; participants can rerun)

1. **Capacity and tenant settings.** You need a Fabric capacity and a Fabric administrator to enable the tenant settings for ontology (preview) items and data agents. AI functions also need *Users can use Copilot and other features powered by Azure OpenAI* and, depending on region, cross-geo processing. No Azure AI resources are required: AI functions use Fabric's built-in AI endpoint and consume capacity.
2. **One workspace per participant**, assigned to the capacity. Create two Lakehouses with **Lakehouse schemas** enabled: `lh_knowledge` and `lh_finance`.
3. **Know-how documents.** Either upload `data/knowledge/documents` to `lh_knowledge/Files/knowhow`, or (to show the real pattern) put the four libraries on a SharePoint site and create a **OneDrive or SharePoint shortcut** named `knowhow` under `lh_knowledge/Files`. The shortcut needs read access to the site for the connection identity. The `sharepoint_url` links in `knowhow_documents.csv` open the same PDFs on the facilitators' KnowHow site (`https://microsofteur.sharepoint.com/sites/knowhow-8cae1c`), so they work only for people with access to it.
4. **Inputs.** Upload NOSLegal CSVs from `data/noslegal-taxonomy/v4` to `lh_knowledge/Files/workshop/input/`: `taxonomy/`, Upload data/finance/*.csv to `lh_knowledge/Files/workshop/input/`: `finance/`, upload `data/knowledge/*.csv` to `lh_knowledge/Files/workshop/input/`: `knowledge/` and upload  `evaluation/question_bank.csv` and the `evaluation/reference_extractions` folder, keeping its name to `lh_knowledge/Files/workshop/input/`: `evaluation/`.
5. **Run `01_load_lakehouses`** with `lh_knowledge` attached as the default Lakehouse. It parses the NOSLegal files as published (and logs two data-quality fixes it applies to v4.02: a mistyped parent code and an unquoted comma), tags the 74 know-how documents with NOSLegal codes (the sector, work type and jurisdiction names each document states become codes, and each library gets its NOSLegal information type), validates 23 cross-silo references and writes 7 tables to `lh_knowledge` and 10 to `lh_finance`. It does not load the know-how itself: you extract that from the PDFs in Challenges 1 and 2.

**Checkpoint 0:** both SQL analytics endpoints list their tables; `lh_knowledge.knowhow_documents` has 74 rows.

## Part 1 - The route

Work through the challenges in order. Challenges 1 and 2 build one ontology between them, Challenge 3 measures it, and Challenge 4 is optional.

| Challenge | Business question | You will use | Typical time |
|---|---|---|---|
| 1 Terms of engagement as data | Which capped-fee matters are about to breach their cap? Which clients are billed behind their terms? | Notebook 02 (all three parts), the shared ontology (7 of its 12 entity types), a data agent | 90 min |
| 2 Learn from past matters | A new matter comes in: what did similar matters take, what did we agree and what did we learn? | Notebook 02 parts B and C (already run), the other 5 entity types of the same ontology, the same data agent, optional AI Search | 60 min |
| 3 Prove it | Does the ontology, with business rules, improve answers? | Notebook 04 and three agents on the shared ontology | 45 min |
| 4 One sector language (optional) | How do our sectors map to NOSLegal, and what do fees look like on the open-source definitions? | Notebook 03, a second ontology, its own data agent | 90 min |

The hack lasts 2 hours 15 minutes, so go as far as you get: the morning demo shows the Challenge 3 results on the facilitators' workspace. If you have spent about 20 minutes without usable rows from the PDFs, switch to the reference extractions (below) and keep going.

### The know-how tables: you generate them from the PDFs

Notebook 01 does not load the terms of engagement, precedent clauses, clause uses or lessons. You extract them from the PDFs with notebook `02_extract_knowhow_ai_functions` at the start of Challenge 1, running all three parts together: part A reads the engagement letters (Challenge 1), parts B and C the precedents and close-out notes (Challenge 2). Each part scores your rows against the reference extractions and saves them as a `*_ai` table for review. When you are happy with them, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell: it checks every reference and writes the tables the ontology binds to.

> **Struggling to generate the data from the PDFs?** Use the reference extractions in `evaluation/reference_extractions`. They are the reviewed answer key, extracted from the same PDFs: 38 engagement terms, 36 precedent clause positions, 22 clause uses and 38 lessons. Set `USE_REFERENCE_EXTRACTIONS = True` in notebook 02 and run it: it skips the AI and writes them to the same tables, so you can carry on with the ontology. You can also open the CSVs to compare them with your own rows.

## Build the ontology: common steps

Challenges 1 and 2 share one ontology: Challenge 1 imports it and binds part of it, and Challenge 2 binds the rest. Challenge 4 builds a second, separate ontology. The *Bind in challenge* column of `ontology/bindings.md` says which challenge binds each entity type and relationship type.

The RDF-import steps below are the standard route. To try automatic generation before importing the reference, use the [optional AI-first workflow](#optional-generate-with-the-ontology-agent-then-compare-with-rdf) in a separate ontology.

1. **Import (Challenges 1 and 4).** In your workspace select **+ New item > Ontology**, name it (for example `onto_know_how` in Challenge 1 or `onto_sectors` in Challenge 4) and select **Import ontology**. Browse to the challenge's RDF in `ontology/` and **Start import**. Download the import log before closing the summary. Import works only into an empty ontology, so Challenge 2 skips this step and carries on in the Challenge 1 ontology.
2. For each entity type marked with your challenge in `bindings.md`, open **Bind data**, choose the table and map the properties (names match the column names). Set the key property listed in `bindings.md`.
3. For each relationship type marked with your challenge, turn **Use mapping table** on and use the mapping table and *Match with* columns from `bindings.md`.
4. Add the business rules your challenge needs from `business-rules.md` (**+ Add > Rule**) and link the concepts.
5. Test in the **Ontology agent** (Plan mode) with one of your hero questions and read the reasoning.
6. **Data agent.** In Challenges 1 and 4, create a **data agent**, switch **Runtime** to **Preview**, add the ontology as a source, and paste the instructions from `agent/agent-instructions.md` (Block A first; add Block B later to see the difference). In Challenge 2, keep the Challenge 1 agent and refresh its ontology context so it sees the new bindings.

Tip: if the agent says there is no data straight after you add or change the ontology, wait a few minutes and ask again. The agent picks up ontology changes within 10 minutes, or straight away when you refresh its ontology context (see [Use Ontology as context in Fabric data agent](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ontology-sources)).

### Optional: generate with the Ontology agent, then compare with RDF

This experiment tests whether the **Ontology agent inside the Fabric ontology item** can infer a useful model from the Lakehouse tables. It is separate from notebook 03's AI-generated sector-mapping rows. Keep the standard challenge ontologies and repository RDF files unchanged.

#### 1. Choose the scope and prepare the data

* **Shared know-how (Challenges 1 and 2):** finish setup, then run all three parts of [notebook 02](notebooks/02_extract_knowhow_ai_functions.ipynb) and promote the reviewed rows, or use `USE_REFERENCE_EXTRACTIONS = True`. The canonical know-how tables must exist; PDFs or `*_ai` tables alone are not sufficient.
* **Sector alignment (Challenge 4):** setup provides all the source tables. Notebook 03 is optional because this ontology uses the existing `sector_mappings` crosswalk, not `sector_mappings_ai_proposed`.
* You need Contributor or higher permissions in the workspace and read access to both Lakehouses.

Keep the matching reference for **later comparison**, not as input to the first generation:

| Scope | Reference RDF | Entity types | Relationship types | Data properties |
|---|---|---|---|---|
| Shared know-how | [contoso-legal-challenges-1-2-know-how.rdf](ontology/contoso-legal-challenges-1-2-know-how.rdf) | 12 | 17 | 123 |
| Sector alignment | [contoso-legal-challenge-4-sector-alignment.rdf](ontology/contoso-legal-challenge-4-sector-alignment.rdf) | 9 | 12 | 81 |

Do not compare a challenge-scoped draft against [contoso-legal-full.rdf](ontology/contoso-legal-full.rdf): the full model deliberately includes additional concepts and relationships.

#### 2. Generate an independent draft in Plan mode

Select **+ New item > Ontology**, name it `onto_know_how_ai_generated` or `onto_sectors_ai_generated`, and select **Start with Ontology agent**, not **Import ontology**. Keep the agent in **Plan** mode.

For the shared know-how model, paste:

```text
Generate a first-pass ontology for Contoso Legal's terms-of-engagement
and matter-intelligence use cases.

Discover only these dbo tables:
lh_finance:
clients, financial_periods, matter_financials, matter_sectors, matters.
lh_knowledge:
clause_uses, engagement_terms, knowhow_documents, matter_applicable_terms,
matter_lessons, noslegal_places, noslegal_sectors, noslegal_work_types,
precedent_clauses.

Exclude experimental *_ai and *_ai_proposed tables and other sources.
Inspect schemas and sample rows. Infer entity types, properties, identifiers,
relationships and data bindings. Do not assume every table must be an entity.
Preserve each entity's row grain. Explain the evidence for each relationship
and flag uncertain joins or business assumptions rather than inventing them.

Stay in Plan mode. Validate the draft and show the full canvas preview.
Do not apply changes or modify source tables.
```

For **Challenge 4**, use the same prompt but describe the use case as sector alignment and financial reporting, and replace the two table lists with:

```text
lh_finance:
clients, financial_periods, firm_markets, firm_sectors, matter_financials,
matter_sectors, matters.
lh_knowledge:
market_place_map, market_sector_map, noslegal_places, noslegal_sectors,
sector_mappings.
```

Do not attach the RDF, binding guide or business rules yet. Review the agent's discovery, validation warnings and canvas preview; correct the scope if it inspected unrelated sources.

#### 3. Apply and preserve the first version

When ready, switch to **Act** mode and send: *Apply and publish the reviewed draft to this ontology item only. Do not modify the source Lakehouses or their tables.*

After publication succeeds, select **Home > Export > RDF/XML (.rdf)** and save the generated definition under a new filename. Keep this first-pass export before providing the reference or requesting fixes. Do not overwrite the supplied RDF.

#### 4. Compare structure, bindings and business meaning

Switch back to **Plan** mode. **Use a plain-text copy of the reference RDF for chat attachments.** The chat uploader can reject `.rdf` even though **Import ontology** supports it. Make a separate copy with a `.txt` extension, keeping the RDF/XML content unchanged. Do not rename or overwrite the repository original; continue using the original `.rdf` for ontology import.

Attach the `.txt` copy, [bindings.md](ontology/bindings.md) and [business-rules.md](ontology/business-rules.md) to the same ontology agent conversation. Ask:

```text
Compare this generated ontology with the reference RDF/XML in the attached .txt file.
Report matching, missing, additional and conflicting entity types,
properties and data types, and relationships with source, target and direction.
Distinguish naming-only differences from semantic differences.

Separately use the attached binding guide to check source tables,
identifiers, mapping tables and join columns for this scope.
Use the attached business rules to identify business meaning that the draft
missed; do not assume those rules are encoded in the RDF.

Produce a comparison table with evidence. Flag anything you cannot verify.
Do not repair or apply changes yet.
```

Compare concepts rather than raw XML lines: generated identifiers, namespaces and ordering can differ. The counts above are useful checks, not proof of equivalence; review the agent's comparison against the files and canvas. RDF structure alone does not establish correct live bindings or business-rule coverage.

Check especially the matter x period grain of `MatterFinancials`, the applicable-terms relationship (R8), primary-sector reporting without double counting (R5), and, for Challenge 4, the distinction between firm sectors, NOSLegal sectors and markets (R6 and R7).

#### 5. Test answers, then refine

After recording the initial differences, add the same rules used by the reference route: R1 to R5 and R8 to R10 for the shared model, or R1, R2, R5, R6 and R7 for sector alignment. Ask the matching questions from [question_bank.csv](evaluation/question_bank.csv) and compare with [expected_answers.md](evaluation/expected_answers.md):

* **Shared know-how:** Q101 to Q106 and Q201 to Q205; start with Q101 for fee-cap exposure and Q201 for similar matters.
* **Sector alignment:** Q401 to Q408; start with Q402 for approved crosswalks, Q404 for hotel-sector fees (expected total: GBP 190,662), and Q406 for place markets.

Use the same underlying table contents, rule set and agent instructions when comparing generated and reference-based models. Keep any repaired version separate from the first-pass export so you can explain what the agent inferred and what needed human input. The standard RDF-import route remains available in a different, empty ontology item.

See Microsoft's [Ontology agent guide](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-use-ontology-agent) and [RDF import/export guide](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-import-export) for the current preview UI.

## Challenge 1 - Terms of engagement as data

*Every client has framework terms; some matters have their own letter. The terms live in PDFs that only the knowledge team reads.*

1. Run **`02_extract_knowhow_ai_functions`** from the top with the default settings, so all three parts run. Part A reads the 38 engagement letters directly from PDF with `ai.extract`, normalises money (for example £180k, £10m) and governing law (English law, Scots law), checks that the quoted fee clause appears in the letter and scores each field against the reference extractions. Results go to `engagement_terms_ai`. Parts B and C read the documents for Challenge 2, so their rows are ready when you get there.
2. Review part A's mismatches. When you are happy with the rows, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell. It writes the tables for all three parts; `matter_applicable_terms` should have 62 rows, one per matter. Struggling? Set `USE_REFERENCE_EXTRACTIONS = True` and run the notebook to use the reference extractions instead.
3. Build the shared ontology from `ontology/contoso-legal-challenges-1-2-know-how.rdf` (12 entity types, 17 relationship types). Bind the 7 entity types and 9 relationship types marked **1** in `bindings.md`, and leave the other 5 entity types for Challenge 2. Add rules R1 to R4, R8 and R10.
4. Ask **Q101 to Q106**.

**Checkpoint 1 (Q101):** at 30 November 2026, two open capped-fee matters are at or above 90% of their cap: *Adjudication - Riverside Tower final account* (cap £75,000, billed £65,480, WIP £17,118, 110.1%: over cap) and *Kessock Bank offshore wind - project finance* (cap £180,000, billed £158,642, WIP £12,761, 95.2%). If your answer differs, compare your `engagement_terms` rows for those two matters with `evaluation/reference_extractions/engagement_terms.csv`.

Stretch: pick the field with the lowest accuracy in part A, improve its label description or its normalisation, run part A again (set `EXTRACT_CLAUSES_AND_LESSONS = False` to skip parts B and C) and compare the scores.

## Challenge 2 - Learn from past matters

*A partner asks: "We've been instructed on an M&A deal in renewable electricity under Scots law. What did similar deals take, what did we agree, what went wrong?"*

1. Back in `02_extract_knowhow_ai_functions`, review parts B and C. Part B read the 12 precedents and part C the 18 matter close-out notes with `ai.generate_response` and a JSON schema, and each was scored against the reference extractions. Did the model invent a clause position or miss a lesson? You promoted these rows in Challenge 1 as `precedent_clauses`, `clause_uses` and `matter_lessons`. To change them, set `EXTRACT_TERMS = False`, run the notebook again and promote; the last cell leaves out any clause use that points at a position the precedent library does not have. Struggling? Set `EXTRACT_TERMS = False` and `USE_REFERENCE_EXTRACTIONS = True` and run the notebook: it loads the reference clauses and lessons and leaves your engagement terms as they are.
2. In the Challenge 1 ontology, bind the 5 entity types and 8 relationship types marked **2** in `bindings.md`. Add rules R5 and R9. Then refresh the ontology context in your data agent.
3. Ask **Q201 to Q205**, starting with Q201. Then rephrase in the partner's own words, for example "onshore wind acquisition in Scotland".
4. Look at how the agent uses the NOSLegal hierarchy: Building and Infrastructure roll up to Construction (Q202), and Electricity (renewable) sits under Energy supply.

**Checkpoint 2 (Q201):** the two similar closed matters are *Acquisition of Ardmore Hill onshore wind farm* (583.2 hours, £204,601 billed; Scots warranty limitations at the fallback position, grid long-stop at the standard position) and *Acquisition of Corran Ridge wind portfolio* (719.8 hours, £252,300 billed; warranty standard, grid long-stop fallback).

Stretch: index `Files/knowhow` in Azure AI Search and add it to the same agent (see `agent/agent-instructions.md`), then ask a narrative question such as "What does our practice note say about effort on onshore wind acquisitions in Scotland?" alongside the numbers.

## Challenge 3 - Prove it

Measure the shared ontology from Challenges 1 and 2. If you finished only Challenge 1, you can still do this challenge on its questions.

1. Create and publish three agents as described in `agent/agent-instructions.md`: `agent_lakehouses`, `agent_ontology` and `agent_ontology_rules`. Your agent from Challenges 1 and 2 can be one of the last two: give it the matching name and instructions.
2. Open **`04_evaluate_agents`** and check `CHALLENGES` in its parameters cell. By default it scores the 11 questions of Challenges 1 and 2. If you finished only Challenge 1, set it to `["1 Terms of engagement"]`: the agents cannot answer questions about entity types you have not bound.
3. Run the notebook. It runs the questions through the Fabric data agent evaluation SDK with a critic prompt tuned for amounts, codes and names, and shows accuracy per configuration. The expected answers are computed from the reference extractions, so AI-extracted values that differ from them can cost marks.
4. Look at the failures and the `tests_business_rule` column. Typical patterns: quarters taken from the calendar year rather than the May to April financial year (R1), WIP added up across periods (R3), fee cap exposure without WIP (R4), the client's framework terms used where the matter has its own (R8), similar matters not matched on sector and work type (R9).
5. Read the scores with the set-up in mind: `agent_lakehouses` has no ontology, while `agent_ontology` and `agent_ontology_rules` use the same ontology, including the rules you added to it. The difference between those two is the rules written into the agent instructions (Block B).

## Challenge 4 (optional) - One sector language

*Firm sectors were defined by business development and consolidated over time. Hotels sit in two firm sectors, Transport & Logistics was merged into Infrastructure & Projects, and some matters were opened as General / Unassigned. Matter markets mix places, sectors and client segments.*

This challenge builds a second ontology and needs nothing from Challenges 1 to 3: everything it uses is loaded in setup.

1. Run **`03_sector_mapping_ai`**. It scores every firm sector against every NOSLegal sector with `ai.similarity`, asks the model to judge the top candidates (Exact, Includes, Overlaps, Not related) with `ai.generate_response`, compares the proposals with the knowledge team's approved crosswalk, and classifies the matter markets with `ai.classify`. Proposals are saved as `sector_mappings_ai_proposed` with status Proposed. Short of time? Skip this notebook: the next steps use the knowledge team's approved crosswalk, which setup loads.
2. Discuss the differences: which mappings would you approve? Where is the open-source description better than the firm's?
3. Build a second ontology from `ontology/contoso-legal-challenge-4-sector-alignment.rdf` (9 entity types, 12 relationship types) and bind the types marked **4** in `bindings.md`. Add rules R1, R2, R5, R6 and R7, and create a data agent for it.
4. Ask the hero questions **Q401 to Q408** from `evaluation/question_bank.csv`. Compare with `evaluation/expected_answers.md`.

**Checkpoint 4 (Q404):** FY26 fees billed for matters whose primary NOSLegal sector is Hotels and accommodation services total **£190,662**, split between Consumer & Retail (£96,216) and Sport & Leisure (£94,446). One open-source sector, two firm sectors.

Stretch: add `ClientRecordedUnderFirmSector` from the full model and look for clients whose CRM sector disagrees with their matters.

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
