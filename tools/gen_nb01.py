import os
from nb_common import nb, RUNTIME, SPARK_WRITE
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "notebooks", "01_load_lakehouses.ipynb")

INTRO = r'''
# 01 - Load the knowledge and finance Lakehouses

This notebook builds the two data "silos" that the ontology joins:

| Lakehouse | Owner in the story | Tables |
|---|---|---|
| `lh_knowledge` | Knowledge team | NOSLegal sectors, work types and places (from the open-source taxonomy files), the firm-to-NOSLegal sector crosswalk, market maps, the SharePoint know-how manifest, and the know-how extractions (terms of engagement, precedent clauses, clause uses, lessons) |
| `lh_finance` | Data / finance team | Clients, matters, matter sectors, fee earners, time entries, bills, financial periods (FY = 1 May to 30 April), the matter x period financial fact, firm sectors and matter markets |

**Before you run:** create both Lakehouses with *Lakehouse schemas* enabled, attach `lh_knowledge` as the default Lakehouse, and upload the inputs:

| From the repo | To `lh_knowledge` |
|---|---|
| `data/noslegal-taxonomy/v4/*.csv` (at least sectors core, work types, places core, legal system subdivisions) | `Files/workshop/input/taxonomy/` |
| `data/finance/*.csv` | `Files/workshop/input/finance/` |
| `data/knowledge/*.csv` and `data/knowledge/reference_extractions/*.csv` | `Files/workshop/input/knowledge/` (keep the `reference_extractions` subfolder) |
| `data/knowledge/documents/` (or a SharePoint shortcut to the know-how libraries) | `Files/knowhow/` |

All client, matter and financial data is fictional. The NOSLegal taxonomy is open source (Apache 2.0, https://github.com/noslegal/taxonomy).
'''

PARAMS = r'''
# Parameters
KNOWLEDGE_LAKEHOUSE = "lh_knowledge"      # attach as default Lakehouse
FINANCE_LAKEHOUSE = "lh_finance"
INPUT_ROOT = "/lakehouse/default/Files/workshop/input"
TAXONOMY_DIR = f"{INPUT_ROOT}/taxonomy"
FINANCE_DIR = f"{INPUT_ROOT}/finance"
KNOWLEDGE_DIR = f"{INPUT_ROOT}/knowledge"
TAXONOMY_VERSION = "4.02"
USE_REFERENCE_EXTRACTIONS = True   # load reviewed answer-key extractions so every challenge starts from the same baseline
ALLOW_OVERWRITE = False            # set True to replace tables from an earlier run
'''

