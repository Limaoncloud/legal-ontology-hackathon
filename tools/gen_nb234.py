import os
from nb_common import nb, RUNTIME, SPARK_WRITE
import gen_nb01 as N1
NB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "notebooks")

# ======================= 02 extract know-how =======================
I2 = r'''
# 02 - Turn SharePoint know-how into data (Challenge 2, stretch for Challenge 3)

The use case, in a law firm data lead's words: *"rather than asking the knowledge team to find the terms of engagement for a client, extract exactly what we're after and add it as an attribute."*

This notebook reads the engagement letters (PDF) directly with **Fabric AI functions** (`ai.extract` with `column_type="path"`), normalises the values (money, governing law codes), checks that the quoted fee clause really appears in the letter, compares every field with the reviewed answer key and writes `lh_knowledge.engagement_terms_ai`.

* No Azure resources are needed: AI functions use Fabric's built-in AI endpoint and consume capacity (watch the progress bar cost estimate).
* Multimodal AI functions read PDF, images and text files. Word files must be converted to PDF first: the sample know-how is supplied as PDF.
* `Files/knowhow` can be an uploaded copy of `data/knowledge/documents` or a OneLake shortcut to the SharePoint know-how libraries.
* Treat AI output as **provisional** until a reviewer signs it off (business rule R10). Set `PROMOTE_TO_ONTOLOGY = True` only after review.
'''
P2 = r'''
# Parameters
KNOWLEDGE_LAKEHOUSE = "lh_knowledge"      # attach as default Lakehouse
FINANCE_LAKEHOUSE = "lh_finance"
KNOWHOW_DIR = "/lakehouse/default/Files/knowhow"
TOE_FOLDER = f"{KNOWHOW_DIR}/Terms of Engagement"
CLOSEOUT_FOLDER = f"{KNOWHOW_DIR}/Matter Close-out Notes"
RUN_CLOSEOUT_EXTRACTION = False   # stretch: clause positions and lessons from close-out notes
PROMOTE_TO_ONTOLOGY = False       # True replaces engagement_terms (and matter_applicable_terms) with the AI rows
ALLOW_OVERWRITE = True            # the *_ai output tables are rewritten on every run
'''
PIP2 = "%pip install -q pypdf"
IMPORTS2 = r'''
import glob, json, re
import pandas as pd
import synapse.ml.aifunc as aifunc          # adds the .ai accessor to pandas
from pypdf import PdfReader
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
    out = pd.DataFrame({
        "terms_id": [d.replace("KH-", "") for d in raw.document_id],
        "document_id": raw.document_id, "client_id": raw.client_id,
        "matter_id": [m if isinstance(m, str) and m else None for m in raw.matter_id],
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
    out.insert(4, "terms_scope", ["Matter-specific" if m else "Client framework" for m in out.matter_id])
    out["review_status"] = "Provisional"
    out["extraction_method"] = "Fabric AI functions (ai.extract)"
    return out
'''
LIST2 = r'''
# Find the engagement letters and join them to the SharePoint manifest (document metadata)
manifest = read_table(KNOWLEDGE_LAKEHOUSE, "knowhow_documents")
reference = read_table(KNOWLEDGE_LAKEHOUSE, "engagement_terms")      # reviewed answer key loaded by notebook 01
toe = pd.DataFrame({"file_path": sorted(glob.glob(f"{TOE_FOLDER}/*.pdf"))})
toe["file_name"] = toe.file_path.str.split("/").str[-1]
toe = toe.merge(manifest[["document_id", "file_name", "client_id", "matter_id"]], on="file_name", how="left")
if toe.document_id.isna().any():
    raise ValueError(f"Files not in the manifest: {list(toe[toe.document_id.isna()].file_name)}")
print(f"{len(toe)} engagement letters ready for extraction")
'''
EXTRACT2 = r'''
# Extract the terms of engagement straight from the PDFs (this code uses AI - always review the output)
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
extracted = toe["file_path"].ai.extract(*LABELS, column_type="path")
raw = pd.concat([toe.reset_index(drop=True), extracted.reset_index(drop=True)], axis=1)
ai_terms = normalise(raw, manifest)
ai_terms["quote_found_in_document"] = [bool(q) and norm_text(q) in norm_text(pdf_text(p)) for q, p in zip(ai_terms.fee_clause_quote, raw.file_path)]
display(ai_terms)
'''
COMPARE2 = r'''
# How good is the extraction? Field-level accuracy against the reviewed answer key
scores, joined = compare(ai_terms, reference)
display(scores)
print("Quotes found verbatim in the source letter:", int(ai_terms.quote_found_in_document.sum()), "of", len(ai_terms))
# Discussion: which fields are hardest? Look at '£180k', '£10m', 'English law' and 'Scots law' wording in the letters.
'''
WRITE2 = r'''
# Save the AI rows next to the answer key; optionally promote them to the ontology-bound table
TYPES2 = dict(N1_TYPES["engagement_terms"]); TYPES2["quote_found_in_document"] = "bool"
plan = [(KNOWLEDGE_LAKEHOUSE, "engagement_terms_ai", ai_terms, TYPES2)]
if PROMOTE_TO_ONTOLOGY:
    matters = read_table(FINANCE_LAKEHOUSE, "matters")
    promoted = ai_terms.drop(columns=["quote_found_in_document"])
    plan += [(KNOWLEDGE_LAKEHOUSE, "engagement_terms", promoted, N1_TYPES["engagement_terms"]),
             (KNOWLEDGE_LAKEHOUSE, "matter_applicable_terms", applicable_terms(matters, promoted), {})]
write_tables(plan, ALLOW_OVERWRITE)
'''
CLOSEOUT2 = r'''
# Stretch: clause positions and lessons learned from matter close-out notes (this code uses AI - review the output)
CLOSEOUT_SCHEMA = {"type": "json_schema", "json_schema": {"name": "closeout", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": ["clauses", "lessons"],
    "properties": {
        "clauses": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                    "required": ["clause_id", "agreed_position", "note"],
                    "properties": {"clause_id": {"type": "string", "description": "Precedent position id shown in brackets, e.g. PC-WAR-SC-F"},
                                   "agreed_position": {"type": "string", "enum": ["Standard", "Fallback", "Walk-away"]},
                                   "note": {"type": "string"}}}},
        "lessons": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["category", "text"],
                    "properties": {"category": {"type": "string", "enum": ["Scoping", "Staffing", "Fees", "Process", "Risk"]},
                                   "text": {"type": "string"}}}}}}}}
if RUN_CLOSEOUT_EXTRACTION:
    co = pd.DataFrame({"file_path": sorted(glob.glob(f"{CLOSEOUT_FOLDER}/*.pdf"))})
    co["file_name"] = co.file_path.str.split("/").str[-1]
    co = co.merge(manifest[["document_id", "file_name", "matter_id"]], on="file_name")
    co["json"] = co["file_path"].ai.generate_response(
        prompt="List the precedent clauses used (with the position agreed) and the lessons learned in this matter close-out note. Return JSON.",
        column_type="path", response_format=CLOSEOUT_SCHEMA)
    uses, lessons = [], []
    for r in co.itertuples():
        j = json.loads(r.json)
        uses += [dict(matter_id=r.matter_id, document_id=r.document_id, **c) for c in j["clauses"]]
        lessons += [dict(matter_id=r.matter_id, document_id=r.document_id, **l) for l in j["lessons"]]
    uses, lessons = pd.DataFrame(uses), pd.DataFrame(lessons)
    ref_uses = read_table(KNOWLEDGE_LAKEHOUSE, "clause_uses")
    gold = set(zip(ref_uses.matter_id, ref_uses.clause_id)); got = set(zip(uses.matter_id, uses.clause_id))
    print(f"Clause uses: precision {len(gold & got) / max(len(got), 1):.0%}, recall {len(gold & got) / max(len(gold), 1):.0%}")
    print(f"Lessons extracted: {len(lessons)} (answer key: {len(read_table(KNOWLEDGE_LAKEHOUSE, 'matter_lessons'))})")
    write_tables([(KNOWLEDGE_LAKEHOUSE, "clause_uses_ai", uses, {}), (KNOWLEDGE_LAKEHOUSE, "matter_lessons_ai", lessons, {})], ALLOW_OVERWRITE)
else:
    print("Skipped: set RUN_CLOSEOUT_EXTRACTION = True to try the stretch goal.")
'''
SHARED2 = "# Shared definitions from notebook 01 (types and the applicable-terms rule)\n" + \
    N1.LOADERS.replace("import pandas as pd\n", "import pandas as pd\nfrom datetime import date\n") + "\nN1_TYPES = TYPES\n"

