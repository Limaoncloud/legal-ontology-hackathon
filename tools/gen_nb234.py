import os
from nb_common import nb, RUNTIME, SPARK_WRITE
import gen_nb01 as N1
NB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "notebooks")

# ======================= 02 extract know-how =======================
I2 = r'''
# 02 - Turn SharePoint know-how into data (Challenges 1 and 2)

The use case, in a law firm data lead's words: *"rather than asking the knowledge team to find the terms of engagement for a client, extract exactly what we're after and add it as an attribute."*

This notebook reads the know-how PDFs directly with **Fabric AI functions** and builds the know-how tables that the ontology binds to:

| Part | Reads | AI function | Ontology tables | Challenge |
|---|---|---|---|---|
| A | 38 engagement letters in `Terms of Engagement` | `ai.extract` | `engagement_terms`, `matter_applicable_terms` | 1 |
| B | 12 precedents in `Precedent Clauses` | `ai.generate_response` with a JSON schema | `precedent_clauses` | 2 |
| C | 18 close-out notes in `Matter Close-out Notes` | `ai.generate_response` with a JSON schema | `clause_uses`, `matter_lessons` | 2 |

Each part normalises the AI output, scores it against the **reference extractions** (the reviewed answer key from `evaluation/reference_extractions`) and saves it for review as a `*_ai` table, marked *Provisional*. When you are happy with the rows, set `PROMOTE_TO_ONTOLOGY = True`, run the parameters cell and the last cell. The last cell checks every reference and writes the ontology tables (business rule R10: extracted values are evidence that needs review).


* Run all three parts in Challenge 1 (the default): part A is for Challenge 1, and parts B and C are for Challenge 2, so those rows are ready when you get there. Promoting writes the tables of every part that is switched on. To rerun one part later, switch the other off with `EXTRACT_TERMS` or `EXTRACT_CLAUSES_AND_LESSONS`.
* No Azure resources are needed: AI functions use Fabric's built-in AI endpoint and consume capacity (watch the progress bar cost estimate). Part A reads 38 PDFs; parts B and C read 30.
* Multimodal AI functions read PDF, images and text files. Word files must be converted to PDF first: the sample know-how is supplied as PDF.
* **In production**, consider Azure Content Understanding for this step: it reads Word files directly and returns a confidence score and source location for every field, which can replace the quote check and focus the review. See `docs/extraction-options.md` in the repo.
* `Files/knowhow` can be an uploaded copy of `data/knowledge/documents` or a OneLake shortcut to the SharePoint know-how libraries.
* The AI reads the content. Document metadata (client, matter, review dates, and the NOSLegal jurisdiction, sector and work type codes that notebook 01 adds to the names each document states) comes from the SharePoint manifest table `knowhow_documents`, as a SharePoint library would hold it.
'''
P2 = r'''
# Parameters
KNOWLEDGE_LAKEHOUSE = "lh_knowledge"      # attach as default Lakehouse
FINANCE_LAKEHOUSE = "lh_finance"
KNOWHOW_DIR = "/lakehouse/default/Files/knowhow"
REFERENCE_DIR = "/lakehouse/default/Files/workshop/input/evaluation/reference_extractions"
EXTRACT_TERMS = True                  # part A (Challenge 1): engagement letters -> engagement_terms
EXTRACT_CLAUSES_AND_LESSONS = True    # parts B and C (Challenge 2): precedents and close-out notes -> precedent_clauses, clause_uses, matter_lessons
USE_REFERENCE_EXTRACTIONS = False     # struggling? True skips the AI and writes the reviewed reference extractions instead
PROMOTE_TO_ONTOLOGY = False           # after review, True writes your AI rows to the tables the ontology binds to
ALLOW_OVERWRITE = True                # the *_ai tables and the ontology tables are rewritten on every run
'''
PIP2 = "%pip install -q pypdf nest_asyncio"
IMPORTS2 = r'''
import glob, json, os, re
import nest_asyncio

# Let pandas AI functions reuse the notebook's running event loop.
nest_asyncio.apply()

import pandas as pd
import synapse.ml.aifunc as aifunc          # adds the .ai accessor to pandas
from pypdf import PdfReader

# Runtime 2.0 can default to an unavailable deployment; use the supported PDF configuration.
aifunc.default_conf.model_deployment_name = "gpt-5-mini"
aifunc.default_conf.api_type = "responses"
aifunc.default_conf.reasoning_effort = "high"
aifunc.default_conf.temperature = None
'''
TERMS_RULE = r'''

# Business rule R8 as code: which terms apply to each matter (builds matter_applicable_terms)
# applicable_terms links matters to engagement terms: matter-specific terms take precedence.
# Otherwise selects the latest client framework effective by opening, or the earliest if none was in force.
# Matters without either kind of terms are omitted from that link table. No Lakehouse writes occur here.
def _day(v):
    return None if v is None or (isinstance(v, float) and v != v) else pd.Timestamp(v).date()

def applicable_terms(matters, terms):
    """Business rule R8: matter-specific terms win; otherwise the client's framework terms in force at opening."""
    terms = terms.assign(effective_from=terms.effective_from.map(_day))
    spec = {t.matter_id: t.terms_id for t in terms.itertuples() if t.matter_id}
    fw = terms[terms.matter_id.isna()].sort_values("effective_from")
    rows = []
    for m in matters.itertuples():
        if m.matter_id in spec:
            rows.append((m.matter_id, spec[m.matter_id], "Matter-specific"))
            continue
        cands = fw[fw.client_id == m.client_id]
        if cands.empty:
            continue
        in_force = cands[cands.effective_from <= _day(m.opened_on)]
        pick = (in_force if not in_force.empty else cands).iloc[-1 if not in_force.empty else 0]
        rows.append((m.matter_id, pick.terms_id, "Client framework"))
    return pd.DataFrame(rows, columns=["matter_id", "terms_id", "terms_scope"], dtype=object)

# The know-how tables the ontology binds to, with their columns (the same as the reference extraction CSVs)
REFERENCE_TABLES = ["engagement_terms", "precedent_clauses", "clause_uses", "matter_lessons"]
REFERENCE_COLUMNS = {
    "engagement_terms": ["terms_id", "document_id", "client_id", "matter_id", "terms_scope", "effective_from", "fee_arrangement",
                         "discount_pct", "fee_cap_gbp", "fixed_fee_gbp", "blended_rate_gbp", "billing_frequency", "payment_terms_days",
                         "liability_cap_gbp", "governing_law_code", "fee_clause_quote", "review_status", "extraction_method"],
    "precedent_clauses": ["clause_id", "document_id", "clause_type", "title", "position", "jurisdiction_code", "sector_code",
                          "work_type_code", "summary", "key_term", "last_reviewed_on"],
    "clause_uses": ["clause_use_id", "matter_id", "clause_id", "document_id", "agreed_position", "negotiation_note"],
    "matter_lessons": ["lesson_id", "matter_id", "document_id", "lesson_category", "lesson_text"],
}
KEYS = {"engagement_terms": "terms_id", "precedent_clauses": "clause_id", "clause_uses": "clause_use_id", "matter_lessons": "lesson_id"}
N1_TYPES = TYPES
'''
NEW_HELPERS = r'''

# --- Parts B and C: precedents and close-out notes ---
POSITIONS = {"standard": "Standard", "fallback": "Fallback", "walk-away": "Walk-away", "walk away": "Walk-away", "walkaway": "Walk-away"}

def clean(v):
    v = first(v)
    return None if _empty(v) else re.sub(r"\s+", " ", str(v)).strip()

def position(v):
    v = clean(v)
    return POSITIONS.get(v.lower()) if v else None

def clause_ref(v):
    """Precedent position references such as PC-WAR-SC-F: upper case, no spaces."""
    v = clean(v)
    return re.sub(r"\s+", "", v).upper() if v else None

def parse_json(v):
    if isinstance(v, dict):
        return v
    try:
        return json.loads(v)
    except (TypeError, ValueError):
        return {}

def normalise_precedents(raw, manifest):
    """One row per position. The AI reads the content; title, tags and review date come from the manifest."""
    man = manifest.set_index("document_id")
    rows = []
    for r in raw.itertuples():
        j, d = parse_json(r.response), man.loc[r.document_id]
        for p in j.get("positions", []):
            rows.append(dict(clause_id=clause_ref(p.get("clause_id")), document_id=r.document_id, clause_type=clean(j.get("clause_type")),
                             title=d.title, position=position(p.get("position")), jurisdiction_code=d.jurisdiction_code,
                             sector_code=d.sector_code, work_type_code=d.work_type_code, summary=clean(p.get("summary")),
                             key_term=clean(p.get("key_term")), last_reviewed_on=d.last_reviewed_on))
    out = pd.DataFrame(rows, columns=REFERENCE_COLUMNS["precedent_clauses"])
    out["review_status"] = "Provisional"
    out["extraction_method"] = "Fabric AI functions (ai.generate_response)"
    return out

def normalise_closeouts(raw):
    """Clause positions agreed and lessons learned, numbered in document order (CU001..., LL001...)."""
    uses, lessons = [], []
    for r in raw.sort_values("document_id").itertuples():
        j = parse_json(r.response)
        uses += [dict(matter_id=r.matter_id, clause_id=clause_ref(c.get("clause_id")), document_id=r.document_id,
                      agreed_position=position(c.get("agreed_position")), negotiation_note=clean(c.get("negotiation_note")))
                 for c in j.get("clauses", [])]
        lessons += [dict(matter_id=r.matter_id, document_id=r.document_id, lesson_category=clean(l.get("lesson_category")),
                         lesson_text=clean(l.get("lesson_text"))) for l in j.get("lessons", [])]
    uses = pd.DataFrame(uses, columns=REFERENCE_COLUMNS["clause_uses"][1:])
    uses.insert(0, "clause_use_id", [f"CU{i:03d}" for i in range(1, len(uses) + 1)])
    lessons = pd.DataFrame(lessons, columns=REFERENCE_COLUMNS["matter_lessons"][1:])
    lessons.insert(0, "lesson_id", [f"LL{i:03d}" for i in range(1, len(lessons) + 1)])
    for t in (uses, lessons):
        t["review_status"] = "Provisional"
        t["extraction_method"] = "Fabric AI functions (ai.generate_response)"
    return uses, lessons

# --- Scoring against the reference extractions ---
def canon(v):
    """Text for comparison: one space between words, straight quotes and dashes, no closing full stop, case-insensitive."""
    v = clean(v)
    if v is None:
        return ""
    v = v.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-").replace("\u2014", "-")
    return v.rstrip(" .;:").casefold()

def keys(df, cols):
    return {tuple(canon(v) for v in row) for row in df[cols].itertuples(index=False, name=None)}

def score_sets(pred, gold):
    agreed = len(pred & gold)
    return dict(extracted=len(pred), expected=len(gold), agreed=agreed,
                precision=round(agreed / max(len(pred), 1), 2), recall=round(agreed / max(len(gold), 1), 2))

def field_accuracy(ai, ref, on, fields):
    """Share of matched rows where each field equals the reference (after canon)."""
    m = ai.merge(ref, on=on, suffixes=("_ai", "_ref"))
    on = [on] if isinstance(on, str) else on
    rows = []
    for f in fields:
        ok = [canon(a) == canon(b) for a, b in zip(m[f + "_ai"], m[f + "_ref"])]
        bad = [" / ".join(map(str, k)) for k, good in zip(m[on].itertuples(index=False, name=None), ok) if not good]
        rows.append(dict(field=f, rows_compared=len(ok), accuracy_pct=round(100 * sum(ok) / max(len(ok), 1), 1),
                         mismatches=", ".join(bad[:8]) + (" ..." if len(bad) > 8 else "")))
    return pd.DataFrame(rows)

# --- Reference checks before anything reaches the ontology ---
def drop_bad_references(final, manifest, clients, matters, places):
    """Keep the rows whose key is unique and whose references resolve; list the rest (they would break ontology relationships)."""
    valid = {"document_id": set(manifest.document_id), "client_id": set(clients.client_id), "matter_id": set(matters.matter_id),
             "governing_law_code": set(places.place_code), "jurisdiction_code": set(places.place_code)}
    checks = {"engagement_terms": ["document_id", "client_id", "matter_id", "governing_law_code"],
              "precedent_clauses": ["document_id", "jurisdiction_code"],
              "clause_uses": ["document_id", "matter_id", "clause_id"],
              "matter_lessons": ["document_id", "matter_id"]}
    out = {}
    for t in REFERENCE_TABLES:                                   # precedents are checked before the clause uses that point at them
        if t not in final:
            continue
        df, key = final[t].reset_index(drop=True), KEYS[t]
        if t == "clause_uses":
            valid["clause_id"] = set(out["precedent_clauses"].clause_id) if "precedent_clauses" in out else set()
        reasons = {i: f"missing or duplicate {key}" for i in df.index[df[key].isna() | df.duplicated(key, keep="first")]}
        for col in checks[t]:
            for i in df.index[df[col].notna() & ~df[col].isin(list(valid[col]))]:
                reasons.setdefault(i, f"{col} {df.at[i, col]} not found")
        if reasons:
            print(f"{t}: {len(reasons)} row(s) left out")
            for i, why in reasons.items():
                print(f"   {df.at[i, key]} from {df.at[i, 'document_id']}: {why}")
        out[t] = df.drop(index=list(reasons)).reset_index(drop=True)
    return out
'''
HELPERS2 = r'''
# Normalisation, grounding and comparison helpers (plain Python - easy to unit test)
LAW_CODES = [("northern ireland", "GB-NIR"), ("england and wales", "GB-EAW"), ("english", "GB-EAW"), ("england", "GB-EAW"),
             ("scots", "GB-SCT"), ("scotland", "GB-SCT"), ("ireland", "IE"), ("irish", "IE"), ("singapore", "SG")]

def first(v):
    if v is None:
        return None
    if isinstance(v, (list, tuple)):
        return v[0] if len(v) else None
    if hasattr(v, "tolist") and not isinstance(v, str):
        v = v.tolist()
        return v[0] if isinstance(v, list) and v else v
    if isinstance(v, float) and v != v:
        return None
    return v

def money(v):
    v = first(v)
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).lower().replace(",", "").replace("£", "").replace("gbp", "").strip()
    m = re.search(r"([\d.]+)\s*(million|m|thousand|k)?\b", s)
    if not m:
        return None
    unit = m.group(2) or ""
    return float(m.group(1)) * (1_000_000 if unit in ("m", "million") else 1_000 if unit in ("k", "thousand") else 1)

def number(v, default=None):
    v = first(v)
    if v is None or v == "":
        return default
    try:
        return float(str(v).replace("%", "").strip())
    except ValueError:
        return default

def law_code(v):
    v = first(v)
    if not v:
        return None
    s = str(v).lower()
    for key, code in LAW_CODES:
        if key in s:
            return code
    return None

def norm_text(s):
    return re.sub(r"\s+", " ", s or "").strip().casefold()

def pdf_text(path):
    return " ".join(page.extract_text() or "" for page in PdfReader(path).pages)

FIELDS = {"fee_arrangement": "text", "discount_pct": "num", "fee_cap_gbp": "num", "fixed_fee_gbp": "num",
          "blended_rate_gbp": "num", "billing_frequency": "text", "payment_terms_days": "num",
          "liability_cap_gbp": "num", "governing_law_code": "text"}

def _empty(x):
    return x is None or (isinstance(x, float) and x != x) or x == ""

def same(a, b, kind):
    if kind == "num":
        a = 0.0 if _empty(a) else float(a)
        b = 0.0 if _empty(b) else float(b)
        return abs(a - b) < 0.5
    if _empty(a) and _empty(b):
        return True
    return not _empty(a) and not _empty(b) and str(a).strip().casefold() == str(b).strip().casefold()

def compare(ai, ref):
    m = ai.merge(ref, on="document_id", suffixes=("_ai", "_ref"))
    rows = []
    for f, kind in FIELDS.items():
        ok = [same(a, b, kind) for a, b in zip(m[f + "_ai"], m[f + "_ref"])]
        bad = [d for d, good in zip(m.document_id, ok) if not good]
        rows.append(dict(field=f, accuracy_pct=round(100 * sum(ok) / max(len(ok), 1), 1), mismatched_documents=", ".join(bad)))
    return pd.DataFrame(rows), m

def normalise(raw, manifest):
    man = manifest.set_index("document_id")
    matter_ids = [m if isinstance(m, str) and m else None for m in raw.matter_id]
    out = pd.DataFrame({
        "terms_id": [d.replace("KH-", "") for d in raw.document_id],
        "document_id": raw.document_id, "client_id": raw.client_id,
        "matter_id": matter_ids,
        "effective_from": [man.loc[d, "last_reviewed_on"] for d in raw.document_id],
        "fee_arrangement": raw.fee_arrangement.map(first),
        "discount_pct": raw.discount_pct.map(lambda v: number(v, 0.0)),
        "fee_cap_gbp": raw.fee_cap_gbp.map(money), "fixed_fee_gbp": raw.fixed_fee_gbp.map(money),
        "blended_rate_gbp": raw.blended_rate_gbp.map(money),
        "billing_frequency": raw.billing_frequency.map(first),
        "payment_terms_days": raw.payment_terms_days.map(lambda v: None if number(v) is None else int(number(v))),
        "liability_cap_gbp": raw.liability_cap_gbp.map(money),
        "governing_law_code": raw.governing_law.map(law_code),
        "fee_clause_quote": raw.fee_clause_quote.map(first),
    })
    out.insert(4, "terms_scope", ["Matter-specific" if m else "Client framework" for m in matter_ids])
    out["matter_id"] = pd.Series(matter_ids, index=out.index, dtype=object)       # keep None (not NaN) for framework terms
    out["review_status"] = "Provisional"
    out["extraction_method"] = "Fabric AI functions (ai.extract)"
    return out
''' + NEW_HELPERS
LOAD2 = r'''
# Inputs: the manifest and lookups written by notebook 01, the reference extractions and the PDFs in each library
manifest = read_table(KNOWLEDGE_LAKEHOUSE, "knowhow_documents")
places = read_table(KNOWLEDGE_LAKEHOUSE, "noslegal_places")
clients = read_table(FINANCE_LAKEHOUSE, "clients")
matters = read_table(FINANCE_LAKEHOUSE, "matters")
reference = {t: load_csv(f"{REFERENCE_DIR}/{t}.csv", t) for t in REFERENCE_TABLES if os.path.exists(f"{REFERENCE_DIR}/{t}.csv")}
print("Reference extractions found:", ", ".join(f"{t} ({len(df)} rows)" for t, df in reference.items()) or "none")
if USE_REFERENCE_EXTRACTIONS:
    missing = [t for t in REFERENCE_TABLES if t not in reference]
    if missing:
        raise FileNotFoundError(f"USE_REFERENCE_EXTRACTIONS is True but {missing} are missing: upload evaluation/reference_extractions to {REFERENCE_DIR}")
    print("USE_REFERENCE_EXTRACTIONS is True: the AI cells are skipped and the last cell writes the reference extractions.")
RUN_A = EXTRACT_TERMS and not USE_REFERENCE_EXTRACTIONS
RUN_B_C = EXTRACT_CLAUSES_AND_LESSONS and not USE_REFERENCE_EXTRACTIONS

def list_pdfs(library):
    """The PDFs in one know-how library, joined to the manifest (document id, client, matter)."""
    files = pd.DataFrame({"file_path": sorted(glob.glob(f"{KNOWHOW_DIR}/{library}/*.pdf"))}, dtype=object)
    if files.empty:
        raise FileNotFoundError(f"No PDFs in {KNOWHOW_DIR}/{library}: upload data/knowledge/documents to Files/knowhow or create the shortcut")
    files["file_name"] = files.file_path.str.split("/").str[-1]
    files = files.merge(manifest[["document_id", "file_name", "client_id", "matter_id"]], on="file_name", how="left")
    if files.document_id.isna().any():
        raise ValueError(f"Files in {library} that are not in the manifest: {list(files[files.document_id.isna()].file_name)}")
    print(f"{library}: {len(files)} PDFs")
    return files

toe = list_pdfs("Terms of Engagement") if RUN_A else None
prec = list_pdfs("Precedent Clauses") if RUN_B_C else None
co = list_pdfs("Matter Close-out Notes") if RUN_B_C else None
'''
MD_A = "## Part A - Terms of engagement from the engagement letters (Challenge 1)"
EXTRACT_A = r'''
# Part A, step 1 - extract the terms of engagement straight from the PDFs
LABELS = [
    aifunc.ExtractLabel("fee_arrangement", description="How professional fees are charged.", max_items=1,
                        properties={"enum": ["Hourly rates", "Discounted hourly rates", "Blended rate", "Capped fee", "Fixed fee"]}),
    aifunc.ExtractLabel("discount_pct", description="Discount on standard hourly rates, in percent. 0 when there is no discount.", max_items=1, type="number"),
    aifunc.ExtractLabel("fee_cap_gbp", description="Fee cap in pounds as a plain number (for example 180k means 180000). Empty if there is no cap.", max_items=1, type="number"),
    aifunc.ExtractLabel("fixed_fee_gbp", description="Fixed fee in pounds as a plain number. Empty if not a fixed fee.", max_items=1, type="number"),
    aifunc.ExtractLabel("blended_rate_gbp", description="Single blended hourly rate in pounds. Empty if none.", max_items=1, type="number"),
    aifunc.ExtractLabel("billing_frequency", description="How often the firm invoices.", max_items=1,
                        properties={"enum": ["Monthly", "Quarterly", "On completion", "Milestones"]}),
    aifunc.ExtractLabel("payment_terms_days", description="Number of days the client has to pay an invoice.", max_items=1, type="integer"),
    aifunc.ExtractLabel("liability_cap_gbp", description="Aggregate liability cap in pounds as a plain number (10m or 10 million means 10000000).", max_items=1, type="number"),
    aifunc.ExtractLabel("governing_law", description="The law governing these engagement terms.", max_items=1,
                        properties={"enum": ["England and Wales", "Scotland", "Northern Ireland", "Ireland", "Singapore", "Other"]}),
    aifunc.ExtractLabel("fee_clause_quote", description="The exact sentence in the Fees section that states how fees are charged.", max_items=1),
]
if RUN_A:
    extracted = toe["file_path"].ai.extract(*LABELS, column_type="path")
    raw = pd.concat([toe.reset_index(drop=True), extracted.reset_index(drop=True)], axis=1)
    ai_terms = normalise(raw, manifest)
    ai_terms["quote_found_in_document"] = [bool(q) and norm_text(q) in norm_text(pdf_text(p)) for q, p in zip(ai_terms.fee_clause_quote, raw.file_path)]
    display(ai_terms)
else:
    print("Part A skipped (EXTRACT_TERMS is False or USE_REFERENCE_EXTRACTIONS is True).")
'''
SCORE_A = r'''
# Part A, step 2 - how good is the extraction? Field-level accuracy against the reference extractions, then save the rows for review
if RUN_A:
    if "engagement_terms" in reference:
        scores, joined = compare(ai_terms, reference["engagement_terms"])
        display(scores)
    else:
        print("No reference extractions to score against: upload evaluation/reference_extractions to", REFERENCE_DIR)
    print("Quotes found verbatim in the source letter:", int(ai_terms.quote_found_in_document.sum()), "of", len(ai_terms))
    write_tables([(KNOWLEDGE_LAKEHOUSE, "engagement_terms_ai", ai_terms, dict(N1_TYPES["engagement_terms"], quote_found_in_document="bool"))],
                 ALLOW_OVERWRITE)
# Discussion: which fields are hardest? Look at the '£180k', '£10m', 'English law' and 'Scots law' wording in the letters.
'''
MD_B = "## Part B - Precedent clause positions from the clause library (Challenge 2)"
EXTRACT_B = r'''
# Part B, step 1 - read every position in each precedent with a JSON schema
PRECEDENT_SCHEMA = {"type": "json_schema", "json_schema": {"name": "precedent", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["clause_type", "positions"],
    "properties": {
        "clause_type": {"type": "string", "description": "The clause type in the header, for example Limitation of liability"},
        "positions": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                      "required": ["clause_id", "position", "summary", "key_term"],
                      "properties": {"clause_id": {"type": "string", "description": "Position reference in brackets after the heading, for example PC-LOL-EW-S"},
                                     "position": {"type": "string", "enum": ["Standard", "Fallback", "Walk-away"]},
                                     "summary": {"type": "string", "description": "The paragraph under the position heading, word for word"},
                                     "key_term": {"type": "string", "description": "The text after 'Key term:', word for word"}}}}}}}}
PRECEDENT_PROMPT = ("This PDF is a precedent from a law firm's clause library. Return the clause type shown in the header and every position "
                    "(standard, fallback and walk-away) with its reference in brackets, the paragraph under its heading as the summary, "
                    "and the text after 'Key term:'. Copy the wording exactly. Return JSON.")
if RUN_B_C:
    prec["response"] = prec["file_path"].ai.generate_response(prompt=PRECEDENT_PROMPT, column_type="path", response_format=PRECEDENT_SCHEMA)
    ai_clauses = normalise_precedents(prec, manifest)
    display(ai_clauses)
else:
    print("Part B skipped (EXTRACT_CLAUSES_AND_LESSONS is False or USE_REFERENCE_EXTRACTIONS is True).")
'''
SCORE_B = r'''
# Part B, step 2 - score against the reference extractions, then save the rows for review
if RUN_B_C:
    if "precedent_clauses" in reference:
        ref = reference["precedent_clauses"]
        display(pd.DataFrame([dict(check="positions found (clause_id)", **score_sets(keys(ai_clauses, ["clause_id"]), keys(ref, ["clause_id"])))]))
        display(field_accuracy(ai_clauses, ref, "clause_id", ["clause_type", "position", "summary", "key_term"]))
    else:
        print("No reference extractions to score against: upload evaluation/reference_extractions to", REFERENCE_DIR)
    write_tables([(KNOWLEDGE_LAKEHOUSE, "precedent_clauses_ai", ai_clauses, N1_TYPES["precedent_clauses"])], ALLOW_OVERWRITE)
'''
MD_C = "## Part C - Clause positions agreed and lessons learned from the matter close-out notes (Challenge 2)"
EXTRACT_C = r'''
# Part C, step 1 - list the clause positions agreed and the lessons in each close-out note 
CLOSEOUT_SCHEMA = {"type": "json_schema", "json_schema": {"name": "closeout", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["clauses", "lessons"],
    "properties": {
        "clauses": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                    "required": ["clause_id", "agreed_position", "negotiation_note"],
                    "properties": {"clause_id": {"type": "string", "description": "Precedent position reference in brackets, for example PC-WAR-SC-F"},
                                   "agreed_position": {"type": "string", "enum": ["Standard", "Fallback", "Walk-away"]},
                                   "negotiation_note": {"type": "string", "description": "The sentence after 'agreed at the ... position', word for word"}}}},
        "lessons": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                    "required": ["lesson_category", "lesson_text"],
                    "properties": {"lesson_category": {"type": "string", "enum": ["Scoping", "Staffing", "Fees", "Process", "Risk"]},
                                   "lesson_text": {"type": "string", "description": "The lesson after the category and colon, word for word"}}}}}}}}
CLOSEOUT_PROMPT = ("This PDF is a matter close-out note from a law firm. Under 'Precedent clauses used', list every clause with its position "
                   "reference in brackets (for example PC-WAR-SC-F), the position agreed and the negotiation note that follows. If the note "
                   "has no such section, return an empty list of clauses. Under 'Lessons learned', list every lesson with its category "
                   "(the word before the colon) and the text after the colon. Copy the wording exactly. Return JSON.")
if RUN_B_C:
    co["response"] = co["file_path"].ai.generate_response(prompt=CLOSEOUT_PROMPT, column_type="path", response_format=CLOSEOUT_SCHEMA)
    ai_uses, ai_lessons = normalise_closeouts(co)
    display(ai_uses)
    display(ai_lessons)
else:
    print("Part C skipped (EXTRACT_CLAUSES_AND_LESSONS is False or USE_REFERENCE_EXTRACTIONS is True).")
'''
SCORE_C = r'''
# Part C, step 2 - score against the reference extractions, then save the rows for review
if RUN_B_C:
    if "clause_uses" in reference and "matter_lessons" in reference:
        ru, rl = reference["clause_uses"], reference["matter_lessons"]
        display(pd.DataFrame([
            dict(check="clause positions agreed (matter, clause, position)", **score_sets(keys(ai_uses, ["matter_id", "clause_id", "agreed_position"]),
                                                                                       keys(ru, ["matter_id", "clause_id", "agreed_position"]))),
            dict(check="lessons (matter, category, text)", **score_sets(keys(ai_lessons, ["matter_id", "lesson_category", "lesson_text"]),
                                                                      keys(rl, ["matter_id", "lesson_category", "lesson_text"]))),
            dict(check="lessons, ignoring the category", **score_sets(keys(ai_lessons, ["matter_id", "lesson_text"]), keys(rl, ["matter_id", "lesson_text"]))),
        ]))
        display(field_accuracy(ai_uses, ru, ["matter_id", "clause_id"], ["agreed_position", "negotiation_note"]))
    else:
        print("No reference extractions to score against: upload evaluation/reference_extractions to", REFERENCE_DIR)
    write_tables([(KNOWLEDGE_LAKEHOUSE, "clause_uses_ai", ai_uses, N1_TYPES["clause_uses"]),
                  (KNOWLEDGE_LAKEHOUSE, "matter_lessons_ai", ai_lessons, N1_TYPES["matter_lessons"])], ALLOW_OVERWRITE)
# Discussion: which close-out notes have no clause positions? Did the model invent any? Which lessons changed category?
'''
MD_W = "## Write the ontology tables (after review, or from the reference extractions)"
PROMOTE2 = r'''
# Write the tables the ontology binds to: your reviewed AI rows (PROMOTE_TO_ONTOLOGY) or the reference extractions (USE_REFERENCE_EXTRACTIONS)
parts = (["engagement_terms"] if EXTRACT_TERMS else []) + (["precedent_clauses", "clause_uses", "matter_lessons"] if EXTRACT_CLAUSES_AND_LESSONS else [])

def read_ai(table):
    try:
        return read_table(KNOWLEDGE_LAKEHOUSE, f"{table}_ai")[REFERENCE_COLUMNS[table]]
    except Exception as e:
        raise RuntimeError(f"{table}_ai not found: run its part of this notebook first, or set USE_REFERENCE_EXTRACTIONS = True") from e

if USE_REFERENCE_EXTRACTIONS:
    final, source = {t: reference[t] for t in parts}, "the reference extractions"
elif PROMOTE_TO_ONTOLOGY:
    final, source = {t: read_ai(t) for t in parts}, "your AI extraction (the *_ai tables)"
else:
    final, source = {}, None
    print("Nothing written to the ontology tables yet. Review the AI rows and scores above, then set PROMOTE_TO_ONTOLOGY = True,\n"
          "run the parameters cell and run this cell again. Struggling? Set USE_REFERENCE_EXTRACTIONS = True and run the notebook again.")
if final:
    final = drop_bad_references(final, manifest, clients, matters, places)
    plan = [(KNOWLEDGE_LAKEHOUSE, t, df, N1_TYPES[t]) for t, df in final.items()]
    if "engagement_terms" in final:
        plan.append((KNOWLEDGE_LAKEHOUSE, "matter_applicable_terms", applicable_terms(matters, final["engagement_terms"]), {}))
    write_tables(plan, ALLOW_OVERWRITE)
    print(f"Ontology tables written from {source}.")
    if "engagement_terms" in final:
        print("Checkpoint for Challenge 1: matter_applicable_terms should have 62 rows, one per matter.")
'''