PARSERS = r'''
# NOSLegal parsers: read the open-source CSVs as published, record provenance and log data-quality fixes
import csv, glob, hashlib, io, os, re
from datetime import date

DQ_LOG = []

def _norm(h):
    return re.sub(r"\s+", " ", h or "").strip().lower()

def _read_csv(path):
    raw = open(path, "rb").read()
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
    header = [_norm(h) for h in rows[0]]
    body = [r for r in rows[1:] if any(c.strip() for c in r)]
    return header, body, hashlib.sha256(raw).hexdigest()

def _col(header, *names):
    for n in names:
        if n in header:
            return header.index(n)
    raise KeyError(f"None of {names} found in columns {header}")

def find_file(folder, pattern):
    hits = sorted(glob.glob(os.path.join(folder, pattern)))
    if len(hits) != 1:
        raise FileNotFoundError(f"Expected one file matching '{pattern}' in {folder}; found {hits}")
    return hits[0]

def _levels(rows, code_key, parent_key, level_key):
    by = {r[code_key]: r for r in rows}
    for r in rows:
        lvl, p, seen = 0, r[parent_key], {r[code_key]}
        while p:
            if p in seen:
                raise ValueError(f"Taxonomy cycle at {p}")
            seen.add(p)
            lvl += 1
            p = by[p][parent_key]
        r[level_key] = lvl

def parse_sectors(path):
    header, body, sha = _read_csv(path)
    ic, iname, ipar = _col(header, "code"), _col(header, "noslegal name", "name"), _col(header, "parent")
    isyn, inotes = _col(header, "synonym", "synonyms"), _col(header, "noslegal short notes", "notes")
    inace, inname = _col(header, "nace section / division"), _col(header, "nace name")
    named = len([h for h in header if h])
    out = []
    for r in body:
        r = r + [""] * (len(header) - len(r))
        code = r[ic].strip()
        if not code:
            continue
        nace, nname = r[inace].strip(), r[inname].strip()
        if any(x.strip() for x in r[named:]):
            tail = [x.strip() for x in r[inace:] if x.strip()]
            nace, nname = ", ".join(tail[:-1]), tail[-1]
            DQ_LOG.append(f"sectors {code}: unquoted comma in the NACE columns; realigned to '{nace}' / '{nname}'")
        out.append(dict(sector_code=code, sector_name=r[iname].strip(), parent_sector_code=r[ipar].strip() or None,
                        synonyms=r[isyn].strip() or None, notes=r[inotes].strip() or None, nace_code=nace or None,
                        nace_name=nname or None, taxonomy_version=TAXONOMY_VERSION, source_file=os.path.basename(path),
                        source_sha256=sha, dq_note=None))
    codes = {x["sector_code"] for x in out}
    for x in out:
        p = x["parent_sector_code"]
        if p and p not in codes:
            fixed = re.sub(r"^sect-", "sec-", p)
            if fixed not in codes:
                raise ValueError(f"sector {x['sector_code']}: unknown parent {p}")
            DQ_LOG.append(f"sectors {x['sector_code']}: parent '{p}' corrected to '{fixed}'")
            x["parent_sector_code"], x["dq_note"] = fixed, f"Parent corrected from {p}"
    _levels(out, "sector_code", "parent_sector_code", "sector_level")
    return out

def parse_work_types(path):
    header, body, sha = _read_csv(path)
    ic, iname, ipar = _col(header, "code"), _col(header, "name"), _col(header, "parent")
    idef, isyn, itop = _col(header, "definition and exclusions", "definition"), _col(header, "synonyms"), _col(header, "topics")
    out = []
    for r in body:
        r = r + [""] * (len(header) - len(r))
        code = r[ic].strip()
        if not code:
            continue
        out.append(dict(work_type_code=code, work_type_name=r[iname].strip(), parent_work_type_code=r[ipar].strip() or None,
                        definition=r[idef].strip() or None, synonyms=r[isyn].strip() or None, topics=r[itop].strip() or None,
                        taxonomy_version=TAXONOMY_VERSION, source_file=os.path.basename(path), source_sha256=sha))
    codes = {x["work_type_code"] for x in out}
    bad = [x["work_type_code"] for x in out if x["parent_work_type_code"] and x["parent_work_type_code"] not in codes]
    if bad:
        raise ValueError(f"Work types with unknown parents: {bad}")
    _levels(out, "work_type_code", "parent_work_type_code", "work_type_level")
    return out

SUPER_REGIONS = {"EMEA": "Europe, Middle East and Africa", "APAC": "Asia-Pacific", "AMER": "Americas"}

def parse_places(core_path, subdivisions_path):
    header, body, sha = _read_csv(core_path)
    ic, iname = _col(header, "code"), _col(header, "noslegal succinct english name", "name")
    ireg, isub = _col(header, "un region"), _col(header, "un sub-region")
    ia3, isr = _col(header, "alt code 3"), _col(header, "alt region 1")
    out, seen_sr = [], set()
    for r in body:
        r = r + [""] * (len(header) - len(r))
        code = r[ic].strip()
        if not code:
            continue
        sr = r[isr].strip().split("_")[0] or None
        if sr:
            seen_sr.add(sr)
        out.append(dict(place_code=code, place_name=r[iname].strip(), place_type="country", parent_place_code=sr, super_region=sr,
                        un_region=r[ireg].strip() or None, un_sub_region=r[isub].strip() or None, iso_alpha3=r[ia3].strip() or None,
                        legal_system_type=None, taxonomy_version=TAXONOMY_VERSION, source_file=os.path.basename(core_path)))
    for sr in sorted(seen_sr):
        out.append(dict(place_code=sr, place_name=SUPER_REGIONS.get(sr, sr), place_type="super_region", parent_place_code=None,
                        super_region=sr, un_region=None, un_sub_region=None, iso_alpha3=None, legal_system_type=None,
                        taxonomy_version=TAXONOMY_VERSION, source_file=os.path.basename(core_path)))
    country = {x["place_code"]: x for x in out}
    h2, b2, _ = _read_csv(subdivisions_path)
    jc = _col(h2, "legal system code")
    jsc = _col(h2, "legal system subivision code", "legal system subdivision code")
    jsn = _col(h2, "leagl system subdivision name", "legal system subdivision name")
    jt = _col(h2, "legal type")
    jh = [i for i, h in enumerate(h2) if h.startswith("hybrid legal type")]
    for r in b2:
        r = r + [""] * (len(h2) - len(r))
        parent, code = r[jc].strip(), r[jsc].strip()
        if not code:
            continue
        kinds = [r[jt].strip()] + [r[i].strip() for i in jh if r[i].strip()]
        c = country.get(parent, {})
        out.append(dict(place_code=code, place_name=r[jsn].strip(), place_type="jurisdiction", parent_place_code=parent,
                        super_region=c.get("super_region"), un_region=c.get("un_region"), un_sub_region=c.get("un_sub_region"),
                        iso_alpha3=None, legal_system_type=" / ".join(k for k in kinds if k) or None,
                        taxonomy_version=TAXONOMY_VERSION, source_file=os.path.basename(subdivisions_path)))
    codes = [x["place_code"] for x in out]
    dupes = sorted({c for c in codes if codes.count(c) > 1})
    if dupes:
        raise ValueError(f"Duplicate place codes: {dupes}")
    return out
'''

