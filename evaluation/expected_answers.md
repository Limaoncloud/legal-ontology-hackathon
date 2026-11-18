# Expected answers (ground truth)

All answers are computed from the fictional Contoso Legal LLP data. As-of date: **30 November 2026** (end of FY27 P07). Financial year runs 1 May to 30 April. Amounts in GBP, rounded to the nearest pound.


## Q101 - What were total fees billed in FY26, by the primary NOSLegal top-level sector of each matter? Rank from highest to lowest.

**Expected answer:** Financial services £633,074; Energy supply £443,185; Information and recreational services £343,863; Transportation and storage £241,583; Manufacturing £227,982; Hospitality services £225,662; Water and waste £203,571; Construction £147,495; Retail and wholesale trade £109,450; Public sector and NGOs £101,898; Education £82,056; Care £48,534. Total £2,808,352.


*Business rule tested:* R1 financial year; R5 report by primary sector only (no double counting)


| Code | NOSLegal sector | Fees billed FY26 |
| --- | --- | --- |
| sec-fsv | Financial services | £633,074 |
| sec-ens | Energy supply | £443,185 |
| sec-ins | Information and recreational services | £343,863 |
| sec-trs | Transportation and storage | £241,583 |
| sec-mfg | Manufacturing | £227,982 |
| sec-hos | Hospitality services | £225,662 |
| sec-wtw | Water and waste | £203,571 |
| sec-csn | Construction | £147,495 |
| sec-rwt | Retail and wholesale trade | £109,450 |
| sec-pub | Public sector and NGOs | £101,898 |
| sec-edu | Education | £82,056 |
| sec-cre | Care | £48,534 |


## Q102 - Which of our firm sectors map to more than one NOSLegal sector in the approved crosswalk? List the NOSLegal sectors for each.

**Expected answer:** 9 firm sectors: Energy & Natural Resources -> 2 NOSLegal sectors; Infrastructure & Projects -> 4 NOSLegal sectors; Real Estate -> 2 NOSLegal sectors; TMT -> 5 NOSLegal sectors; Life Sciences & Healthcare -> 3 NOSLegal sectors; Consumer & Retail -> 4 NOSLegal sectors; Public Sector & Education -> 2 NOSLegal sectors; Advanced Manufacturing -> 5 NOSLegal sectors; Sport & Leisure -> 3 NOSLegal sectors.


*Business rule tested:* R6 use Approved mappings only


| firm_sector | noslegal |
| --- | --- |
| Energy & Natural Resources | Energy supply (sec-ens), Natural resources (sec-nar) |
| Infrastructure & Projects | Infrastructure (sec-csn-2), Water and waste (sec-wtw), Transportation and storage (sec-trs), Building (sec-csn-1) |
| Real Estate | Real estate (sec-res), Building (sec-csn-1) |
| TMT | Software and data (sec-ins-1), Computer games (sec-ins-2), Films, TV and video (sec-ins-3), Music and audio (sec-ins-4), Telecoms (sec-ins-6) |
| Life Sciences & Healthcare | Pharmaceuticals (sec-mfg-5), Healthcare (sec-cre-1), Social care (sec-cre-2) |
| Consumer & Retail | Retail and wholesale trade (sec-rwt), Food and drink (sec-mfg-1), Fashion (sec-mfg-3), Hospitality services (sec-hos) |
| Public Sector & Education | Public sector and NGOs (sec-pub), Education (sec-edu) |
| Advanced Manufacturing | Chemicals (sec-mfg-4), Electronics (sec-mfg-6), Machinery (sec-mfg-7), Vehicles (ex automotive) (sec-mfg-8), Automotive (sec-mfg-9) |
| Sport & Leisure | Sports (sec-ins-7), Gambling (sec-ins-8), Hotels and accommodation services (sec-hos-1) |


## Q103 - Which matters are recorded under the legacy Transport & Logistics firm sector, and what is the primary NOSLegal sector of each?

**Expected answer:** M0041 Aircraft lease restructuring - Aviation (sec-trs-4); M0043 Courier network outsourcing - Courier and postal services (sec-trs-7). Transport & Logistics was merged into Infrastructure & Projects on 1 May 2025.