def shared2():
    """Notebook 01's column types and typed CSV loader (without its comment header), plus R8 and the know-how table layouts."""
    code = N1.LOADERS.split("import pandas as pd", 1)[1]
    return ("# Shared definitions: column types and the typed CSV loader from notebook 01, business rule R8 and the know-how table layouts\n"
            "import pandas as pd\nfrom datetime import date" + code.rstrip("\n") + TERMS_RULE)


SHARED2 = shared2()

# ======================= 03 sector mapping =======================
I3 = r'''
# 03 - One sector language: map the firm's sectors to NOSLegal with AI, then review (Challenge 4, optional)

The use case, in a law firm data lead's words: *"if we've got our own customised sectors and an open-source one, how do you map them, so we get the benefit of the open-source descriptions and labels?"*

1. Score every firm sector against every NOSLegal sector with `ai.similarity` (semantic similarity).
2. Ask the model to judge the top candidates (`ai.generate_response` with a JSON schema): Exact, Includes, Overlaps or Not related, with a rationale.
3. Compare the proposals with the knowledge team's approved crosswalk and discuss the differences.
4. Classify the "matter markets" into Place, Sector, Client segment or Theme with `ai.classify`.

AI proposals are written with status **Proposed**. Only **Approved** rows are used for reporting (business rule R6).
'''
P3 = r'''
# Parameters
KNOWLEDGE_LAKEHOUSE = "lh_knowledge"      # attach as default Lakehouse
FINANCE_LAKEHOUSE = "lh_finance"
TOP_K = 6                 # candidates per firm sector sent to the model for judgement
ALLOW_OVERWRITE = True
'''
IMPORTS3 = r'''
import json
import pandas as pd
import synapse.ml.aifunc as aifunc          # adds the .ai accessor to pandas
'''
LOAD3 = r'''
firm = read_table(FINANCE_LAKEHOUSE, "firm_sectors")
nos = read_table(KNOWLEDGE_LAKEHOUSE, "noslegal_sectors")
approved = read_table(KNOWLEDGE_LAKEHOUSE, "sector_mappings")
markets = read_table(FINANCE_LAKEHOUSE, "firm_markets")
nos = nos[nos.sector_level.isin([1, 2])].copy()
parent_name = nos.set_index("sector_code").sector_name
nos["nos_text"] = [f"{r.sector_name}" + (f" (part of {parent_name.get(r.parent_sector_code, '')})" if r.sector_level == 2 else "")
                   + (f". {r.notes}" if isinstance(r.notes, str) else "") + (f". Also called: {r.synonyms}" if isinstance(r.synonyms, str) else "")
                   for r in nos.itertuples()]
firm = firm[firm.firm_sector_code != "FS99"].copy()            # 'General / Unassigned' is not a sector
firm["firm_text"] = firm.firm_sector_name + ": " + firm.description
pairs = firm[["firm_sector_code", "firm_sector_name", "firm_text"]].merge(nos[["sector_code", "sector_name", "sector_level", "nos_text"]], how="cross")
print(f"{len(firm)} firm sectors x {len(nos)} NOSLegal sectors = {len(pairs)} pairs")
'''
SCORE3 = r'''
# Step 1 - semantic similarity for every pair (this code uses AI)
pairs["similarity"] = pairs["firm_text"].ai.similarity(pairs["nos_text"])
top = pairs.sort_values("similarity", ascending=False).groupby("firm_sector_code").head(TOP_K).copy()
display(top.sort_values(["firm_sector_code", "similarity"], ascending=[True, False])[["firm_sector_name", "sector_code", "sector_name", "similarity"]])
'''
JUDGE3 = r'''
# Step 2 - let the model judge each candidate (this code uses AI - review the output)
MATCH_SCHEMA = {"type": "json_schema", "json_schema": {"name": "sector_match", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["match_type", "confidence", "rationale"],
    "properties": {"match_type": {"type": "string", "enum": ["Exact", "Includes", "Overlaps", "Not related"]},
                   "confidence": {"type": "number"}, "rationale": {"type": "string"}}}}}
PROMPT = ("You align a law firm's internal sector pick-list with the open-source NOSLegal sector taxonomy.\n"
          "Firm sector: {firm_text}\nNOSLegal sector {sector_code}: {nos_text}\n"
          "Classify the relationship as Exact (same scope), Includes (the firm sector covers all of this NOSLegal sector), "
          "Overlaps (they share some activity) or Not related. Give a confidence between 0 and 1 and a one-sentence rationale. Return JSON.")
top["judgement"] = top.ai.generate_response(PROMPT, is_prompt_template=True, response_format=MATCH_SCHEMA)
parsed = top.judgement.map(json.loads)
for k in ("match_type", "confidence", "rationale"):
    top[k] = parsed.map(lambda j: j[k])
proposals = top[top.match_type != "Not related"].copy()
display(proposals[["firm_sector_name", "sector_code", "sector_name", "match_type", "confidence", "rationale"]])
'''
EVAL3_HELPERS = r'''
# Evaluation helpers (plain Python)
def roll_up(code, parents):
    while parents.get(code) not in (None, "sec"):
        code = parents[code]
    return code

def score(pred_pairs, gold_pairs):
    tp = len(pred_pairs & gold_pairs)
    return dict(proposed=len(pred_pairs), approved=len(gold_pairs), agreed=tp,
                precision=round(tp / max(len(pred_pairs), 1), 2), recall=round(tp / max(len(gold_pairs), 1), 2))
'''
EVAL3 = r'''
# Step 3 - compare with the approved crosswalk (exact code, and rolled up to top-level sectors)
parents = dict(zip(nos.sector_code, nos.parent_sector_code))
gold = approved[approved.status == "Approved"]
G = set(zip(gold.firm_sector_code, gold.noslegal_sector_code)); P = set(zip(proposals.firm_sector_code, proposals.sector_code))
G1 = {(f, roll_up(s, parents)) for f, s in G}; P1 = {(f, roll_up(s, parents)) for f, s in P}
display(pd.DataFrame([dict(level="exact NOSLegal code", **score(P, G)), dict(level="top-level sector", **score(P1, G1))]))
print("Approved but not proposed (top level):", sorted(G1 - P1))
print("Proposed but not approved (top level):", sorted(P1 - G1))
# Discussion: hotels sit in two firm sectors; Transport & Logistics is legacy; is 'Includes' vs 'Overlaps' a judgement call?
'''
SAVE3 = r'''
out = proposals.reset_index(drop=True)
out = pd.DataFrame({"mapping_id": [f"AI{i:03d}" for i in range(1, len(out) + 1)], "firm_sector_code": out.firm_sector_code,
                    "noslegal_sector_code": out.sector_code, "match_type": out.match_type, "is_primary": False,
                    "confidence": out.confidence.astype(float), "status": "Proposed", "rationale": out.rationale,
                    "proposed_by": "AI-assisted (Fabric AI functions)", "reviewed_by": None, "reviewed_on": None,
                    "similarity": out.similarity.astype(float)})
write_tables([(KNOWLEDGE_LAKEHOUSE, "sector_mappings_ai_proposed", out,
               {"is_primary": "bool", "confidence": "double", "reviewed_on": "date", "similarity": "double"})], ALLOW_OVERWRITE)
'''
MKT3 = r'''
# Step 4 - markets are not sectors: classify each matter market (this code uses AI)
markets["text"] = markets.market_name + ": " + markets.description
markets["market_kind_ai"] = markets["text"].ai.classify("Place", "Sector", "Client segment", "Theme")
markets["agrees"] = markets.market_kind_ai == markets.market_kind
display(markets[["market_code", "market_name", "market_kind", "market_kind_ai", "agrees"]])
'''

