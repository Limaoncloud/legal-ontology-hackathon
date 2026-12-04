# Solution architecture

![Solution architecture of the legal ontology hackathon](images/legal-ontology-architecture.png)

The hackathon joins two silos that a law firm usually keeps apart, **SharePoint know-how** and **practice and finance data**, through a Microsoft Fabric ontology. The open-source [NOSLegal taxonomy](https://www.noslegal.org/resources/the-taxonomy/) supplies the shared keys: **sectors, places, work types and client types**. Everything except the source systems and the optional Azure AI Search index runs in one Fabric workspace per participant. All data in this repository is synthetic (the fictional firm Contoso Legal LLP).

## Layers

| # | Layer | Components | What happens | Challenge |
|---|---|---|---|---|
| 1 | Sources | SharePoint know-how site (four libraries, 74 PDFs); practice management and finance extracts; NOSLegal v4.02 CSV files | Systems of record stay where they are | All |
| 2 | Land in OneLake | `lh_knowledge/Files/knowhow` (OneLake shortcut or upload); `lh_knowledge/Files/workshop/input` (CSV upload) | The shortcut reads the PDFs in place, with no copy; the CSV files are uploaded once | 0 Setup |
| 3 | Prepare and enrich | Notebooks `01_load_lakehouses`, `02_extract_knowhow_ai_functions`, `03_sector_mapping_ai`; human review | `01` parses NOSLegal as published, tags the know-how documents with NOSLegal codes, validates 23 cross-silo references and writes 17 Delta tables. `02` reads the engagement letters with `ai.extract` and the precedents and close-out notes with `ai.generate_response`, scores the rows against the reference extractions and, after review, writes the 5 know-how tables (or loads the reference extractions instead). `03` proposes sector mappings with `ai.similarity`, `ai.generate_response` and `ai.classify`. People decide what is promoted | 0, 1, 3 |
| 4 | Lakehouses | `lh_knowledge` (12 tables: 7 from notebook `01`, 5 from notebook `02`, plus the `*_ai` review tables), `lh_finance` (10 tables) | Delta tables, one per entity type or mapping table | All |
| 5 | Ontology | Fabric IQ ontology item `onto_know_how`, built in Challenge 1 and extended in the optional Challenge 3: 15 entity types and 24 relationship types once both are done (the facilitators' full model has 33), business rules R1 to R10 | Entity and relationship types are bound to Lakehouse tables; the graph view and the Ontology agent are used to explore and test | 1, 3 |
| 6 | Ask and prove | Fabric data agents `agent_lakehouses` (without the ontology) and `agent_ontology_rules` (with it); optional Azure AI Search index; notebook `04_evaluate_agents` | `agent_ontology_rules` answers questions with the ontology as its source and `agent_lakehouses` from the Lakehouse tables alone; `04` scores both on the question bank | 2, 3 |

## Data flow

1. **Know-how lands without copying.** One OneLake shortcut per SharePoint library appears under `lh_knowledge/Files/knowhow`: `Terms of Engagement` (38 PDFs), `Precedent Clauses` (12), `Practice Notes` (6) and `Matter Close-out Notes` (18). Uploading the PDFs to the same paths works the same way for the notebooks.
2. **Finance data and the taxonomy arrive as CSV** in `lh_knowledge/Files/workshop/input` (`taxonomy/`, `finance/`, `knowledge/`, and `evaluation/` with the reference extractions).
3. **Notebook `01` builds both Lakehouses.** It reads the NOSLegal files exactly as published, turns the sector, work type and jurisdiction names in the SharePoint manifest into NOSLegal codes, gives each document the NOSLegal information type of its library, checks every cross-silo reference and writes 7 tables to `lh_knowledge` and 10 to `lh_finance`. NOSLegal codes become the join keys: a matter's sector, work type and governing law, a client's sector, domicile and client type, and a document's sector, work type, jurisdiction and information type.
4. **Fabric AI functions turn documents into data.** Notebook `02` extracts fee caps, discounts, billing frequency, liability caps and governing law from the 38 engagement letters, the clause positions from the 12 precedents, and the positions agreed and lessons learned from the 18 close-out notes, into `*_ai` tables. Notebook `03` maps the firm's own sectors to NOSLegal and writes `sector_mappings_ai_proposed`. Both are scored against a reviewed answer key (for `02`, the reference extractions in `evaluation/reference_extractions`), and a person decides what to promote. A participant who cannot get usable rows from the PDFs loads the reference extractions instead.
5. **The ontology binds the tables.** Each entity type and relationship type is bound to a Lakehouse table (see [`ontology/bindings.md`](../ontology/bindings.md)), and the business rules in [`ontology/business-rules.md`](../ontology/business-rules.md) define fees billed, WIP, the financial year, fee-cap exposure and similar matters.
6. **Data agents answer, and the answers are measured.** Agents generate queries over the bound tables with the asking user's permissions. Notebook `04` runs the question bank against two agents, `agent_lakehouses` without the ontology and `agent_ontology_rules` with it, to show what the ontology and its rules add.

## How the ontology joins the silos

The core of the model (20 of the 33 relationship types). `SectorHasParent`, `WorkTypeHasParent` and `PlaceWithin` add the NOSLegal hierarchies; the full list is in [`ontology/bindings.md`](../ontology/bindings.md).

```mermaid
flowchart LR
  subgraph NOS["NOSLegal taxonomy"]
    Sector
    Place
    WorkType
  end
  subgraph FIN["Practice and finance"]
    Client
    Matter
    FinancialPeriod
    MatterFinancials
  end
  subgraph KH["Know-how from SharePoint"]
    KnowHowDocument
    EngagementTerms
    PrecedentClause
    ClauseUse
    MatterLesson
  end
  subgraph FIRM["Firm pick-lists and crosswalk"]
    FirmSector
    FirmMarket
    SectorMapping
  end
  Matter -->|MatterForClient| Client
  Matter -->|MatterInSector| Sector
  Matter -->|MatterHasWorkType| WorkType
  Matter -->|MatterGovernedBy| Place
  Matter -->|MatterInMarket| FirmMarket
  Client -->|ClientPrimarySector| Sector
  Client -->|ClientDomiciledIn| Place
  MatterFinancials -->|FinancialsForMatter| Matter
  MatterFinancials -->|FinancialsInPeriod| FinancialPeriod
  KnowHowDocument -->|DocumentForClient| Client
  EngagementTerms -->|TermsFromDocument| KnowHowDocument
  Matter -->|MatterHasApplicableTerms| EngagementTerms
  EngagementTerms -->|TermsGovernedBy| Place
  ClauseUse -->|ClauseUseOnMatter| Matter
  ClauseUse -->|ClauseUseOfPrecedent| PrecedentClause
  MatterLesson -->|LessonForMatter| Matter
  SectorMapping -->|MappingFromFirmSector| FirmSector
  SectorMapping -->|MappingToSector| Sector
  FirmMarket -->|MarketIsPlace| Place
  FirmMarket -->|MarketIsSector| Sector
  classDef nos fill:#FCE9DE,stroke:#CA5010,color:#252423
  classDef fin fill:#E5F1E5,stroke:#107C10,color:#252423
  classDef kh fill:#EDE6F5,stroke:#5C2D91,color:#252423
  classDef firm fill:#F3F2F1,stroke:#605E5C,color:#252423
  class Sector,Place,WorkType nos
  class Client,Matter,FinancialPeriod,MatterFinancials fin
  class KnowHowDocument,EngagementTerms,PrecedentClause,ClauseUse,MatterLesson kh
  class FirmSector,FirmMarket,SectorMapping firm
```

## Getting the know-how into OneLake

| Option | When to use it | Connection identity | What it needs |
|---|---|---|---|
| Upload | Quickest; no SharePoint needed | None | Upload `data/knowledge/documents` to `lh_knowledge/Files/knowhow` |
| Shortcut, same tenant | SharePoint and Fabric are in the same Microsoft Entra tenant | Organisational account or workspace identity | Read access to the site. For workspace identity: SharePoint `Sites.Selected` with admin consent, then a read grant on the site |
| Shortcut, across tenants | SharePoint is in another tenant | Service principal with a certificate held in Azure Key Vault | An app registration in the SharePoint tenant with `Sites.Selected` and admin consent, a read grant on the site, an Azure Key Vault reference in Fabric and a certificate-based connection created in **Manage connections and gateways** |

Rules that matter for the notebooks:

* Create a plain `knowhow` folder under `lh_knowledge/Files`, then one shortcut per library inside it, named exactly as the library folder. Notebook `02` reads `Files/knowhow/Terms of Engagement`, `Files/knowhow/Precedent Clauses` and `Files/knowhow/Matter Close-out Notes`, and matches file names to the manifest.
* Shortcuts work at folder level only and do not support SharePoint subsites or hub sites.
* Workspace identity is less likely than an organisational account to hit SharePoint throttling.

Reference: [Create a OneDrive or SharePoint shortcut](https://learn.microsoft.com/en-us/fabric/onelake/shortcuts/create-onedrive-sharepoint-shortcut) (Microsoft Learn).

## Extraction in production

The hackathon uses Fabric AI functions in layer 3 because they need no Azure resources and write straight to the Lakehouse. For production, consider Azure Content Understanding in Foundry Tools to read the know-how documents: it reads Word files directly and returns a confidence score and source location for every field, so confident values can be approved automatically and the rest sent to the knowledge team with a link to the passage. Its output goes into the same `*_ai` review tables, so layers 4 to 6 don't change. Keep AI functions for work on table rows, such as the sector crosswalk in notebook `03`. The comparison with Document Intelligence, costs and a production pattern are in [`extraction-options.md`](extraction-options.md).

## Security and governance

* Data agents query the bound Lakehouses with the asking user's permissions.
* The shortcut reads SharePoint with the connection's identity, not each user's. Grant that identity read access to the know-how site only, and control who can open `lh_knowledge`.
* AI functions run on the Fabric capacity through Fabric's built-in AI endpoint, so no Azure AI resources are needed. A Fabric administrator enables the tenant settings for ontology items, data agents and Copilot and Azure OpenAI-powered features.
* Extracted values stay provisional until a person reviews them (rule R10).

## Preview features

The ontology item, data agents (preview runtime), AI functions and the data agent evaluation SDK are in preview and can change. Run the whole flow in the target tenant before the event.

## Regenerating the diagram

```
cd tools
python gen_architecture.py    # writes docs/images/legal-ontology-architecture.png
```

Requires matplotlib. Edit the card text in `tools/gen_architecture.py` if the design changes.