| matter_id | matter_name | opened_on | primary_sector |
| --- | --- | --- | --- |
| M0041 | Aircraft lease restructuring | 2024-05-20 | Aviation (sec-trs-4) |
| M0043 | Courier network outsourcing | 2024-08-12 | Courier and postal services (sec-trs-7) |


## Q104 - How much did we bill in FY26 for matters whose primary NOSLegal sector is Hotels and accommodation services, and under which firm sectors were those matters recorded?

**Expected answer:** £190,662 in total, split Consumer & Retail £96,216 and Sport & Leisure £94,446 - the same NOSLegal sector is recorded under two different firm sectors.


*Business rule tested:* R1 financial year; R5 primary sector


| matter_id | matter_name | firm_sector | fees_billed_FY26 |
| --- | --- | --- | --- |
| M0037 | Hotel management agreements - UK portfolio | Sport & Leisure | £0 |
| M0038 | Acquisition of Highland lodge resort | Sport & Leisure | £94,446 |
| M0039 | Hotel portfolio refinancing | Consumer & Retail | £96,216 |
| M0040 | Hotel operations restructuring programme | Sport & Leisure | £0 |


## Q105 - Which matters were opened as General / Unassigned, and which NOSLegal sector and active firm sector should they carry?

**Expected answer:** M0034 Customs and sanctions investigation: Wholesale (sec-rwt-1), firm sector Consumer & Retail; M0044 Worker status tribunal claims: Courier and postal services (sec-trs-7), firm sector Infrastructure & Projects.


*Business rule tested:* R6; R7


| matter_id | matter_name | primary_sector | suggested_firm_sector |
| --- | --- | --- | --- |
| M0034 | Customs and sanctions investigation | Wholesale (sec-rwt-1) | Consumer & Retail |
| M0044 | Worker status tribunal claims | Courier and postal services (sec-trs-7) | Infrastructure & Projects |


## Q106 - Which matter markets are places rather than sectors, and which NOSLegal place codes do they map to?

**Expected answer:** Scotland -> GB-SCT; Northern Ireland -> GB-NIR; Ireland -> IE; Middle East -> AE, QA, SA; Asia Pacific -> APAC; UK Regions -> GB. Renewables, Real Estate Funds and Public Sector are sectors; Private Capital is a client segment; Data Centres is a cross-sector theme.


*Business rule tested:* R7 a market is not a sector


| market_code | market_name | place_codes |
| --- | --- | --- |
| MK01 | Scotland | GB-SCT |
| MK02 | Northern Ireland | GB-NIR |
| MK03 | Ireland | IE |
| MK04 | Middle East | AE, QA, SA |
| MK05 | Asia Pacific | APAC |
| MK09 | UK Regions | GB |


## Q107 - Which open matters span more than one NOSLegal sector? Show the primary and secondary sectors.

**Expected answer:** 10 open matters: M0005, M0017, M0019, M0024, M0046, M0048, M0051, M0053, M0057, M0062.


| matter_id | matter_name | primary | secondary |
| --- | --- | --- | --- |
| M0005 | Kessock Bank offshore wind - project finance | Electricity (renewable) | Banking |
| M0017 | Acquisition of Irish manufacturing site | Pharmaceuticals | Commercial property |
| M0019 | Estates strategy - hospital redevelopment | Healthcare | Commercial property, Building |
| M0024 | Tower portfolio sale | Telecoms | Commercial property |
| M0046 | Supply chain financing | Vehicles (ex automotive) | Banking |
| M0048 | Student accommodation PPP | Education | Residential property |
| M0051 | Regeneration scheme - development agreement | General government | Commercial property |
| M0053 | Hyperscale data centre - land and power | Software and data | Commercial property, Electricity (renewable) |
| M0057 | Co-investment - Scottish wind portfolio | Investment funds | Electricity (renewable) |
| M0062 | Studio expansion - planning and construction | Films, TV and video | Commercial property |


## Q108 - Compare fees billed in periods P01 to P07 of FY27 with the same periods of FY26, by firm sector.

