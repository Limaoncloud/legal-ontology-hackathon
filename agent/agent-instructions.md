# Data agent configuration

Create agents with **Runtime: Preview** (recommended for ontology context). The ontology is a context source: the agent reads its entity types, relationships, synonyms and bindings, then generates SQL against the bound Lakehouses using the asking user's permissions.

## Agents for Challenge 2

| Agent | Sources | Instructions |
|---|---|---|
| `agent_lakehouses` | `lh_finance` and `lh_knowledge` added as plain Lakehouse sources (select all tables except the experimental `*_ai` and `*_ai_proposed` tables) | Block A only |
| `agent_ontology_rules` | Your shared ontology `onto_know_how` from Challenge 1 (it brings its bound Lakehouses as ontology data sources) | Blocks A and B |

Both agents can query the same tables: `agent_lakehouses` reads them directly, while `agent_ontology_rules` reads them through the ontology, including the rules you added to it, and also has Block B. The difference between their scores is what the ontology and its business rules add. The optional Challenge 3 extends the same ontology, so `agent_ontology_rules` answers its questions once you refresh its ontology context.

## Block A - agent instructions (both agents)

```
You support the data and knowledge teams of Contoso Legal LLP, a fictional law firm. All clients, matters and amounts are fictional.
Answer in British English. Show amounts in GBP rounded to the nearest pound and state the financial period or as-of date you used.
The as-of date for "current" or "now" is 30 November 2026, the end of FY27 P07.
When an answer uses a value from a know-how document, cite the document_id.
If a question is ambiguous (for example sector versus market), say which interpretation you used.
Support group by in GQL.
```

The last line works around a documented known issue with aggregation over ontology data.

## Block B - business rules (agent_ontology_rules only)

If your ontology uses different names, substitute those names before pasting this block.

```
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

## Data source descriptions and instructions

`agent_ontology_rules` does not need `lh_finance` or `lh_knowledge` added as separate sources: the ontology brings the Lakehouses it is bound to. To give a Lakehouse its own description, instructions and example queries, mount it in the agent:

1. In the agent's **Explorer** pane, select the **Setup** tab. Below **Agent instructions** it lists **Ontology data sources**: the Lakehouses your ontology is bound to.
2. Hover over `lh_finance` and select **+** at the end of its row. It expands into **Data source instructions** and **Example queries**.
3. Select **Data source instructions**. Paste the description below into **Data source description** and the instructions into **Data source instructions**.
4. Select **Example queries** > **Add example** and add the pairs in [`example-queries.md`](example-queries.md).
5. Repeat steps 2 and 3 for `lh_knowledge`, then start a new chat to test.

If the Lakehouses are not listed, refresh the ontology context in the agent. These settings stay in the data agent and are not written back to the ontology, so set them up in each agent. For a fair comparison in Challenge 2, give both agents the same data source settings, or none: the instructions repeat parts of rules R3, R5 and R6, so adding them to one agent only would blur what the ontology and Block B add. In `agent_lakehouses`, add the same settings to its two Lakehouse sources.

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

## Optional - know-how full text through Azure AI Search

For narrative questions ("what does our practice note say about onshore wind due diligence?"), build the index `knowhow-fulltext` as described in *Optional: the know-how full text with Azure AI Search* in `hackathon-instructions.md` (the indexer does not support SharePoint shortcuts, so it indexes a copy of the PDFs, and the index has a `filePath` field so citations display), and add the index to `agent_ontology_rules`, once you have scored it, with this description:

```
Full text of Contoso Legal's know-how documents: engagement letters, precedent clauses, practice notes and matter close-out notes.
Use it for wording, guidance and narrative. Use the ontology for numbers, lists and anything that must be counted or totalled.
```
A data agent can combine up to five sources, so the ontology and the index can sit in the same agent.
