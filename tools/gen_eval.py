"""Compute ground-truth answers for the hackathon question bank from the generated data."""
import os
from datetime import date
import pandas as pd
import model as M

PACK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FIN = f"{PACK}/data/finance"; KNO = f"{PACK}/data/knowledge"; REF = f"{PACK}/evaluation/reference_extractions"
EV = f"{PACK}/evaluation"; os.makedirs(EV, exist_ok=True)
rd = lambda p, **k: pd.read_csv(p, **k)
SECN = {c: n for c, n, _ in M.SECTORS}; SECP = {c: p for c, _, p in M.SECTORS}
WTN = {c: n for c, n, _ in M.WORK_TYPES}; PLN = {r[0]: r[1] for r in M.PLACES}
FSN = {r[0]: r[1] for r in M.FIRM_SECTORS}

def L1(code):
    while SECP.get(code) and SECP[code] != "sec":
        code = SECP[code]
    return code

def gbp(v): return f"£{v:,.0f}"

def to_md(df):
    cols = list(df.columns)
    esc = lambda v: str(v).replace("|", "/").replace("\n", " ")
    lines = ["| " + " | ".join(esc(c) for c in cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    lines += ["| " + " | ".join(esc(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)

def load():
    D = {n: rd(f"{FIN}/{n}.csv") for n in ["clients","matters","matter_sectors","bills","time_entries","financial_periods","matter_financials","firm_sectors","firm_markets"]}
    D.update({n: rd(f"{KNO}/{n}.csv") for n in ["sector_mappings","market_place_map","market_sector_map","knowhow_documents"]})
    D.update({n: rd(f"{REF}/{n}.csv") for n in ["engagement_terms","precedent_clauses","clause_uses","matter_lessons"]})
    return D

def applicable_terms(D):
    et = D["engagement_terms"]; m = D["matters"][["matter_id","client_id"]]
    spec = et[et.matter_id.notna()].set_index("matter_id")
    fw = et[et.matter_id.isna()].set_index("client_id")
    rows = []
    for r in m.itertuples():
        t = spec.loc[r.matter_id] if r.matter_id in spec.index else fw.loc[r.client_id]
        rows.append(dict(matter_id=r.matter_id, terms_id=t.terms_id, **{k: t[k] for k in ["fee_arrangement","discount_pct","fee_cap_gbp","billing_frequency","governing_law_code","liability_cap_gbp"]}))
    return pd.DataFrame(rows)

def answers(D):
    Q = []; md = ["# Expected answers (ground truth)\n", f"All answers are computed from the fictional Contoso Legal LLP data. As-of date: **{M.AS_OF:%d %B %Y}** (end of FY27 P07). Financial year runs 1 May to 30 April. Amounts in GBP, rounded to the nearest pound.\n"]
    b = D["bills"].merge(D["financial_periods"][["period_id","fiscal_year","fiscal_quarter","period_number"]], on="period_id")
    prim = D["matter_sectors"][D["matter_sectors"].is_primary].set_index("matter_id").sector_code
    mt = D["matters"].set_index("matter_id")
    parts = {}                                  # markdown per question, written in question_id order (Challenge 1, then 3)
    def add(qid, ch, q, ans, table=None, rule="", note=""):
        Q.append(dict(question_id=qid, challenge=ch, question=q, expected_answer=ans, tests_business_rule=rule, notes=note))
        p = parts[qid] = [f"\n## {qid} - {q}\n\n**Expected answer:** {ans}\n"]
        if rule: p.append(f"\n*Business rule tested:* {rule}\n")
        if table is not None: p.append("\n" + to_md(table) + "\n")
    # ---------------- Challenge 3 (optional): one sector language ----------------
    fy26 = b[b.fiscal_year == "FY26"].copy(); fy26["primary_sector"] = fy26.matter_id.map(prim); fy26["l1"] = fy26.primary_sector.map(L1)
    t = fy26.groupby("l1").fees_billed_gbp.sum().sort_values(ascending=False).reset_index()
    t["NOSLegal sector"] = t.l1.map(SECN); t["Fees billed FY26"] = t.fees_billed_gbp.map(gbp)
    add("Q301","3 Sector alignment","What were total fees billed in FY26, by the primary NOSLegal top-level sector of each matter? Rank from highest to lowest.",
        "; ".join(f"{SECN[r.l1]} {gbp(r.fees_billed_gbp)}" for r in t.itertuples()) + f". Total {gbp(t.fees_billed_gbp.sum())}.",
        t[["l1","NOSLegal sector","Fees billed FY26"]].rename(columns={"l1":"Code"}),
        "R1 financial year; R5 report by primary sector only (no double counting)")
    sm = D["sector_mappings"]; ap = sm[sm.status == "Approved"]
    g = ap.groupby("firm_sector_code").noslegal_sector_code.apply(list); g = g[g.map(len) > 1]
    t = pd.DataFrame([dict(firm_sector=FSN[k], noslegal=", ".join(f"{SECN[c]} ({c})" for c in v)) for k, v in g.items()])
    add("Q302","3 Sector alignment","Which of our firm sectors map to more than one NOSLegal sector in the approved crosswalk? List the NOSLegal sectors for each.",
        f"{len(g)} firm sectors: " + "; ".join(f"{FSN[k]} -> {len(v)} NOSLegal sectors" for k, v in g.items()) + ".", t, "R6 use Approved mappings only")
    t = D["matters"][D["matters"].firm_sector_code == "FS11"][["matter_id","matter_name","opened_on"]].copy()
    t["primary_sector"] = t.matter_id.map(lambda m: f"{SECN[prim[m]]} ({prim[m]})")
    add("Q303","3 Sector alignment","Which matters are recorded under the legacy Transport & Logistics firm sector, and what is the primary NOSLegal sector of each?",
        "; ".join(f"{r.matter_id} {r.matter_name} - {r.primary_sector}" for r in t.itertuples()) + ". Transport & Logistics was merged into Infrastructure & Projects on 1 May 2025.", t)
    hm = [m for m, s in prim.items() if s == "sec-hos-1"]
    t = fy26[fy26.matter_id.isin(hm)].groupby("matter_id").fees_billed_gbp.sum().reindex(hm, fill_value=0).reset_index()
    t["matter_name"] = t.matter_id.map(mt.matter_name); t["firm_sector"] = t.matter_id.map(lambda m: FSN[mt.loc[m, "firm_sector_code"]])
    by_fs = t.groupby("firm_sector").fees_billed_gbp.sum()
    t["fees_billed_FY26"] = t.fees_billed_gbp.map(gbp)
    add("Q304","3 Sector alignment","How much did we bill in FY26 for matters whose primary NOSLegal sector is Hotels and accommodation services, and under which firm sectors were those matters recorded?",
        f"{gbp(t.fees_billed_gbp.sum())} in total, split " + " and ".join(f"{k} {gbp(v)}" for k, v in by_fs.items()) + " - the same NOSLegal sector is recorded under two different firm sectors.",
        t[["matter_id","matter_name","firm_sector","fees_billed_FY26"]], "R1 financial year; R5 primary sector")
    t = D["matters"][D["matters"].firm_sector_code == "FS99"][["matter_id","matter_name"]].copy()
    def suggest(sec):
        cands = ap[ap.noslegal_sector_code.isin([sec, SECP[sec]])]
        cands = cands[cands.firm_sector_code.map(lambda f: dict((r[0], r[3]) for r in M.FIRM_SECTORS)[f]) == "Active"]
        return ", ".join(FSN[f] for f in cands.firm_sector_code.unique())
    t["primary_sector"] = t.matter_id.map(lambda m: f"{SECN[prim[m]]} ({prim[m]})"); t["suggested_firm_sector"] = t.matter_id.map(lambda m: suggest(prim[m]))
    add("Q305","3 Sector alignment","Which matters were opened as General / Unassigned, and which NOSLegal sector and active firm sector should they carry?",
        "; ".join(f"{r.matter_id} {r.matter_name}: {r.primary_sector}, firm sector {r.suggested_firm_sector}" for r in t.itertuples()) + ".", t, "R6; R7")
    mp = D["market_place_map"].groupby("market_code").place_code.apply(lambda s: ", ".join(s))
    fm = D["firm_markets"]; t = fm[fm.market_kind == "Place"][["market_code","market_name"]].copy(); t["place_codes"] = t.market_code.map(mp)
    add("Q306","3 Sector alignment","Which matter markets are places rather than sectors, and which NOSLegal place codes do they map to?",
        "; ".join(f"{r.market_name} -> {r.place_codes}" for r in t.itertuples()) + ". Renewables, Real Estate Funds and Public Sector are sectors; Private Capital is a client segment; Data Centres is a cross-sector theme.",
        t, "R7 a market is not a sector")
    ms = D["matter_sectors"]; op = D["matters"][D["matters"].status == "Open"].matter_id
    multi = ms[ms.matter_id.isin(op)].groupby("matter_id").filter(lambda g: len(g) > 1)
    t = multi.groupby("matter_id").apply(lambda g: pd.Series(dict(primary=SECN[g[g.is_primary].sector_code.iloc[0]],
            secondary=", ".join(SECN[s] for s in g[~g.is_primary].sector_code)))).reset_index()
    t.insert(1, "matter_name", t.matter_id.map(mt.matter_name))
    add("Q307","3 Sector alignment","Which open matters span more than one NOSLegal sector? Show the primary and secondary sectors.",
        f"{len(t)} open matters: " + ", ".join(t.matter_id) + ".", t)
    ytd = b[(b.period_number <= 7) & b.fiscal_year.isin(["FY26","FY27"])].copy()
    ytd["firm_sector"] = ytd.matter_id.map(lambda m: FSN[mt.loc[m, "firm_sector_code"]])
    t = ytd.pivot_table(index="firm_sector", columns="fiscal_year", values="fees_billed_gbp", aggfunc="sum", fill_value=0).reset_index()
    t["change"] = t.FY27 - t.FY26
    tot26, tot27 = t.FY26.sum(), t.FY27.sum()
    tt = t.copy()
    for c in ("FY26","FY27","change"): tt[c] = tt[c].map(gbp)
    add("Q308","3 Sector alignment","Compare fees billed in periods P01 to P07 of FY27 with the same periods of FY26, by firm sector.",
        f"P01-P07 total FY27 {gbp(tot27)} vs FY26 {gbp(tot26)} ({(tot27/tot26-1)*100:+.1f}%). FY27 P01-P07 is 1 May to 30 November 2026.", tt, "R1 financial year and periods")
    # ---------------- Challenge 1: terms of engagement ----------------
    at = applicable_terms(D)
    te = D["time_entries"]
    asof = M.AS_OF.isoformat()
    billed = D["bills"].groupby("matter_id").fees_billed_gbp.sum()
    wip = te[(te.status == "WIP")].groupby("matter_id").time_value_gbp.sum()
    cap = at[(at.fee_arrangement == "Capped fee")].merge(D["matters"][["matter_id","matter_name","status"]], on="matter_id")
    cap["fees_billed_to_date"] = cap.matter_id.map(billed).fillna(0); cap["wip"] = cap.matter_id.map(wip).fillna(0)
    cap["exposure"] = cap.fees_billed_to_date + cap.wip; cap["pct_used"] = (cap.exposure / cap.fee_cap_gbp * 100).round(1)
    t = cap[(cap.status == "Open")].sort_values("pct_used", ascending=False)
    flag = t[t.pct_used >= 90]
    tt = t[["matter_id","matter_name","fee_cap_gbp","fees_billed_to_date","wip","exposure","pct_used"]].copy()
    for c in ("fee_cap_gbp","fees_billed_to_date","wip","exposure"): tt[c] = tt[c].map(gbp)
    add("Q101","1 Terms and past matters","As at 30 November 2026 (end of FY27 P07), which open capped-fee matters have used at least 90% of their fee cap? Show the cap, fees billed to date, WIP and the percentage used.",
        "; ".join(f"{r.matter_id} {r.matter_name}: cap {gbp(r.fee_cap_gbp)}, billed {gbp(r.fees_billed_to_date)}, WIP {gbp(r.wip)}, {r.pct_used}% used{' (over cap)' if r.pct_used > 100 else ''}" for r in flag.itertuples()) + ". Other open capped matters are below 90%.",
        tt, "R4 fee cap exposure = fees billed + WIP; at risk >= 90%; terms precedence (matter-specific over framework)")
    q = at[at.billing_frequency == "Quarterly"]
    qc = D["engagement_terms"][(D["engagement_terms"].billing_frequency == "Quarterly")].client_id.unique()
    old = te[(te.status == "WIP") & (te.work_date <= "2026-10-31")].groupby("matter_id").time_value_gbp.sum()
    t = q.merge(D["matters"][["matter_id","matter_name","client_id","status"]], on="matter_id")
    t = t[t.status == "Open"].copy(); t["unbilled_to_31_Oct"] = t.matter_id.map(old).fillna(0)
    t["client"] = t.client_id.map(dict((r[0], r[1]) for r in M.CLIENTS))
    late = t[t.unbilled_to_31_Oct > 0]
    tt = t[["client","matter_id","matter_name","unbilled_to_31_Oct"]].copy(); tt["unbilled_to_31_Oct"] = tt.unbilled_to_31_Oct.map(gbp)
    add("Q102","1 Terms and past matters","Which clients have quarterly billing in their terms of engagement, and which of their open matters still had unbilled work dated on or before 31 October 2026 at 30 November 2026? How much?",
        "Quarterly billing: " + ", ".join(dict((r[0], r[1]) for r in M.CLIENTS)[c] for c in qc) + ". Behind terms: " +
        "; ".join(f"{r.matter_id} {r.matter_name} ({r.client}) {gbp(r.unbilled_to_31_Oct)}" for r in late.itertuples()) + ".", tt,
        "R3 WIP definition; R1 quarters; terms precedence")
    w = D["engagement_terms"][(D["engagement_terms"].client_id == "CL003") & D["engagement_terms"].matter_id.isna()].iloc[0]
    add("Q103","1 Terms and past matters","What liability cap, governing law and billing frequency did we agree with Woodgrove Bank?",
        f"Liability cap {gbp(w.liability_cap_gbp)}; governed by the law of {PLN[w.governing_law_code]} ({w.governing_law_code}); billed {w.billing_frequency.lower()} with payment in {w.payment_terms_days} days; {w.fee_arrangement.lower()} with a {w.discount_pct:g}% discount (framework terms {w.terms_id}, document {w.document_id}).",
        None, "Document-derived attributes cited to source")
    sc = at[at.governing_law_code == "GB-SCT"].merge(D["matters"][["matter_id","matter_name"]], on="matter_id")
    sc["fees_FY26"] = sc.matter_id.map(fy26.groupby("matter_id").fees_billed_gbp.sum()).fillna(0)
    tt = sc[["terms_id","matter_id","matter_name","fees_FY26"]].copy(); tot = tt.fees_FY26.sum(); tt["fees_FY26"] = tt.fees_FY26.map(gbp)
    add("Q104","1 Terms and past matters","Which matters are covered by engagement terms governed by Scots law, and what were total fees billed on them in FY26?",
        f"{len(sc)} matters ({', '.join(sc.matter_id)}); FY26 fees billed {gbp(tot)}.", tt, "R10 governing law codes; terms precedence")
    et = D["engagement_terms"]; dsc = et[et.fee_arrangement == "Discounted hourly rates"]
    mx = dsc.discount_pct.max(); who = dsc[dsc.discount_pct == mx]
    add("Q105","1 Terms and past matters","What is the average discount across engagements on discounted hourly rates, and which clients have the largest discount?",
        f"Average {dsc.discount_pct.mean():.2f}% across {len(dsc)} engagements; largest {mx:g}% for " + " and ".join(dict((r[0], r[1]) for r in M.CLIENTS)[c] for c in who.client_id) + ".")
    est = D["matters"][["matter_id","matter_name","fee_estimate_gbp"]].merge(at[["matter_id","fee_cap_gbp","fee_arrangement"]], on="matter_id")
    diff = est[(est.fee_arrangement == "Capped fee") & est.fee_estimate_gbp.notna() & (est.fee_estimate_gbp != est.fee_cap_gbp)]
    tt = diff[["matter_id","matter_name","fee_estimate_gbp","fee_cap_gbp"]].copy()
    for c in ("fee_estimate_gbp","fee_cap_gbp"): tt[c] = tt[c].map(gbp)
    add("Q106","1 Terms and past matters","Which capped-fee matters have a fee estimate in the practice management system that differs from the fee cap in their terms of engagement?",
        "; ".join(f"{r.matter_id} estimate {gbp(r.fee_estimate_gbp)} vs cap {gbp(r.fee_cap_gbp)}" for r in diff.itertuples()) + ".", tt, "Data quality across knowledge and finance")
    # ---------------- Challenge 1: past matters ----------------
    hrs = te.groupby("matter_id").hours.sum(); fees = D["bills"].groupby("matter_id").fees_billed_gbp.sum()
    cu = D["clause_uses"].merge(D["precedent_clauses"][["clause_id","clause_type","title"]], on="clause_id")
    ls = D["matter_lessons"]
    cl = D["matters"][(D["matters"].status == "Closed") & (D["matters"].work_type_code == "wkt-tra-1")]
    sim = cl[cl.matter_id.map(prim) == "sec-ens-2"]
    rows = []
    for r in sim.itertuples():
        rows.append(dict(matter_id=r.matter_id, matter_name=r.matter_name, governing_law=r.governing_law_code, hours=round(hrs[r.matter_id], 1),
                         fees_billed=gbp(fees[r.matter_id]),
                         positions="; ".join(f"{x.clause_type} {x.clause_id} ({x.agreed_position})" for x in cu[cu.matter_id == r.matter_id].itertuples()),
                         lessons=" | ".join(f"{x.lesson_category}: {x.lesson_text}" for x in ls[ls.matter_id == r.matter_id].itertuples())))
    t = pd.DataFrame(rows)
    add("Q107","1 Terms and past matters","We have a new instruction: an M&A deal in the renewable electricity sector governed by Scots law. Which closed matters are most similar, and what were their total hours and fees billed, the clause positions agreed and the lessons learned?",
        "; ".join(f"{r.matter_id} {r.matter_name}: {r.hours} hours, {r.fees_billed} billed; {r.positions}" for r in t.itertuples()) + ". Lessons: grid and Scots title diligence ~30% of effort; involve Scots property early; build long-stop flexibility.",
        t, "R9 similar matters = same primary NOSLegal sector and work type; same governing law is a stronger match")
    adj = D["matters"][(D["matters"].status == "Closed") & (D["matters"].work_type_code == "wkt-dsp-4") & (D["matters"].governing_law_code == "GB-EAW")]
    adj = adj[adj.matter_id.map(lambda m: L1(prim[m])) == "sec-csn"]
    t = pd.DataFrame([dict(matter_id=r.matter_id, matter_name=r.matter_name, hours=round(hrs[r.matter_id], 1), fees_billed=round(fees[r.matter_id], 0),
                           lessons=" | ".join(f"{x.lesson_category}: {x.lesson_text}" for x in ls[ls.matter_id == r.matter_id].itertuples())) for r in adj.itertuples()])
    add("Q108","1 Terms and past matters","For construction adjudications (determinative resolution) governed by the law of England and Wales, what were the average hours and fees billed per closed matter, and what lessons were recorded?",
        f"{len(t)} closed matters ({', '.join(t.matter_id)}); average {t.hours.mean():.1f} hours and {gbp(t.fees_billed.mean())} fees billed per matter. Lessons: instruct the delay expert before the notice; anticipate jurisdiction challenges; price at 200-260 hours.",
        t.assign(fees_billed=t.fees_billed.map(gbp)), "R9; NOSLegal hierarchy (Building and Infrastructure roll up to Construction)")
    fb = cu[cu.agreed_position == "Fallback"].groupby("clause_type").matter_id.agg(["count", lambda s: ", ".join(sorted(s))]).reset_index()
    fb.columns = ["clause_type","fallback_uses","matters"]; fb = fb.sort_values("fallback_uses", ascending=False)
    add("Q109","1 Terms and past matters","Which precedent clause types most often ended at the fallback position in past matters?",
        "; ".join(f"{r.clause_type} {r.fallback_uses}" for r in fb.itertuples()) + ".", fb)
    ws = cu[cu.clause_id.str.startswith("PC-WAR-SC")][["matter_id","clause_id","agreed_position"]].copy(); ws.insert(1, "matter_name", ws.matter_id.map(mt.matter_name))
    add("Q110","1 Terms and past matters","Which closed matters used the Scots law warranty limitations precedent, and which position was agreed on each?",
        "; ".join(f"{r.matter_id} {r.matter_name}: {r.agreed_position}" for r in ws.itertuples()) + ".", ws)
    st = ls[ls.lesson_category == "Staffing"].copy(); st["sector"] = st.matter_id.map(lambda m: SECN[prim[m]]); st["matter_name"] = st.matter_id.map(mt.matter_name)
    add("Q111","1 Terms and past matters","What lessons have we recorded about staffing on closed matters, and in which sectors?",
        f"{len(st)} staffing lessons across {st.sector.nunique()} sectors: " + "; ".join(f"{r.matter_id} ({r.sector})" for r in st.itertuples()) + ".",
        st[["matter_id","matter_name","sector","lesson_text"]])
    qb = pd.DataFrame(Q).sort_values("question_id", kind="stable").reset_index(drop=True)
    for qid in sorted(parts): md += parts[qid]
    qb.to_csv(f"{EV}/question_bank.csv", index=False)
    qb[["question","expected_answer"]].to_csv(f"{EV}/evaluation_input.csv", index=False)
    open(f"{EV}/expected_answers.md", "w").write("\n".join(md))
    return qb

if __name__ == "__main__":
    qb = answers(load())
    for r in qb.itertuples(): print(r.question_id, "|", r.expected_answer[:400]); print()
