"""Write the structured CSV inputs (finance + knowledge) for the hackathon pack."""
import os, json
from datetime import date, timedelta
import pandas as pd
import model as M
import gen_finance as G

PACK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FIN = f"{PACK}/data/finance"; KNO = f"{PACK}/data/knowledge"; REF = f"{KNO}/reference_extractions"
for p in (FIN, KNO, REF): os.makedirs(p, exist_ok=True)

SEC = {c: (n, p) for c, n, p in M.SECTORS}
WT = {c: (n, p) for c, n, p in M.WORK_TYPES}
PL = {r[0]: r for r in M.PLACES}
FE = G.FE.set_index("fee_earner_id")
CLIENT = {r[0]: r for r in M.CLIENTS}

PG = {"wkt-tra":"Corporate & Commercial","wkt-enb":"Corporate & Commercial","wkt-fin":"Banking & Finance","wkt-dsp":"Disputes & Investigations",
      "wkt-ivp":"Disputes & Investigations","wkt-grc":"Regulatory","wkt-dev":"Projects & Construction","wkt-dir":"Restructuring"}

def write(df, path):
    df.to_csv(path, index=False, date_format="%Y-%m-%d")

def build():
    te, bills = G.simulate()
    per = G.financial_periods()
    mf = G.matter_financials(te, bills, per)
    # ---------- finance ----------
    clients = pd.DataFrame([dict(client_id=r[0], client_name=r[1], client_type_code=r[2], client_type_name=M.PARTICIPANT_TYPES[r[2]],
                                 primary_sector_code=r[3], crm_firm_sector_code=r[4], domicile_place_code=r[5],
                                 relationship_partner_id=r[6], relationship_partner=FE.loc[r[6], "name"], client_since=r[7],
                                 registered_address=r[8]) for r in M.CLIENTS])
    seq = {}
    mrows, srows = [], []
    for (mid, cid, name, wt, secs, law, fsec, mkt, partner, opened, closed, hours) in M.MATTERS:
        seq[cid] = seq.get(cid, 0) + 1
        mrows.append(dict(matter_id=mid, matter_number=f"{cid}-{seq[cid]:03d}", client_id=cid, matter_name=name, work_type_code=wt,
                          governing_law_code=law, firm_sector_code=fsec, market_code=mkt or None, practice_group=PG[wt.rsplit('-',1)[0]],
                          office=FE.loc[partner, "office"], matter_partner_id=partner, matter_partner=FE.loc[partner, "name"],
                          opened_on=opened, closed_on=closed or None, status="Closed" if closed else "Open",
                          fee_estimate_gbp=M.FEE_ESTIMATES.get(mid)))
        for i, s in enumerate(secs):
            srows.append(dict(matter_id=mid, sector_code=s, is_primary=(i == 0),
                              tag_source="Knowledge team review" if i == 0 else "AI suggested, reviewed by knowledge team"))
    matters = pd.DataFrame(mrows); msec = pd.DataFrame(srows)
    fe = G.FE[["fee_earner_id","name","grade","office","practice_group","standard_rate_gbp","cost_rate_gbp"]]
    te_out = te[["time_entry_id","matter_id","fee_earner_id","work_date","period_id","hours","standard_rate_gbp","time_value_gbp",
                 "cost_gbp","activity","status","bill_id","billed_on","written_off_on"]]
    bills_out = bills.drop(columns=["terms_key"])
    fsec = pd.DataFrame(M.FIRM_SECTORS, columns=["firm_sector_code","firm_sector_name","description","status","valid_from","valid_to"])
    fmkt = pd.DataFrame(M.FIRM_MARKETS, columns=["market_code","market_name","description","market_kind"])
    for df, n in [(clients,"clients"),(matters,"matters"),(msec,"matter_sectors"),(fe,"fee_earners"),(te_out,"time_entries"),
                  (bills_out,"bills"),(per,"financial_periods"),(mf,"matter_financials"),(fsec,"firm_sectors"),(fmkt,"firm_markets")]:
        write(df, f"{FIN}/{n}.csv")
    # ---------- knowledge: crosswalks ----------
    sm = pd.DataFrame([dict(mapping_id=f"SM{i:03d}", firm_sector_code=f, noslegal_sector_code=n, match_type=t, is_primary=p,
                            confidence=c, status=s, rationale=r, proposed_by="Knowledge team",
                            reviewed_by="Knowledge team and BD" if s == "Approved" else None,
                            reviewed_on="2026-09-30" if s == "Approved" else None)
                       for i, (f, n, t, p, c, s, r) in enumerate(M.SECTOR_MAP, 1)])
    write(sm, f"{KNO}/sector_mappings.csv")
    write(pd.DataFrame(M.MARKET_PLACE_MAP, columns=["market_code","place_code"]), f"{KNO}/market_place_map.csv")
    write(pd.DataFrame(M.MARKET_SECTOR_MAP, columns=["market_code","sector_code"]), f"{KNO}/market_sector_map.csv")
    return dict(te=te, bills=bills, per=per, mf=mf, clients=clients, matters=matters, msec=msec, fe=fe, sm=sm, fsec=fsec, fmkt=fmkt)

if __name__ == "__main__":
    out = build()
    for k, v in out.items(): print(k, len(v))
    # referential checks
    secs = set(c for c, _, _ in M.SECTORS); wts = set(c for c, _, _ in M.WORK_TYPES); pls = set(r[0] for r in M.PLACES)
    assert set(out["msec"].sector_code) <= secs, set(out["msec"].sector_code) - secs
    assert set(out["clients"].primary_sector_code) <= secs
    assert set(out["matters"].work_type_code) <= wts
    assert set(out["matters"].governing_law_code) <= pls, set(out["matters"].governing_law_code) - pls
    assert set(out["clients"].domicile_place_code) <= pls
    assert set(out["sm"].noslegal_sector_code) <= secs
    assert set(r[1] for r in M.MARKET_PLACE_MAP) <= pls and set(r[1] for r in M.MARKET_SECTOR_MAP) <= secs
    assert out["msec"].groupby("matter_id").is_primary.sum().eq(1).all()
    print("reference checks passed")