LOADERS = r'''
# Typed CSV loading for the finance and knowledge inputs
import pandas as pd

TYPES = {
 "clients": {"client_since": "date"},
 "matters": {"opened_on": "date", "closed_on": "date", "fee_estimate_gbp": "double"},
 "matter_sectors": {"is_primary": "bool"},
 "fee_earners": {"standard_rate_gbp": "double", "cost_rate_gbp": "double"},
 "time_entries": {"work_date": "date", "hours": "double", "standard_rate_gbp": "double", "time_value_gbp": "double",
                  "cost_gbp": "double", "billed_on": "date", "written_off_on": "date"},
 "bills": {"bill_date": "date", "fees_billed_gbp": "double", "time_value_billed_gbp": "double", "write_down_gbp": "double",
           "disbursements_gbp": "double", "vat_gbp": "double", "total_gbp": "double", "due_date": "date", "paid_date": "date"},
 "financial_periods": {"fiscal_year_start": "date", "period_number": "long", "start_date": "date", "end_date": "date", "is_closed": "bool"},
 "matter_financials": {"hours_recorded": "double", "time_value_recorded_gbp": "double", "cost_of_time_gbp": "double",
                       "fees_billed_gbp": "double", "write_down_gbp": "double", "write_off_gbp": "double",
                       "wip_closing_gbp": "double", "bills_issued": "long"},
 "firm_sectors": {"valid_from": "date", "valid_to": "date"},
 "firm_markets": {},
 "sector_mappings": {"is_primary": "bool", "confidence": "double", "reviewed_on": "date"},
 "market_place_map": {}, "market_sector_map": {},
 "knowhow_documents": {"last_reviewed_on": "date", "pages": "long"},
 "engagement_terms": {"effective_from": "date", "discount_pct": "double", "fee_cap_gbp": "double", "fixed_fee_gbp": "double",
                      "blended_rate_gbp": "double", "payment_terms_days": "long", "liability_cap_gbp": "double"},
 "precedent_clauses": {"last_reviewed_on": "date"},
 "clause_uses": {}, "matter_lessons": {}, "matter_applicable_terms": {},
 "noslegal_sectors": {"sector_level": "long"}, "noslegal_work_types": {"work_type_level": "long"}, "noslegal_places": {},
}

def _conv(v, t):
    if v == "":
        return None
    if t == "date":
        return date.fromisoformat(v[:10])
    if t == "double":
        return float(v)
    if t == "long":
        return int(float(v))
    if t == "bool":
        return v.strip().lower() in ("true", "1", "yes")
    return v

def load_csv(path, table):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    types = TYPES[table]
    return pd.DataFrame({c: pd.Series([_conv(v.strip(), types.get(c, "string")) for v in raw[c]], dtype=object) for c in raw.columns})

FINANCE_TABLES = ["clients", "matters", "matter_sectors", "fee_earners", "time_entries", "bills", "financial_periods",
                  "matter_financials", "firm_sectors", "firm_markets"]
KNOWLEDGE_TABLES = ["sector_mappings", "market_place_map", "market_sector_map", "knowhow_documents"]
REFERENCE_TABLES = ["engagement_terms", "precedent_clauses", "clause_uses", "matter_lessons"]

def applicable_terms(matters, terms):
    """Business rule R8: matter-specific terms win; otherwise the client's framework terms in force at opening."""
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
        in_force = cands[cands.effective_from <= m.opened_on]
        pick = (in_force if not in_force.empty else cands).iloc[-1 if not in_force.empty else 0]
        rows.append((m.matter_id, pick.terms_id, "Client framework"))
    return pd.DataFrame(rows, columns=["matter_id", "terms_id", "terms_scope"], dtype=object)
'''

