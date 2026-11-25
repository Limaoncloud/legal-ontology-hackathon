# Reference extractions (the answer key)

These four CSV files hold the know-how that participants extract from the PDFs in notebook `02_extract_knowhow_ai_functions`, as it should come out. They were extracted from the same 74 know-how PDFs by the rule-based parser [`tools/extract_knowhow.py`](../../tools/extract_knowhow.py) and are marked `Reviewed`.

| File | Rows | Extracted from | Ontology entity type |
|---|---|---|---|
| `engagement_terms.csv` | 38 | Sections 3 to 6 of each engagement letter: fee arrangement and amount, billing, payment terms, liability cap, governing law, and the fee clause word for word | `EngagementTerms` |
| `precedent_clauses.csv` | 36 | The standard, fallback and walk-away positions in each of the 12 precedents | `PrecedentClause` |
| `clause_uses.csv` | 22 | The "Precedent clauses used" bullets in the matter close-out notes | `ClauseUse` |
| `matter_lessons.csv` | 38 | The "Lessons learned" bullets in the 18 matter close-out notes | `MatterLesson` |

## How they are used

* **To check your extraction.** Notebook 02 scores every field and row it extracts with Fabric AI functions against these files and lists the mismatches.
* **If you get stuck.** If you struggle to generate the data from the PDFs, set `USE_REFERENCE_EXTRACTIONS = True` in notebook 02 and run it. It skips the AI and writes these rows to the tables the ontology binds to (`engagement_terms`, `matter_applicable_terms`, `precedent_clauses`, `clause_uses` and `matter_lessons`), so you can carry on with the ontology and the agents. You can also open the files to see what a correct row looks like.
* **For the expected answers.** The expected answers to questions Q201 to Q206 and Q301 to Q305 in [`../question_bank.csv`](../question_bank.csv) are computed from these files. If your own extraction differs from them, your agent's answers can differ too.

Upload this folder, keeping its name, to `lh_knowledge/Files/workshop/input/evaluation/` (Part 0 of [`hackathon-instructions.md`](../../hackathon-instructions.md)). Notebook 02 reads it from `Files/workshop/input/evaluation/reference_extractions`.

To rebuild the files, run `python extract_knowhow.py` from `tools`. [`data/knowledge/README.md`](../../data/knowledge/README.md) explains where each value comes from.
