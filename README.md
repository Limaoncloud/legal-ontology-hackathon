# Legal ontology hackathon on Microsoft Fabric

A one-day, hands-on hackathon for law firm data and knowledge teams. Participants use a Microsoft Fabric ontology, built on the open-source [NOSLegal taxonomy](https://www.noslegal.org/resources/the-taxonomy/), to join **unstructured know-how** held in SharePoint (terms of engagement, precedent clauses, practice notes, matter close-out notes) with **structured finance data** (matters, time recording, fees billed, WIP and the financial calendar). The taxonomy supplies the shared business language: **sectors, places, work types and client types**.

> **Built on** [david-pizzi-msft/fabric-ontology-hackathon](https://github.com/david-pizzi-msft/fabric-ontology-hackathon) by David Pizzi, which proved the pattern of extracting ontology entities from legal documents and joining them to business data. This repository extends that pattern into a full law firm scenario with its own data, ontology, notebooks, agents and evaluation.

All firm, client, matter, people and financial data is **synthetic**. The firm is the fictional Contoso Legal LLP; client names are Microsoft fictitious company names or invented.

## The problem it solves

| Silo | Owner | What it holds | What it cannot answer alone |
|---|---|---|---|
| Practice management | Data / finance team | Matters, time entries, bills, WIP, financial periods | What did we agree with the client? What did we learn last time? |
| SharePoint know-how | Knowledge team | Engagement letters, precedent clauses, practice notes, close-out notes | How many hours did it take? Are we over the fee cap? |
| Firm pick-lists | Both | The firm's own sectors and "matter markets", used interchangeably | How does this compare with an industry-standard classification? |

The ontology connects the three through NOSLegal: one sector language, know-how turned into attributes, and similar past matters found by sector, place and work type.

## Architecture

![Solution architecture: SharePoint know-how and finance data land in OneLake, notebooks with Fabric AI functions build two Lakehouses, a Fabric IQ ontology binds them through NOSLegal, and data agents answer questions that are then evaluated](docs/images/legal-ontology-architecture.png)

Know-how is read from SharePoint through a OneLake shortcut; finance data and the NOSLegal taxonomy are loaded as CSV. Notebooks with Fabric AI functions turn the documents into rows, a Fabric IQ ontology binds both Lakehouses with NOSLegal codes as the join keys, and data agents answer the questions that Challenge 2 scores. Component detail, the ontology model and the SharePoint connection options are in [`docs/architecture.md`](docs/architecture.md).

## The challenges

| Challenge | Goal | Checkpoint |
|---|---|---|
| 0. Setup | Load both Lakehouses with notebook `01`, which also tags the know-how documents with NOSLegal codes | `lh_knowledge.knowhow_documents` has 74 rows |
| 1. Terms of engagement and past matters | Extract fee caps, discounts, billing frequency, liability caps and governing law from the engagement letters, and clause positions and lessons from the precedents and close-out notes, with Fabric AI functions; build the shared ontology; then find the capped-fee matters near their cap and, for a new matter, similar closed matters with their hours, fees, clause positions and lessons | Two open capped-fee matters at or above 90% of cap; the two similar Scots law wind farm acquisitions |
| 2. Prove it | Measure whether the ontology and business rules make a data agent more accurate | Scores for two data agents, `agent_lakehouses` without the ontology and `agent_ontology_rules` with it, on the Challenge 1 questions |
| 3. One sector language (optional) | Map the firm's sectors to NOSLegal, add them to the same ontology and report fees on the open-source definitions | FY26 fees billed for Hotels and accommodation services: £190,662 |

Participants work independently, each in their own Fabric workspace, and follow the challenges in order: Challenge 1 builds one shared ontology, Challenge 2 measures it, and the optional Challenge 3 extends it. At the start of Challenge 1 they generate the know-how tables from the PDFs themselves with notebook `02`; if they get stuck, the notebook loads the reference extractions in `evaluation/reference_extractions` instead. Full steps are in [`hackathon-instructions.md`](hackathon-instructions.md).

## Start here

| If you are | Read |
|---|---|
| A participant | [`hackathon-instructions.md`](hackathon-instructions.md): one walkthrough from setup (Part 0) through each challenge, with prompts, bindings and rules where you use them |
| Looking for the big picture | [`docs/architecture.md`](docs/architecture.md): layers, data flow, ontology model, SharePoint connection options |
| Planning for production | [`docs/extraction-options.md`](docs/extraction-options.md): why the hackathon uses AI functions, why production should consider Azure Content Understanding, and where Document Intelligence fits |
| A facilitator or coach | [`facilitator-guide.md`](facilitator-guide.md): agenda, morning session outline, demo storyline, preparation timeline, risks |
| Building the agents | [`agent/agent-instructions.md`](agent/agent-instructions.md) and [`ontology/business-rules.md`](ontology/business-rules.md) |
| Changing the data | [`tools/README.md`](tools/README.md): finance CSVs, PDFs, RDF files and notebooks are generated from `tools/model.py`; the knowledge CSVs are then extracted from the PDFs |

## Repository map

| Path | Contents |
|---|---|
| `docs` | `architecture.md`, `extraction-options.md` (which extraction service to use, for the hackathon and for production) and the diagram in `images/` |
| `data/finance` | 26 clients, 62 matters, matter-sector tags, 35 fee earners, 8,895 time entries, 414 bills, 36 financial periods (May-April year), matter x period financials, the firm's 12 sectors and 11 matter markets |
| `data/knowledge` | `documents/` with the 74 know-how PDFs in four libraries, and the CSVs extracted from them: SharePoint manifest, firm-to-NOSLegal sector crosswalk and market maps (from the sector tagging guide); see the README in that folder |
| `data/noslegal-taxonomy/v4` | The four NOSLegal v4.02 CSV files the notebooks read (work types, sectors, places, legal system subdivisions), included unchanged; see the README in that folder |
| `ontology` | `contoso-legal-know-how.rdf` (the reference model for the shared ontology that Challenge 1 builds and the optional Challenge 3 extends: 15 entity types, 24 relationship types), `contoso-legal-full.rdf` (the facilitators' demo model: the same entity types and 33 relationship types), `bindings.md`, `business-rules.md` (rules R1-R10) |
| `notebooks` | `01_load_lakehouses`, `02_extract_knowhow_ai_functions`, `03_sector_mapping_ai` |
| `agent` | Agent and data source instructions, example queries |
| `evaluation` | `question_bank.csv` (12 questions with computed answers), `evaluation_input.csv`, `expected_answers.md`, and `reference_extractions/`: the reviewed answer key for the know-how that participants extract from the PDFs (engagement terms, precedent clause positions, clause uses and lessons). Notebook 02 scores AI extraction against it and can load it instead; see the README in that folder |
| `tools` | Python generators for the finance data, PDFs, RDF files, notebooks and architecture diagram, and `extract_knowhow.py`, which builds the knowledge CSVs and the reference extractions from the PDFs |

## What you need

* A Microsoft Fabric capacity and one workspace per participant.
* Fabric tenant settings for ontology (preview) items, data agents, and Copilot and Azure OpenAI-powered features (AI functions). Cross-geo processing may be needed depending on the capacity region.
* No Azure AI resources: extraction uses Fabric AI functions, which run on the capacity. For production, consider Azure Content Understanding; see [`docs/extraction-options.md`](docs/extraction-options.md).
* Optional: a SharePoint site with the four know-how libraries, to show the SharePoint shortcut pattern instead of uploading the PDFs.

## Quick start

1. Download this repository (**Code > Download ZIP**) or clone it. The NOSLegal v4.02 files are already in `data/noslegal-taxonomy/v4`.
2. Create two Lakehouses with schemas enabled: `lh_knowledge` and `lh_finance`.
3. Put the PDFs in `lh_knowledge/Files/knowhow` (upload, or a SharePoint shortcut named `knowhow`).
4. Upload the inputs to `lh_knowledge/Files/workshop/input/` (`taxonomy/`, `finance/`, `knowledge/`, and `evaluation/` with the `reference_extractions` folder).
5. Run `notebooks/01_load_lakehouses` with `lh_knowledge` as the default Lakehouse and check Checkpoint 0.
6. Follow the challenges in [`hackathon-instructions.md`](hackathon-instructions.md) in order. Challenge 1 starts by extracting the know-how from the PDFs with notebook `02`.

## Status

Draft for rehearsal. Data, answer keys and notebook logic were verified locally (notebook 02 with simulated AI output); the Fabric steps (ontology generation with the Ontology agent, ontology import and binding, data agents, AI functions, evaluation) need a full run-through in the target tenant. Ontology, data agent, AI function and evaluation features are in preview and can change.

## Credits and licences

* Starter repository and pattern: David Pizzi, [fabric-ontology-hackathon](https://github.com/david-pizzi-msft/fabric-ontology-hackathon).
* NOSLegal taxonomy v4: [noslegal](https://www.noslegal.org/), Apache 2.0 licence ([github.com/noslegal/taxonomy](https://github.com/noslegal/taxonomy)). The four v4.02 CSV files in `data/noslegal-taxonomy/v4` are redistributed unchanged.