BUILD = r'''
# Build every table in memory (no writes yet)
sectors = pd.DataFrame(parse_sectors(find_file(TAXONOMY_DIR, "*5.0_sectors_core*.csv")), dtype=object)
work_types = pd.DataFrame(parse_work_types(find_file(TAXONOMY_DIR, "*1.0_work_types.csv")), dtype=object)
places = pd.DataFrame(parse_places(find_file(TAXONOMY_DIR, "*6.0_places_core.csv"),
                                   find_file(TAXONOMY_DIR, "*6.5_xp_legal_system_subdivisions.csv")), dtype=object)
fin = {t: load_csv(f"{FINANCE_DIR}/{t}.csv", t) for t in FINANCE_TABLES}
kno = {t: load_csv(f"{KNOWLEDGE_DIR}/{t}.csv", t) for t in KNOWLEDGE_TABLES}
if USE_REFERENCE_EXTRACTIONS:
    kno.update({t: load_csv(f"{KNOWLEDGE_DIR}/reference_extractions/{t}.csv", t) for t in REFERENCE_TABLES})
    kno["matter_applicable_terms"] = applicable_terms(fin["matters"], kno["engagement_terms"])
print(f"NOSLegal: {len(sectors)} sectors, {len(work_types)} work types, {len(places)} places")
for k, v in {**fin, **kno}.items():
    print(f"{k}: {len(v)} rows")
print("\nData-quality fixes applied to the open-source files:")
for line in DQ_LOG:
    print(" -", line)
'''

