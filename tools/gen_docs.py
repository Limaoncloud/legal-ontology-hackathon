"""Render the SharePoint know-how documents (PDF).

This script only writes PDFs (and, through gen_data.py, the finance CSVs). The knowledge CSVs - the document
manifest, the extractions and the crosswalks - are built from these PDFs by extract_knowhow.py.
"""
import os, hashlib, html
from datetime import date, timedelta
import pandas as pd
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem, PageBreak
from reportlab import rl_config
import model as M
import gen_data as GD
import gen_finance as G

rl_config.invariant = 1   # same bytes on every run, so checksums only change when the content does
KNO = GD.KNO; REF = GD.REF
DOCS = f"{KNO}/documents"
LIBS = {"Terms of engagement":"Terms of Engagement","Precedent clause":"Precedent Clauses",
        "Practice note":"Practice Notes","Matter close-out note":"Matter Close-out Notes"}
SS = getSampleStyleSheet()
H = ParagraphStyle("h", parent=SS["Heading2"], fontName="Helvetica-Bold", fontSize=12, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#1F3864"))
T = ParagraphStyle("t", parent=SS["Title"], fontName="Helvetica-Bold", fontSize=15, spaceAfter=6, alignment=0, textColor=colors.HexColor("#1F3864"))
B = ParagraphStyle("b", parent=SS["BodyText"], fontName="Helvetica", fontSize=10, leading=13.5, spaceAfter=5)
S = ParagraphStyle("s", parent=B, fontSize=8.5, textColor=colors.HexColor("#555555"))
LH = ParagraphStyle("lh", parent=B, fontName="Helvetica-Bold", fontSize=13, textColor=colors.HexColor("#1F3864"), spaceAfter=0)

SEC = GD.SEC; WT = GD.WT; PL = GD.PL; FE = GD.FE; CLIENT = GD.CLIENT
def e(s): return html.escape(str(s), quote=False)
def money(v): return f"£{v:,.0f}"

def render(path, story):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                            title=os.path.basename(path), author="Contoso Legal LLP (fictional)")
    def footer(c, d):
        c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor("#777777"))
        c.drawString(20*mm, 10*mm, "Contoso Legal LLP - fictional sample document for the ontology hackathon. Not legal advice.")
        c.drawRightString(190*mm, 10*mm, f"Page {d.page}"); c.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)

def letterhead(ref, dt):
    return [Paragraph("Contoso Legal LLP", LH), Paragraph("1 Example Square, London EC2A 9ZZ | contosolegal.example", S),
            Spacer(1, 6), Paragraph(f"Our ref: {e(ref)} &nbsp;&nbsp;&nbsp; Date: {dt.strftime('%d %B %Y')}", S), Spacer(1, 6)]

# ---------------- Terms of engagement ----------------
FEE_TXT = {
 "Hourly rates":["Our fees will be calculated on the basis of the time spent by the lawyers working on your matters, at our standard hourly rates set out in the Schedule.",
                 "We charge for our work on a time-spent basis at the standard hourly rates in the Schedule. No discount applies."],
 "Discounted hourly rates":["Our fees will be based on time spent at our standard hourly rates, reduced by a discount of {d}% as agreed with you.",
                            "We have agreed to apply a {d}% discount to our standard hourly rates for all work under these terms."],
 "Blended rate":["We will charge a single blended hourly rate of £{b} for all fee earners, irrespective of seniority."],
 "Capped fee":["We will cap our professional fees for the scope described above at £{cap:,} (exclusive of VAT and disbursements). Time recorded beyond the cap will not be charged unless the scope changes.",
               "Our professional fees for this scope will not exceed £{cap:,} plus VAT and disbursements. We will bill time as it is recorded until the cap is reached.",
               "Our fees are capped at £{capk}k (excluding VAT and disbursements) for the scope set out in section 1."],
 "Fixed fee":["We will charge a fixed fee of £{fixed:,} plus VAT for the scope described above."],
}
BILL_TXT = {"Monthly":["We will invoice you monthly in arrears.","Invoices will be issued at the end of each month for work done in that month."],
            "Quarterly":["We will invoice you quarterly in arrears, at the end of July, October, January and April."],
            "On completion":["We will submit a single invoice when the matter is completed."],
            "Milestones":["We will invoice 50% of the fixed fee at the agreed interim milestone and the remaining 50% on completion."]}
PAY_TXT = ["Our invoices are payable within {n} days of the invoice date.","Payment is due {n} days after the date of each invoice."]
LIAB_TXT = ["Our aggregate liability to you in connection with this engagement shall not exceed £{v:,}.",
            "Our total liability arising out of or in connection with these terms is limited to £{m} million in aggregate.",
            "Our liability under these terms shall be limited to £{m}m in aggregate."]
