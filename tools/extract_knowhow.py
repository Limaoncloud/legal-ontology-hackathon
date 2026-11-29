"""Build the knowledge CSVs from the know-how PDFs.

Reads every PDF under data/knowledge/documents/<library>/ and writes:

  data/knowledge/knowhow_documents.csv                        one row per document (the manifest)
  data/knowledge/sector_mappings.csv                          firm-to-NOSLegal crosswalk (sector tagging guide, Appendix A)
  data/knowledge/market_place_map.csv                         matter markets to NOSLegal places (Appendix B)
  data/knowledge/market_sector_map.csv                        matter markets to NOSLegal sectors (Appendix B)

and the reference extractions: the answer key that notebook 02 scores AI extraction against, and the fallback it
loads when a participant cannot generate the data from the PDFs:

  evaluation/reference_extractions/engagement_terms.csv       terms from each engagement letter
  evaluation/reference_extractions/precedent_clauses.csv      standard, fallback and walk-away positions
  evaluation/reference_extractions/clause_uses.csv            positions agreed on past matters (close-out notes)
  evaluation/reference_extractions/matter_lessons.csv         lessons learned (close-out notes)

Where each value comes from:
  * the text of a PDF;
  * the file itself: name, library folder, page count and checksum;
  * a lookup that turns a name or reference printed in a PDF into a code: client names and matter numbers through
    the finance client and matter lists, and, in the reference extractions, NOSLegal sector, work type and place
    names through the official taxonomy files;
  * library-level settings (document type, default owner, status, site address), set once per library in
    LIBRARIES below, as a SharePoint library would hold them.
A value a document does not state is left blank. Nothing is read from model.py.

knowhow_documents.csv keeps the NOSLegal sector, work type and jurisdiction a document states as names, spelt as in
the taxonomy, the way SharePoint library columns would hold them. The extractor checks every name against the taxonomy
files; notebook 01 turns the names into NOSLegal codes and adds each document's NOSLegal information type from its
library.

The parser is rule-based: it knows the layout of the firm's templates and stops with an error when a document does
not match, rather than guessing. Notebook 02 does the same job with Fabric AI functions and scores itself against
the files written here.

Usage (from the tools folder):
    python extract_knowhow.py [--documents DIR] [--taxonomy DIR] [--finance DIR] [--out DIR] [--reference-out DIR]
                              [--site-url URL]
Requires Python 3.10+, pandas and pypdf.
"""
import argparse, hashlib, os, re, sys
from datetime import datetime
import pandas as pd
from pypdf import PdfReader

TOOLS = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.abspath(os.path.join(TOOLS, ".."))
# Document library of the KnowHow SharePoint site. Pass --site-url when the PDFs are hosted on another site.
SITE_URL = "https://microsofteur.sharepoint.com/sites/knowhow-8cae1c/Shared%20Documents"

# Library folder -> (document type, default owner when the document names none).
# The NOSLegal information type of each library is set in notebook 01, not here.
LIBRARIES = {
    "Terms of Engagement": ("Terms of engagement", "Risk and Compliance"),
    "Precedent Clauses": ("Precedent clause", "Knowledge team"),
    "Practice Notes": ("Practice note", "Knowledge team"),
    "Matter Close-out Notes": ("Matter close-out note", "Matter team"),
}
STATUS = "Current"
FOOTERS = [re.compile(r"^Contoso Legal LLP - fictional sample document"), re.compile(r"^Page \d+$")]
METHOD = "Rule-based PDF parser (tools/extract_knowhow.py)"
DATE = r"\d{1,2} [A-Z][a-z]+ \d{4}"


class ExtractionError(ValueError):
    pass


def need(cond, doc, msg):
    if not cond:
        raise ExtractionError(f"{doc}: {msg}")


# ---------------------------------------------------------------- text helpers
def pdf_lines(path):
    """Text lines of a PDF in reading order, without page headers and footers."""
    out = []
    for page in PdfReader(path).pages:
        for ln in (page.extract_text() or "").splitlines():
            ln = re.sub(r"\s+", " ", ln).strip()
            if ln and not any(f.search(ln) for f in FOOTERS):
                out.append(ln)
    return out


def join(lines):
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def iso(text):
    return datetime.strptime(text, "%d %B %Y").date().isoformat()