VALIDATE = r'''
# Validate keys and references across the two silos before writing anything
def require_unique(df, key, name):
    d = df[df.duplicated(key, keep=False)]
    if len(d):
        raise ValueError(f"{name}: duplicate {key}: {sorted(d[key].unique())[:10]}")

def require_ref(child, col, parent, pcol, name):
    vals = set(v for v in child[col] if v is not None)
    missing = sorted(vals - set(parent[pcol]))
    if missing:
        raise ValueError(f"{name}: {col} values not found in {pcol}: {missing[:10]}")

require_unique(sectors, "sector_code", "noslegal_sectors")
require_unique(work_types, "work_type_code", "noslegal_work_types")
require_unique(places, "place_code", "noslegal_places")
keys = {"clients": "client_id", "matters": "matter_id", "fee_earners": "fee_earner_id", "time_entries": "time_entry_id",
        "bills": "bill_id", "financial_periods": "period_id", "matter_financials": "matter_period_id",
        "firm_sectors": "firm_sector_code", "firm_markets": "market_code"}
for t, k in keys.items():
    require_unique(fin[t], k, t)
require_unique(kno["sector_mappings"], "mapping_id", "sector_mappings")
require_unique(kno["knowhow_documents"], "document_id", "knowhow_documents")
checks = [
 (fin["clients"], "primary_sector_code", sectors, "sector_code", "clients"),
 (fin["clients"], "domicile_place_code", places, "place_code", "clients"),
 (fin["clients"], "crm_firm_sector_code", fin["firm_sectors"], "firm_sector_code", "clients"),
 (fin["matters"], "client_id", fin["clients"], "client_id", "matters"),
 (fin["matters"], "work_type_code", work_types, "work_type_code", "matters"),
 (fin["matters"], "governing_law_code", places, "place_code", "matters"),
 (fin["matters"], "firm_sector_code", fin["firm_sectors"], "firm_sector_code", "matters"),
 (fin["matters"], "market_code", fin["firm_markets"], "market_code", "matters"),
 (fin["matter_sectors"], "sector_code", sectors, "sector_code", "matter_sectors"),
 (fin["matter_sectors"], "matter_id", fin["matters"], "matter_id", "matter_sectors"),
 (fin["time_entries"], "matter_id", fin["matters"], "matter_id", "time_entries"),
 (fin["time_entries"], "fee_earner_id", fin["fee_earners"], "fee_earner_id", "time_entries"),
 (fin["time_entries"], "period_id", fin["financial_periods"], "period_id", "time_entries"),
 (fin["bills"], "matter_id", fin["matters"], "matter_id", "bills"),
 (fin["matter_financials"], "matter_id", fin["matters"], "matter_id", "matter_financials"),
 (fin["matter_financials"], "period_id", fin["financial_periods"], "period_id", "matter_financials"),
 (kno["sector_mappings"], "firm_sector_code", fin["firm_sectors"], "firm_sector_code", "sector_mappings"),
 (kno["sector_mappings"], "noslegal_sector_code", sectors, "sector_code", "sector_mappings"),
 (kno["market_place_map"], "place_code", places, "place_code", "market_place_map"),
 (kno["market_sector_map"], "sector_code", sectors, "sector_code", "market_sector_map"),
 (kno["knowhow_documents"], "client_id", fin["clients"], "client_id", "knowhow_documents"),
 (kno["knowhow_documents"], "matter_id", fin["matters"], "matter_id", "knowhow_documents"),
 (kno["knowhow_documents"], "sector_code", sectors, "sector_code", "knowhow_documents"),
]
if USE_REFERENCE_EXTRACTIONS:
    checks += [
     (kno["engagement_terms"], "document_id", kno["knowhow_documents"], "document_id", "engagement_terms"),
     (kno["engagement_terms"], "governing_law_code", places, "place_code", "engagement_terms"),
     (kno["clause_uses"], "clause_id", kno["precedent_clauses"], "clause_id", "clause_uses"),
     (kno["clause_uses"], "matter_id", fin["matters"], "matter_id", "clause_uses"),
     (kno["matter_lessons"], "matter_id", fin["matters"], "matter_id", "matter_lessons"),
    ]
for c in checks:
    require_ref(*c)
prim = fin["matter_sectors"].groupby("matter_id").is_primary.sum()
if (prim != 1).any():
    raise ValueError(f"Every matter needs exactly one primary sector: {list(prim[prim != 1].index)}")
print(f"Validation passed: {len(checks)} reference checks across lh_knowledge and lh_finance.")
'''

WRITE = r'''
# Write all tables (refuses to overwrite unless ALLOW_OVERWRITE = True)
plan = [(KNOWLEDGE_LAKEHOUSE, "noslegal_sectors", sectors, TYPES["noslegal_sectors"]),
        (KNOWLEDGE_LAKEHOUSE, "noslegal_work_types", work_types, TYPES["noslegal_work_types"]),
        (KNOWLEDGE_LAKEHOUSE, "noslegal_places", places, TYPES["noslegal_places"])]
plan += [(FINANCE_LAKEHOUSE, t, df, TYPES[t]) for t, df in fin.items()]
plan += [(KNOWLEDGE_LAKEHOUSE, t, df, TYPES[t]) for t, df in kno.items()]
write_tables(plan, ALLOW_OVERWRITE)
print("Done. Check both Lakehouse SQL analytics endpoints show the tables before you build the ontology.")
'''

if __name__ == "__main__":
    nb([("markdown", INTRO), ("code", PARAMS), ("code", RUNTIME), ("code", PARSERS), ("code", LOADERS), ("code", BUILD),
        ("code", VALIDATE), ("code", SPARK_WRITE), ("code", WRITE)], OUT)
    print("written", OUT)
