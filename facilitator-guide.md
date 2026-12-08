# Facilitator guide - Legal ontology hackathon

## Goal

Show a law firm's data team, and the knowledge team through them, that an ontology built on the open-source NOSLegal taxonomy can join SharePoint know-how with time recording and billing data, and that the result gives better answers from agents. The customer's head of data asked for activities that people can do independently, in a legal context with examples of matter records, without trying to cover the whole model.

## Agenda (virtual, Teams)

| Time | Session | Suggested lead |
|---|---|---|
| 10:00 | Welcome, objectives and the "knowledge and data silos" problem | Li Ma |
| 10:15 | Ontology fundamentals and best practices (see outline below) | Li Ma, Ines Lantero Oraa |
| 10:55 | Break | |
| 11:05 | End-to-end demo on the reference workspace | David Pizzi; Li Ma for the AI Search step |
| 11:50 | Challenge briefing (the route: Challenges 1 and 2, then the optional Challenge 3) and environment check | Terry Pollard, Bex Netteryd |
| 12:15 | Lunch | |
| 13:00 | Hack: independent work, coaches in breakout rooms plus a drop-in chat | All |
| 15:15 | Show and tell, 5 minutes each | Participants |
| 15:45 | Wrap-up: value, next steps, feedback | Li Ma |
| 16:00 | Close | |

Suggested coaches: Challenge 1 David (terms of engagement) and Terry (past matters), Challenge 2 David, Challenge 3 Ines, environment and capacity Bex. Everyone starts on Challenge 1, so every coach helps there at the start.

Timing: at the typical times in the participant guide, Challenges 1 and 2 take 2 hours 45 minutes against 2 hours 15 minutes of hacking, so expect most participants to finish Challenge 1 and start Challenge 2. The demo compares the agents' answers side by side to show what Challenge 2 measures.

Participants extract the know-how (terms of engagement, precedent clauses, clause uses and lessons) from the PDFs themselves in notebook 02. If someone has spent about 20 minutes without usable rows, point them to the reference extractions in `evaluation/reference_extractions` and the `USE_REFERENCE_EXTRACTIONS` switch in notebook 02, so they still reach their checkpoint.

## Morning session outline: ontology fundamentals and best practices (40 minutes)

1. The problem in the firm's own words: matters and time recording are structured; know-how (terms of engagement, precedent clauses, past experience) sits with the knowledge team; sectors and markets are used interchangeably.
2. Semantic model, ontology and knowledge graph: what each is for. The ontology is the business meaning; the Lakehouses still execute the queries.
3. Fabric IQ ontology building blocks: entity types, properties and keys, relationship types, data bindings, business rules, synonyms, resource links, metrics from semantic models.
4. Ten practices the hackathon demonstrates:
   1. Start from business questions, not tables.
   2. Reuse an open standard (NOSLegal) for shared concepts; map to it rather than renaming it.
   3. Keep the firm's own pick-lists as their own entity types, joined by a governed crosswalk with match type, status and reviewer.
   4. Model hierarchies as relationships (sub-sector to sector, jurisdiction to country).
   5. Materialise rules that are hard for agents (which terms apply to a matter) as relationships; write the rest as natural-language rules.
   6. Describe every concept and add the words people actually use as synonyms (ToE, WIP, matter market).
   7. Treat extracted values as evidence with a source document and a review status.
   8. Separate balances from flows (WIP versus fees billed) and say so in descriptions and rules.
   9. Bind to governed tables in OneLake and keep the ontology thin.
   10. Measure with an evaluation set before and after every change.
5. Which agent when: ontology agent, Fabric data agent, operations agent, Foundry IQ, Copilot Studio, MCP.

## Demo storyline (45 minutes, reference workspace)