def index_of(lines, test, doc, what):
    for i, ln in enumerate(lines):
        if test(ln):
            return i
    raise ExtractionError(f"{doc}: '{what}' not found")


MONEY = re.compile(r"£\s?([\d,]+(?:\.\d+)?)\s*(million|thousand|m|k)?\b", re.I)


def money(text):
    m = MONEY.search(text or "")
    if not m:
        return None
    unit = (m.group(2) or "").lower()
    return float(m.group(1).replace(",", "")) * {"million": 1e6, "m": 1e6, "thousand": 1e3, "k": 1e3}.get(unit, 1)


# ---------------------------------------------------------------- reference data
class Lookups:
    """NOSLegal names to codes (official taxonomy files) and client and matter references to IDs (finance lists)."""

    def __init__(self, taxonomy_dir, finance_dir):
        ns = {"TAXONOMY_VERSION": "4.02"}
        sys.path.insert(0, TOOLS)
        import gen_nb01                                   # the same parsers notebook 01 uses
        exec(gen_nb01.PARSERS, ns)
        f = lambda pattern: ns["find_file"](taxonomy_dir, pattern)
        sectors = ns["parse_sectors"](f("*5.0_sectors_core*.csv"))
        work_types = ns["parse_work_types"](f("*1.0_work_types.csv"))
        places = ns["parse_places"](f("*6.0_places_core.csv"), f("*6.5_xp_legal_system_subdivisions.csv"))
        self.sector = self._index(sectors, "sector_code", "sector_name", "sector_level")
        self.work_type = self._index(work_types, "work_type_code", "work_type_name", "work_type_level")
        self.place = self._index(places, "place_code", "place_name", None)
        self.sector_codes = {r["sector_code"]: r["sector_name"] for r in sectors}
        self.work_type_codes = {r["work_type_code"]: r["work_type_name"] for r in work_types}
        self.place_codes = {r["place_code"]: r["place_name"] for r in places}
        clients = pd.read_csv(f"{finance_dir}/clients.csv", dtype=str)
        matters = pd.read_csv(f"{finance_dir}/matters.csv", dtype=str)
        self.client_by_name = dict(zip(clients.client_name, clients.client_id))
        self.matter_by_number = {r.matter_number: r for r in matters.itertuples()}
        self.firm_sectors = dict(pd.read_csv(f"{finance_dir}/firm_sectors.csv", dtype=str)[["firm_sector_code", "firm_sector_name"]].values)
        self.firm_markets = set(pd.read_csv(f"{finance_dir}/firm_markets.csv", dtype=str).market_code)

    @staticmethod
    def _index(rows, code, name, level):
        idx = {}
        for r in rows:
            idx.setdefault(r[name].strip().casefold(), []).append((r[level] if level else 0, r[code]))
        return idx

    @staticmethod
    def _pick(idx, name, kind, doc):
        hits = idx.get(name.strip().casefold())
        need(hits, doc, f"{kind} '{name}' is not in the NOSLegal taxonomy")
        # A name used at two levels (v4.02 has 'Education' as a sector and its only sub-sector): take the most specific
        return max(hits)[1]

    def sector_of(self, name, doc):
        return self._pick(self.sector, name, "sector", doc)

    def work_type_of(self, name, doc):
        return self._pick(self.work_type, name, "work type", doc)

    def place_of(self, name, doc):
        return self._pick(self.place, name, "place", doc)

    # The name as the taxonomy spells it, for the register (letters print work types in lower case mid-sentence).
    # Each stops if the name is not in the taxonomy.
    def sector_name(self, name, doc):
        return self.sector_codes[self.sector_of(name, doc)]

    def work_type_name(self, name, doc):
        return self.work_type_codes[self.work_type_of(name, doc)]

    def place_name(self, name, doc):
        return self.place_codes[self.place_of(name, doc)]

    def client_of(self, name, doc):
        need(name in self.client_by_name, doc, f"client '{name}' is not in the finance client list")
        return self.client_by_name[name]

    def matter_of(self, number, doc):
        need(number in self.matter_by_number, doc, f"matter number '{number}' is not in the finance matter list")
        return self.matter_by_number[number]


# ---------------------------------------------------------------- terms of engagement
TOE_HEADINGS = ["Scope of work", "Our team", "Fees", "Billing and payment", "Limitation of liability",
                "Governing law and jurisdiction", "Conflicts, confidentiality and data protection", "Complaints"]