LAW_TXT = {"GB-EAW":["These terms are governed by the law of England and Wales, and the courts of England and Wales have exclusive jurisdiction.",
                     "English law governs these terms and any dispute will be subject to the exclusive jurisdiction of the English courts."],
           "GB-SCT":["These terms are governed by Scots law and the parties submit to the exclusive jurisdiction of the Scottish courts."],
           "IE":["These terms are governed by the laws of Ireland and the Irish courts have exclusive jurisdiction."],
           "SG":["These terms are governed by the laws of Singapore."]}

def toe_docs(matters):
    rows, manifest = [], []
    mt = matters.set_index("matter_id")
    for i, (key, a) in enumerate(M.TOE.items(), 1):
        arr, disc, cap, fixed, blended, billing, pay, liab, law, eff = a
        doc_id = f"KH-TOE-{i:03d}"
        if key.startswith("CL"):
            cid, mid, scope = key, None, "Client framework"
            c = CLIENT[cid]; title = f"Framework terms of engagement - {c[1]}"
            scope_txt = ("These terms apply to all matters we handle for you unless a matter-specific engagement letter says otherwise. "
                         "Each new matter will be confirmed by email with a matter number.")
            ref = f"{cid}-FW"; partner = FE.loc[c[6], "name"]; wt = ""
        else:
            mid = key; m = mt.loc[mid]; cid = m.client_id; c = CLIENT[cid]; scope = "Matter-specific"
            title = f"Terms of engagement - {m.matter_name}"
            scope_txt = (f"We will act for you on the following matter: {m.matter_name}. Our work covers {WT[m.work_type_code][0].lower()} work "
                         f"as discussed with you, including advice, drafting, negotiation and project management up to completion.")
            ref = m.matter_number; partner = m.matter_partner; wt = m.work_type_code
        eff_d = date.fromisoformat(eff)
        v = i % 3
        fee_t = FEE_TXT[arr][v % len(FEE_TXT[arr])].format(d=f"{disc:g}", b=blended, cap=int(cap or 0), capk=f"{(cap or 0)/1000:g}", fixed=int(fixed or 0))
        bill_t = BILL_TXT[billing][v % len(BILL_TXT[billing])]
        pay_t = PAY_TXT[v % 2].format(n=pay)
        liab_t = LIAB_TXT[v].format(v=int(liab), m=f"{liab/1e6:g}")
        law_t = LAW_TXT[law][v % len(LAW_TXT[law])]
        story = letterhead(ref, eff_d - timedelta(days=5))
        story += [Paragraph(e(c[1]), B), Paragraph(e(c[8]), B), Spacer(1, 4), Paragraph("For the attention of the General Counsel", B),
                  Paragraph(e(title), T),
                  Paragraph("1. Scope of work", H), Paragraph(e(scope_txt), B),
                  Paragraph("2. Our team", H), Paragraph(f"The partner responsible for this engagement is {e(partner)}. They will be supported by lawyers at "
                                                         "an appropriate level of seniority.", B),
                  Paragraph("3. Fees", H), Paragraph(e(fee_t), B)]
        if arr in ("Hourly rates", "Discounted hourly rates"):
            band = 0 if FE.loc[c[6], "office"] in M.BAND_A else 1
            tbl = [["Grade","Standard hourly rate (GBP)"]] + [[g, f"{r[band]:,}"] for g, r in M.RATES.items()]
            t = Table(tbl, colWidths=[70*mm, 60*mm])
            t.setStyle(TableStyle([("FONT",(0,0),(-1,-1),"Helvetica",9),("FONT",(0,0),(-1,0),"Helvetica-Bold",9),
                                   ("LINEBELOW",(0,0),(-1,0),0.6,colors.HexColor("#1F3864")),("ALIGN",(1,0),(1,-1),"RIGHT")]))
            story += [Paragraph("Schedule - standard hourly rates", S), t, Spacer(1, 4)]
        story += [Paragraph("Disbursements, such as court fees and search fees, are charged at cost. VAT is added where applicable.", B),
                  Paragraph("4. Billing and payment", H), Paragraph(e(bill_t + " " + pay_t), B),
                  Paragraph("5. Limitation of liability", H), Paragraph(e(liab_t + " We do not limit liability where the law does not allow it, including for fraud."), B),
                  Paragraph("6. Governing law and jurisdiction", H), Paragraph(e(law_t), B),
                  Paragraph("7. Conflicts, confidentiality and data protection", H),
                  Paragraph("We have carried out conflict checks. We will keep your information confidential and process personal data in line with our privacy notice.", B),
                  Paragraph("8. Complaints", H), Paragraph("If you are unhappy with our service, please contact the partner named above or our General Counsel.", B),
                  Spacer(1, 8), Paragraph("Yours faithfully,", B), Paragraph("Contoso Legal LLP", B)]
        fname = f"{doc_id}_{(key)}_{'framework' if scope=='Client framework' else 'matter'}.pdf"
        path = f"{DOCS}/{LIBS['Terms of engagement']}/{fname}"
        render(path, story)
        rows.append(dict(terms_id=f"TOE-{i:03d}", document_id=doc_id, client_id=cid, matter_id=mid, terms_scope=scope, effective_from=eff,
                         fee_arrangement=arr, discount_pct=disc, fee_cap_gbp=cap, fixed_fee_gbp=fixed, blended_rate_gbp=blended,
                         billing_frequency=billing, payment_terms_days=pay, liability_cap_gbp=liab, governing_law_code=law,
                         fee_clause_quote=fee_t, review_status="Reviewed", extraction_method="Reference (answer key)"))
        manifest.append(dict(document_id=doc_id, title=title, document_type="Terms of engagement", info_type_code="inf-5",
                             library=LIBS["Terms of engagement"], file_name=fname, client_id=cid, matter_id=mid, sector_code=c[3],
                             work_type_code=wt or None, jurisdiction_code=law, owner_team="Risk and Compliance", last_reviewed_on=eff, path=path))
    return pd.DataFrame(rows), manifest

