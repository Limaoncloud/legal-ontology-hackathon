"""Simulate time recording, billing and the matter x financial-period fact for Contoso Legal LLP."""
import math, random, calendar
from datetime import date, timedelta
import numpy as np
import pandas as pd
import model as M

AS_OF = M.AS_OF

def fy_info(d):
    fy = d.year + 1 if d.month >= 5 else d.year
    pn = (d.month - 5) % 12 + 1
    q = (pn - 1) // 3 + 1
    return fy, pn, q

def period_id(d):
    fy, pn, _ = fy_info(d)
    return f"FY{fy % 100:02d}-P{pn:02d}"

def month_end(d):
    return date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])

def add_months(d, n):
    y, m = d.year + (d.month - 1 + n) // 12, (d.month - 1 + n) % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))

def financial_periods():
    rows, d = [], date(2024, 5, 1)
    while d <= date(2027, 4, 1):
        fy, pn, q = fy_info(d)
        rows.append(dict(period_id=period_id(d), fiscal_year=f"FY{fy % 100:02d}", fiscal_year_start=date(fy - 1, 5, 1),
                         fiscal_quarter=f"FY{fy % 100:02d}-Q{q}", period_number=pn, period_name=d.strftime("%b %Y"),
                         start_date=d, end_date=month_end(d), is_closed=month_end(d) <= AS_OF))
        d = add_months(d, 1)
    return pd.DataFrame(rows)

def d(s):
    return date.fromisoformat(s) if s else None

FE = pd.DataFrame(M.FEE_EARNERS, columns=["fee_earner_id","name","grade","office","practice_group"])
FE["standard_rate_gbp"] = [M.RATES[g][0 if o in M.BAND_A else 1] for g, o in zip(FE.grade, FE.office)]
FE["cost_rate_gbp"] = (FE.standard_rate_gbp * np.where(FE.grade == "Partner", 0.38, 0.45)).round(0)
FE["region"] = FE.office.map(M.REGION)

ACTIVITIES = {
 "wkt-tra":["Due diligence","Drafting","Negotiation","Client call","Completion mechanics"],
 "wkt-fin":["Drafting","Conditions precedent","Negotiation","Security package","Completion mechanics"],
 "wkt-dsp":["Pleadings","Disclosure","Witness evidence","Hearing preparation","Advice"],
 "wkt-ivp":["Fact finding","Interviews","Regulator correspondence","Advice"],
 "wkt-grc":["Research","Advice","Correspondence","Meeting"],
 "wkt-dev":["Drafting","Negotiation","Technical meeting","Advice"],
 "wkt-enb":["Advice","Drafting","Meeting"],
}

def team_for(partner_id, rng):
    p = FE.set_index("fee_earner_id").loc[partner_id]
    pool = FE[(FE.region == p.region) & (FE.fee_earner_id != partner_id)]
    if len(pool[pool.grade != "Partner"]) < 2:
        pool = pd.concat([pool, FE[(FE.office == "London")]])
    pool = pool[pool.grade != "Partner"].drop_duplicates("fee_earner_id")
    def pick(grades, k=1):
        c = pool[pool.grade.isin(grades)]
        if c.empty: c = FE[(FE.office == "London") & FE.grade.isin(grades)]
        ids = list(c.fee_earner_id)
        rng.shuffle(ids)
        return ids[:k]
    return {"partner":[partner_id], "senior":pick(["Legal Director","Senior Associate"]),
            "associate":pick(["Associate"], 2), "junior":pick(["Trainee","Paralegal"])}

SHARES = {"partner":0.15, "senior":0.30, "associate":0.35, "junior":0.20}

def applicable_toe(mid, cid):
    key = mid if mid in M.TOE else cid
    a = M.TOE[key]
    return key, dict(arrangement=a[0], discount=a[1], cap=a[2], fixed=a[3], blended=a[4], billing=a[5],
                     pay_days=a[6], liability=a[7], law=a[8], effective=a[9])