LAW_ADJECTIVES = {"english": "England and Wales", "scots": "Scotland", "scottish": "Scotland", "irish": "Ireland"}


def toe_sections(lines, doc):
    heads = {i: m.group(2) for i, ln in enumerate(lines) if (m := re.match(r"^(\d)\. (.+)$", ln)) and m.group(2) in TOE_HEADINGS}
    need([heads[i] for i in sorted(heads)] == TOE_HEADINGS, doc, "the eight numbered sections of the letter were not found")
    starts = sorted(heads)
    end = index_of(lines, lambda ln: ln == "Yours faithfully,", doc, "Yours faithfully,")
    return {heads[s]: join(lines[s + 1:(starts[k + 1] if k + 1 < len(starts) else end)]) for k, s in enumerate(starts)}


def governing_law(text, lk, doc):
    low = text.casefold()
    names = sorted(lk.place, key=len, reverse=True)          # longest first: 'northern ireland' before 'ireland'
    for name in names:
        if re.search(rf"\blaws? of {re.escape(name)}(?!\w)", low):
            return lk.place_of(name, doc)
    for adj, place in LAW_ADJECTIVES.items():
        if re.search(rf"\b{adj} law\b", low):
            return lk.place_of(place, doc)
    raise ExtractionError(f"{doc}: governing law not recognised in '{text}'")


def fee_terms(clause, doc):
    c = clause.casefold()
    out = dict(fee_arrangement=None, discount_pct=0.0, fee_cap_gbp=None, fixed_fee_gbp=None, blended_rate_gbp=None)
    if "fixed fee" in c:
        out.update(fee_arrangement="Fixed fee", fixed_fee_gbp=money(clause))
    elif re.search(r"\bcap(ped)?\b|not exceed", c):
        out.update(fee_arrangement="Capped fee", fee_cap_gbp=money(clause))
    elif "blended" in c:
        out.update(fee_arrangement="Blended rate", blended_rate_gbp=money(clause))
    elif (m := re.search(r"discount of (\d+(?:\.\d+)?)\s?%|(\d+(?:\.\d+)?)\s?% discount", c)):
        out.update(fee_arrangement="Discounted hourly rates", discount_pct=float(m.group(1) or m.group(2)))
    elif "hourly rate" in c or "time spent" in c or "time-spent" in c:
        out.update(fee_arrangement="Hourly rates")
    need(out["fee_arrangement"], doc, f"fee arrangement not recognised in '{clause}'")
    need(out["fee_arrangement"] in ("Hourly rates", "Discounted hourly rates") or
         any(out[k] for k in ("fee_cap_gbp", "fixed_fee_gbp", "blended_rate_gbp")), doc, f"amount missing in '{clause}'")
    return out


def billing(text, doc):
    c = text.casefold()
    for test, value in [(r"quarterly", "Quarterly"), (r"monthly|each month", "Monthly"), (r"milestone", "Milestones"),
                        (r"when the matter is completed|on completion", "On completion")]:
        if re.search(test, c):
            days = re.search(r"(?:within|due) (\d+) days", c)
            need(days, doc, f"payment terms not found in '{text}'")
            return value, int(days.group(1))
    raise ExtractionError(f"{doc}: billing frequency not recognised in '{text}'")