1. SharePoint know-how libraries appear in OneLake through a shortcut; open one engagement letter. Then show the output of notebook 01's tagging cell (pre-run): the sector, work type and jurisdiction names the documents state, turned into NOSLegal codes.
2. Notebook 02 (pre-run): `ai.extract` reads the letters and `ai.generate_response` the precedents and close-out notes; show the accuracy tables, one quote check and the review step before rows are promoted. Then give the production message in one sentence: AI functions suit the hackathon because they need no Azure resources; for production the firm should consider Azure Content Understanding, which adds a confidence score and source location to every field (see `docs/extraction-options.md`).
3. The full ontology canvas (`contoso-legal-full.rdf`, pre-bound): NOSLegal sectors, places and work types in the middle, finance on one side, know-how on the other.
4. Ontology agent in Plan mode: Q109 (similar matters for a Scots law renewables acquisition).
5. The same questions in `agent_lakehouses` (no ontology), then in `agent_ontology_rules` (ontology and business rules): Q103 (fee cap exposure) and Q303 (hotel fees by firm sector).
6. Compare the two agents' answers with [the answer key](evaluation/expected_answers.md). Show which answers match and inspect the query or evidence behind a difference.
7. Li: the know-how full text with Azure AI Search (about 5 minutes), following [AI Search demo](#ai-search-demo) below. If the demo is running late, show the screenshots from the dry run instead.

## AI Search demo

The point to land: the ontology gives the agent facts it can count, and an Azure AI Search index over the same PDFs gives it the documents' own words, with the source document named. That includes the six practice notes, which no notebook extracts. The agent reads only a few documents for each question, so totals, lists and rules stay with the ontology.

**Before the day** (7 December dry run, reference workspace):

1. Follow steps 1 to 3 of [Optional: the know-how full text with Azure AI Search](hackathon-instructions.md#optional-the-know-how-full-text-with-azure-ai-search) in the participant guide: create the search service in the same tenant as the reference workspace, add it to the workspace as Contributor and run the indexing cell. Note how long this takes and which folder form the cell used, and correct the participant guide if anything differs.
2. Create a third data agent, `agent_ontology_search`, set up exactly like `agent_ontology_rules` (Preview runtime, `onto_know_how`, Blocks A and B and the same data source settings). Add the index to it as in step 5 of that section, then publish. Leave `agent_ontology_rules` without the index for the side-by-side comparison.
3. Rehearse the steps below, time them and keep screenshots of the answers.

**On the day** (about 5 minutes):

1. In `agent_ontology_rules`, continue the Q103 chat from step 5 and ask *What does our practice note say we should do about these matters?* It may name the capped-fee practice note from its title, but it cannot say what the note advises: the ontology holds only the practice notes' titles and tags.
2. In `agent_ontology_search`, ask Q103 in a new chat, then the same follow-up. The figures are the same (M0025 at 110.1% of its £75,000 cap, M0005 at 95.2%), and the agent now quotes the capped-fee practice note (KH-PN-001) and names it: warn the client at 80% of the cap, escalate to the matter partner at 90%, and do not bill time recorded after the cap unless the client agrees a change in scope. Point out the join: M0025's fees billed and WIP come to £82,598, so by the firm's own guidance the £7,598 above the cap cannot be billed without a change in scope.
3. If there is time, ask these in `agent_ontology_search`, each in a new chat:
   * *Why can a hotel matter be recorded under two different firm sectors?* This picks up Q303 from step 5 (£190,662, split across Consumer & Retail and Sport & Leisure). The sector tagging guide (KH-PN-005) explains that the firm sectors overlap, so hotels can be recorded under either, which is why reporting uses the NOSLegal sector.
   * Q101. The answer stays £162,523: the figures come from the ontology, and the index adds wording and sources.

**Questions to expect:**

* *Why not put everything in the index?* The agent reads only the top few documents for each question (Microsoft recommends 3 to 20), so it cannot add up fees or hours across matters from documents. Anything that must be counted or totalled belongs in the ontology.
* *Does it respect who may open which document?* Not in this demo: the index holds copies of the PDFs without their SharePoint permissions, so anyone with a reader role on the index can get answers from all 74. In production, an Azure AI Search SharePoint indexer can store each document's permissions and filter results by the person searching, but it does not support tenants that use Microsoft Entra Conditional Access and is not a live check of every SharePoint policy (see [Microsoft's guide](https://learn.microsoft.com/en-us/azure/search/search-indexer-sharepoint-access-control-lists)). Test that the data agent applies these filters before relying on them for ethical walls.

## Preparation timeline

| By | Action | Owner (suggested) |
|---|---|---|
| Fri 20 Nov | Review the new repo; invite the v-team as collaborators; agree branch and review rules | Li, David |
| Mon 23 Nov (v-team call) | Agree scenario and challenges; decide the environment (below); confirm attendees and capacity | v-team |
| Fri 27 Nov | Build the reference workspace end to end: notebooks 01-03, full ontology bound, rules, the two Challenge 2 agents, baseline evaluation, screenshots | David, Ines |
| Mon 30 Nov (v-team call) | Timed dry run of each challenge by someone who did not build it, including the AI extraction in notebook 02 and its capacity use; fix issues | v-team |
| Wed 2 Dec | Send joining instructions and a one-page pre-read to the customer; confirm access | Li |
| Fri 4 Dec | Provision participant workspaces and run notebook 01 in each (checkpoint 0); test the SharePoint shortcut in the target tenant | Bex |
| Mon 7 Dec | Final capacity and tenant-setting check; open each agent once to warm it up | Bex, David |
| Mon 7 Dec | Set up and rehearse the [AI Search demo](#ai-search-demo) on the reference workspace | Li |
| Tue 8 Dec | Run the hackathon | All |
| 9-11 Dec | Write-up, feedback survey and follow-up actions with the customer sponsor | Li, Ines |

## Decision needed: where to run it

| Option | For | Against |
|---|---|---|
| Customer's tenant | Realistic: their SharePoint, security and capacity; shows the path to production | Their Fabric admin must enable ontology, data agent, Copilot/AI and possibly cross-geo settings, and provide capacity, before 4 December |
| Microsoft-provided environment with guest access | Quick to set up and fully under our control | Less realistic; guest access and MFA can eat into the morning |

All data is synthetic, so either option is acceptable from a data-handling point of view.

## Capacity and settings checklist

* Capacity assigned to every participant workspace; size for 6 to 8 concurrent users running notebooks, AI functions and data agents. Notebook 02 runs AI over up to 68 PDFs per participant (38 engagement letters, 12 precedents and 18 close-out notes) in one run at the start of Challenge 1, so expect the capacity peak early in the afternoon.
* Tenant settings: users can create Fabric items, ontology (preview) items and data agents; Copilot and Azure OpenAI features enabled; cross-geo processing and storage for AI if the capacity region requires it. A capacity outside the US and the EU Data Boundary, such as a UK one, does: without cross-geo processing the Ontology agent, which participants use to build their ontology, is disabled.
* Lakehouses created with schemas enabled.
* For the [AI Search demo](#ai-search-demo) and the Challenge 2 stretch: an Azure AI Search service on the Basic tier or higher, in the same tenant as the workspaces, and the Fabric setting *Users can access data stored in OneLake with apps external to Fabric* left on (the default).

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| Preview features change before the day | Dry run on 30 November and again on 7 December; keep screenshots current |
| The AI Search index, or the data agent's connection to it (in preview), fails during the demo | Show the screenshots from the 7 December dry run. No challenge or checkpoint depends on the index |
| Binding many entities takes too long | The Ontology agent proposes the entity types, keys and bindings, so participants review them rather than bind by hand. On the optional import route, Challenge 1 binds 12 entity types and Challenge 3 adds 3, all in the same ontology. `bindings.md` lists every key and mapping |
| On the import route, the data agent struggles with the shared ontology while the 3 entity types of Challenge 3 are still unbound | Check in the 7 December dry run that the Challenge 1 questions work before those types are bound. If they do not, participants bind all 15 entity types in Challenge 1: every table exists once notebook 02 has promoted all three parts, and setup loads the Challenge 3 tables. The Ontology agent route avoids this: the ontology holds only the entity types each challenge has added |
| The Ontology agent is unavailable, or its draft misses a join a checkpoint needs | Run the two prompts in the 7 December dry run on the target capacity and keep the exported drafts. Participants compare their draft with the reference and ask the agent to fix it; if that fails, they import the reference RDF (the optional route in the participant guide) |
| Extending the shared ontology in Challenge 3 changes the answers to Challenge 1 questions, for example the agent reads a firm sector or market as a NOSLegal sector | The Challenge 3 prompt keeps the existing types and bindings, and rules R6 and R7 say how to treat the crosswalk and markets. Participants re-ask the same Challenge 1 questions in fresh chats and compare with the answer key and their Challenge 2 results; the ontology's version history restores an earlier version if a checkpoint breaks |
| Extraction takes too long, consumes too much capacity or gives poor results | Participants set `USE_REFERENCE_EXTRACTIONS = True` in notebook 02 to load the reference extractions (`evaluation/reference_extractions`) instead, so Challenges 1 and 2 never depend on AI extraction working |
| A participant's answers differ from the checkpoints | The expected answers are computed from the reference extractions. Compare the participant's rows with the reference CSVs: a good discussion of why extracted values need review |
| Notebook 01 stops on a NOSLegal name it cannot match | A taxonomy file is missing, from another release or was re-saved in Excel: upload the four v4.02 files from `data/noslegal-taxonomy/v4` unchanged. The message lists the names |
| Agent answers "no data" just after setup | Warm agents up the day before; wait a few minutes and retry |
| Participants fall behind | Each challenge has its own checkpoint answer, and Challenge 2 has two: Q103 for the terms of engagement and Q109 for past matters. After about 20 minutes without usable rows from the PDFs, participants switch to the reference extractions |
| Synthetic data feels artificial | Explain the design choices: the firm, its pick-lists and the stories (capped fees, quarterly billing, legacy sectors) mirror the scoping call |

## Success measures

* Every participant reaches Checkpoint 2a (Q103).
* At least three hero questions answered correctly per challenge, with the evidence checked against `expected_answers.md`.
* The evaluation shows the effect of the ontology and of the business rules.
* The firm names two real use cases and the data and knowledge owners for each.

## Follow-ups to offer the customer sponsor

* Extracting attributes from SharePoint documents in production: keep the SharePoint shortcut, and evaluate Azure Content Understanding for the documents (Word files read directly, a confidence score and source location for every field), with AI functions for work on table rows such as the sector crosswalk. Document Intelligence suits high volumes of fixed-format forms or on-premises processing. See `docs/extraction-options.md`.
* Mapping the firm's real sectors and markets to NOSLegal with the notebook 03 approach, reviewed by the knowledge team.
* Searching the know-how full text: an Azure AI Search index over the SharePoint libraries beside the ontology, so that agents quote the firm's guidance next to its figures. Agree first how document permissions and ethical walls carry into the index (see [AI Search demo](#ai-search-demo)).
* A follow-up session with the knowledge team on review workflows for extracted terms.