def simulate():
    rate = FE.set_index("fee_earner_id").standard_rate_gbp.to_dict()
    cost = FE.set_index("fee_earner_id").cost_rate_gbp.to_dict()
    entries, bills = [], []
    te_n, bill_n = 0, 0
    for (mid, cid, name, wt, secs, law, fsec, mkt, partner, opened, closed, hours) in M.MATTERS:
        rng = random.Random(int(mid[1:]) * 7919 + 7)
        nprng = np.random.default_rng(int(mid[1:]) * 97)
        o, c = d(opened), d(closed)
        end = c or AS_OF
        days = pd.bdate_range(o, end).date
        t = np.linspace(0, 1 if c else 0.65, len(days))
        w = 0.35 + np.sin(np.pi * t) ** 1.2
        w = w / w.sum()
        team = team_for(partner, rng)
        roles = {r: ids for r, ids in team.items() if ids}
        tot_share = sum(SHARES[r] for r in roles)
        acts = ACTIVITIES[wt.rsplit("-", 1)[0] if wt.count("-") == 2 else wt]
        m_entries = []
        for role, ids in roles.items():
            h_role = hours * SHARES[role] / tot_share
            for fe in ids:
                h = h_role / len(ids)
                n = max(1, int(round(h / 2.3)))
                idx = nprng.choice(len(days), size=n, replace=True, p=w)
                parts = nprng.dirichlet(np.ones(n) * 3) * h
                for i, hp in zip(idx, parts):
                    hh = max(0.1, round(hp, 1))
                    m_entries.append([mid, fe, days[i], hh, rng.choice(acts)])
        df = pd.DataFrame(m_entries, columns=["matter_id","fee_earner_id","work_date","hours","activity"])
        # exact hours total
        drift = round(hours - df.hours.sum(), 1)
        df.loc[df.index[-1], "hours"] = max(0.1, round(df.loc[df.index[-1], "hours"] + drift, 1))
        df["standard_rate_gbp"] = df.fee_earner_id.map(rate)
        if mid in M.TARGET_VALUE:
            target = M.TARGET_VALUE[mid]
            f = target / (df.hours * df.standard_rate_gbp).sum()
            df["hours"] = (df.hours * f).round(1).clip(lower=0.1)
            gap = target - (df.hours * df.standard_rate_gbp).sum()
            j = df.standard_rate_gbp.idxmin()
            df.loc[j, "hours"] = max(0.1, round(df.loc[j, "hours"] + gap / df.loc[j, "standard_rate_gbp"], 1))
        df["time_value_gbp"] = (df.hours * df.standard_rate_gbp).round(2)
        df["cost_gbp"] = (df.hours * df.fee_earner_id.map(cost)).round(2)
        df = df.sort_values(["work_date","fee_earner_id"]).reset_index(drop=True)
        df["bill_id"], df["billed_on"], df["written_off_on"] = None, None, None
        # ---- billing ----
        key, toe = applicable_toe(mid, cid)
        windows = []  # (bill_date, cutoff, kind)
        if toe["billing"] == "Monthly":
            m0 = date(o.year, o.month, 1)
            while m0 <= end:
                cutoff = month_end(m0)
                if c and cutoff > c: cutoff = c
                windows.append((add_months(date(m0.year, m0.month, 7), 1), cutoff, "time"))
                m0 = add_months(m0, 1)
        elif toe["billing"] == "Quarterly":
            m0 = date(o.year, o.month, 1)
            while m0 <= end:
                if m0.month in (7, 10, 1, 4):
                    cutoff = month_end(m0)
                    if c and cutoff >= c:
                        break
                    windows.append((add_months(date(m0.year, m0.month, 7), 1), cutoff, "time"))
                m0 = add_months(m0, 1)
            if c: windows.append((c + timedelta(days=10), c, "time"))
        elif toe["billing"] == "On completion":
            if c: windows.append((c + timedelta(days=14), c, "time"))
        elif toe["billing"] == "Milestones":
            mdate = o + timedelta(days=int((end - o).days * 0.45))
            windows.append((mdate, mdate, "fixed50"))
            if c: windows.append((c + timedelta(days=7), c, "fixed50"))
        billed_total = 0.0
        for bdate, cutoff, kind in windows:
            if bdate > AS_OF or M.SKIP_BILLS.get(mid) == bdate:
                continue
            mask = df.bill_id.isna() & df.written_off_on.isna() & (df.work_date <= cutoff)
            sel = df[mask]
            if kind == "time" and sel.empty:
                continue
            if toe["arrangement"] == "Capped fee":
                remaining = toe["cap"] - billed_total
                if remaining <= 0.5:
                    continue
                cum = sel.time_value_gbp.cumsum()
                take = sel[cum.shift(fill_value=0) < remaining]
                tv = take.time_value_gbp.sum()
                fees = min(tv, remaining)
                sel = take
            elif toe["arrangement"] == "Fixed fee":
                tv = sel.time_value_gbp.sum()
                fees = toe["fixed"] * 0.5
            elif toe["arrangement"] == "Blended rate":
                tv = sel.time_value_gbp.sum()
                fees = sel.hours.sum() * toe["blended"]
            else:
                tv = sel.time_value_gbp.sum()
                fees = tv * (1 - toe["discount"] / 100)
            bill_n += 1
            bid = f"B{bill_n:05d}"
            df.loc[sel.index, "bill_id"] = bid
            df.loc[sel.index, "billed_on"] = bdate
            fees = round(fees, 2)
            billed_total += fees
            disb = round(fees * rng.uniform(0.002, 0.02 if wt.startswith("wkt-dsp") else 0.008), 2)
            vat = round((fees + disb) * 0.2, 2) if dict((r[0], r[5]) for r in M.CLIENTS)[cid] == "GB" else 0.0
            due = bdate + timedelta(days=toe["pay_days"])
            paid = due + timedelta(days=rng.randint(-12, 28))
            if mid in ("M0032", "M0042") and bdate >= date(2026, 9, 1):
                paid = None  # slow payers (overdue)
            if paid and paid > AS_OF: paid = None
            bills.append(dict(bill_id=bid, matter_id=mid, bill_date=bdate, period_id=period_id(bdate),
                              fees_billed_gbp=fees, time_value_billed_gbp=round(tv, 2), write_down_gbp=round(tv - fees, 2),
                              disbursements_gbp=disb, vat_gbp=vat, total_gbp=round(fees + disb + vat, 2),
                              due_date=due, paid_date=paid, terms_key=key))
        if c:
            left = df.bill_id.isna()
            # unbilled time on a closed matter: written off at closure (capped matters) unless a later bill is pending
            pending = any(b > AS_OF for b, _, _ in windows)
            if left.any() and not pending:
                df.loc[left, "written_off_on"] = c
        entries.append(df)
    te = pd.concat(entries, ignore_index=True)
    te.insert(0, "time_entry_id", [f"T{i:06d}" for i in range(1, len(te) + 1)])
    te["period_id"] = te.work_date.map(period_id)
    te["status"] = np.where(te.bill_id.notna(), "Billed", np.where(te.written_off_on.notna(), "Written off", "WIP"))
    return te, pd.DataFrame(bills)