# ======================= 04 evaluate agents =======================
I4 = r'''
# 04 - Prove it: evaluate data agents with and without the ontology (Challenge 3)

Use the Fabric data agent SDK to run the question bank against several agent configurations and compare accuracy:

| Agent (create and publish these first) | Configuration |
|---|---|
| `agent_lakehouses` | Both Lakehouses added as plain data sources, no ontology, minimal instructions |
| `agent_ontology` | The shared ontology from Challenges 1 and 2 (and 4, if you extended it) added as a source (Preview runtime), no business rules in the agent instructions |
| `agent_ontology_rules` | The same ontology plus the business rules (R1-R10) in the agent instructions |

Both ontology agents use the same ontology, including the rules you added to it, so the difference between them is the rules written into the agent instructions.

Upload `evaluation/question_bank.csv` to `lh_knowledge/Files/workshop/input/evaluation/`. Each question is tagged with the challenge it belongs to and the business rule it tests. `CHALLENGES` in the next cell picks the questions: by default the Challenge 1 and 2 questions, which the shared ontology covers. If you finished only Challenge 1, keep only `"1 Terms of engagement"`: the agents cannot answer questions about entity types you have not bound. If you have extended the ontology in Challenge 4, add `"4 Sector alignment"` to score all 19 questions.

The questions need the know-how tables from notebook `02_extract_knowhow_ai_functions`: your promoted AI rows, or the reference extractions loaded with `USE_REFERENCE_EXTRACTIONS = True`. Your agents' answers are compared with expected answers computed from the reference extractions, so AI-extracted values that differ from them can cost marks.
'''
PIP4 = "%pip install -q -U fabric-data-agent-sdk"
P4 = r'''
QUESTION_FILE = "/lakehouse/default/Files/workshop/input/evaluation/question_bank.csv"
AGENTS = {"agent_lakehouses": "Lakehouses only", "agent_ontology": "Ontology", "agent_ontology_rules": "Ontology + business rules"}
CHALLENGES = ["1 Terms of engagement", "2 Matter intelligence"]   # finished only Challenge 1? keep "1 Terms of engagement"; did Challenge 4? add "4 Sector alignment"
WORKSPACE_NAME = None              # None = the notebook's workspace
DATA_AGENT_STAGE = "production"    # publish each agent first, or use "sandbox"
'''
RUN4 = r'''
import pandas as pd
from fabric.dataagent.evaluation import evaluate_data_agent, get_evaluation_summary, get_evaluation_details

qb = pd.read_csv(QUESTION_FILE)
qb = qb[qb.challenge.isin(CHALLENGES)].reset_index(drop=True)
df = qb[["question", "expected_answer"]]
CRITIC = """You are checking answers about a law firm's matters, fees, sectors and terms of engagement.
Query: {query}
Expected answer: {expected_answer}
Actual answer: {actual_answer}
The actual answer is correct if it names the same items (matters, clients, sectors, clauses) and the same amounts, allowing
rounding to the nearest pound or 0.1 percentage points, and allowing either codes or names (for example GB-SCT or Scotland).
Extra explanation is fine. Missing items, extra items or different amounts are not. Answer 'yes' if correct, otherwise 'no'."""
runs = {}
for agent in AGENTS:
    try:
        runs[agent] = evaluate_data_agent(df, agent, workspace_name=WORKSPACE_NAME, table_name=f"eval_{agent}",
                                          data_agent_stage=DATA_AGENT_STAGE, critic_prompt=CRITIC)
        print(f"{agent}: evaluation id {runs[agent]}")
    except Exception as e:
        print(f"{agent}: evaluation failed - {e}")
'''
SUM4 = r'''
summaries = []
for agent in runs:
    s = get_evaluation_summary(f"eval_{agent}")
    s.insert(0, "configuration", AGENTS[agent])
    summaries.append(s)
if summaries:
    display(pd.concat(summaries, ignore_index=True))
'''
DET4 = r'''
# Which questions failed, per configuration? Look for the business rule each failed question tests.
for agent, eid in runs.items():
    print(f"=== {AGENTS[agent]} ===")
    get_evaluation_details(eid, f"eval_{agent}", get_all_rows=False, verbose=True)
display(qb[["question_id", "challenge", "tests_business_rule"]])
'''