def parse_toe(doc_id, lines, lk):
    t = join(lines)
    m = re.search(rf"Our ref: (\S+) Date: ({DATE})", t)
    need(m, doc_id, "reference and date line not found")
    ref, letter_date = m.group(1), iso(m.group(2))
    i = index_of(lines, lambda ln: ln.startswith("Our ref:"), doc_id, "Our ref")
    j = index_of(lines, lambda ln: ln.startswith("For the attention of"), doc_id, "For the attention of")
    k = index_of(lines, lambda ln: ln == "1. Scope of work", doc_id, "1. Scope of work")
    addressee, title = lines[i + 1], join(lines[j + 1:k])
    s = toe_sections(lines, doc_id)
    client_id = lk.client_of(addressee, doc_id)
    matter_id, work_type_name = None, None
    if title.startswith("Framework terms of engagement"):
        scope = "Client framework"
    else:
        need(title.startswith("Terms of engagement - "), doc_id, f"unexpected title '{title}'")
        scope = "Matter-specific"
        mt = lk.matter_of(ref, doc_id)
        need(mt.client_id == client_id, doc_id, f"matter {ref} belongs to {mt.client_id}, letter is addressed to {client_id}")
        named = re.search(r"following matter: (.+?)\. Our work covers (.+?) work as discussed", s["Scope of work"])
        need(named and named.group(1) == mt.matter_name, doc_id, "matter name in the scope does not match the matter list")
        matter_id, work_type_name = mt.matter_id, lk.work_type_name(named.group(2), doc_id)
    fees = s["Fees"]
    quote = re.split(r" Schedule - standard hourly rates| Disbursements, such as", fees)[0].strip()
    freq, days = billing(s["Billing and payment"], doc_id)
    liability = money(s["Limitation of liability"])
    need(liability, doc_id, "liability cap not found")
    row = dict(terms_id=doc_id.replace("KH-", ""), document_id=doc_id, client_id=client_id, matter_id=matter_id,
               terms_scope=scope, effective_from=letter_date, **fee_terms(quote, doc_id), billing_frequency=freq,
               payment_terms_days=days, liability_cap_gbp=liability,
               governing_law_code=governing_law(s["Governing law and jurisdiction"], lk, doc_id), fee_clause_quote=quote)
    # The parser stops on anything it cannot read or cross-check, so every row it writes has passed its checks
    row.update(review_status="Reviewed", extraction_method=METHOD)
    # The register keeps names, as SharePoint columns would; notebook 01 turns them into NOSLegal codes
    meta = dict(title=title, client_id=client_id, matter_id=matter_id, sector_name=None, work_type_name=work_type_name,
                jurisdiction_name=lk.place_codes[row["governing_law_code"]], owner_team=None, last_reviewed_on=letter_date)
    return meta, row


# ---------------------------------------------------------------- precedent clauses
def parse_precedent(doc_id, lines, lk):
    i = index_of(lines, lambda ln: ln == "Precedent clause library", doc_id, "Precedent clause library")
    j = index_of(lines, lambda ln: ln.startswith("Precedent reference:"), doc_id, "Precedent reference")
    title, t = join(lines[i + 1:j]), join(lines[j:])
    m = re.match(rf"Precedent reference: (\S+) \| Clause type: (.+?) \| Jurisdiction: (.+?) \(([A-Z]+(?:-[A-Z]+)?)\) "
                 rf"Applies to: (.+?); (.+?)\. Last reviewed ({DATE}) by the (.+?)\. ", t)
    need(m, doc_id, "precedent header not recognised")
    _, ctype, jname, jcode, sname, wname, reviewed, owner = m.groups()
    need(lk.place_codes.get(jcode, "").casefold() == jname.casefold(), doc_id, f"jurisdiction '{jname} ({jcode})' not in NOSLegal places")
    sector = None if sname == "all sectors" else lk.sector_of(sname, doc_id)
    work_type = None if wname == "all work types" else lk.work_type_of(wname, doc_id)
    rows = []
    for p in re.finditer(r"(Standard|Fallback|Walk-away) position \((PC-[A-Z0-9-]+)\) (.+?) Key term: (.+?)"
                         r"(?= (?:Standard|Fallback|Walk-away) position \(| Guidance |$)", t):
        rows.append(dict(clause_id=p.group(2), document_id=doc_id, clause_type=ctype, title=title, position=p.group(1),
                         jurisdiction_code=jcode, sector_code=sector, work_type_code=work_type, summary=p.group(3),
                         key_term=p.group(4), last_reviewed_on=iso(reviewed)))
    need([r["position"] for r in rows] == ["Standard", "Fallback", "Walk-away"], doc_id, "expected standard, fallback and walk-away positions")
    meta = dict(title=title, client_id=None, matter_id=None, sector_name=None if sname == "all sectors" else lk.sector_name(sname, doc_id),
                work_type_name=None if wname == "all work types" else lk.work_type_name(wname, doc_id),
                jurisdiction_name=lk.place_codes[jcode], owner_team=owner, last_reviewed_on=iso(reviewed))
    return meta, rows