def matter_financials(te, bills, periods):
    rows = []
    pend = periods.set_index("period_id").end_date.to_dict()
    for mid, g in te.groupby("matter_id"):
        b = bills[bills.matter_id == mid]
        first = g.work_date.min()
        for pid, pe in pend.items():
            if pe < date(first.year, first.month, 1) or pe > month_end(AS_OF):
                continue
            ps = date(pe.year, pe.month, 1)
            inper = g[(g.work_date >= ps) & (g.work_date <= pe)]
            bp = b[(b.bill_date >= ps) & (b.bill_date <= pe)]
            wo = g[g.written_off_on.notna() & g.written_off_on.map(lambda x: x is not None and ps <= x <= pe)]
            wip = g[(g.work_date <= pe) & g.billed_on.map(lambda x: x is None or x > pe)
                    & g.written_off_on.map(lambda x: x is None or x > pe)]
            r = dict(matter_period_id=f"{mid}|{pid}", matter_id=mid, period_id=pid,
                     hours_recorded=round(inper.hours.sum(), 1), time_value_recorded_gbp=round(inper.time_value_gbp.sum(), 2),
                     cost_of_time_gbp=round(inper.cost_gbp.sum(), 2), fees_billed_gbp=round(bp.fees_billed_gbp.sum(), 2),
                     write_down_gbp=round(bp.write_down_gbp.sum(), 2), write_off_gbp=round(wo.time_value_gbp.sum(), 2),
                     wip_closing_gbp=round(wip.time_value_gbp.sum(), 2), bills_issued=int(len(bp)))
            if any(r[k] for k in ("hours_recorded","fees_billed_gbp","write_off_gbp","wip_closing_gbp")):
                rows.append(r)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    te, bills = simulate()
    per = financial_periods()
    mf = matter_financials(te, bills, per)
    print(len(te), "time entries;", len(bills), "bills;", len(mf), "matter-period rows")
    for mid in ["M0004","M0005","M0006","M0010","M0017","M0021","M0025","M0035","M0051"]:
        g = te[te.matter_id == mid]; b = bills[bills.matter_id == mid]
        wip = g[g.status == "WIP"].time_value_gbp.sum()
        print(mid, "hours", round(g.hours.sum(),1), "value", round(g.time_value_gbp.sum()), "billed", round(b.fees_billed_gbp.sum()),
              "WIP", round(wip), "written off", round(g[g.status=="Written off"].time_value_gbp.sum()), "bills", len(b),
              "last bill", b.bill_date.max())
