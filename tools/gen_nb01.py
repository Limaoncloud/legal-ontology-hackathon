import os
from nb_common import nb, RUNTIME, SPARK_WRITE
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "notebooks", "01_load_lakehouses.ipynb")

INTRO = r'''
# 01 - Load the knowledge and finance Lakehouses

This notebook builds the two data "silos" that the ontology joins:

| Lakehouse | Owner in the story | Tables |
|---|---|---|
| `lh_knowledge` | Knowledge team | NOSLegal sectors, work types and places (from the open-source taxonomy files), the firm-to-NOSLegal sector crosswalk, market maps and the SharePoint know-how manifest, tagged with NOSLegal codes |
| `lh_finance` | Data / finance team | Clients, matters, matter sectors, fee earners, time entries, bills, financial periods (FY = 1 May to 30 April), the matter x period financial fact, firm sectors and matter markets |

The manifest, `knowhow_documents.csv`, holds what each SharePoint document states: its client and matter, and the names of its sector, work type and jurisdiction. The *Tag the know-how documents* cell turns those names into NOSLegal codes and gives each document the NOSLegal information type of its library, so documents join to the same sectors, work types and places as clients and matters.

The know-how itself (terms of engagement, precedent clauses, clause uses and lessons) is not loaded here. You extract it from the PDFs with notebook `02_extract_knowhow_ai_functions`.

**Before you run:** create both Lakehouses with *Lakehouse schemas* enabled, attach `lh_knowledge` as the default Lakehouse, and upload the inputs:

| From the repo | To `lh_knowledge` |
|---|---|
| `data/noslegal-taxonomy/v4/*.csv` (at least sectors core, work types, places core, legal system subdivisions) | `Files/workshop/input/taxonomy/` |
| `data/finance/*.csv` | `Files/workshop/input/finance/` |
| `data/knowledge/*.csv` | `Files/workshop/input/knowledge/` |
| `data/knowledge/documents/` (or a SharePoint shortcut to the know-how libraries) | `Files/knowhow/` |
| `evaluation/question_bank.csv` and the `evaluation/reference_extractions` folder (used by notebooks 02 and 04, not by this one) | `Files/workshop/input/evaluation/` |

**Checkpoint 0:** both SQL analytics endpoints list their tables (7 in `lh_knowledge`, 10 in `lh_finance`) and `lh_knowledge.knowhow_documents` has 74 rows.

All client, matter and financial data is fictional. The NOSLegal taxonomy is open source (Apache 2.0, https://github.com/noslegal/taxonomy).
'''

PARAMS = r'''
# Parameters
# Sets the two destination Lakehouses and input folders under the default knowledge Lakehouse.
# TAXONOMY_VERSION labels parsed records; it does not download or select a taxonomy release.
# ALLOW_OVERWRITE protects existing target tables by default; enable it only to replace their contents.
# Run this cell first so later cells use the same paths and loading options.
KNOWLEDGE_LAKEHOUSE = "lh_knowledge"      # attach as default Lakehouse
FINANCE_LAKEHOUSE = "lh_finance"
INPUT_ROOT = "/lakehouse/default/Files/workshop/input"
TAXONOMY_DIR = f"{INPUT_ROOT}/taxonomy"
FINANCE_DIR = f"{INPUT_ROOT}/finance"
KNOWLEDGE_DIR = f"{INPUT_ROOT}/knowledge"
TAXONOMY_VERSION = "4.02"
ALLOW_OVERWRITE = False            # set True to replace tables from an earlier run
'''

PARSERS = r'''
# NOSLegal parsers: read the open-source CSVs as published, record provenance and log data-quality fixes
# Converts taxonomy CSVs into structured records, not legal-document or clause extractions.
# Shared helpers normalize headers, locate inputs, read CSVs and calculate hierarchy levels.
# Sectors: capture industry classifications and NACE mappings; repair known CSV and parent-code issues.
# Work types: capture legal-work categories, definitions and topics; validate parent relationships.
# Places: combine countries and legal subdivisions into a super-region > country > jurisdiction hierarchy.
# Records retain version and source filename; sectors and work types also retain a SHA-256 fingerprint.
# This cell only defines parsers. Later cells call them, print DQ_LOG, validate and write Lakehouse tables.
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
# Defines loaders and table groups; the next cell calls them to read the input files.
# TYPES declares date, numeric and boolean columns; all other columns remain strings.
# load_csv reads text first, trims values and converts empty fields to None before applying types.
# Boolean conversion treats true/1/yes as True and all other non-empty values as False.
# TYPES also covers the know-how extraction tables, which notebook 02 writes. No Lakehouse writes occur here.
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
'''

