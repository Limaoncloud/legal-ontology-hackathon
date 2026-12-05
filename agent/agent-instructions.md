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

```
Business rules:
R1 Financial year runs 1 May to 30 April and is named after the year it ends (FY27 = 1 May 2026 to 30 April 2027). P01 = May ... P12 = April. Q1 = P01-P03, Q2 = P04-P06, Q3 = P07-P09, Q4 = P10-P12. Use FinancialPeriod for any FY, period or quarter.
R2 Fees billed exclude VAT and disbursements and belong to the period of the bill date. Revenue and billings mean fees billed. Select by bill date or period only: never filter billing on matter status, opened_on or closed_on (open matters bill too).
R3 WIP (wip_closing_gbp) is a period-end balance. Never sum it across periods; take the requested period, default FY27-P07.
R4 Fee cap exposure = fees billed to date + WIP at the as-of date. At risk >= 90% of the cap; over cap > 100%.
R5 Report fees, hours and WIP by the matter's primary NOSLegal sector only (is_primary = true). If the sector asked about is top-level (including one chosen under R11), include its sub-sectors; if it is a sub-sector, such as Hotels and accommodation services, use that code alone and never widen it to the parent sector.
R6 Use only Approved sector mappings for reporting. A matter's firm sector is its recorded firm_sector_code and its NOSLegal sectors are those in matter_sectors: never derive either from a sector mapping. A mapping can suggest which firm sector a matter should be under (for example a General / Unassigned one).
R7 Matter markets are not sectors: use market_kind (Place, Sector, Client segment, Theme).
R8 Use MatterHasApplicableTerms to find the terms that apply to a matter (matter-specific terms win over client framework terms).
R9 Similar matters share the primary NOSLegal level-2 sector and level-2 work type; same governing law is a stronger match. Benchmark on closed matters.
R10 Governing law codes: GB-EAW England and Wales, GB-SCT Scotland, GB-NIR Northern Ireland. Extracted values are provisional unless review_status = Reviewed.
R11 An industry in a question (manufacturing, hospitality, renewables and so on) means the one NOSLegal sector closest in meaning, at any level, plus all its sub-sectors, by primary sector: sector_code = 'sec-xxx' OR sector_code LIKE 'sec-xxx-%'. Never build the sector list by matching words in sector, client, matter or document names. Use firm (BD) sectors only when a question asks about them, for example "our Real Estate sector".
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