# ======================= 03 sector mapping =======================
I3 = r'''
# 03 - One sector language: map the firm's sectors to NOSLegal with AI, then review (Challenge 1)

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
# 04 - Prove it: evaluate data agents with and without the ontology (Challenge 4)

Use the Fabric data agent SDK to run the question bank against several agent configurations and compare accuracy:

| Agent (create and publish these first) | Configuration |
|---|---|
| `agent_lakehouses` | Both Lakehouses added as plain data sources, no ontology, minimal instructions |
| `agent_ontology` | The ontology added as a source (Preview runtime), no business rules |
| `agent_ontology_rules` | The ontology plus the business rules (R1-R10) in the agent instructions and ontology rules |

Upload `evaluation/question_bank.csv` to `lh_knowledge/Files/workshop/input/evaluation/`. Each question is tagged with the challenge it belongs to and the business rule it tests.
'''
PIP4 = "%pip install -q -U fabric-data-agent-sdk"
P4 = r'''
QUESTION_FILE = "/lakehouse/default/Files/workshop/input/evaluation/question_bank.csv"
AGENTS = {"agent_lakehouses": "Lakehouses only", "agent_ontology": "Ontology", "agent_ontology_rules": "Ontology + business rules"}
CHALLENGES = ["1 Sector alignment", "2 Terms of engagement", "3 Matter intelligence"]   # keep only the slices you built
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
    nb([("markdown", I2), ("code", P2), ("code", PIP2), ("code", RUNTIME), ("code", IMPORTS2), ("code", SHARED2), ("code", HELPERS2),
        ("code", SPARK_WRITE), ("code", LIST2), ("code", EXTRACT2), ("code", COMPARE2), ("code", WRITE2), ("code", CLOSEOUT2)],
       f"{NB}/02_extract_knowhow_ai_functions.ipynb")
    nb([("markdown", I3), ("code", P3), ("code", RUNTIME), ("code", IMPORTS3), ("code", SPARK_WRITE), ("code", LOAD3), ("code", SCORE3),
        ("code", JUDGE3), ("code", EVAL3_HELPERS), ("code", EVAL3), ("code", SAVE3), ("code", MKT3)], f"{NB}/03_sector_mapping_ai.ipynb")
    nb([("markdown", I4), ("code", PIP4), ("code", P4), ("code", RUN4), ("code", SUM4), ("code", DET4)], f"{NB}/04_evaluate_agents.ipynb")
    print("notebooks written")
