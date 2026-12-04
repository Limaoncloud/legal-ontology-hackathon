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
| `ontology` | `contoso-legal-know-how.rdf` (the reference model for `onto_know_how`, the ontology that Challenge 1 builds and the optional Challenge 3 extends: 15 entity types, 24 relationship types), `contoso-legal-full.rdf` (the facilitators' demo model: the same entity types and 33 relationship types), `bindings.md`, `business-rules.md` |
| `notebooks` | `01_load_lakehouses`, `02_extract_knowhow_ai_functions`, `03_sector_mapping_ai`, `04_evaluate_agents` |
| `agent` | Agent and data source instructions, example queries |
| `evaluation` | `question_bank.csv` (19 questions with expected answers), `expected_answers.md`, and `reference_extractions/`: the reviewed answer key for the know-how you extract from the PDFs (38 engagement terms, 36 precedent clause positions, 22 clause uses, 38 lessons). Notebook 02 scores your extraction against it and can load it if you get stuck |

## Part 0 - Setup (facilitators before the day; participants can rerun)

1. **Capacity and tenant settings.** You need a Fabric capacity and a Fabric administrator to enable the tenant settings for ontology (preview) items and data agents. AI functions, the Ontology agent and data agents also need *Users can use Copilot and other features powered by Azure OpenAI* and, depending on region, cross-geo processing: on a capacity outside the US and the EU Data Boundary, such as a UK one, the Ontology agent stays disabled until *Data sent to Azure OpenAI can be processed outside your capacity's geographic region, compliance boundary, or national cloud instance* is on. No Azure AI resources are required: AI functions use Fabric's built-in AI endpoint and consume capacity.
2. **One workspace**, assigned to the capacity. Create two Lakehouses with **Lakehouse schemas** enabled: `lh_knowledge` and `lh_finance`.
3. **Know-how documents.** Either upload `data/knowledge/documents` to `lh_knowledge/Files/knowhow`, or (to show the real pattern) put the four libraries on a SharePoint site and create a **OneDrive or SharePoint shortcut** named `knowhow` under `lh_knowledge/Files`. The shortcut needs read access to the site for the connection identity. The `sharepoint_url` links in `knowhow_documents.csv` open the same PDFs on the facilitators' KnowHow site (`https://microsofteur.sharepoint.com/sites/knowhow-8cae1c`), so they work only for people with access to it.
4. **Inputs.** Upload NOSLegal CSVs from `data/noslegal-taxonomy/v4` to `lh_knowledge/Files/workshop/input/`: `taxonomy/`, Upload data/finance/*.csv to `lh_knowledge/Files/workshop/input/`: `finance/`, upload `data/knowledge/*.csv` to `lh_knowledge/Files/workshop/input/`: `knowledge/` and upload  `evaluation/question_bank.csv` and the `evaluation/reference_extractions` folder, keeping its name to `lh_knowledge/Files/workshop/input/`: `evaluation/`.
5. **Run `01_load_lakehouses`** with `lh_knowledge` attached as the default Lakehouse. It parses the NOSLegal files as published (and logs two data-quality fixes it applies to v4.02: a mistyped parent code and an unquoted comma), tags the 74 know-how documents with NOSLegal codes (the sector, work type and jurisdiction names each document states become codes, and each library gets its NOSLegal information type), validates 23 cross-silo references and writes 7 tables to `lh_knowledge` and 10 to `lh_finance`. It does not load the know-how itself: you extract that from the PDFs in Challenge 1.

**Checkpoint 0:** both SQL analytics endpoints list their tables; `lh_knowledge.knowhow_documents` has 74 rows.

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

1. Run **`02_extract_knowhow_ai_functions`** from the top with the default settings, so all three parts run. Part A reads the 38 engagement letters directly from PDF with `ai.extract`, normalises money (for example £180k, £10m) and governing law (English law, Scots law), checks that the quoted fee clause appears in the letter and scores each field against the reference extractions. Part B reads the 12 precedents and part C the 18 matter close-out notes with `ai.generate_response` and a JSON schema, and both are scored against the reference extractions too. Results go to `*_ai` tables for review.
2. Review each part's mismatches: did the model misread a fee cap, invent a clause position or miss a lesson? When you are happy with the rows, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell. It writes `engagement_terms`, `matter_applicable_terms`, `precedent_clauses`, `clause_uses` and `matter_lessons`, and leaves out any clause use that points at a position the precedent library does not have; `matter_applicable_terms` should have 62 rows, one per matter. Struggling? Set `USE_REFERENCE_EXTRACTIONS = True` and run the notebook to use the reference extractions instead. To swap in only the reference clauses and lessons, also set `EXTRACT_TERMS = False`: your engagement terms stay as they are.
3. Create the shared ontology `onto_know_how` with the Ontology agent and the Challenge 1 prompt (see [Build the ontology: common steps](#build-the-ontology-common-steps)). Compare it with the Challenge 1 part of `ontology/contoso-legal-know-how.rdf`: the 12 entity types and 17 relationship types marked **1** in `bindings.md`. The other 3 entity types come in the optional Challenge 3. Add rules R1 to R5 and R8 to R10. If the agent is not available, or you cannot fix its draft in the time you have, use the [optional import route](#optional-import-the-reference-rdf-instead).
4. **Check the bindings** before you move on, starting with the joins between the two Lakehouses: see [Check and fix the bindings](#check-and-fix-the-bindings). The questions come in Challenge 2, where you ask them of two data agents: one with this ontology and one without it.

**Checkpoint 1:** `onto_know_how` is published with the 12 entity types and 17 relationship types marked **1** in `bindings.md` (your names can differ) and rules R1 to R5 and R8 to R10. The relationship types that join the two Lakehouses use the mapping tables and *Match with* columns listed in `bindings.md`.

Stretch: pick the field with the lowest accuracy in part A, improve its label description or its normalisation, run part A again (set `EXTRACT_CLAUSES_AND_LESSONS = False` to skip parts B and C) and compare the scores.

## Challenge 2 - Prove it

Measure what the shared ontology from Challenge 1 adds. Build two data agents over the same Lakehouses, one without the ontology and one with it, ask both the same questions and score them. Create both with **Runtime** set to **Preview**, take their instructions from `agent/agent-instructions.md` and publish them.

1. **`agent_lakehouses`, without the ontology.** Create a **data agent** named `agent_lakehouses` and add `lh_finance` and `lh_knowledge` as sources. Select all their tables except the experimental `*_ai` and `*_ai_proposed` tables, so it can query every table the ontology is bound to. Paste Block A.
2. **`agent_ontology_rules`, with the ontology.** Create a second data agent named `agent_ontology_rules`, add `onto_know_how` as its source and paste Blocks A and B. It does not need `lh_finance` or `lh_knowledge` as separate sources: the ontology brings the Lakehouses it is bound to, listed under **Ontology data sources** on the **Setup** tab of the agent's Explorer. To add the data source instructions or example queries from `agent/`, hover over a Lakehouse there and select **+** to mount it, then fill in **Data source instructions** (the same page has the **Data source description**) and **Example queries**. These settings stay in the data agent; they are not written back to the ontology. Give both agents the same data source settings, or none.
3. **Ask both agents the same questions.** In each agent, ask Q101 and Q107 from `evaluation/question_bank.csv`, each in a new chat. Compare the answers with the checkpoints below and look at the query each agent ran. Then rephrase Q107 in the partner's own words, for example "onshore wind acquisition in Scotland", and look at how each agent uses the NOSLegal hierarchy: Building and Infrastructure roll up to Construction (Q108), and Electricity (renewable) sits under Energy supply.
4. **Score both agents.** Open **`04_evaluate_agents`**. In its parameters cell, check that `AGENTS` lists only your two agents, `agent_lakehouses` and `agent_ontology_rules`, and check `CHALLENGES`: by default it scores the 11 questions of Challenge 1. Run the notebook. It runs the questions through the Fabric data agent evaluation SDK with a critic prompt tuned for amounts, codes and names, and shows accuracy per agent. The expected answers are computed from the reference extractions, so AI-extracted values that differ from them can cost marks.
5. Look at the failures and the `tests_business_rule` column. Typical patterns: quarters taken from the calendar year rather than the May to April financial year (R1), WIP added up across periods (R3), fee cap exposure without WIP (R4), the client's framework terms used where the matter has its own (R8), similar matters not matched on sector and work type (R9).
6. Read the scores with the set-up in mind: `agent_lakehouses` can query the same tables but has no ontology and only Block A, while `agent_ontology_rules` has the ontology, the rules you added to it and Block B. The difference between the two is what the ontology and its business rules add.

Tip: if `agent_ontology_rules` says there is no data straight after you add or change the ontology, wait a few minutes and ask again. The data agent picks up ontology changes within 10 minutes, or straight away when you refresh its ontology context (see [Use Ontology as context in Fabric data agent](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-ontology-sources)).

**Checkpoint 2a (Q101):** at 30 November 2026, two open capped-fee matters are at or above 90% of their cap: *Adjudication - Riverside Tower final account* (cap £75,000, billed £65,480, WIP £17,118, 110.1%: over cap) and *Kessock Bank offshore wind - project finance* (cap £180,000, billed £158,642, WIP £12,761, 95.2%). If `agent_ontology_rules` gives a different answer, compare your `engagement_terms` rows for those two matters with `evaluation/reference_extractions/engagement_terms.csv`.

**Checkpoint 2b (Q107):** the two similar closed matters are *Acquisition of Ardmore Hill onshore wind farm* (583.2 hours, £204,601 billed; Scots warranty limitations at the fallback position, grid long-stop at the standard position) and *Acquisition of Corran Ridge wind portfolio* (719.8 hours, £252,300 billed; warranty standard, grid long-stop fallback).

Stretch:

* How close did the Ontology agent get? Import the reference RDF into a new ontology and bind the types marked **1** ([optional import route](#optional-import-the-reference-rdf-instead)), create `agent_ontology_reference` on it with Blocks A and B, add it to `AGENTS` in notebook 04 and compare its score with `agent_ontology_rules`.
* Index `Files/knowhow` in Azure AI Search and add it to `agent_ontology_rules` once you have scored it (see `agent/agent-instructions.md`), then ask a narrative question such as "What does our practice note say about effort on onshore wind acquisitions in Scotland?" alongside the numbers.

## Challenge 3 (optional) - One sector language

*Firm sectors were defined by business development and consolidated over time. Hotels sit in two firm sectors, Transport & Logistics was merged into Infrastructure & Projects, and some matters were opened as General / Unassigned. Matter markets mix places, sectors and client segments.*

This challenge extends the shared ontology `onto_know_how` with the firm's own sectors and matter markets, so finish Challenge 1's ontology step first: fees are reported through the Sector type and matter-sector links that Challenge 1 adds. You ask its questions in `agent_ontology_rules` from Challenge 2 (if you skipped Challenge 2, create that agent as in its step 2), and setup loads the five tables it adds.

1. Run **`03_sector_mapping_ai`**. It scores every firm sector against every NOSLegal sector with `ai.similarity`, asks the model to judge the top candidates (Exact, Includes, Overlaps, Not related) with `ai.generate_response`, compares the proposals with the knowledge team's approved crosswalk, and classifies the matter markets with `ai.classify`. Proposals are saved as `sector_mappings_ai_proposed` with status Proposed. Short of time? Skip this notebook: the next steps use the knowledge team's approved crosswalk, which setup loads.
2. Discuss the differences: which mappings would you approve? Where is the open-source description better than the firm's?
3. Open `onto_know_how`, select **Home > Ontology agent** and extend the ontology with the Challenge 3 prompt: review the change in Plan mode, apply it in Act mode and compare the result with the whole of `ontology/contoso-legal-know-how.rdf` (the 3 entity types and 7 relationship types marked **3** in `bindings.md` are new). If you imported the RDF in Challenge 1, bind the types marked **3** instead. Add rules R6 and R7; R1, R2 and R5, which these questions also test, are already in the ontology. Then refresh the ontology context in `agent_ontology_rules`.
4. Ask `agent_ontology_rules` the hero questions **Q301 to Q308** from `evaluation/question_bank.csv`. Compare with `evaluation/expected_answers.md`.
5. Optional: add `"3 Sector alignment"` to `CHALLENGES` in notebook 04 and run it again to score both agents on all 19 questions. Compare the Challenge 1 scores with your Challenge 2 run: did the firm's sectors and markets change any answers?

**Checkpoint 3 (Q304):** FY26 fees billed for matters whose primary NOSLegal sector is Hotels and accommodation services total **£190,662**, split between Consumer & Retail (£96,216) and Sport & Leisure (£94,446). One open-source sector, two firm sectors.

Stretch: add `ClientRecordedUnderFirmSector` from the full model and look for clients whose CRM sector disagrees with their matters.
### The know-how tables: you generate them from the PDFs

Notebook 01 does not load the terms of engagement, precedent clauses, clause uses or lessons. You extract them from the PDFs with notebook `02_extract_knowhow_ai_functions` at the start of Challenge 1, running all three parts together: part A reads the engagement letters, parts B and C the precedents and close-out notes. Each part scores your rows against the reference extractions and saves them as a `*_ai` table for review. When you are happy with them, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell: it checks every reference and writes the tables the ontology binds to.

> **Struggling to generate the data from the PDFs?** Use the reference extractions in `evaluation/reference_extractions`. They are the reviewed answer key, extracted from the same PDFs: 38 engagement terms, 36 precedent clause positions, 22 clause uses and 38 lessons. Set `USE_REFERENCE_EXTRACTIONS = True` in notebook 02 and run it: it skips the AI and writes them to the same tables, so you can carry on with the ontology. You can also open the CSVs to compare them with your own rows.

## Build the ontology: common steps

Challenges 1 and 3 share one ontology, `onto_know_how`: in Challenge 1 the **Ontology agent** creates it from your know-how, finance and NOSLegal tables, and in the optional Challenge 3 it extends the same ontology with the firm's own sectors, matter markets and sector crosswalk. `ontology/contoso-legal-know-how.rdf` is the reference model: compare the agent's draft with it, or import it if you need the exact reference model (the [optional import route](#optional-import-the-reference-rdf-instead) after these steps). The *Bind in challenge* column of `ontology/bindings.md` says which challenge covers each entity type and relationship type.

The Ontology agent is the Copilot inside the ontology item: it builds the ontology from your tables and can query the data behind it. The **data agent** is a separate item that answers the business questions: Challenge 2 creates one with this ontology and one without it, and scores both.

### Generate the ontology with the Ontology agent

1. **Prepare the data.** The agent works from tables, so they must exist first.
   * **Know-how and finance (Challenge 1):** finish setup, then run all three parts of [notebook 02](notebooks/02_extract_knowhow_ai_functions.ipynb) and promote the reviewed rows, or use `USE_REFERENCE_EXTRACTIONS = True`. The canonical know-how tables must exist; PDFs or `*_ai` tables alone are not sufficient.
   * **Sector alignment (Challenge 3):** the ontology must already have Challenge 1's Sector type and matter-sector links, and setup loads the five tables this challenge adds. Notebook 03 comes first, but the ontology binds the approved `sector_mappings` crosswalk, not the notebook's `sector_mappings_ai_proposed`, so you can skip the notebook when you are short of time.
   * You need Contributor or higher permissions in the workspace and read access to both Lakehouses.
2. **Start the agent in Plan mode.** In Challenge 1, select **+ New item > Ontology**, name it `onto_know_how` and select **Start with Ontology agent**, not **Import ontology**. In Challenge 3, open `onto_know_how` and select **Home > Ontology agent**. Keep the agent in **Plan** mode and paste your challenge's prompt from [Prompts for step 2](#prompts-for-step-2). Do not attach the RDF, binding guide or business rules yet: the first draft shows what the agent infers from the tables alone.
3. **Check the draft.** Review the agent's discovery, validation warnings and canvas preview; correct the scope if it inspected unrelated sources. In Challenge 3 the preview highlights what the change adds. The preview is read-only: ask the agent to explain or revise anything you are unsure of, and it posts a new preview.
4. **Apply and keep the first version.** Switch to **Act** mode and send: *Apply and publish the reviewed draft to this ontology item only. Do not modify the source Lakehouses or their tables.* After publication succeeds, select **Home > Export > RDF/XML (.rdf)** and save the generated definition under a new filename. Keep this first-pass export before providing the reference or requesting fixes. Do not overwrite the supplied RDF.
5. **Compare with the reference and fix what matters.** Switch back to **Plan** mode, attach the reference and ask for a comparison, as described in [Compare with the reference](#compare-with-the-reference). Fix the differences your hero questions depend on: describe the change, review the preview, then apply it in **Act** mode. To check or fix a binding yourself, see [Check and fix the bindings](#check-and-fix-the-bindings).
6. Add the business rules your challenge needs from `business-rules.md` (**+ Add > Rule**) and link the concepts. The *Link to* column uses the reference names: link the matching concepts in your ontology.
7. **Check the bindings**, starting with the joins between the two Lakehouses: see [Check and fix the bindings](#check-and-fix-the-bindings). Leave the business questions to the data agents: Challenge 2 asks the Challenge 1 questions, and Challenge 3 asks its own once you have refreshed `agent_ontology_rules`.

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

#### Compare with the reference

Use the reference for your scope:

| Scope | Reference RDF | Entity types | Relationship types | Data properties |
|---|---|---|---|---|
| Challenge 1 | [contoso-legal-know-how.rdf](ontology/contoso-legal-know-how.rdf), the types marked **1** in `bindings.md` | 12 | 17 | 123 |
| Challenges 1 and 3 | [contoso-legal-know-how.rdf](ontology/contoso-legal-know-how.rdf), all of it | 15 | 24 | 144 |

The reference also covers the optional Challenge 3, so in Challenge 1 expect the three entity types marked **3** in `bindings.md` to be missing. Do not compare a challenge-scoped draft against [contoso-legal-full.rdf](ontology/contoso-legal-full.rdf): the full model deliberately includes additional concepts and relationships.

**Use a plain-text copy of the reference RDF for chat attachments.** The chat uploader can reject `.rdf` even though **Import ontology** supports it. Make a separate copy with a `.txt` extension, keeping the RDF/XML content unchanged. Do not rename or overwrite the repository original; continue using the original `.rdf` for ontology import.

Attach the `.txt` copy, [bindings.md](ontology/bindings.md) and [business-rules.md](ontology/business-rules.md) to the same ontology agent conversation. In Challenge 1, start the prompt with your scope, for example *Scope: only the types marked 1 in the binding guide.* Ask:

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

Check especially the matter x period grain of `MatterFinancials`, the applicable-terms relationship (R8), primary-sector reporting without double counting (R5), and, for Challenge 3, the distinction between firm sectors, NOSLegal sectors and markets (R6 and R7).

Naming-only differences can stay, but the rules and Block B of `agent/agent-instructions.md` use the reference names, such as `FinancialPeriod` and `MatterHasApplicableTerms`: ask the agent to rename yours, or use your names when you paste the rules. Keep any repaired version separate from the first-pass export so you can explain what the agent inferred and what needed human input.

#### Check and fix the bindings

A binding connects an entity type or relationship type to the Lakehouse table behind it. The data agent queries those tables, so a missing or wrong binding shows up as a wrong or empty answer. The Ontology agent creates the bindings when you apply its draft (step 4), and the comparison prompt checks them against `ontology/bindings.md`. To see or fix a binding yourself:

* **Entity types.** Select the entity type on the canvas to open its **Configure** page. The **Properties** pane shows each property and the data source it is bound to: check the table and key property against `bindings.md`. Select **Bind data** to change the source table or columns, rename properties or add a second table.
* **Relationship types.** Select the relationship type on the canvas, or **Manage relationships** on an entity type's **Configure** page. Every relationship type here has **Use mapping table** on, with the mapping table and the two *Match with* columns listed in `bindings.md`.
* **Check the joins between the two Lakehouses first.** They link finance to know-how and NOSLegal, and the hero questions depend on them: `MatterInSector`, `MatterHasWorkType` and `MatterGovernedBy` (matters to NOSLegal sectors, work types and jurisdictions), `MatterHasApplicableTerms` and `TermsForMatter` (matters to terms), and `ClauseUseOnMatter` and `LessonForMatter` (matters to clause positions and lessons). Your draft's names can differ from these reference names.
* **After a fix,** refresh the ontology context in `agent_ontology_rules` if you have created it (Challenge 2). You can also describe the fix to the Ontology agent instead, as in step 5. If you change the rows in a bound table, for example by switching to the reference extractions, refresh the ontology item too: it shows new rows only after a manual refresh (see Microsoft's [data binding guide](https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-bind-data)).

### Optional: import the reference RDF instead

Use this route when you need the exact reference model: for example, the Ontology agent is not available on your capacity, you cannot fix its draft in the time you have, or you want to score a reference-based ontology against your generated one in Challenge 2. Import works only into an empty ontology item, so start a new one; if it replaces your generated ontology, use it for the rest of the challenges.

1. **Import (once).** In your workspace select **+ New item > Ontology**, name it (for example `onto_know_how_rdf`) and select **Import ontology**. Browse to `ontology/contoso-legal-know-how.rdf` and **Start import**. Download the import log before closing the summary. The import brings the entity types of Challenges 1 and 3 without bindings; Challenge 3 skips this step and carries on in the same ontology.
2. For each entity type marked with your challenge in `bindings.md`, open **Bind data**, choose the table and map the properties (names match the column names). Set the key property listed in `bindings.md`. If you switch to this route in Challenge 3, bind the types marked **1** too.
3. For each relationship type marked with your challenge, turn **Use mapping table** on and use the mapping table and *Match with* columns from `bindings.md`.
4. Carry on from step 6 above: add the business rules and check the bindings.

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