if __name__ == "__main__":
    nb([("markdown", I2), ("code", PIP2), ("code", IMPORTS2), ("code", P2), ("code", RUNTIME), ("code", SHARED2), ("code", HELPERS2),
        ("code", SPARK_WRITE), ("code", LOAD2), ("markdown", MD_A), ("code", EXTRACT_A), ("code", SCORE_A), ("markdown", MD_B),
        ("code", EXTRACT_B), ("code", SCORE_B), ("markdown", MD_C), ("code", EXTRACT_C), ("code", SCORE_C), ("markdown", MD_W),
        ("code", PROMOTE2)],
       f"{NB}/02_extract_knowhow_ai_functions.ipynb")
    nb([("markdown", I3), ("code", P3), ("code", RUNTIME), ("code", IMPORTS3), ("code", SPARK_WRITE), ("code", LOAD3), ("code", SCORE3),
        ("code", JUDGE3), ("code", EVAL3_HELPERS), ("code", EVAL3), ("code", SAVE3), ("code", MKT3)], f"{NB}/03_sector_mapping_ai.ipynb")
    nb([("markdown", I4), ("code", PIP4), ("code", P4), ("code", RUN4), ("code", SUM4), ("code", DET4)], f"{NB}/04_evaluate_agents.ipynb")
    print("notebooks written")
