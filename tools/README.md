# Regenerating the data

The data is deterministic. From this folder run, in order:

```
python gen_docs.py    # finance CSVs, knowledge CSVs, PDFs and the reference extractions
python gen_eval.py    # question bank and expected answers
python onto.py        # RDF files and bindings.md
python gen_nb01.py    # notebook 01
python gen_nb234.py   # notebooks 02-04
python gen_architecture.py   # docs/images/legal-ontology-architecture.png (needs matplotlib)
```

Edit `model.py` to change the firm, clients, matters, terms of engagement, precedents, close-out notes or the "as-of" date. Requires Python 3.10+, pandas, numpy, reportlab and pypdf.
