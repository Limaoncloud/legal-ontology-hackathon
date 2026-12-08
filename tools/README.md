# Regenerating the data

The data is deterministic. From this folder run, in order:

```
python gen_docs.py           # finance CSVs and the 74 know-how PDFs
python extract_knowhow.py    # every knowledge CSV and the reference extractions, read from the PDFs
python gen_eval.py           # question bank and expected answers
python onto.py               # RDF files and bindings.md
python gen_nb01.py           # notebook 01
python gen_nb234.py          # notebooks 02 and 03
python gen_architecture.py   # docs/images/legal-ontology-architecture.png (needs matplotlib)
```

`model.py` describes the fictional firm: clients, matters, terms of engagement, precedents, close-out notes, practice notes, its own sectors and markets, the sector crosswalk and the "as-of" date. `gen_docs.py` turns it into the finance CSVs and the PDFs; it writes no knowledge CSVs.

`extract_knowhow.py` builds everything in `data/knowledge` from the PDFs alone, and the reference extractions in `evaluation/reference_extractions`: the answer key that notebook 02 scores participants' AI extraction against, and loads if they get stuck. `gen_eval.py` computes the expected answers from them. The extractor checks NOSLegal names against the official files in `data/noslegal-taxonomy/v4`: it writes them as codes in the reference extractions and as names in `knowhow_documents.csv`, which notebook 01 turns into codes. It links documents to clients and matters with the finance client and matter lists. It is rule-based: it knows the layout of the firm's templates and stops with the file name and the reason when a document does not match. [`data/knowledge/README.md`](../data/knowledge/README.md) says where each value comes from.

Notebook 02 places dependency installation and imports before parameters and runtime setup. Notebook 03's explanatory cells and Runtime 2.0 setup were added to the notebook directly, so `gen_nb234.py` does not write them and regenerating notebook 03 would remove them: edit it directly. Its notebook 02 matches the committed notebook apart from cell IDs.

The Challenge 1 questions Q101 to Q109 in `evaluation/`, and the question numbers that the notebooks, guides and `ontology/business-rules.md` cite, were edited directly on 4 December 2026. `gen_eval.py` and `gen_nb234.py` still write the earlier Challenge 1 questions (Q101 to Q111), so running them would undo those edits: edit those files directly.

Requires Python 3.10+, pandas, numpy, reportlab and pypdf.