# ---------------- Precedent clauses ----------------
def precedent_docs():
    rows, manifest, keymap = [], [], {}
    for i, (key, ctype, jur, sec, wt, title, pos) in enumerate(M.PRECEDENTS, 1):
        doc_id = f"KH-PC-{i:03d}"
        story = [Paragraph("Contoso Legal LLP - Know-how", LH), Paragraph("Precedent clause library", S), Spacer(1, 6), Paragraph(e(title), T),
                 Paragraph(f"Precedent reference: PC-{e(key)} &nbsp;|&nbsp; Clause type: {e(ctype)} &nbsp;|&nbsp; Jurisdiction: {e(PL[jur][1])} ({jur})", S),
                 Paragraph(f"Applies to: {e(SEC[sec][0]) if sec else 'all sectors'}; {e(WT[wt][0]) if wt else 'all work types'}. Last reviewed 31 March 2026 by the Knowledge team.", S),
                 Spacer(1, 6)]
        for p, (summary, keyterm) in pos.items():
            code = {"Standard":"S","Fallback":"F","Walk-away":"W"}[p]
            cid = f"PC-{key}-{code}"
            keymap[(key, p)] = cid
            story += [Paragraph(f"{p} position ({cid})", H), Paragraph(e(summary), B), Paragraph(f"Key term: {e(keyterm)}", S)]
            rows.append(dict(clause_id=cid, document_id=doc_id, clause_type=ctype, title=title, position=p, jurisdiction_code=jur,
                             sector_code=sec or None, work_type_code=wt or None, summary=summary, key_term=keyterm, last_reviewed_on="2026-03-31"))
        story += [Paragraph("Guidance", H),
                  Paragraph("Start from the standard position. Move to the fallback only with partner approval and record the agreed position in the "
                            "matter close-out note. Walk-away positions must not be crossed without Risk and Compliance sign-off.", B)]
        fname = f"{doc_id}_PC-{key}.pdf"; path = f"{DOCS}/{LIBS['Precedent clause']}/{fname}"
        render(path, story)
        manifest.append(dict(document_id=doc_id, title=title, document_type="Precedent clause", info_type_code="inf-1",
                             library=LIBS["Precedent clause"], file_name=fname, client_id=None, matter_id=None, sector_code=sec or None,
                             work_type_code=wt or None, jurisdiction_code=jur, owner_team="Knowledge team", last_reviewed_on="2026-03-31", path=path))
    return pd.DataFrame(rows), manifest, keymap

# ---------------- Practice notes ----------------
# The sector tagging guide (PN-005) was re-issued with the approved crosswalk and the market maps as appendices
PN_REVIEWED = {"PN-005": date(2026, 9, 30)}
CW = ParagraphStyle("cw", parent=B, fontSize=7.5, leading=9.5, spaceAfter=0)
CWH = ParagraphStyle("cwh", parent=CW, fontName="Helvetica-Bold")

def grid(rows, widths):
    t = Table(rows, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor("#1F3864")),
                           ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#BBBBBB")),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
    return t