BUILD = r'''
# Build every table in memory (no writes yet)
# Finds the required taxonomy CSVs and runs the parsers to create three pandas DataFrames.
# Loads finance inputs into fin and knowledge inputs into kno, keyed by their destination table names.
# Prints row counts and the accumulated taxonomy data-quality fixes for inspection.
# All results stay in memory for the tagging and validation cells; no Lakehouse tables are changed.
import pandas as pd  # Ensure pandas is available as pd

sectors = pd.DataFrame(parse_sectors(find_file(TAXONOMY_DIR, "*5.0_sectors_core*.csv")), dtype=object)
work_types = pd.DataFrame(parse_work_types(find_file(TAXONOMY_DIR, "*1.0_work_types.csv")), dtype=object)
places = pd.DataFrame(parse_places(find_file(TAXONOMY_DIR, "*6.0_places_core.csv"),
                                   find_file(TAXONOMY_DIR, "*6.5_xp_legal_system_subdivisions.csv")), dtype=object)
fin = {t: load_csv(f"{FINANCE_DIR}/{t}.csv", t) for t in FINANCE_TABLES}
kno = {t: load_csv(f"{KNOWLEDGE_DIR}/{t}.csv", t) for t in KNOWLEDGE_TABLES}
print(f"NOSLegal: {len(sectors)} sectors, {len(work_types)} work types, {len(places)} places")
for k, v in {**fin, **kno}.items():
    print(f"{k}: {len(v)} rows")
print("\nData-quality fixes applied to the open-source files:")
for line in DQ_LOG:
    print(" -", line)
'''

TAG = r'''
# Tag the know-how documents with NOSLegal codes (no writes yet)
# knowhow_documents.csv holds what each SharePoint document states, as library columns would: its client and matter,
# and the names of its sector, work type and jurisdiction. This cell adds the NOSLegal codes the ontology joins on.
# Names are matched to the NOSLegal tables built above, ignoring case. A name used at two levels (v4.02 has
# 'Education' as a sector and as its only sub-sector) takes the more specific code.
# A blank name (the document states none, or applies to all) leaves the code blank.
# The information type (NOSLegal facet 8, Information types) is set once per library in INFO_TYPE_BY_LIBRARY.
# Stops with the names it cannot match. The table keeps the codes in the same columns as before; names stay in the CSV.
import pandas as pd  # Ensure pandas is available as pd
INFO_TYPE_BY_LIBRARY = {
    "Terms of Engagement": "inf-5",     # Administrative material: NOSLegal lists engagement letters as an example
    "Precedent Clauses": "inf-1",       # Legal document: wording intended to have legal effect, templates included
    "Practice Notes": "inf-2",          # Legal analysis: material describing or applying the law
    "Matter Close-out Notes": "inf-4",  # Process material: a record of how the legal work was done
}
KNOWHOW_DOCUMENT_COLUMNS = ["document_id", "title", "document_type", "info_type_code", "library", "file_name", "sharepoint_url",
                            "client_id", "matter_id", "sector_code", "work_type_code", "jurisdiction_code", "owner_team",
                            "last_reviewed_on", "status", "pages", "sha256"]

def name_index(df, code_col, name_col, level_col=None):
    """NOSLegal name in lower case -> [(level, code)]."""
    idx = {}
    for _, r in df.iterrows():
        idx.setdefault(r[name_col].strip().casefold(), []).append((r[level_col] if level_col else 0, r[code_col]))
    return idx

def names_to_codes(names, idx, kind):
    codes, unknown, ambiguous = [], set(), set()
    for n in names:
        hits = idx.get(n.strip().casefold()) if n is not None else None
        if n is not None and not hits:
            unknown.add(n)
        if not hits:
            codes.append(None)
            continue
        top = max(level for level, _ in hits)
        found = sorted({code for level, code in hits if level == top})
        if len(found) > 1:
            ambiguous.add(f"{n} ({', '.join(found)})")
        codes.append(found[0])
    if unknown or ambiguous:
        raise ValueError(f"knowhow_documents: {kind} names not found in NOSLegal {TAXONOMY_VERSION}: {sorted(unknown)}"
                         + (f"; names matching more than one code: {sorted(ambiguous)}" if ambiguous else ""))
    return pd.Series(codes, index=names.index, dtype=object)     # keep None (not NaN) for blanks

docs = kno["knowhow_documents"]
unknown_libraries = sorted(set(docs.library) - set(INFO_TYPE_BY_LIBRARY))
if unknown_libraries:
    raise ValueError(f"knowhow_documents: no NOSLegal information type set for libraries {unknown_libraries}")
docs["info_type_code"] = docs.library.map(INFO_TYPE_BY_LIBRARY).astype(object)
docs["sector_code"] = names_to_codes(docs.sector_name, name_index(sectors, "sector_code", "sector_name", "sector_level"), "sector")
docs["work_type_code"] = names_to_codes(docs.work_type_name,
                                        name_index(work_types, "work_type_code", "work_type_name", "work_type_level"), "work type")
docs["jurisdiction_code"] = names_to_codes(docs.jurisdiction_name, name_index(places, "place_code", "place_name"), "jurisdiction")

print(f"Tagged {len(docs)} know-how documents with NOSLegal codes:")
print(" - information type:", ", ".join(f"{c} {n}" for c, n in docs.info_type_code.value_counts().sort_index().items()))
for kind, name_col, code_col in [("sector", "sector_name", "sector_code"), ("work type", "work_type_name", "work_type_code"),
                                 ("jurisdiction", "jurisdiction_name", "jurisdiction_code")]:
    tagged = docs[docs[code_col].notna()]
    pairs = tagged.groupby([name_col, code_col]).size()
    print(f" - {kind}, {len(tagged)} of {len(docs)} documents:", "; ".join(f"{name} = {code} ({n})" for (name, code), n in pairs.items()))
kno["knowhow_documents"] = docs[KNOWHOW_DOCUMENT_COLUMNS]
'''