# ---------------------------------------------------------------- practice notes (and the crosswalk appendices)
def parse_practice_note(doc_id, lines, lk):
    i = index_of(lines, lambda ln: ln == "Practice note", doc_id, "Practice note")
    j = index_of(lines, lambda ln: ln.startswith("Owner:"), doc_id, "Owner")
    title, t = join(lines[i + 1:j]), join(lines[j:])
    m = re.match(rf"Owner: (.+?)\. Last reviewed ({DATE})\. Applies to: (.+?); (.+?)\. Jurisdiction: (.+?)\.(?: |$)", t)
    need(m, doc_id, "owner, review date and Applies-to line not recognised")
    owner, reviewed, sname, wname, jur = m.groups()
    jm = re.match(r"(.+) \(([A-Z]+(?:-[A-Z]+)?)\)$", jur)
    need(jur == "all jurisdictions" or (jm and lk.place_codes.get(jm.group(2), "").casefold() == jm.group(1).casefold()),
         doc_id, f"jurisdiction '{jur}' not in NOSLegal places")
    return dict(title=title, client_id=None, matter_id=None,
                sector_name=None if sname == "all sectors" else lk.sector_name(sname, doc_id),
                work_type_name=None if wname == "all work types" else lk.work_type_name(wname, doc_id),
                jurisdiction_name=lk.place_codes[jm.group(2)] if jm else None, owner_team=owner, last_reviewed_on=iso(reviewed)), t


A_HEAD = re.compile(r"Ref Firm sector NOSLegal sector Match Primary Status Confiden ?ce Rationale")
B_HEAD = re.compile(r"Market Kind NOSLegal places NOSLegal sectors")


def parse_crosswalks(doc_id, text, lk):
    """Appendix A (firm sector to NOSLegal crosswalk) and Appendix B (markets) of the sector tagging guide."""
    a = text.find("Appendix A - Firm sector to NOSLegal sector crosswalk")
    b = text.find("Appendix B - Matter markets mapped to NOSLegal")
    need(0 <= a < b, doc_id, "crosswalk appendices not found")
    part_a, part_b = A_HEAD.sub(" ", text[a:b]), B_HEAD.sub(" ", text[b:])   # tables repeat their header on each page
    who = re.search(rf"Prepared by the (.+?)\. Approved rows were reviewed by the (.+?) on ({DATE})", part_a)
    need(who, doc_id, "who prepared and approved the crosswalk not found")
    rows = []
    for m in re.finditer(r"(SM\d{3}) (FS\d{2}) (.+?) (sec(?:-[a-z]+)?(?:-\d+)?) (.+?) (Exact|Includes|Overlaps) (Yes|No) "
                         r"(Approved|Proposed) (\d\.\d+) (.+?)(?= SM\d{3} FS\d{2} |$)", re.sub(r"\s+", " ", part_a)):
        ref, fs, fs_name, code, name, match, primary, status, conf, why = m.groups()
        need(lk.firm_sectors.get(fs) == fs_name, doc_id, f"{ref}: firm sector '{fs} {fs_name}' not in the finance list")
        need(lk.sector_codes.get(code, "").casefold() == name.casefold(), doc_id, f"{ref}: '{code} {name}' not in NOSLegal sectors")
        approved = status == "Approved"
        rows.append(dict(mapping_id=ref, firm_sector_code=fs, noslegal_sector_code=code, match_type=match, is_primary=primary == "Yes",
                         confidence=float(conf), status=status, rationale=why.strip(), proposed_by=who.group(1),
                         reviewed_by=who.group(2) if approved else None, reviewed_on=iso(who.group(3)) if approved else None))
    need(rows, doc_id, "no crosswalk rows found")
    places, sectors = [], []
    chunks = re.split(r" (?=MK\d{2} )", re.sub(r"\s+", " ", part_b))
    for chunk in chunks:
        mk = re.match(r"(MK\d{2}) ", chunk)
        if not mk:
            continue
        need(mk.group(1) in lk.firm_markets, doc_id, f"market {mk.group(1)} not in the finance list")
        # Each NOSLegal code in the row must be followed by its own NOSLegal name. Words in market names that are not
        # NOSLegal codes (for example 'UK' in 'UK Regions') are ignored; a code printed with the wrong name stops the run.
        for kind, names, out, col in (("place", lk.place_codes, places, "place_code"), ("sector", lk.sector_codes, sectors, "sector_code")):
            found = []
            for c, n in names.items():
                for hit in re.finditer(rf"(?<![\w-]){re.escape(c)}(?![\w-])", chunk[len(mk.group(0)):]):
                    tail = chunk[len(mk.group(0)) + hit.end():]
                    need(re.match(rf" {re.escape(n)}(?!\w)", tail), doc_id, f"{mk.group(1)}: {kind} code {c} is not followed by its NOSLegal name '{n}'")
                    found.append((hit.start(), c))
            out += [{"market_code": mk.group(1), col: c} for _, c in sorted(found)]
    need(places and sectors, doc_id, "no market mappings found")
    return pd.DataFrame(rows), pd.DataFrame(places), pd.DataFrame(sectors)