**Expected answer:** P01-P07 total FY27 £2,190,732 vs FY26 £1,827,746 (+19.9%). FY27 P01-P07 is 1 May to 30 November 2026.


*Business rule tested:* R1 financial year and periods


| firm_sector | FY26 | FY27 | change |
| --- | --- | --- | --- |
| Advanced Manufacturing | £48,148 | £24,102 | £-24,046 |
| Consumer & Retail | £218,701 | £146,953 | £-71,749 |
| Energy & Natural Resources | £250,018 | £302,266 | £52,248 |
| Financial Institutions | £481,105 | £365,383 | £-115,722 |
| General / Unassigned | £0 | £195,560 | £195,560 |
| Infrastructure & Projects | £390,141 | £383,058 | £-7,083 |
| Life Sciences & Healthcare | £67,631 | £88,384 | £20,753 |
| Public Sector & Education | £120,956 | £150,808 | £29,851 |
| Real Estate | £21,478 | £117,944 | £96,466 |
| Sport & Leisure | £0 | £100,666 | £100,666 |
| TMT | £229,567 | £315,610 | £86,043 |


## Q201 - As at 30 November 2026 (end of FY27 P07), which open capped-fee matters have used at least 90% of their fee cap? Show the cap, fees billed to date, WIP and the percentage used.

**Expected answer:** M0025 Adjudication - Riverside Tower final account: cap £75,000, billed £65,480, WIP £17,118, 110.1% used (over cap); M0005 Kessock Bank offshore wind - project finance: cap £180,000, billed £158,642, WIP £12,761, 95.2% used. Other open capped matters are below 90%.


*Business rule tested:* R4 fee cap exposure = fees billed + WIP; at risk >= 90%; terms precedence (matter-specific over framework)


| matter_id | matter_name | fee_cap_gbp | fees_billed_to_date | wip | exposure | pct_used |
| --- | --- | --- | --- | --- | --- | --- |
| M0025 | Adjudication - Riverside Tower final account | £75,000 | £65,480 | £17,118 | £82,598 | 110.1 |
| M0005 | Kessock Bank offshore wind - project finance | £180,000 | £158,642 | £12,761 | £171,402 | 95.2 |
| M0017 | Acquisition of Irish manufacturing site | £150,000 | £88,384 | £15,610 | £103,994 | 69.3 |
| M0051 | Regeneration scheme - development agreement | £240,000 | £141,924 | £9,070 | £150,994 | 62.9 |


## Q202 - Which clients have quarterly billing in their terms of engagement, and which of their open matters still had unbilled work dated on or before 31 October 2026 at 30 November 2026? How much?

**Expected answer:** Quarterly billing: Woodgrove Bank plc, Margie's Travel & Hotels Ltd, Graphic Design Institute, VanArsdel Capital Partners LLP. Behind terms: M0010 Consumer credit regulatory review (Woodgrove Bank plc) £49,252.


*Business rule tested:* R3 WIP definition; R1 quarters; terms precedence


| client | matter_id | matter_name | unbilled_to_31_Oct |
| --- | --- | --- | --- |
| Woodgrove Bank plc | M0010 | Consumer credit regulatory review | £49,252 |
| Woodgrove Bank plc | M0011 | Mortgage book sale - due diligence | £0 |
| Graphic Design Institute | M0048 | Student accommodation PPP | £0 |
| VanArsdel Capital Partners LLP | M0057 | Co-investment - Scottish wind portfolio | £0 |


## Q203 - What liability cap, governing law and billing frequency did we agree with Woodgrove Bank?

**Expected answer:** Liability cap £25,000,000; governed by the law of England and Wales (GB-EAW); billed quarterly with payment in 30 days; discounted hourly rates with a 12.5% discount (framework terms TOE-003, document KH-TOE-003).


*Business rule tested:* Document-derived attributes cited to source


## Q204 - Which matters are covered by engagement terms governed by Scots law, and what were total fees billed on them in FY26?

**Expected answer:** 8 matters (M0004, M0005, M0006, M0007, M0035, M0036, M0049, M0050); FY26 fees billed £466,139.


*Business rule tested:* R10 governing law codes; terms precedence