VALIDATE = r'''
# Validate keys and references across the two silos before writing anything
# Checks the in-memory knowledge and finance data before the later Lakehouse write step.
# require_unique rejects duplicate IDs/codes in the taxonomy and selected finance/knowledge tables.
# require_ref checks that each non-None reference exists in its target table, including cross-silo links.
# These links connect clients, matters, time, bills and documents to each other and to taxonomy codes.
# For each matter represented in matter_sectors, checks that exactly one sector is marked primary.
# The first failed check raises ValueError; duplicate/reference errors show up to 10 offending values.
# On success, prints the reference-check count. This cell does not write or modify Lakehouse tables.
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
for c in checks:
    require_ref(*c)
prim = fin["matter_sectors"].groupby("matter_id").is_primary.sum()
if (prim != 1).any():
    raise ValueError(f"Every matter needs exactly one primary sector: {list(prim[prim != 1].index)}")
print(f"Validation passed: {len(checks)} reference checks across lh_knowledge and lh_finance.")
'''

WRITE = r'''
# Write all tables (refuses to overwrite unless ALLOW_OVERWRITE = True)
# Builds the write plan: taxonomy and knowledge frames go to knowledge; finance frames go to finance.
# The know-how extraction tables are not written here: notebook 02 creates them from the PDFs.
# Calls write_tables to perform the target-existence precheck, typed Delta writes and row-count checks.
# This is the cell that persists data; run the preceding validation cell successfully before running it.
# After completion, confirm tables appear in both SQL analytics endpoints before building the ontology.
plan = [(KNOWLEDGE_LAKEHOUSE, "noslegal_sectors", sectors, TYPES["noslegal_sectors"]),
        (KNOWLEDGE_LAKEHOUSE, "noslegal_work_types", work_types, TYPES["noslegal_work_types"]),
        (KNOWLEDGE_LAKEHOUSE, "noslegal_places", places, TYPES["noslegal_places"])]
plan += [(FINANCE_LAKEHOUSE, t, df, TYPES[t]) for t, df in fin.items()]
plan += [(KNOWLEDGE_LAKEHOUSE, t, df, TYPES[t]) for t, df in kno.items()]
write_tables(plan, ALLOW_OVERWRITE)
print("Done. Check both Lakehouse SQL analytics endpoints show the tables before you build the ontology.")
print(f"Checkpoint 0: lh_knowledge.knowhow_documents has {len(kno['knowhow_documents'])} rows (expected 74).")
'''

RUNTIME_NOTES = """# Requires the configured knowledge Lakehouse to be attached as the notebook's default.
# Gets the current workspace and knowledge Lakehouse IDs, then looks up the finance Lakehouse there.
# table_path builds absolute OneLake paths to dbo tables in either Lakehouse without switching defaults.
# read_table is a helper for reading a Delta table into pandas; no table is read until it is called.
# Prints the resolved IDs for confirmation; this cell does not write any data."""

SPARK_WRITE_NOTES = """# Defines conversion and write helpers only; the next cell calls write_tables to persist data.
# to_spark uses TYPES to build a nullable Spark schema, avoiding inference problems for empty/null columns.
# _clean converts None/NaN to null and normalizes numeric and boolean values for that schema.
# write_tables checks every target path first and refuses existing targets unless overwrite is allowed.
# Writes each table as Delta, replacing its schema, then reads it back to verify its row count.
# Writes are sequential, not one cross-table transaction: a later failure can leave earlier tables written."""


def with_notes(src, notes):
    """Insert explanatory comment lines after a cell's first (title) line."""
    lines = src.strip("\n").split("\n")
    return "\n".join(lines[:1] + notes.split("\n") + lines[1:]) + "\n"


if __name__ == "__main__":
    nb([("markdown", INTRO), ("code", PARAMS), ("code", with_notes(RUNTIME, RUNTIME_NOTES)), ("code", PARSERS), ("code", LOADERS),
        ("code", BUILD), ("code", TAG), ("code", VALIDATE), ("code", with_notes(SPARK_WRITE, SPARK_WRITE_NOTES)), ("code", WRITE)], OUT)
    print("written", OUT)
