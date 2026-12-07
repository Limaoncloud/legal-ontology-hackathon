# Ontology hackathon: joining legal know-how and finance data with NOSLegal and Fabric IQ

|                    |                                                                                                                                                                                                                                                            |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Audience** | A law firm data team (with knowledge team guests)                                                                                                                                                                                                          |
| **Format**   | Virtual, one day, 10:00-16:00. Morning: ontology introduction and best practices. Afternoon: hack. Each participant works independently in their own workspace.                                                                                            |
| **Scenario** | Contoso Legal LLP, a fictional UK-headquartered law firm, keeps know-how (engagement letters, precedent clauses, practice notes, close-out notes) in SharePoint and time recording and billing in its practice management system. Nobody can join the two. |
| **Taxonomy** | NOSLegal v4.02 (open source, Apache 2.0): sectors, places (including the England and Wales, Scotland and Northern Ireland jurisdictions), work types, participant types for clients, information types for documents                                       |
| **Status**   | Draft for rehearsal. Ontology, data agent and AI functions features used here are in preview and can change.                                                                                                                                               |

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
| `ontology` | `contoso-legal-know-how-challenge-1.rdf` (Challenge 1 reference: 12 entity types, 17 relationship types), `contoso-legal-know-how.rdf` (the combined reference for `onto_know_how` after Challenges 1 and 3: 15 entity types, 24 relationship types), `contoso-legal-full.rdf` (the facilitators' demo model: the same entity types and 33 relationship types), `bindings.md`, `business-rules.md` |
| `notebooks` | `01_load_lakehouses`, `02_extract_knowhow_ai_functions`, `03_sector_mapping_ai`, `04_evaluate_agents` |
| `agent` | Agent and data source instructions, example queries |
| `evaluation` | `question_bank.csv` (12 questions with expected answers), `expected_answers.md`, and `reference_extractions/`: the reviewed answer key for the know-how you extract from the PDFs (38 engagement terms, 36 precedent clause positions, 22 clause uses, 38 lessons). Notebook 02 scores your extraction against it and can load it if you get stuck |

## Part 0 - Setup (facilitators before the day; participants can rerun)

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
   | `evaluation/`                       | `question_bank.csv`                                                                                                                                                                                                | `evaluation/`                       |
   | `evaluation/reference_extractions/` | `clause_uses.csv`, `engagement_terms.csv`, `matter_lessons.csv`, `precedent_clauses.csv`                                                                                                                     | `evaluation/reference_extractions/` |


   * Upload the `evaluation/reference_extractions` folder, keeping its name.
5. **Run `notebooks/01_load_lakehouses`.**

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

## Part 1 - The route

Work through the challenges in order. Challenge 1 builds the shared ontology, Challenge 2 measures it, and the optional Challenge 3 extends it.

| Challenge | Business question | You will use | Typical time |
|---|---|---|---|
| 1 Terms of engagement and past matters | Which capped-fee matters are about to breach their cap? Which clients are billed behind their terms? A new matter comes in: what did similar matters take, what did we agree and what did we learn? | Notebook 02 (all three parts), the Ontology agent to create the shared ontology (12 entity types) and its business rules | 105 min |
| 2 Prove it | Does the ontology, with business rules, improve answers? | Two data agents, `agent_lakehouses` without the ontology and `agent_ontology_rules` with it, notebook 04, optional AI Search | 60 min |
| 3 One sector language (optional) | How do our sectors map to NOSLegal, and what do fees look like on the open-source definitions? | Notebook 03, the Ontology agent to add 3 entity types to the same ontology, `agent_ontology_rules` | 60 min |

The hack lasts 2 hours 15 minutes, so go as far as you get: the morning demo shows the Challenge 2 results on the facilitators' workspace. If you have spent about 20 minutes without usable rows from the PDFs, switch to the reference extractions (below) and keep going.

## Challenge 1 - Terms of engagement and past matters

*Every client has framework terms; some matters have their own letter. Precedent clauses and matter close-out notes record what the firm agreed and learned. All of it lives in PDFs that only the knowledge team reads. Finance wants to know which capped-fee matters are about to breach their cap, and a partner asks: "We've been instructed on an M&A deal in renewable electricity under Scots law. What did similar deals take, what did we agree, what went wrong?"*

1. Open **`notebooks/02_extract_knowhow_ai_functions`**.

   * Attach `lh_knowledge` as the notebook's **default Lakehouse** before running any cells.
   * Run the notebook from the top with the default settings, so all three parts run.
   * **Part A** reads the 38 engagement letters directly from PDF with `ai.extract`:
     * Normalises money (for example £180k, £10m) and governing law (English law, Scots law).
     * Checks that the quoted fee clause appears in the letter.
     * Scores each field against the reference extractions.
   * **Part B** reads the 12 precedents and **part C** the 18 matter close-out notes with `ai.generate_response` and a JSON schema, and both are scored against the reference extractions too.
   * Results go to `*_ai` tables for review.
2. **Review each part's mismatches:** did the model misread a fee cap, invent a clause position or miss a lesson?

   * **Tip - improve extraction accuracy (all parts):** compare mismatches with the source PDFs, then clarify the extraction guidance:
     * **Part A:** tweak the relevant `ExtractLabel` description.
     * **Parts B and C:** refine `PRECEDENT_PROMPT` or `CLOSEOUT_PROMPT` and, where needed, clarify the corresponding JSON schema descriptions.
     * Keep the guidance generic rather than adding document-specific answers. Rerun the affected extraction and scoring cells and compare all scored fields and documents in that part to check whether accuracy improves without regressions.
     * To focus on Part A, set `EXTRACT_CLAUSES_AND_LESSONS = False`; to focus on parts B and C, set `EXTRACT_TERMS = False`. Rerun the parameters cell and keep `USE_REFERENCE_EXTRACTIONS = False` to measure the AI extraction.
   * When you are happy with the rows, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell.
   * It writes:
     * `engagement_terms`
     * `matter_applicable_terms`
     * `precedent_clauses`
     * `clause_uses`
     * `matter_lessons`
   * It leaves out any clause use that points at a position the precedent library does not have.
   * `matter_applicable_terms` should have **62 rows, one per matter**.
   * **Struggling?** Set `USE_REFERENCE_EXTRACTIONS = True` and run the notebook to use the reference extractions instead.
     * To swap in only the reference clauses and lessons, also set `EXTRACT_TERMS = False`: your engagement terms stay as they are.
3. **Create the shared ontology `onto_know_how`** with the Ontology agent and the Challenge 1 prompt (see [Build the ontology: common steps](#build-the-ontology-common-steps)).

   * Compare it with [contoso-legal-know-how-challenge-1.rdf](ontology/contoso-legal-know-how-challenge-1.rdf):
     * The **12 entity types** marked **1** and the **17 relationship types** in the Challenge 1 relationship table in `bindings.md`.
     * The other 3 entity types come in the optional Challenge 3.
   * Add rules **R1 to R5** and **R8 to R11**.
   * If the agent is not available, or you cannot fix its draft in the time you have, use the [optional import route](#optional-import-the-reference-rdf-instead).
4. **Check the bindings** before you move on, starting with the joins between the two Lakehouses:

   * See [Check and fix the bindings](#check-and-fix-the-bindings).
   * The questions come in Challenge 2, where you ask them of two data agents: one with this ontology and one without it.

Stretch:

* Pick the field with the lowest accuracy in part A, improve its label description or its normalisation, run part A again (set `EXTRACT_CLAUSES_AND_LESSONS = False` to skip parts B and C) and compare the scores.

## Challenge 2 - Prove it

Measure what the shared ontology from Challenge 1 adds. Build two data agents over the same Lakehouses, one without the ontology and one with it, ask both the same questions and score them. Create both with **Runtime** set to **Preview**, take their instructions from `agent/agent-instructions.md` and publish them.

1. **`agent_lakehouses`, without the ontology.**

   * Create a **data agent** named `agent_lakehouses` and add `lh_finance` and `lh_knowledge` as sources.
   * Select all their tables except the experimental `*_ai` and `*_ai_proposed` tables, so it can query every table the ontology is bound to.
   * Paste Block A.

2. **`agent_ontology_rules`, with the ontology.**

   * Create a second data agent named `agent_ontology_rules`, add `onto_know_how` as its source and paste Blocks A and B.
   * It does not need `lh_finance` or `lh_knowledge` as separate sources: the ontology brings the Lakehouses it is bound to, listed under **Ontology data sources** on the **Setup** tab of the agent's Explorer.
   * To add the data source instructions or example queries from `agent/`:
     * Hover over a Lakehouse there and select **+** to mount it.
     * Then fill in **Data source instructions** (the same page has the **Data source description**) and **Example queries**.
     * These settings stay in the data agent; they are not written back to the ontology.
   * Give both agents the same data source settings, or none.

3. **Ask both agents the same questions.**

   * In each agent, ask Q103 and Q109 from `evaluation/question_bank.csv`, each in a new chat.
   * Compare the answers with [the expected answers](evaluation/expected_answers.md) and look at the query each agent ran.
   * Then rephrase Q109 in the partner's own words, for example "onshore wind acquisition in Scotland", and look at how each agent uses the NOSLegal hierarchy:
     * Electricity (renewable) sits under Energy supply, just as Q102 and Q105 roll sub-sectors up to Manufacturing and Hospitality services.

4. **Score both agents.**

   * Open **`04_evaluate_agents`**.
   * Before running any cells, attach `lh_knowledge` as the notebook's **default Lakehouse** so it can read `Files/workshop/input/evaluation/question_bank.csv`. You do not need to attach `lh_finance` to the notebook; the agents use their own configured sources.
   * In its parameters cell, check that `AGENTS` lists only your two agents, `agent_lakehouses` and `agent_ontology_rules`, and check `CHALLENGES`: by default it scores the 9 questions of Challenge 1.
   * Run the notebook.
   * It runs the questions through the Fabric data agent evaluation SDK one at a time and shows accuracy per agent for the current run. The notebook grades from the first word of the judge's reply and shows the SDK's score alongside it.
   * The expected answers are computed from the reference extractions, so AI-extracted values that differ from them can cost marks.

5. Look at the failures and the `tests_business_rule` column. Typical patterns:

   * Quarters taken from the calendar year rather than the May to April financial year (R1).
   * WIP added up across periods (R3).
   * Fee cap exposure without WIP (R4).
   * The client's framework terms used where the matter has its own (R8).
   * Similar matters not matched on sector and work type (R9).
   * Industry totals that miss a sub-sector whose name does not repeat the industry word (R11) or a matter that is still open (R2).

6. Read the scores with the set-up in mind:

   * `agent_lakehouses` can query the same tables but has no ontology and only Block A, while `agent_ontology_rules` has the ontology, the rules you added to it and Block B.
   * The difference between the two is what the ontology and its business rules add.

Tip: if `agent_ontology_rules` says there is no data straight after you add or change the ontology, wait a few minutes and ask again. The data agent picks up ontology changes within 10 minutes, or straight away when you refresh its ontology context (see [Use Ontology as context in Fabric data agent](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ontology-sources)).

Stretch:

* How close did the Ontology agent get? Import [contoso-legal-know-how-challenge-1.rdf](ontology/contoso-legal-know-how-challenge-1.rdf) into a new ontology and bind the types marked **1** ([optional import route](#optional-import-the-reference-rdf-instead)), create `agent_ontology_reference` on it with Blocks A and B, add it to `AGENTS` in notebook 04 and compare its score with `agent_ontology_rules`.
* Add the know-how full text with Azure AI Search once you have scored `agent_ontology_rules` (see [Optional: the know-how full text with Azure AI Search](#optional-the-know-how-full-text-with-azure-ai-search)), then ask a narrative question such as "What does our practice note say about effort on onshore wind acquisitions in Scotland?" alongside the numbers.

## Challenge 3 (optional) - One sector language

*Firm sectors were defined by business development and consolidated over time. Hotels sit in two firm sectors, Transport & Logistics was merged into Infrastructure & Projects, and some matters were opened as General / Unassigned. Matter markets mix places, sectors and client segments.*

This challenge extends the shared ontology `onto_know_how` with the firm's own sectors and matter markets:

* Finish Challenge 1's ontology step first: fees are reported through the Sector type and matter-sector links that Challenge 1 adds.
* You ask its questions in `agent_ontology_rules` from Challenge 2 (if you skipped Challenge 2, create that agent as in its step 2), and setup loads the five tables it adds.

1. Run **`03_sector_mapping_ai`**.

   * It:
     * Scores every firm sector against every NOSLegal sector with `ai.similarity`.
     * Asks the model to judge the top candidates (Exact, Includes, Overlaps, Not related) with `ai.generate_response`.
     * Compares the proposals with the knowledge team's approved crosswalk.
     * Classifies the matter markets with `ai.classify`.
   * Proposals are saved as `sector_mappings_ai_proposed` with status Proposed.
   * **Short of time?** Skip this notebook: the next steps use the knowledge team's approved crosswalk, which setup loads.

2. Discuss the differences: which mappings would you approve? Where is the open-source description better than the firm's?

3. Open `onto_know_how`, select **Home > Ontology agent** and extend the ontology with the Challenge 3 prompt:

   * Review the change in Plan mode.
   * Apply it in Act mode.
   * Compare the result with the whole of `ontology/contoso-legal-know-how.rdf` (the 3 entity types marked **3** and the 7 relationships in the Challenge 3 table in `bindings.md` are new).
   * If you imported the combined `contoso-legal-know-how.rdf` in Challenge 1, the Challenge 3 types already exist: bind them manually instead of generating them. If you imported `contoso-legal-know-how-challenge-1.rdf`, use the Challenge 3 prompt to add the new types in the same ontology, then follow the [manual binding steps](#optional-import-the-reference-rdf-instead).
   * Add rules R6 and R7; R1, R2, R5 and R11, which these questions also test, are already in the ontology.
   * Then refresh the ontology context in `agent_ontology_rules`.

4. Ask `agent_ontology_rules` the hero questions **Q301 to Q303** from `evaluation/question_bank.csv`.

   * Compare with `evaluation/expected_answers.md`.

5. Optional:

   * Add `"3 Sector alignment"` to `CHALLENGES` in notebook 04 and run it again to score both agents on all 12 questions.
   * Compare the Challenge 1 scores with your Challenge 2 run: did the firm's sectors and markets change any answers?


## Optional: the know-how full text with Azure AI Search

*The ontology holds the facts extracted from the PDFs, so the agent can count and total them. An Azure AI Search index holds the full text, so the same agent can also quote what the documents say and show which one it used, including the six practice notes that no notebook extracts. This is the only part of the hackathon that needs an Azure resource: the facilitators demo it, and teams with an Azure subscription can add it after scoring `agent_ontology_rules` in Challenge 2.*

You need an Azure AI Search service on the Basic tier or higher, in the same Microsoft Entra tenant as your Fabric workspace, Owner rights on it to assign roles, and the Admin or Member role in the Fabric workspace. Typical time: 30 minutes, once the search service exists.

1. **Set up the Foundry IQ (Azure AI search service)** in the Azure portal:
   * **Security + networking > Identity:** turn **System assigned** on and save.
   * **Security + networking > Keys:** set **API access control** to **Both**: the data agent uses role-based access and the indexing cell uses the admin key. Copy the **Primary admin key**, and the **Url** from **Overview**.
   * **Settings > Semantic ranker:** select the **Free** plan.
   * **Access control (IAM):** assign **Search Index Data Contributor** and **Search Index Data Reader** to yourself and to everyone who will ask the agent questions. The data agent searches the index as the person asking.
2. **Let the search service read the Lakehouse.** In the Fabric workspace, select **Manage access > Add people or groups**, search for the search service's name and add it as **Contributor**. The Fabric setting *Users can access data stored in OneLake with apps external to Fabric* must be on; it is on by default.
3. **Index the PDFs.** Create a notebook, attach `lh_knowledge` as the default Lakehouse, paste [the indexing cell](#the-indexing-cell) below, set `SEARCH_ENDPOINT` and `SEARCH_ADMIN_KEY` and run it. The indexer does not support SharePoint shortcuts, so the cell first copies the PDFs from `Files/knowhow` into an ordinary folder, `Files/knowhow_index`. It then creates the index `knowhow-fulltext`, with a `filePath` field so that the data agent can show its sources and a semantic configuration, runs the indexer and tries a search. Expect 74 documents, and `KH-PN-002.pdf`, the onshore wind practice note, at the top of the test search.
4. **Ask before you add.** In `agent_ontology_rules`, ask the questions in step 6, each in a new chat, and keep the answers.
5. **Add the index to `agent_ontology_rules`.** Score the agent with notebook 04 first: the index changes its answers. Go to the **Data** tab and select **Add AI Search Index**, paste the search service URL and choose `knowhow-fulltext`. In the index settings, paste the description from *Optional - know-how full text through Azure AI Search* in `agent/agent-instructions.md` as the context, set **Search type** to **Semantic** and **Number of documents** to 5, then publish the agent again.
6. **Ask the questions again**, each in a new chat, and compare:
   * Q103, then *What does our practice note say we should do about these matters?* With the index, the agent quotes the capped-fee practice note (KH-PN-001): an early warning to the client at 80% of the cap, escalation to the matter partner at 90%, and no billing for time recorded after the cap is reached unless the client agrees a change in scope.

   Check that each narrative answer names its source document.

If something goes wrong:

* **No PDFs found:** finish Part 0 step 3, so that `Files/knowhow` holds the four libraries.
* **Nothing indexed:** check that the search service is a Contributor in the workspace (step 2) and that its identity is on (step 1). The cell prints the indexer's errors. It gives the folder first as `knowhow_index` and then as `Files/knowhow_index`, because Microsoft's guide does not say which form the indexer expects.
* **The agent cannot search the index:** check your two **Search Index Data** roles and that **API access control** is **Both** or **Role-based access control**.
* **No sources under the answer:** the index needs a field named `url`, `sourceUrl`, `filePath`, `path` or `folderPath`; the cell adds `filePath`.

Connecting a data agent to an Azure AI Search index is in preview. See Microsoft's [data agent guide](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ai-search-index) and [OneLake indexer guide](https://learn.microsoft.com/en-us/azure/search/search-how-to-index-onelake-files).

### The indexing cell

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


## Build the ontology: common steps

Challenges 1 and 3 share one ontology, `onto_know_how`:

* **Challenge 1:** the **Ontology agent** creates it from your know-how, finance and NOSLegal tables.
* **Challenge 3 (optional):** it extends the same ontology with the firm's own sectors, matter markets and sector crosswalk.
* **Reference models:**
  * **Challenge 1:** [contoso-legal-know-how-challenge-1.rdf](ontology/contoso-legal-know-how-challenge-1.rdf).
  * **Challenges 1 and 3 combined:** [contoso-legal-know-how.rdf](ontology/contoso-legal-know-how.rdf).
  * Compare the agent's draft with the reference for your scope, or import it if you need the exact reference model (the [optional import route](#optional-import-the-reference-rdf-instead) after these steps).
* **Challenge scope:** the *Bind in challenge* column of `ontology/bindings.md` says which challenge covers each entity type and relationship type.

The two agents have different roles:

| Agent                         | Role                                                                                                            |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **Ontology agent**      | The Copilot inside the ontology item: it builds the ontology from your tables and can query the data behind it. |
| **Data agent** | A separate item that answers the business questions: Challenge 2 creates one with this ontology and one without it, and scores both. |

### Generate the ontology with the Ontology agent

1. **Prepare the data.** The agent works from tables, so they must exist first.

   * **Know-how and finance (Challenge 1):**
     * Finish setup, then run all three parts of [notebook 02](notebooks/02_extract_knowhow_ai_functions.ipynb) and promote the reviewed rows, or use `USE_REFERENCE_EXTRACTIONS = True`.
     * The canonical know-how tables must exist; PDFs or `*_ai` tables alone are not sufficient.
   * **Sector alignment (Challenge 3):**
     * The ontology must already have Challenge 1's Sector type and matter-sector links, and setup loads the five tables this challenge adds.
     * Notebook 03 comes first, but the ontology binds the approved `sector_mappings` crosswalk, not the notebook's `sector_mappings_ai_proposed`, so you can skip the notebook when you are short of time.
   * You need Contributor or higher permissions in the workspace and read access to both Lakehouses.
2. **Start the agent in Plan mode.**

   * **Challenge 1:** select **+ New item > Ontology**, name it `onto_know_how` and select **Start with Ontology agent**, not **Import ontology**.
   * **Challenge 3:** open `onto_know_how` and select **Home > Ontology agent**.
   * Keep the agent in **Plan** mode and paste your challenge's prompt from [Prompts for step 2](#prompts-for-step-2). Short of time? Use a [guided prompt](#guided-prompts-for-step-2) instead: it spells out the reference design, so the draft needs fewer fixes.
   * Do not attach the RDF, binding guide or business rules yet: the first draft shows what the agent infers from the tables alone.
3. **Check the draft.**

   * Review the agent's discovery, validation warnings and canvas preview; correct the scope if it inspected unrelated sources.
   * In Challenge 3 the preview highlights what the change adds.
   * The preview is read-only: ask the agent to explain or revise anything you are unsure of, and it posts a new preview.
4. **Apply and keep the first version.**

   * Switch to **Act** mode and send:

     > Apply the reviewed draft to this ontology item only. Do not modify the source Lakehouses or their tables.
     >
   * After the changes are applied, select **Home > Export > RDF/XML (.rdf)** and save the generated definition under a new filename.
   * Keep this first-pass export before providing the reference or requesting fixes.
   * Do not overwrite the supplied RDF.
5. **Compare with the reference and fix what matters.**

   * Switch back to **Plan** mode, attach the reference and ask for a comparison, as described in [Compare with the reference](#compare-with-the-reference).
   * Fix the differences your hero questions depend on:
     * Describe the change.
     * Review the preview.
     * Then apply it in **Act** mode.
   * To check or fix a binding yourself, see [Check and fix the bindings](#check-and-fix-the-bindings).
6. **Add the business rules.**

   * Add the business rules your challenge needs from `business-rules.md` (**+ Add > Rule**) and link the concepts.
   * The *Link to* column uses the reference names: link the matching concepts in your ontology.
7. **Check the bindings**, starting with the joins between the two Lakehouses:

   * See [Check and fix the bindings](#check-and-fix-the-bindings).
   * Leave the business questions to the data agents: Challenge 2 asks the Challenge 1 questions, and Challenge 3 asks its own once you have refreshed `agent_ontology_rules`.

#### Prompts for step 2

**Challenge 1**, in the new `onto_know_how`:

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

**Challenge 3**, in the existing `onto_know_how`, after Challenge 1:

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

#### Guided prompts for step 2

The first-pass prompts above leave the design to the agent, so you can see what it infers from the tables. The guided prompts give it the reference design instead: one entity type per table with its key, and each relationship type with its join, built around the client and the NOSLegal sectors, places and work types. Use them when:

* You are short of time, or the first-pass draft misses types your questions need.
* You want a draft that already uses the names in `business-rules.md` and Block B of `agent/agent-instructions.md`, so there is nothing to rename.

A guided draft shows how well the agent follows a design, not what it infers on its own: say which prompt you used in the show and tell.

| Prompt | Use it when | Expect |
|---|---|---|
| Challenge 1, one message | You want the whole Challenge 1 model in one draft | 12 entity types, 17 relationship types and 123 data properties, as in the reference |
| Challenge 1, step by step | The one-message prompt stops early, times out or leaves out tables | The same model, built and previewed in five smaller steps |
| Challenge 3 | You extend the ontology in the optional Challenge 3 | 3 more entity types and 7 more relationship types |

Send them in **Plan** mode, then carry on from step 3: check the draft, apply it in **Act** mode and export the first version. Compare it with the reference as usual; it should need few fixes.

**Challenge 1, one message**, in the new `onto_know_how`:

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

**Challenge 1, step by step**, in the new `onto_know_how`. Send each message in **Plan** mode and wait for the agent's answer or preview before the next one.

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

If `engagement_terms`, `matter_applicable_terms`, `precedent_clauses`, `clause_uses` or `matter_lessons` is missing or empty, go back to Challenge 1 step 2 and promote the rows first.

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

**Challenge 3**, in the existing `onto_know_how`, after Challenge 1:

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

#### Compare with the reference

Use the reference for your scope:

| Scope              | Reference RDF                                                                                                     | Entity types | Relationship types | Data properties |
| ------------------ | ----------------------------------------------------------------------------------------------------------------- | ------------ | ------------------ | --------------- |
| Challenge 1        | [contoso-legal-know-how-challenge-1.rdf](ontology/contoso-legal-know-how-challenge-1.rdf) | 12           | 17                 | 123             |
| Challenges 1 and 3 | [contoso-legal-know-how.rdf](ontology/contoso-legal-know-how.rdf) | 15           | 24                 | 144             |

* The Challenge 1-only reference contains exactly the entity and relationship types listed for Challenge 1 in `bindings.md`; you do not need to exclude any types from that RDF. Use the combined reference after extending the ontology in Challenge 3.
* Do not compare a challenge-scoped draft against [contoso-legal-full.rdf](ontology/contoso-legal-full.rdf): the full model deliberately includes additional concepts and relationships.

**Use a plain-text copy of the reference RDF for chat attachments.**

* The chat uploader can reject `.rdf` even though **Import ontology** supports it.
* Make a separate copy of the reference for your scope with a `.txt` extension, keeping the RDF/XML content unchanged (for example `contoso-legal-know-how-challenge-1.txt` for Challenge 1).
* Do not rename or overwrite the repository original; continue using the original `.rdf` for ontology import.

Attach these files to the same ontology agent conversation:

* The `.txt` copy.
* [bindings.md](ontology/bindings.md).
* [business-rules.md](ontology/business-rules.md).

In Challenge 1, start the prompt with your scope, for example *Scope: the attached Challenge 1-only RDF and the types marked 1 in the binding guide.* Ask:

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

**Review the comparison:**

* Compare concepts rather than raw XML lines: generated identifiers, namespaces and ordering can differ.
* The counts above are useful checks, not proof of equivalence; review the agent's comparison against the files and canvas.
* RDF structure alone does not establish correct live bindings or business-rule coverage.
* Check especially:
  * The matter x period grain of `MatterFinancials`.
  * The applicable-terms relationship (R8).
  * Primary-sector reporting without double counting (R5).
  * For Challenge 3, the distinction between firm sectors, NOSLegal sectors and markets (R6 and R7).

**Handle differences:**

* Naming-only differences can stay, but the rules and Block B of `agent/agent-instructions.md` use the reference names, such as `FinancialPeriod` and `MatterHasApplicableTerms`: ask the agent to rename yours, or use your names when you paste the rules.
* Keep any repaired version separate from the first-pass export so you can explain what the agent inferred and what needed human input.

**Fix prompts.** Say exactly which entity type, relationship type or binding is wrong, why, and what it should be. Send each fix in **Plan** mode, review the new preview, then apply it in **Act** mode. For example:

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

#### Check and fix the bindings

A binding connects an entity type or relationship type to the Lakehouse table behind it.

* The data agent queries those tables, so a missing or wrong binding shows up as a wrong or empty answer.
* The Ontology agent creates the bindings when you apply its draft (step 4), and the comparison prompt checks them against `ontology/bindings.md`.

To see or fix a binding yourself:

* **Entity types.**
  * Select the entity type on the canvas to open its **Configure** page.
  * The **Properties** pane shows each property and the data source it is bound to: check the table and key property against `bindings.md`.
  * Select **Bind data** to change the source table or columns, rename properties or add a second table.
* **Relationship types.**
  * Select the relationship type on the canvas, or **Manage relationships** on an entity type's **Configure** page.
  * Set **Use mapping table** to **On** or **Off** as listed in `bindings.md`. For direct bindings, check the origin and target properties. For mapping-table bindings, also check the selected table and both *Match with* columns.
* **Check the joins between the two Lakehouses first.** They link finance to know-how and NOSLegal, and the hero questions depend on them:
  * `MatterInSector`, `MatterHasWorkType` and `MatterGovernedBy`: matters to NOSLegal sectors, work types and jurisdictions.
  * `MatterHasApplicableTerms` and `TermsForMatter`: matters to terms.
  * `ClauseUseOnMatter` and `LessonForMatter`: matters to clause positions and lessons.
  * Your draft's names can differ from these reference names.
* **After a fix:**
  * Refresh the ontology context in `agent_ontology_rules` if you have created it (Challenge 2).
  * You can also describe the fix to the Ontology agent instead, as in step 5.
  * If you change the rows in a bound table, for example by switching to the reference extractions, refresh the ontology item too: it shows new rows only after a manual refresh (see Microsoft's [data binding guide](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-bind-data)).

**Check with the Ontology agent.** Once the ontology is applied, ask the agent about the data behind it, in **Plan** mode so nothing changes. It shows each query it ran, so you can see which tables and joins it used; it may answer in several queries, for example one per Lakehouse. The expected answers come from the reference extractions: with your own extraction, the know-how counts and values can differ.

| Check | Ask the Ontology agent | Expected answer |
|---|---|---|
| Keys | For each entity type, count its instances and the distinct values of its key property. List any entity type where the two differ or the key is empty. | No differences. Client 26, Matter 62, FinancialPeriod 36, MatterFinancials 538, KnowHowDocument 74, EngagementTerms 38, PrecedentClause 36, ClauseUse 22, MatterLesson 38; the NOSLegal types have as many instances as their tables have rows |
| Link tables | How many matters have applicable terms? Of those matters, how many have matter-specific terms and how many have client framework terms? How many matters have a primary NOSLegal sector? | 62 matters have applicable terms: 12 matter-specific and 50 client framework. All 62 matters have one primary sector (89 sector tags in all) |
| One matter across both Lakehouses | For matter M0001, follow its relationships and show its client, its NOSLegal sectors with the primary flag, its work type, its governing law, the engagement terms that apply to it, its clause uses with their precedent clauses and its lessons. | City Power & Light plc (CL001); Electricity (non-renewable) `sec-ens-1`, primary, and Infrastructure `sec-csn-2`; Modification / expansion `wkt-dev-2`; England and Wales `GB-EAW`; TOE-001, the client's framework terms (discounted hourly rates, 10% discount, billed monthly), found through MatterHasApplicableTerms because TOE-001 has no matter_id; Change in law PC-CIL-EW-F (Fallback) and Liquidated damages for delay PC-LD-EW-S (Standard); lessons LL001 (Scoping) and LL002 (Staffing) |
| Financial grain | What were the total fees billed across all matters in FY26, and what was the total WIP closing balance in period FY27-P07? | £2,808,352 billed in FY26 and £424,155.50 of WIP in FY27-P07. A much larger WIP figure means the balances were added up across periods (R3) |
| NOSLegal hierarchy | Which NOSLegal sector is the parent of Electricity (renewable), and how many matters have that parent sector or one of its sub-sectors as their primary sector? | Energy supply (`sec-ens`); 7 matters: M0001 to M0003 under Electricity (non-renewable) and M0004 to M0007 under Electricity (renewable) |

A wrong or empty answer points to the binding behind it: open that entity type or relationship type and compare it with `bindings.md`, or describe the fix to the agent, as in the fix prompts under [Compare with the reference](#compare-with-the-reference).

### Optional: import the reference RDF instead

Use this route when you need the exact reference model, for example:

* The Ontology agent is not available on your capacity.
* You cannot fix its draft in the time you have.
* You want to score a reference-based ontology against your generated one in Challenge 2.

Import works only into an empty ontology item, so start a new one; if it replaces your generated ontology, use it for the rest of the challenges.

1. **Import (once).**

   * In your workspace select **+ New item > Ontology**, name it (for example `onto_know_how_rdf`) and select **Import ontology**.
   * Choose the RDF for your scope and **Start import**:
     * **Challenge 1 only:** [contoso-legal-know-how-challenge-1.rdf](ontology/contoso-legal-know-how-challenge-1.rdf), containing 12 entity types and 17 relationship types.
     * **Challenges 1 and 3:** [contoso-legal-know-how.rdf](ontology/contoso-legal-know-how.rdf), containing 15 entity types and 24 relationship types. Use this combined file if the Ontology agent is unavailable and you plan to do Challenge 3 too.
   * Download the import log before closing the summary.
   * The import brings the selected types without bindings. With the combined file, Challenge 3 skips this import step and binds its types in the same ontology. With the Challenge 1-only file, use the Ontology agent and the Challenge 3 prompt to extend the same ontology before binding its new types.
2. **Bind entity and relationship types manually.** Use the settings in [bindings.md](ontology/bindings.md).

   * **Scope:** for Challenge 1, bind the **12 entity types marked 1** and the **17 relationships in the Challenge 1 table**. For Challenge 3, bind the **3 entity types marked 3** and the **7 relationships in the Challenge 3 table**. If you first import in Challenge 3, bind the Challenge 1 types too.
   * **Entity types first:** select each entity type on the canvas, open **Bind data**, choose the listed Lakehouse table and map the properties to the matching columns. Set the documented key property.
   * **Relationship types next:** select each relationship on the canvas.
     * Set **Use mapping table** to **On** or **Off** and select both endpoint properties as listed in the relationship table.
     * When **On**, select the documented mapping table and both **Match with** columns; these columns belong to the mapping table.
     * When **Off**, use the listed endpoint properties directly. The origin property is the foreign key, not necessarily the origin entity's key.
     * An empty reference produces no relationship instance; do not remove the source entity or invent a target.
     * Save each relationship binding.
3. **Add the Challenge 1 business rules: R1 to R5 and R8 to R11.**

   * Use **Home > + Add > Rule** to add each rule manually.
   * Copy each rule's definition and link the listed concepts as described in [business-rules.md](ontology/business-rules.md).
   * For optional Challenge 3, add R6 and R7 later; keep the Challenge 1 rules.
4. **Check the bindings** as described in [Check and fix the bindings](#check-and-fix-the-bindings) before continuing to the data agents in Challenge 2.

When you compare a generated and a reference-based ontology, use the same table contents, rule set and agent instructions for both.

See Microsoft's [Ontology agent guide](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-use-ontology-agent) and [RDF import/export guide](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-import-export) for the current preview UI.

## Show and tell (5 minutes each)

* Three questions where your two agents' answers differed, and how you checked them.
* What made the difference: the taxonomy, a relationship, a rule, a synonym or the extraction.
* What the Ontology agent inferred on its own and what needed your input.
* What the firm would need to do for real: data owners, SharePoint access, review workflow for extracted terms, who approves the sector crosswalk.

## Known issues and tips

* Ontology import works only into an empty ontology item. Review the import summary before closing it.
* The Ontology agent's conversation lives in your browser tab: refreshing or closing the page ends it, and the agent starts afresh next time. Applying a change has no undo in the conversation; restore an earlier definition from the ontology's version history.
* If the Ontology agent is unavailable, ask the Fabric administrator to check the Copilot and cross-geo processing settings in Part 0, and meanwhile use the [optional import route](#optional-import-the-reference-rdf-instead).
* A data agent does not currently work with an ontology that uses semantic models for binding: bind to Lakehouse tables, as here.
* Add "Support group by in GQL" to agent instructions to help aggregation.
* Multimodal AI functions read PDF, images and text files, not Word: convert .docx to PDF or extract text first.
* AI functions consume capacity: notebook 02 reads up to 68 PDFs. The progress bar's stats mode estimates CU use; `USE_REFERENCE_EXTRACTIONS = True` skips the AI calls entirely.
* If notebook 02 raises `RuntimeError: This event loop is already running`, rerun its setup cells: the installation cell includes `nest_asyncio`, and the imports cell calls `nest_asyncio.apply()` before importing the pandas AI functions. Installing packages can restart Python, so rerun the notebook from the top after installation. See the [pandas AI functions runtime compatibility guidance](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/runtime-2-0-workarounds#configure-pandas-ai-functions).
* If notebook 02 raises `DeploymentConfigNotFound` from `/openai/responses`, rerun its imports/setup cell: it explicitly selects `gpt-5-mini` and the Responses API using the [Fabric Runtime 2.0 compatibility settings](https://learn.microsoft.com/en-us/fabric/data-science/ai-functions/runtime-2-0-workarounds#configure-pandas-ai-functions). Older runtime defaults can select an unavailable deployment such as `gpt-4.1-mini`. Keep `api_type="responses"` for `column_type="path"`: file-based PDF input does not support `chat_completions`. If the error persists with these settings, ask the Fabric administrator to check AI endpoint availability and tenant settings.
* Why AI functions? They need no Azure resources, so everyone can run them in their own workspace. For production, the firm should consider Azure Content Understanding, which reads Word files and returns a confidence score and source location for every field: see `docs/extraction-options.md`.
* Stuck generating the data from the PDFs? Use the reference extractions in `evaluation/reference_extractions`, as described under Part 1.