def crosswalk_appendices():
    P = lambda s, st=CW: Paragraph(e(s), st)
    fs = {r[0]: r[1] for r in M.FIRM_SECTORS}
    rows = [[P(h, CWH) for h in ["Ref", "Firm sector", "NOSLegal sector", "Match", "Primary", "Status", "Confidence", "Rationale"]]]
    for i, (f, n, t, p, c, s, r) in enumerate(M.SECTOR_MAP, 1):
        rows.append([P(f"SM{i:03d}"), P(f"{f} {fs[f]}"), P(f"{n} {SEC[n][0]}"), P(t), P("Yes" if p else "No"), P(s), P(f"{c:.2f}"), P(r)])
    story = [PageBreak(), Paragraph("Appendix A - Firm sector to NOSLegal sector crosswalk", H),
             Paragraph("Prepared by the Knowledge team. Approved rows were reviewed by the Knowledge team and BD on 30 September 2026; "
                       "Proposed rows are still under review and must not be used for reporting. Match: Exact means the same scope; "
                       "Includes means the NOSLegal sector sits within the firm sector; Overlaps means the NOSLegal sector is shared "
                       "with another firm sector. Primary marks the main NOSLegal sector for each firm sector.", B),
             grid(rows, [11, 28, 30, 14, 12, 15, 17, 43])]
    places, sectors = {}, {}
    for m, c in M.MARKET_PLACE_MAP:
        places.setdefault(m, []).append(c)
    for m, c in M.MARKET_SECTOR_MAP:
        sectors.setdefault(m, []).append(c)
    rows = [[P(h, CWH) for h in ["Market", "Kind", "NOSLegal places", "NOSLegal sectors"]]]
    for code, name, desc, kind in M.FIRM_MARKETS:
        rows.append([P(f"{code} {name}"), P(kind), P("; ".join(f"{c} {PL[c][1]}" for c in places.get(code, [])) or "-"),
                     P("; ".join(f"{c} {SEC[c][0]}" for c in sectors.get(code, [])) or "-")])
    story += [Spacer(1, 8), Paragraph("Appendix B - Matter markets mapped to NOSLegal", H),
              Paragraph("Markets that are places map to NOSLegal places. Markets that are sectors, client segments or themes map to NOSLegal sectors.", B),
              grid(rows, [38, 24, 54, 54])]
    return story

def practice_notes():
    manifest = []
    for (pid, title, inf, sec, wt, jur, paras) in M.PRACTICE_NOTES:
        doc_id = f"KH-{pid}"
        reviewed = PN_REVIEWED.get(pid, date(2026, 6, 30))
        applies = (f"Applies to: {SEC[sec][0] if sec else 'all sectors'}; {WT[wt][0] if wt else 'all work types'}. "
                   f"Jurisdiction: {PL[jur][1] + ' (' + jur + ')' if jur else 'all jurisdictions'}.")
        story = [Paragraph("Contoso Legal LLP - Know-how", LH), Paragraph("Practice note", S), Spacer(1, 6), Paragraph(e(title), T),
                 Paragraph(f"Owner: Knowledge team. Last reviewed {reviewed.strftime('%d %B %Y')}.", S), Paragraph(e(applies), S), Spacer(1, 4)]
        story += [Paragraph(e(p), B) for p in paras]
        if pid == "PN-005":
            story += crosswalk_appendices()
        fname = f"{doc_id}.pdf"; path = f"{DOCS}/{LIBS['Practice note']}/{fname}"
        render(path, story)
        manifest.append(dict(document_id=doc_id, title=title, document_type="Practice note", info_type_code=inf, library=LIBS["Practice note"],
                             file_name=fname, client_id=None, matter_id=None, sector_code=sec or None, work_type_code=wt or None,
                             jurisdiction_code=jur or None, owner_team="Knowledge team", last_reviewed_on=reviewed.isoformat(), path=path))
    return manifest