| terms_id | matter_id | matter_name | fees_FY26 |
| --- | --- | --- | --- |
| TOE-027 | M0004 | Acquisition of Ardmore Hill onshore wind farm | £0 |
| TOE-028 | M0005 | Kessock Bank offshore wind - project finance | £43,128 |
| TOE-029 | M0006 | Acquisition of Corran Ridge wind portfolio | £252,300 |
| TOE-030 | M0007 | Grid connection agreement advice | £15,000 |
| TOE-036 | M0035 | Sale of distillery business | £58,592 |
| TOE-012 | M0036 | Bonded warehouse lease | £23,132 |
| TOE-019 | M0049 | Water treatment works - design and build contract | £73,987 |
| TOE-019 | M0050 | Drought orders - regulatory advice | £0 |


## Q205 - What is the average discount across engagements on discounted hourly rates, and which clients have the largest discount?

**Expected answer:** Average 10.42% across 12 engagements; largest 15% for Blue Yonder Airlines Ltd and Gulf Desal Holdings PJSC.


## Q206 - Which capped-fee matters have a fee estimate in the practice management system that differs from the fee cap in their terms of engagement?

**Expected answer:** M0004 estimate £200,000 vs cap £210,000; M0006 estimate £250,000 vs cap £260,000; M0021 estimate £150,000 vs cap £160,000; M0025 estimate £60,000 vs cap £75,000.


*Business rule tested:* Data quality across knowledge and finance


| matter_id | matter_name | fee_estimate_gbp | fee_cap_gbp |
| --- | --- | --- | --- |
| M0004 | Acquisition of Ardmore Hill onshore wind farm | £200,000 | £210,000 |
| M0006 | Acquisition of Corran Ridge wind portfolio | £250,000 | £260,000 |
| M0021 | Acquisition of UK analytics start-up | £150,000 | £160,000 |
| M0025 | Adjudication - Riverside Tower final account | £60,000 | £75,000 |


## Q301 - We have a new instruction: an M&A deal in the renewable electricity sector governed by Scots law. Which closed matters are most similar, and what were their total hours and fees billed, the clause positions agreed and the lessons learned?

**Expected answer:** M0004 Acquisition of Ardmore Hill onshore wind farm: 583.2 hours, £204,601 billed; Warranty limitations PC-WAR-SC-F (Fallback); Grid connection condition precedent PC-GRID-SC-S (Standard); M0006 Acquisition of Corran Ridge wind portfolio: 719.8 hours, £252,300 billed; Warranty limitations PC-WAR-SC-S (Standard); Grid connection condition precedent PC-GRID-SC-F (Fallback). Lessons: grid and Scots title diligence ~30% of effort; involve Scots property early; build long-stop flexibility.


*Business rule tested:* R9 similar matters = same primary NOSLegal sector and work type; same governing law is a stronger match


| matter_id | matter_name | governing_law | hours | fees_billed | positions | lessons |
| --- | --- | --- | --- | --- | --- | --- |
| M0004 | Acquisition of Ardmore Hill onshore wind farm | GB-SCT | 583.2 | £204,601 | Warranty limitations PC-WAR-SC-F (Fallback); Grid connection condition precedent PC-GRID-SC-S (Standard) | Scoping: Grid connection and title due diligence consumed about 30% of the hours; scope it explicitly in the fee estimate. / Staffing: Involve a Scots property specialist from day one to deal with servitudes and access rights. / Fees: The capped fee was almost fully used; flag at 80% next time and agree a scope change earlier. |
| M0006 | Acquisition of Corran Ridge wind portfolio | GB-SCT | 719.8 | £252,300 | Warranty limitations PC-WAR-SC-S (Standard); Grid connection condition precedent PC-GRID-SC-F (Fallback) | Risk: Build long-stop flexibility into the SPA from the first draft for any project awaiting a grid offer variation. / Process: A shared diligence tracker with the client's technical adviser removed duplicate requests. / Fees: Hours exceeded the original estimate; the cap held because the variation was treated as a change in scope. |


