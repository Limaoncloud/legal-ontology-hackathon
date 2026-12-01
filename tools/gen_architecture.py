"""Draw the solution architecture diagram for the legal ontology hackathon.

Usage:  python gen_architecture.py [output.png]
Default output: ../docs/images/legal-ontology-architecture.png (relative to this file).
Requires matplotlib. Uses the Carlito or Calibri font when installed, otherwise DejaVu Sans;
text is measured before it is wrapped, so any of them lays out cleanly.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import FontProperties
import sys

W, H, DPI = 18.0, 10.6, 200
UX, UY = 180.0, 106.0
from matplotlib import font_manager

def _pick_font():
    for name in ("Carlito", "Calibri", "DejaVu Sans"):
        try:
            font_manager.findfont(name, fallback_to_default=False)
            return name
        except Exception:
            pass
    return "DejaVu Sans"

FONT = _pick_font()
plt.rcParams["font.family"] = FONT

fig = plt.figure(figsize=(W, H), dpi=DPI)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, UX); ax.set_ylim(0, UY); ax.axis("off")
fig.patch.set_facecolor("white")
renderer = fig.canvas.get_renderer()
PX_PER_UNIT = W * DPI / UX

INK = "#252423"; MUTED = "#605E5C"; LINE = "#8A8886"
COL = dict(src="#605E5C", lake="#03787C", nb="#5C2D91", lh="#107C10", onto="#CA5010", agent="#0F6CBD")
CHIP = "#243A5E"

def tw(s, size, weight="normal"):
    fp = FontProperties(family=FONT, size=size, weight=weight)
    w, h, d = renderer.get_text_width_height_descent(s, fp, ismath=False)
    return w / PX_PER_UNIT

def wrap(s, width, size, weight="normal", indent=""):
    words = s.split(" "); lines = []; cur = ""
    for w_ in words:
        trial = (cur + " " + w_).strip() if cur else w_
        test = trial if not lines else indent + trial
        if tw(test, size, weight) <= width or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    return [lines[0]] + [indent + l for l in lines[1:]]

BODY = 10.6; LH = 1.95; TITLE = 11.6; HEAD = 3.4; PAD = 1.1

def card(x, ytop, w, title, lines, color, chips=(), dashed=False, sub=None):
    """lines: list of str; a str starting with '• ' is a bullet; '§' prefix = small bold label"""
    inner = w - 2 * PAD
    body = []
    if sub:
        for l in wrap(sub, inner, BODY - 0.4):
            body.append(("sub", l))
    for s in lines:
        if s.startswith("§"):
            for l in wrap(s[1:], inner, BODY, "bold"):
                body.append(("lab", l))
        elif s.startswith("• "):
            for l in wrap(s, inner, BODY, indent="   "):
                body.append(("txt", l))
        else:
            for l in wrap(s, inner, BODY):
                body.append(("txt", l))
    h = HEAD + PAD * 0.9 + len(body) * LH + PAD * 0.6
    y0 = ytop - h
    box = FancyBboxPatch((x, y0), w, h, boxstyle="round,pad=0,rounding_size=0.9",
                         fc="white", ec=color, lw=1.4, ls=(0, (4, 2.5)) if dashed else "-", zorder=2)
    ax.add_patch(box)
    hdr = FancyBboxPatch((x, ytop - HEAD), w, HEAD, boxstyle="round,pad=0,rounding_size=0.9",
                         fc=color, ec=color, lw=1.4, zorder=3)
    ax.add_patch(hdr)
    ax.add_patch(plt.Rectangle((x, ytop - HEAD), w, HEAD * 0.5, fc=color, ec=color, lw=0, zorder=3))
    ax.text(x + PAD, ytop - HEAD / 2, title, color="white", fontsize=TITLE, fontweight="bold",
            va="center", ha="left", zorder=4)
    cx = x + w - PAD
    for c in reversed(chips):
        cw = tw(c, 9.2, "bold") + 1.4
        ax.add_patch(FancyBboxPatch((cx - cw, ytop - HEAD / 2 - 1.0), cw, 2.0,
                     boxstyle="round,pad=0,rounding_size=0.9", fc="white", ec="white", zorder=4))
        ax.text(cx - cw / 2, ytop - HEAD / 2, c, color=color, fontsize=9.2, fontweight="bold",
                ha="center", va="center", zorder=5)
        cx -= cw + 0.6
    yy = ytop - HEAD - PAD * 0.9 - LH * 0.5
    for kind, l in body:
        if kind == "sub":
            ax.text(x + PAD, yy, l, fontsize=BODY - 0.4, color=color, fontstyle="italic", fontweight="bold", va="center", zorder=4)
        elif kind == "lab":
            ax.text(x + PAD, yy, l, fontsize=BODY, color=INK, fontweight="bold", va="center", zorder=4)
        else:
            ax.text(x + PAD, yy, l, fontsize=BODY, color=INK, va="center", zorder=4)
        yy -= LH
    return dict(x=x, y0=y0, ytop=ytop, w=w, h=h, cx=x + w / 2, cy=y0 + h / 2, r=x + w, b=y0)

def arrow(p1, p2, label=None, dashed=False, rad=0.0, lpos=0.5, loff=(0, 0), color=LINE):
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=16, lw=1.7, color=color,
                        connectionstyle=f"arc3,rad={rad}", ls=(0, (4, 2.5)) if dashed else "-",
                        zorder=1, shrinkA=1, shrinkB=1)
    ax.add_patch(a)
    if label:
        lx = p1[0] + (p2[0] - p1[0]) * lpos + loff[0]
        ly = p1[1] + (p2[1] - p1[1]) * lpos + loff[1]
        ax.text(lx, ly, label, fontsize=9.2, color=MUTED, ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none"))

def poly_arrow(pts, label=None, dashed=False, lpt=None, color=LINE):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax.plot(xs[:-1], ys[:-1], color=color, lw=1.7, ls=(0, (4, 2.5)) if dashed else "-", zorder=1, solid_capstyle="round")
    arrow(pts[-2], pts[-1], dashed=dashed, color=color)
    if label and lpt:
        ax.text(lpt[0], lpt[1], label, fontsize=9.2, color=MUTED, ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none"))

# ---------- layout ----------
X = dict(c1=2.0, c2=33.0, c3=62.5, c4=94.0, c5=123.5, c6=153.0)
WD = dict(c1=26.0, c2=25.0, c3=27.0, c4=25.0, c5=25.5, c6=25.0)
TOP = 86.5; GAP = 2.6

# title
ax.text(2.0, 101.6, "Legal ontology hackathon on Microsoft Fabric: solution architecture", fontsize=23, fontweight="bold", color=INK, va="center")
ax.text(2.0, 97.6, "SharePoint know-how and practice finance data joined through a Fabric IQ ontology, with the open-source NOSLegal taxonomy as the shared language",
        fontsize=12.6, color=MUTED, va="center")

# users box top-right
ux, uw = X["c6"], WD["c6"]
ax.add_patch(FancyBboxPatch((ux, 95.6), uw, 7.8, boxstyle="round,pad=0,rounding_size=0.9", fc="#F3F2F1", ec=LINE, lw=1.2, zorder=2))
ax.text(ux + uw / 2, 101.4, "Firm users", fontsize=11.2, fontweight="bold", color=INK, ha="center", va="center", zorder=4)
ax.text(ux + uw / 2, 99.4, "Knowledge, finance and practice teams", fontsize=10.2, color=INK, ha="center", va="center", zorder=4)
ax.text(ux + uw / 2, 97.4, "ask questions in plain English", fontsize=10.2, color=MUTED, ha="center", va="center", zorder=4)

# platform bars
ax.add_patch(FancyBboxPatch((X["c1"], 91.4), WD["c1"], 2.7, boxstyle="round,pad=0,rounding_size=0.8", fc="#EDEBE9", ec="none", zorder=1))
ax.text(X["c1"] + WD["c1"] / 2, 92.75, "Source systems (outside Fabric)", fontsize=10.6, fontweight="bold", color=MUTED, ha="center", va="center")
fx0 = X["c2"]; fx1 = X["c6"] + WD["c6"]
ax.add_patch(FancyBboxPatch((fx0, 91.4), fx1 - fx0, 2.7, boxstyle="round,pad=0,rounding_size=0.8", fc="#E8EBFA", ec="none", zorder=1))
ax.text((fx0 + fx1) / 2, 92.75, "Microsoft Fabric  ·  one workspace per participant on a Fabric capacity  ·  everything stored once in OneLake",
        fontsize=10.6, fontweight="bold", color="#243A5E", ha="center", va="center")

heads = [("c1", "1  Sources", COL["src"]), ("c2", "2  Land in OneLake", COL["lake"]), ("c3", "3  Prepare and enrich", COL["nb"]),
         ("c4", "4  Lakehouses (Delta tables)", COL["lh"]), ("c5", "5  Ontology (Fabric IQ)", COL["onto"]), ("c6", "6  Ask and prove", COL["agent"])]
for k, t, c in heads:
    ax.text(X[k], 89.1, t, fontsize=12.6, fontweight="bold", color=c, va="center")

# ---------- column 1: sources ----------
s1 = card(X["c1"], TOP, WD["c1"], "SharePoint know-how site", [
    "4 document libraries, 74 PDFs",
    "• Terms of Engagement (38)",
    "• Precedent Clauses (12)",
    "• Practice Notes (6)",
    "• Matter Close-out Notes (18)",
    "Owned by the knowledge, risk and matter teams"], COL["src"], sub="Unstructured know-how")
s2 = card(X["c1"], s1["b"] - GAP - 2.0, WD["c1"], "Practice management and finance", [
    "Clients, matters and fee earners",
    "Time entries (hours) and bills (fees billed)",
    "WIP and matter financials by period",
    "Financial calendar: FY runs May to April",
    "Firm sectors and matter markets"], COL["src"], sub="Structured finance data")
s3 = card(X["c1"], s2["b"] - GAP - 2.0, WD["c1"], "NOSLegal taxonomy v4.02", [
    "Sectors, places and work types",
    "Client types carried on each client",
    "Open source, Apache 2.0 licence"], COL["src"], sub="Open-source shared language")

# ---------- column 2: OneLake landing ----------
l1 = card(X["c2"], TOP, WD["c2"], "Files / knowhow", [
    "lh_knowledge: one shortcut per library, read in place, no copy",
    "§Connection identity",
    "• Same tenant: organisational account or workspace identity",
    "• Cross-tenant: service principal with a Key Vault certificate",
    "Fallback: upload the PDFs"], COL["lake"], sub="OneLake shortcut to SharePoint")
l2 = card(X["c2"], s2["ytop"], WD["c2"], "Files / workshop / input", [
    "lh_knowledge, uploaded once",
    "• taxonomy/  NOSLegal CSVs",
    "• finance/  practice and finance extracts",
    "• knowledge/  crosswalk, manifest",
    "• evaluation/  question bank, reference extractions"], COL["lake"], sub="CSV upload")

# ---------- column 3: notebooks ----------
n2 = card(X["c3"], TOP, WD["c3"], "02  Extract know-how", [
    "ai.extract reads the 38 engagement letters straight from PDF",
    "ai.generate_response reads 12 precedents and 18 close-out notes",
    "Scored against the reference extractions; fallback: load them"], COL["nb"], chips=("C1", "C2"), sub="Fabric AI functions")
n1 = card(X["c3"], n2["b"] - GAP, WD["c3"], "01  Load Lakehouses", [
    "Parse NOSLegal files as published",
    "Validate 23 cross-silo references",
    "Write 7 tables to lh_knowledge and 10 to lh_finance"], COL["nb"], sub="Spark notebook (setup)")
n3 = card(X["c3"], n1["b"] - GAP, WD["c3"], "03  Map sectors", [
    "ai.similarity, ai.generate_response, ai.classify",
    "Firm sectors mapped to NOSLegal; markets classified",
    "Writes sector_mappings_ai_proposed"], COL["nb"], chips=("C4",), sub="Fabric AI functions")
n4 = card(X["c3"], n3["b"] - GAP, WD["c3"], "Human in the loop", [
    "Knowledge team approves sector mappings and promotes extracted know-how"], COL["nb"], dashed=True)

# ---------- column 4: lakehouses ----------
h1 = card(X["c4"], TOP, WD["c4"], "lh_knowledge  (12 tables)", [
    "• noslegal_sectors, noslegal_places, noslegal_work_types",
    "• sector_mappings, market maps",
    "• knowhow_documents (SharePoint manifest)",
    "• engagement_terms, matter_applicable_terms",
    "• precedent_clauses, clause_uses, matter_lessons"], COL["lh"], sub="Taxonomy and know-how")
h2 = card(X["c4"], h1["b"] - GAP, WD["c4"], "lh_finance  (10 tables)", [
    "• clients, matters, matter_sectors",
    "• fee_earners, time_entries, bills",
    "• financial_periods, matter_financials",
    "• firm_sectors, firm_markets"], COL["lh"], sub="Practice and finance")

# ---------- column 5: ontology ----------
o1 = card(X["c5"], TOP, WD["c5"], "Legal ontology", [
    "15 entity types, 33 relationship types, bound to Lakehouse tables",
    "§NOSLegal spine",
    "Sector · Place · WorkType",
    "§Business",
    "Client · Matter · FinancialPeriod · MatterFinancials",
    "§Know-how",
    "KnowHowDocument · EngagementTerms · PrecedentClause · ClauseUse · MatterLesson",
    "§Firm pick-lists",
    "FirmSector · FirmMarket · SectorMapping"], COL["onto"], sub="Fabric IQ ontology item (preview)")
o2 = card(X["c5"], o1["b"] - GAP, WD["c5"], "Business rules R1 to R10", [
    "Financial year, fees billed, WIP, fee-cap exposure, primary sector, approved mappings, similar matters"], COL["onto"])
o3 = card(X["c5"], o2["b"] - GAP, WD["c5"], "Explore and test", [
    "Graph view and Ontology agent (Plan mode)",
    "C1 and C2 share one ontology; C4 builds its own"], COL["onto"])

# ---------- column 6: agents ----------
a1 = card(X["c6"], TOP, WD["c6"], "Fabric data agents", [
    "• agent_lakehouses: tables only",
    "• agent_ontology: ontology as source",
    "• agent_ontology_rules: ontology plus rules R1 to R10",
    "Answers in GBP by financial period and cite the document_id"], COL["agent"], sub="Preview runtime")
a2 = card(X["c6"], a1["b"] - GAP - 2.5, WD["c6"], "Azure AI Search", [
    "Optional full-text index of Files/knowhow for narrative questions, added as an extra agent source"], COL["agent"], chips=("C2",), dashed=True, sub="Optional, outside Fabric")
a3 = card(X["c6"], a2["b"] - GAP - 1.5, WD["c6"], "04  Evaluate agents", [
    "Challenge 1 and 2 questions through the data agent evaluation SDK",
    "Accuracy for each agent configuration"], COL["agent"], chips=("C3",), sub="Spark notebook")

lowest = min(c["b"] for c in [s3, l2, n4, h2, o3, a3])
print("lowest card bottom:", round(lowest, 2), file=sys.stderr)

# ---------- arrows ----------
def ov(a, b, frac=0.5, off=0.0):
    hi = min(a["ytop"] - HEAD - 1, b["ytop"] - HEAD - 1); lo = max(a["b"] + 1, b["b"] + 1)
    if hi < lo: print("NO OVERLAP", a["x"], b["x"], file=sys.stderr)
    return lo + (hi - lo) * frac + off
def harrow(a, b, label=None, frac=0.5, off=0.0, dashed=False):
    y = ov(a, b, frac, off)
    arrow((a["r"], y), (b["x"], y), label, dashed=dashed)
    return y

harrow(s1, l1, "shortcut", frac=0.55)
harrow(s2, l2, "CSV", frac=0.6)
arrow((s3["r"], s3["ytop"] - 6), (l2["x"], l2["b"] + 2.5), "CSV", lpos=0.45, rad=0.15)
harrow(l1, n2, "PDFs", frac=0.55)
harrow(l2, n1, "CSVs", frac=0.5)
# notebooks -> lakehouses via a bus
bx = (X["c3"] + WD["c3"] + X["c4"]) / 2
ys_n = [n2["cy"], n1["cy"], n3["cy"]]
for c in (n2, n1, n3):
    ax.plot([c["r"], bx], [c["cy"], c["cy"]], color=LINE, lw=1.7, zorder=1, solid_capstyle="round")
    ax.add_patch(plt.Circle((bx, c["cy"]), 0.35, color=LINE, zorder=1))
yh1 = ov(h1, h1, 0.5); yh2 = h2["cy"]
ax.plot([bx, bx], [min(ys_n + [yh2]), max(ys_n + [yh1])], color=LINE, lw=1.7, zorder=1, solid_capstyle="round")
arrow((bx, yh1), (h1["x"], yh1))
arrow((bx, yh2), (h2["x"], yh2))
ax.text(bx, (yh1 + yh2) / 2 + 4, "write Delta tables", rotation=90, fontsize=9.2, color=MUTED, ha="center", va="center", zorder=6,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none"))
# lakehouses -> ontology
harrow(h1, o1, "bind", frac=0.6)
harrow(h2, o1, "bind", frac=0.5)
# ontology -> agents
harrow(o1, a1, "source", frac=0.7)
# users -> agents
arrow((ux + uw * 0.78, 95.6), (ux + uw * 0.78, a1["ytop"]), None)
# AI search -> agents
arrow((a2["cx"], a2["ytop"]), (a2["cx"], a1["b"]), None, dashed=True)
# evaluate -> agents (right side route)
rx = a1["r"] + 1.3
poly_arrow([(a3["r"], a3["cy"]), (rx, a3["cy"]), (rx, a1["cy"] - 4), (a1["r"], a1["cy"] - 4)])


# ---------- legend and footer ----------
ly = lowest - 4.5
ax.text(2.0, ly, "Challenges:", fontsize=10.6, fontweight="bold", color=INK, va="center")
items = [("C1", "Terms of engagement as data"), ("C2", "Learn from past matters"), ("C3", "Prove it"), ("C4", "One sector language (optional)")]
lx = 2.0 + tw("Challenges:", 10.6, "bold") + 1.5
for c, t in items:
    cw = tw(c, 9.2, "bold") + 1.4
    ax.add_patch(FancyBboxPatch((lx, ly - 1.0), cw, 2.0, boxstyle="round,pad=0,rounding_size=0.9", fc=CHIP, ec=CHIP))
    ax.text(lx + cw / 2, ly, c, fontsize=9.2, fontweight="bold", color="white", ha="center", va="center")
    lx += cw + 0.8
    ax.text(lx, ly, t, fontsize=10.4, color=INK, va="center")
    lx += tw(t, 10.4) + 2.6
ax.text(lx + 1.0, ly, "Dashed box: optional or manual step", fontsize=10.4, color=MUTED, va="center")

ax.plot([2.0, 178.0], [ly - 2.7, ly - 2.7], color="#E1DFDD", lw=1.0)
foot = ("Security: agents query the bound Lakehouses with the asking user's permissions; the shortcut reads SharePoint with the connection identity.   "
        "Data: fully synthetic (fictional firm Contoso Legal LLP).   NOSLegal codes are the join keys across the silos.")
for i, l in enumerate(wrap(foot, 176, 9.8)):
    ax.text(2.0, ly - 4.8 - i * 1.8, l, fontsize=9.8, color=MUTED, va="center")
ymin = ly - 4.8 - (len(wrap(foot, 176, 9.8)) - 1) * 1.8 - 2.6
ax.set_ylim(ymin, UY)
fig.set_size_inches(W, (UY - ymin) / 10.0)

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "images", "legal-ontology-architecture.png")
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
fig.savefig(out, dpi=DPI, facecolor="white")
print("saved", out, file=sys.stderr)