# ---------------- Close-out notes ----------------
def closeout_docs(matters, msec, te, bills, toe_rows, keymap):
    uses, lessons, manifest = [], [], []
    mt = matters.set_index("matter_id")
    prim = msec[msec.is_primary].set_index("matter_id").sector_code
    toe_by_key = {}
    for r in toe_rows.itertuples():
        toe_by_key[r.matter_id if isinstance(r.matter_id, str) else r.client_id] = r
    u_n = l_n = 0
    for i, (mid, (outcome, clauses, lsns)) in enumerate(M.CLOSEOUTS.items(), 1):
        m = mt.loc[mid]; doc_id = f"KH-CO-{i:03d}"
        hours = te[te.matter_id == mid].hours.sum(); fees = bills[bills.matter_id == mid].fees_billed_gbp.sum()
        toe = toe_by_key.get(mid) or toe_by_key[m.client_id]
        est = m.fee_estimate_gbp
        effort = (f"Approximately {round(hours, -1):,.0f} hours were recorded and {money(round(fees, -3))} was billed "
                  f"under {('matter-specific' if isinstance(toe.matter_id, str) else 'the client framework')} terms ({toe.fee_arrangement.lower()}).")
        if pd.notna(est):
            effort += f" The fee estimate recorded at opening was {money(est)}."
        story = [Paragraph("Contoso Legal LLP - Know-how", LH), Paragraph("Matter close-out note", S), Spacer(1, 6),
                 Paragraph(f"Close-out: {e(m.matter_name)}", T),
                 Paragraph(f"Client: {e(CLIENT[m.client_id][1])} &nbsp;|&nbsp; Matter number: {m.matter_number} &nbsp;|&nbsp; Partner: {e(m.matter_partner)}", S),
                 Paragraph(f"Opened {m.opened_on} &nbsp;|&nbsp; Closed {m.closed_on} &nbsp;|&nbsp; Work type: {e(WT[m.work_type_code][0])} &nbsp;|&nbsp; "
                           f"Sector: {e(SEC[prim[mid]][0])} &nbsp;|&nbsp; Governing law: {e(PL[m.governing_law_code][1])}", S),
                 Paragraph("Outcome", H), Paragraph(e(outcome), B), Paragraph("Effort and fees", H), Paragraph(e(effort), B)]
        if clauses:
            story.append(Paragraph("Precedent clauses used", H))
            items = []
            for key, pos, note in clauses:
                cid = keymap[(key, pos)]
                u_n += 1
                uses.append(dict(clause_use_id=f"CU{u_n:03d}", matter_id=mid, clause_id=cid, document_id=doc_id, agreed_position=pos, negotiation_note=note))
                items.append(ListItem(Paragraph(f"{e(dict((p[0], p[5]) for p in M.PRECEDENTS)[key])} ({cid}): agreed at the {pos.lower()} position. {e(note)}", B)))
            story.append(ListFlowable(items, bulletType="bullet", start="-", leftIndent=10))
        story.append(Paragraph("Lessons learned", H))
        items = []
        for cat, txt in lsns:
            l_n += 1
            lessons.append(dict(lesson_id=f"LL{l_n:03d}", matter_id=mid, document_id=doc_id, lesson_category=cat, lesson_text=txt))
            items.append(ListItem(Paragraph(f"{e(cat)}: {e(txt)}", B)))
        story.append(ListFlowable(items, bulletType="bullet", start="-", leftIndent=10))
        fname = f"{doc_id}_{m.matter_number}.pdf"; path = f"{DOCS}/{LIBS['Matter close-out note']}/{fname}"
        render(path, story)
        closed = date.fromisoformat(m.closed_on)
        manifest.append(dict(document_id=doc_id, title=f"Close-out: {m.matter_name}", document_type="Matter close-out note", info_type_code="inf-4",
                             library=LIBS["Matter close-out note"], file_name=fname, client_id=m.client_id, matter_id=mid, sector_code=prim[mid],
                             work_type_code=m.work_type_code, jurisdiction_code=m.governing_law_code, owner_team="Matter team",
                             last_reviewed_on=(closed + timedelta(days=21)).isoformat(), path=path))
    return pd.DataFrame(uses), pd.DataFrame(lessons), manifest

def build():
    out = GD.build()
    toe_rows, man1 = toe_docs(out["matters"])
    pc_rows, man2, keymap = precedent_docs()
    man3 = practice_notes()
    uses, lessons, man4 = closeout_docs(out["matters"], out["msec"], out["te"], out["bills"], toe_rows, keymap)
    # The rows above are the values each document was written from. They are kept in memory only (for checks);
    # the knowledge CSVs are built from the finished PDFs by extract_knowhow.py.
    docs = pd.DataFrame(man1 + man2 + man3 + man4)
    docs["pages"] = [len(PdfReader(p).pages) for p in docs.path]
    out.update(dict(toe=toe_rows, pc=pc_rows, uses=uses, lessons=lessons, docs=docs))
    return out

if __name__ == "__main__":
    out = build()
    print(len(out["docs"]), "PDF documents rendered. Next: python extract_knowhow.py to build the knowledge CSVs from them.")
    print(out["docs"].groupby("document_type").pages.agg(["count","sum"]))