## Q302 - For construction adjudications (determinative resolution) governed by the law of England and Wales, what were the average hours and fees billed per closed matter, and what lessons were recorded?

**Expected answer:** 2 closed matters (M0026, M0028); average 245.0 hours and £83,601 fees billed per matter. Lessons: instruct the delay expert before the notice; anticipate jurisdiction challenges; price at 200-260 hours.


*Business rule tested:* R9; NOSLegal hierarchy (Building and Infrastructure roll up to Construction)


| matter_id | matter_name | hours | fees_billed | lessons |
| --- | --- | --- | --- | --- |
| M0026 | Adjudication - Northgate school delay claim | 260.0 | £86,028 | Process: Instruct the delay expert before the notice of adjudication; the 28-day timetable left four days for the reply. / Staffing: A trainee managing the bundle saved partner time. |
| M0028 | Adjudication - Harbour Road retaining wall | 230.0 | £81,174 | Process: Front-load expert instruction; jurisdiction challenges should be anticipated in the referral. / Fees: Adjudications of this size consistently need 200 to 260 hours; price accordingly. |


## Q303 - Which precedent clause types most often ended at the fallback position in past matters?

**Expected answer:** Warranty limitations 3; Change in law 2; Force majeure 1; Grid connection condition precedent 1; Limitation of liability 1; Liquidated damages for delay 1; Step-in rights 1.


| clause_type | fallback_uses | matters |
| --- | --- | --- |
| Warranty limitations | 3 | M0004, M0021, M0035 |
| Change in law | 2 | M0001, M0058 |
| Force majeure | 1 | M0027 |
| Grid connection condition precedent | 1 | M0006 |
| Limitation of liability | 1 | M0049 |
| Liquidated damages for delay | 1 | M0027 |
| Step-in rights | 1 | M0041 |


## Q304 - Which closed matters used the Scots law warranty limitations precedent, and which position was agreed on each?

**Expected answer:** M0004 Acquisition of Ardmore Hill onshore wind farm: Fallback; M0006 Acquisition of Corran Ridge wind portfolio: Standard; M0035 Sale of distillery business: Fallback; M0038 Acquisition of Highland lodge resort: Standard.


| matter_id | matter_name | clause_id | agreed_position |
| --- | --- | --- | --- |
| M0004 | Acquisition of Ardmore Hill onshore wind farm | PC-WAR-SC-F | Fallback |
| M0006 | Acquisition of Corran Ridge wind portfolio | PC-WAR-SC-S | Standard |
| M0035 | Sale of distillery business | PC-WAR-SC-F | Fallback |
| M0038 | Acquisition of Highland lodge resort | PC-WAR-SC-S | Standard |


## Q305 - What lessons have we recorded about staffing on closed matters, and in which sectors?

**Expected answer:** 8 staffing lessons across 7 sectors: M0001 (Electricity (non-renewable)); M0004 (Electricity (renewable)); M0009 (Banking); M0021 (Software and data); M0026 (Building); M0041 (Aviation); M0049 (Water); M0058 (Water).


| matter_id | matter_name | sector | lesson_text |
| --- | --- | --- | --- |
| M0001 | Gas-fired plant life extension - EPC contract | Electricity (non-renewable) | A senior associate with EPC experience could have run day-to-day work instead of the partner. |
| M0004 | Acquisition of Ardmore Hill onshore wind farm | Electricity (renewable) | Involve a Scots property specialist from day one to deal with servitudes and access rights. |
| M0009 | Renewables portfolio refinancing | Banking | A banking associate in Glasgow covered the Scottish security package efficiently. |
| M0021 | Acquisition of UK analytics start-up | Software and data | Too many associates rotated through the deal; keep a core team of three. |
| M0026 | Adjudication - Northgate school delay claim | Building | A trainee managing the bundle saved partner time. |
| M0041 | Aircraft lease restructuring | Aviation | Aviation finance experience was essential; avoid generalist staffing. |
| M0049 | Water treatment works - design and build contract | Water | Construction associates in Glasgow handled most of the drafting at regional rates. |
| M0058 | Desalination plant - EPC and O&M contracts | Water | The Dubai team ran the project with London support only for financing interfaces. |