# ---------------------------------------------------------------- matter close-out notes
POSITIONS = {"standard": "Standard", "fallback": "Fallback", "walk-away": "Walk-away"}


def bullets(lines):
    items, cur = [], None
    for ln in lines:
        if ln == "-":
            if cur:
                items.append(join(cur))
            cur = []
        elif cur is not None:
            cur.append(ln)
    if cur:
        items.append(join(cur))
    return items


def parse_closeout(doc_id, lines, lk):
    i = index_of(lines, lambda ln: ln == "Matter close-out note", doc_id, "Matter close-out note")
    j = index_of(lines, lambda ln: ln.startswith("Client:"), doc_id, "Client")
    o = index_of(lines, lambda ln: ln == "Outcome", doc_id, "Outcome")
    title = join(lines[i + 1:j])
    m = re.match(r"Client: (.+?) \| Matter number: (\S+) \| Partner: (.+?) Opened (\d{4}-\d{2}-\d{2}) \| Closed (\d{4}-\d{2}-\d{2}) \| "
                 r"Work type: (.+?) \| Sector: (.+?) \| Governing law: (.+)$", join(lines[j:o]))
    need(m, doc_id, "matter header not recognised")
    client, number, _, _, _, wname, sname, law = m.groups()
    client_id, mt = lk.client_of(client, doc_id), lk.matter_of(number, doc_id)
    need(mt.client_id == client_id, doc_id, f"matter {number} belongs to {mt.client_id}, note names {client_id}")
    need(title == f"Close-out: {mt.matter_name}", doc_id, "title does not match the matter name in the matter list")
    lessons_at = index_of(lines, lambda ln: ln == "Lessons learned", doc_id, "Lessons learned")
    used_at = next((k for k, ln in enumerate(lines) if ln == "Precedent clauses used"), None)
    uses = []
    for b in bullets(lines[used_at + 1:lessons_at]) if used_at is not None else []:
        u = re.match(r"(.+) \((PC-[A-Z0-9-]+-[SFW])\): agreed at the (standard|fallback|walk-away) position\. (.+)$", b)
        need(u, doc_id, f"clause bullet not recognised: '{b}'")
        uses.append(dict(matter_id=mt.matter_id, clause_id=u.group(2), document_id=doc_id, agreed_position=POSITIONS[u.group(3)],
                         negotiation_note=u.group(4)))
    lessons = []
    for b in bullets(lines[lessons_at + 1:]):
        l = re.match(r"([A-Z][A-Za-z ]*?): (.+)$", b)
        need(l, doc_id, f"lesson bullet not recognised: '{b}'")
        lessons.append(dict(matter_id=mt.matter_id, document_id=doc_id, lesson_category=l.group(1), lesson_text=l.group(2)))
    meta = dict(title=title, client_id=client_id, matter_id=mt.matter_id, sector_name=lk.sector_name(sname, doc_id),
                work_type_name=lk.work_type_name(wname, doc_id), jurisdiction_name=lk.place_name(law, doc_id), owner_team=None,
                last_reviewed_on=None)
    return meta, uses, lessons


# ---------------------------------------------------------------- run
MANIFEST_COLUMNS = ["document_id", "title", "document_type", "library", "file_name", "sharepoint_url", "client_id",
                    "matter_id", "sector_name", "work_type_name", "jurisdiction_name", "owner_team", "last_reviewed_on", "status",
                    "pages", "sha256"]


def extract(documents, taxonomy, finance, site_url=SITE_URL):
    lk = Lookups(taxonomy, finance)
    manifest, terms, clauses, uses, lessons, crosswalk = [], [], [], [], [], None
    for library, (doc_type, default_owner) in LIBRARIES.items():
        folder = os.path.join(documents, library)
        files = sorted(f for f in os.listdir(folder) if f.lower().endswith(".pdf"))
        for fname in files:
            path = os.path.join(folder, fname)
            doc_id = re.match(r"^([A-Z]+-[A-Z]+-\d{3})", fname)
            if not doc_id:
                raise ExtractionError(f"{fname}: file name does not start with a document id")
            doc_id = doc_id.group(1)
            lines = pdf_lines(path)
            if library == "Terms of Engagement":
                meta, row = parse_toe(doc_id, lines, lk); terms.append(row)
            elif library == "Precedent Clauses":
                meta, rows = parse_precedent(doc_id, lines, lk); clauses += rows
            elif library == "Practice Notes":
                meta, text = parse_practice_note(doc_id, lines, lk)
                if "Appendix A - Firm sector to NOSLegal sector crosswalk" in text:
                    need(crosswalk is None, doc_id, "a second document carries the crosswalk")
                    crosswalk = parse_crosswalks(doc_id, text, lk)
            else:
                meta, u, l = parse_closeout(doc_id, lines, lk); uses += u; lessons += l
            raw = open(path, "rb").read()
            manifest.append(dict(document_id=doc_id, document_type=doc_type, library=library, file_name=fname,
                                 sharepoint_url=f"{site_url}/{library.replace(' ', '%20')}/{fname}", status=STATUS,
                                 pages=len(PdfReader(path).pages), sha256=hashlib.sha256(raw).hexdigest(),
                                 **{**meta, "owner_team": meta["owner_team"] or default_owner}))
    if crosswalk is None:
        raise ExtractionError("no practice note carries the sector crosswalk (Appendix A)")
    clause_ids = {c["clause_id"] for c in clauses}
    for u in uses:
        need(u["clause_id"] in clause_ids, u["document_id"], f"{u['clause_id']} is not in the precedent library")
    for n, u in enumerate(uses, 1):
        u["clause_use_id"] = f"CU{n:03d}"
    for n, l in enumerate(lessons, 1):
        l["lesson_id"] = f"LL{n:03d}"
    man = pd.DataFrame(manifest)[MANIFEST_COLUMNS]
    need(man.document_id.is_unique, "manifest", "duplicate document ids")
    et = pd.DataFrame(terms)
    for c in ("payment_terms_days", "liability_cap_gbp"):
        et[c] = et[c].astype("int64")
    return dict(
        knowhow_documents=man,
        engagement_terms=et,
        precedent_clauses=pd.DataFrame(clauses),
        clause_uses=pd.DataFrame(uses)[["clause_use_id", "matter_id", "clause_id", "document_id", "agreed_position", "negotiation_note"]],
        matter_lessons=pd.DataFrame(lessons)[["lesson_id", "matter_id", "document_id", "lesson_category", "lesson_text"]],
        sector_mappings=crosswalk[0], market_place_map=crosswalk[1], market_sector_map=crosswalk[2])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--documents", default=f"{PACK}/data/knowledge/documents")
    ap.add_argument("--taxonomy", default=f"{PACK}/data/noslegal-taxonomy/v4")
    ap.add_argument("--finance", default=f"{PACK}/data/finance")
    ap.add_argument("--out", default=f"{PACK}/data/knowledge")
    ap.add_argument("--reference-out", default=f"{PACK}/evaluation/reference_extractions",
                    help="folder for the reference extractions (the answer key)")
    ap.add_argument("--site-url", default=SITE_URL, help="address of the know-how libraries, used to build sharepoint_url")
    a = ap.parse_args()
    try:
        t = extract(a.documents, a.taxonomy, a.finance, a.site_url.rstrip("/"))
    except ExtractionError as err:
        sys.exit(f"Extraction stopped: {err}")
    ref = a.reference_out
    os.makedirs(ref, exist_ok=True)
    for name, df in t.items():
        folder = ref if name in ("engagement_terms", "precedent_clauses", "clause_uses", "matter_lessons") else a.out
        df.to_csv(os.path.join(folder, f"{name}.csv"), index=False)
        print(f"{name}: {len(df)} rows")
    print(f"{len(t['knowhow_documents'])} PDFs read")


if __name__ == "__main__":
    main()
