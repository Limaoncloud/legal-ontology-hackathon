"""Ontology specification -> RDF/XML files (the full model, the ontology Challenges 1 and 2 share, the Challenge 4 slice) and the binding guide."""
import os
from xml.sax.saxutils import escape
PACK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); OD = f"{PACK}/ontology"; os.makedirs(OD, exist_ok=True)
BASE = "https://example.org/contoso-legal-ontology"
XSD = {"string":"string","long":"long","double":"double","dateTime":"dateTime","boolean":"boolean"}
K, F = "lh_knowledge", "lh_finance"

# entity: (lakehouse, table, key, description, synonyms, [(prop, type, description)])
E = {
"Sector": (K,"noslegal_sectors","sector_code","A NOSLegal v4 sector (facet 5): an area of economic activity, in a two-level hierarchy mapped to the EU NACE scheme. Level 1 is the top-level sector, level 2 the sub-sector.",
  ["industry","NOSLegal sector","industry sector"],
  [("sector_code","string","NOSLegal sector code, for example sec-ens-2."),("sector_name","string","NOSLegal sector name."),
   ("parent_sector_code","string","Code of the broader sector; sec for top-level sectors."),("sector_level","long","1 for a top-level sector, 2 for a sub-sector."),
   ("synonyms","string","Alternative names from NOSLegal."),("notes","string","NOSLegal scope notes, inclusions and exclusions."),
   ("nace_code","string","Mapped EU NACE section or division."),("nace_name","string","Mapped NACE name."),("taxonomy_version","string","NOSLegal release, for example 4.02.")]),
"WorkType": (K,"noslegal_work_types","work_type_code","A NOSLegal v4 work type (facet 1): the purpose of legal work irrespective of area of law, sector or place. Level 1 is the category, level 2 the type.",
  ["type of work","matter type","work category"],
  [("work_type_code","string","NOSLegal work type code, for example wkt-tra-1."),("work_type_name","string","NOSLegal work type name."),
   ("parent_work_type_code","string","Code of the broader work type."),("work_type_level","long","1 for a category, 2 for a type."),
   ("definition","string","NOSLegal definition and exclusions."),("synonyms","string","NOSLegal synonyms."),("topics","string","Example topics."),
   ("taxonomy_version","string","NOSLegal release.")]),
"Place": (K,"noslegal_places","place_code","A NOSLegal v4 place (facet 6): a super-region, an ISO 3166 country or a legal jurisdiction within a country (for example GB-EAW England and Wales, GB-SCT Scotland).",
  ["jurisdiction","country","region","governing law"],
  [("place_code","string","NOSLegal place code: ISO 3166 alpha-2, subdivision code such as GB-SCT, or EMEA, APAC, AMER."),("place_name","string","Place name."),
   ("place_type","string","super_region, country or jurisdiction."),("parent_place_code","string","Broader place: jurisdiction to country, country to super-region."),
   ("super_region","string","EMEA, APAC or AMER."),("un_region","string","UN region."),("legal_system_type","string","Legal system type for jurisdictions, for example Common or Scots."),
   ("taxonomy_version","string","NOSLegal release.")]),
"FirmSector": (F,"firm_sectors","firm_sector_code","An internal business development sector from the firm's matter-opening pick-list. Consolidated and partly overlapping; mapped to NOSLegal through SectorMapping.",
  ["internal sector","BD sector","practice sector","pick-list sector"],
  [("firm_sector_code","string","Firm sector code, for example FS02."),("firm_sector_name","string","Firm sector name."),("description","string","What the firm sector covers."),
   ("status","string","Active or Legacy."),("valid_from","dateTime","Date the sector became available."),("valid_to","dateTime","Date a legacy sector was retired.")]),
"FirmMarket": (F,"firm_markets","market_code","An internal 'matter market'. Markets are not sectors: each is a Place, Sector, Client segment or cross-sector Theme.",
  ["matter market","market"],
  [("market_code","string","Market code, for example MK06."),("market_name","string","Market name."),("description","string","Market description."),
   ("market_kind","string","Place, Sector, Client segment or Theme.")]),
"SectorMapping": (K,"sector_mappings","mapping_id","One row of the crosswalk from a firm sector to a NOSLegal sector, with match type, confidence and review status.",
  ["sector crosswalk","sector mapping"],
  [("mapping_id","string","Crosswalk row identifier."),("firm_sector_code","string","Firm sector being mapped."),("noslegal_sector_code","string","Target NOSLegal sector."),
   ("match_type","string","Exact, Includes (firm sector includes the NOSLegal sector) or Overlaps."),("is_primary","boolean","True for the main NOSLegal sector of the firm sector."),
   ("confidence","double","Reviewer confidence from 0 to 1."),("status","string","Approved or Proposed. Use Approved rows for reporting."),
   ("rationale","string","Why the mapping exists."),("proposed_by","string","Knowledge team or AI-assisted."),("reviewed_by","string","Reviewer."),("reviewed_on","dateTime","Review date.")]),
"Client": (F,"clients","client_id","A client of Contoso Legal LLP (fictional). Classified by NOSLegal participant type and a primary NOSLegal sector.",
  ["customer","account"],
  [("client_id","string","Client identifier."),("client_name","string","Client name."),("client_type_code","string","NOSLegal participant code, for example par-per-3.1."),
   ("client_type_name","string","Corporate body, Authority, Unincorporated body or Individual."),("primary_sector_code","string","Client's primary NOSLegal sector."),
   ("crm_firm_sector_code","string","Firm sector recorded in the CRM."),("domicile_place_code","string","NOSLegal place of domicile."),
   ("relationship_partner","string","Client relationship partner."),("client_since","dateTime","Start of the relationship.")]),
"Matter": (F,"matters","matter_id","A legal matter for a client: classified by NOSLegal work type, sectors and governing-law place, and by the legacy firm sector and market chosen at opening.",
  ["legal matter","case","file"],
  [("matter_id","string","Matter identifier."),("matter_number","string","Client-matter number."),("client_id","string","Client identifier."),("matter_name","string","Matter name."),
   ("work_type_code","string","NOSLegal work type code."),("governing_law_code","string","NOSLegal place code of the governing law."),
   ("firm_sector_code","string","Firm sector picked at opening."),("market_code","string","Matter market picked at opening, if any."),
   ("practice_group","string","Practice group."),("office","string","Lead office."),("matter_partner","string","Matter partner."),
   ("opened_on","dateTime","Opening date."),("closed_on","dateTime","Closing date; empty while open."),("status","string","Open or Closed."),
   ("fee_estimate_gbp","double","Fee estimate recorded in the practice management system at opening.")]),
"FinancialPeriod": (F,"financial_periods","period_id","A financial period (month) of the firm's financial year, which runs 1 May to 30 April and is named after the year it ends: FY27 = 1 May 2026 to 30 April 2027.",
  ["fiscal period","financial month","period"],
  [("period_id","string","Period identifier, for example FY27-P07."),("fiscal_year","string","Financial year, for example FY27."),
   ("fiscal_quarter","string","Financial quarter, for example FY27-Q3."),("period_number","long","1 (May) to 12 (April)."),("period_name","string","Calendar month name."),
   ("start_date","dateTime","First day of the period."),("end_date","dateTime","Last day of the period."),("is_closed","boolean","True when the period has ended.")]),
"MatterFinancials": (F,"matter_financials","matter_period_id","Time recording and billing facts for one matter in one financial period: matter-related hours, time value, fees billed, write-downs, write-offs and closing WIP.",
  ["time recording","matter financials","billings","fees","WIP"],
  [("matter_period_id","string","Matter and period key."),("matter_id","string","Matter identifier."),("period_id","string","Financial period."),
   ("hours_recorded","double","Matter-related hours recorded in the period."),("time_value_recorded_gbp","double","Recorded time at standard rates."),
   ("cost_of_time_gbp","double","Cost of the recorded time."),("fees_billed_gbp","double","Fees billed in the period, excluding VAT and disbursements."),
   ("write_down_gbp","double","Time value billed less fees billed."),("write_off_gbp","double","Unbilled time written off in the period."),
   ("wip_closing_gbp","double","Work in progress at period end. A balance: do not add across periods."),("bills_issued","long","Bills issued in the period.")]),
"KnowHowDocument": (K,"knowhow_documents","document_id","A know-how document held in the Knowledge SharePoint site: terms of engagement, precedent clause, practice note or matter close-out note.",
  ["know-how","SharePoint document","knowledge document"],
  [("document_id","string","Document identifier."),("title","string","Title."),("document_type","string","Terms of engagement, Precedent clause, Practice note or Matter close-out note."),
   ("info_type_code","string","NOSLegal information type code."),("library","string","SharePoint library."),("file_name","string","File name."),
   ("sharepoint_url","string","SharePoint URL."),("client_id","string","Client the document relates to, if any."),("matter_id","string","Matter the document relates to, if any."),
   ("sector_code","string","NOSLegal sector tag."),("work_type_code","string","NOSLegal work type tag."),("jurisdiction_code","string","NOSLegal place tag."),
   ("owner_team","string","Owning team."),("last_reviewed_on","dateTime","Last review date."),("status","string","Current or Superseded.")]),
"EngagementTerms": (K,"engagement_terms","terms_id","Terms of engagement extracted from an engagement letter: fee arrangement, cap, discount, billing frequency, payment terms, liability cap and governing law. Client framework terms apply unless matter-specific terms exist.",
  ["terms of engagement","ToE","engagement letter","letter of engagement"],
  [("terms_id","string","Terms identifier."),("document_id","string","Source engagement letter."),("client_id","string","Client."),
   ("matter_id","string","Matter for matter-specific terms; empty for client framework terms."),("terms_scope","string","Client framework or Matter-specific."),
   ("effective_from","dateTime","Effective date."),("fee_arrangement","string","Hourly rates, Discounted hourly rates, Blended rate, Capped fee or Fixed fee."),
   ("discount_pct","double","Discount on standard hourly rates, in percent."),("fee_cap_gbp","double","Fee cap for capped-fee terms."),
   ("fixed_fee_gbp","double","Fixed fee amount."),("blended_rate_gbp","double","Blended hourly rate."),
   ("billing_frequency","string","Monthly, Quarterly, On completion or Milestones."),("payment_terms_days","long","Days to pay an invoice."),
   ("liability_cap_gbp","double","Aggregate liability cap."),("governing_law_code","string","NOSLegal place code of the law governing the engagement."),
   ("fee_clause_quote","string","Quote of the fee clause from the letter."),("review_status","string","Reviewed or Provisional."),("extraction_method","string","How the row was produced.")]),
"PrecedentClause": (K,"precedent_clauses","clause_id","A position in the precedent clause library (standard, fallback or walk-away) for a clause type and jurisdiction.",
  ["precedent","clause library","standard clause","template clause"],
  [("clause_id","string","Clause position identifier, for example PC-WAR-SC-F."),("document_id","string","Precedent document."),("clause_type","string","Clause type."),
   ("title","string","Precedent title."),("position","string","Standard, Fallback or Walk-away."),("jurisdiction_code","string","NOSLegal place code."),
   ("sector_code","string","Sector the precedent is designed for, if any."),("work_type_code","string","Work type the precedent is designed for, if any."),
   ("summary","string","Summary of the position."),("key_term","string","Key commercial term."),("last_reviewed_on","dateTime","Last review date.")]),
"ClauseUse": (K,"clause_uses","clause_use_id","A precedent clause position agreed on a past matter, as recorded in the matter close-out note.",
  ["negotiated clause","clause outcome","agreed position"],
  [("clause_use_id","string","Identifier."),("matter_id","string","Matter."),("clause_id","string","Precedent clause position used."),
   ("document_id","string","Close-out note recording it."),("agreed_position","string","Standard, Fallback or Walk-away."),("negotiation_note","string","What happened in negotiation.")]),
"MatterLesson": (K,"matter_lessons","lesson_id","A lesson learned recorded in a matter close-out note (past experience).",
  ["lesson learned","close-out insight","past experience"],
  [("lesson_id","string","Identifier."),("matter_id","string","Matter."),("document_id","string","Close-out note."),
   ("lesson_category","string","Scoping, Staffing, Fees, Process or Risk."),("lesson_text","string","The lesson.")]),
}
# relationship: (name, from, to, lakehouse, table, from column, to column, description)
R = [
("SectorHasParent","Sector","Sector",K,"noslegal_sectors","sector_code","parent_sector_code","A sub-sector belongs to a top-level NOSLegal sector."),
("WorkTypeHasParent","WorkType","WorkType",K,"noslegal_work_types","work_type_code","parent_work_type_code","A work type belongs to a work type category."),
("PlaceWithin","Place","Place",K,"noslegal_places","place_code","parent_place_code","A jurisdiction lies within a country; a country within a super-region."),
("MappingFromFirmSector","SectorMapping","FirmSector",K,"sector_mappings","mapping_id","firm_sector_code","The crosswalk row maps this firm sector."),
("MappingToSector","SectorMapping","Sector",K,"sector_mappings","mapping_id","noslegal_sector_code","The crosswalk row points to this NOSLegal sector."),
("MarketIsPlace","FirmMarket","Place",K,"market_place_map","market_code","place_code","A geographic matter market corresponds to a NOSLegal place."),
("MarketIsSector","FirmMarket","Sector",K,"market_sector_map","market_code","sector_code","A sector-like matter market corresponds to a NOSLegal sector."),
("ClientPrimarySector","Client","Sector",F,"clients","client_id","primary_sector_code","The client's primary NOSLegal sector."),
("ClientDomiciledIn","Client","Place",F,"clients","client_id","domicile_place_code","Where the client is domiciled."),
("ClientRecordedUnderFirmSector","Client","FirmSector",F,"clients","client_id","crm_firm_sector_code","Firm sector recorded for the client in the CRM."),
("MatterForClient","Matter","Client",F,"matters","matter_id","client_id","The matter belongs to the client."),
("MatterHasWorkType","Matter","WorkType",F,"matters","matter_id","work_type_code","The matter's NOSLegal work type."),
("MatterInSector","Matter","Sector",F,"matter_sectors","matter_id","sector_code","The matter is tagged with this NOSLegal sector (one is primary)."),
("MatterGovernedBy","Matter","Place",F,"matters","matter_id","governing_law_code","The law governing the matter."),
("MatterRecordedUnderFirmSector","Matter","FirmSector",F,"matters","matter_id","firm_sector_code","Firm sector picked when the matter was opened."),
("MatterInMarket","Matter","FirmMarket",F,"matters","matter_id","market_code","Matter market picked when the matter was opened."),
("FinancialsForMatter","MatterFinancials","Matter",F,"matter_financials","matter_period_id","matter_id","The financial facts belong to the matter."),
("FinancialsInPeriod","MatterFinancials","FinancialPeriod",F,"matter_financials","matter_period_id","period_id","The financial facts belong to the period."),
("DocumentForClient","KnowHowDocument","Client",K,"knowhow_documents","document_id","client_id","The document relates to the client."),
("DocumentForMatter","KnowHowDocument","Matter",K,"knowhow_documents","document_id","matter_id","The document relates to the matter."),
("DocumentInSector","KnowHowDocument","Sector",K,"knowhow_documents","document_id","sector_code","The document is tagged with the NOSLegal sector."),
("TermsFromDocument","EngagementTerms","KnowHowDocument",K,"engagement_terms","terms_id","document_id","The terms were extracted from this engagement letter."),
("TermsForClient","EngagementTerms","Client",K,"engagement_terms","terms_id","client_id","The terms were agreed with this client."),
("TermsForMatter","EngagementTerms","Matter",K,"engagement_terms","terms_id","matter_id","Matter-specific terms for this matter."),
("TermsGovernedBy","EngagementTerms","Place",K,"engagement_terms","terms_id","governing_law_code","The law governing the engagement."),
("MatterHasApplicableTerms","Matter","EngagementTerms",K,"matter_applicable_terms","matter_id","terms_id","The terms that apply to the matter: matter-specific terms if any, otherwise the client framework."),
("ClauseFromDocument","PrecedentClause","KnowHowDocument",K,"precedent_clauses","clause_id","document_id","The precedent position comes from this document."),
("ClauseForJurisdiction","PrecedentClause","Place",K,"precedent_clauses","clause_id","jurisdiction_code","The jurisdiction the precedent is drafted for."),
("ClauseUseOnMatter","ClauseUse","Matter",K,"clause_uses","clause_use_id","matter_id","The clause position was agreed on this matter."),
("ClauseUseOfPrecedent","ClauseUse","PrecedentClause",K,"clause_uses","clause_use_id","clause_id","The precedent position that was agreed."),
("ClauseUseEvidence","ClauseUse","KnowHowDocument",K,"clause_uses","clause_use_id","document_id","The close-out note that records the clause use."),
("LessonForMatter","MatterLesson","Matter",K,"matter_lessons","lesson_id","matter_id","The lesson was learned on this matter."),
("LessonFromDocument","MatterLesson","KnowHowDocument",K,"matter_lessons","lesson_id","document_id","The close-out note that records the lesson."),
]
# Which challenge covers each entity type and relationship type. Challenges 1 and 2 share one ontology:
# the Ontology agent builds Challenge 1's part and extends it in Challenge 2 (on the optional import route,
# Challenge 1 binds its part and Challenge 2 the rest). Challenge 4 (optional) builds its own.
BIND = {
 "1": (["KnowHowDocument","EngagementTerms","Client","Matter","Place","MatterFinancials","FinancialPeriod"],
       ["TermsFromDocument","TermsForClient","TermsForMatter","TermsGovernedBy","MatterHasApplicableTerms","MatterForClient","DocumentForClient",
        "FinancialsForMatter","FinancialsInPeriod"]),
 "2": (["Sector","WorkType","PrecedentClause","ClauseUse","MatterLesson"],
       ["MatterInSector","MatterHasWorkType","MatterGovernedBy","SectorHasParent","WorkTypeHasParent","ClauseUseOnMatter","ClauseUseOfPrecedent",
        "LessonForMatter"]),
 "4": (["Sector","FirmSector","SectorMapping","FirmMarket","Place","Client","Matter","MatterFinancials","FinancialPeriod"],
       ["SectorHasParent","MappingFromFirmSector","MappingToSector","MarketIsPlace","MarketIsSector","ClientPrimarySector","MatterForClient","MatterInSector",
        "MatterRecordedUnderFirmSector","MatterInMarket","FinancialsForMatter","FinancialsInPeriod"]),
}
SLICES = {
 "full": (list(E), [r[0] for r in R], "Complete reference model (facilitator build)"),
 "challenges-1-2-know-how": (BIND["1"][0] + BIND["2"][0], BIND["1"][1] + BIND["2"][1],
   "Challenges 1 and 2 - know-how as data (one shared ontology: Challenge 1 binds its part, Challenge 2 the rest)"),
 "challenge-4-sector-alignment": (BIND["4"][0], BIND["4"][1], "Challenge 4 (optional) - one sector language"),
}

def lit(v): return f'<rdfs:label rdf:datatype="http://www.w3.org/2001/XMLSchema#string">{escape(v)}</rdfs:label>'
def rdf(name, ents, rels, label):
    o = ["<?xml version='1.0' encoding='utf-8'?>",
         '<rdf:RDF xmlns:owl="http://www.w3.org/2002/07/owl#" xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#" xmlns:skos="http://www.w3.org/2004/02/skos/core#">',
         f'  <owl:Ontology rdf:about="{BASE}">', f"    {lit('Contoso Legal ontology hackathon - ' + label)}", "  </owl:Ontology>"]
    S = 'rdf:datatype="http://www.w3.org/2001/XMLSchema#string"'
    for en in ents:
        lh, tb, key, desc, syn, props = E[en]
        o += [f'  <owl:Class rdf:about="{BASE}#{en}">', f"    {lit(en)}", f"    <rdfs:comment {S}>{escape(desc)}</rdfs:comment>"]
        o += [f"    <skos:altLabel {S}>{escape(s)}</skos:altLabel>" for s in syn]
        o.append("  </owl:Class>")
        for p, t, d in props:
            o += [f'  <owl:DatatypeProperty rdf:about="{BASE}/properties/{en}#{p}">', f'    <rdfs:domain rdf:resource="{BASE}#{en}" />',
                  f"    {lit(p)}", f"    <rdfs:comment {S}>{escape(d)}</rdfs:comment>",
                  f'    <rdfs:range rdf:resource="http://www.w3.org/2001/XMLSchema#{XSD[t]}" />', "  </owl:DatatypeProperty>"]
    for r in R:
        if r[0] not in rels: continue
        assert r[1] in ents and r[2] in ents, (name, r)
        o += [f'  <owl:ObjectProperty rdf:about="{BASE}#{r[0]}">', f'    <rdfs:domain rdf:resource="{BASE}#{r[1]}" />', f"    {lit(r[0])}",
              f"    <rdfs:comment {S}>{escape(r[7])}</rdfs:comment>", f'    <rdfs:range rdf:resource="{BASE}#{r[2]}" />', "  </owl:ObjectProperty>"]
    o.append("</rdf:RDF>\n")
    open(f"{OD}/contoso-legal-{name}.rdf", "w").write("\n".join(o))
    return sum(len(E[e][5]) for e in ents)

def binding_md():
    md = ["# Ontology bindings\n", "Challenges 1 and 2 build one shared ontology and Challenge 4 (optional) builds a second. Participants create them with the Ontology agent "
          "and use this guide to check its draft: Challenge 1 covers the entity types and relationship types marked **1** below, Challenge 2 adds the ones "
          "marked **2** to the same ontology, and Challenge 4's ontology has the ones marked **4**. On the optional import route, import "
          "`contoso-legal-challenges-1-2-know-how.rdf` into a new, empty ontology item and bind the types marked **1** in Challenge 1 and those marked **2** "
          "in Challenge 2; Challenge 4 imports `contoso-legal-challenge-4-sector-alignment.rdf` into a second new ontology and binds the ones marked **4**. "
          "Rows marked - are only in `contoso-legal-full.rdf`, the complete model the facilitators bind for the demo.\n",
          "All relationship types use **Use mapping table: On**; the *Match with* columns are columns of the mapping table. "
          "Lakehouse `lh_knowledge` holds taxonomy and know-how; `lh_finance` holds clients, matters and financials. The ontology joins the two silos.\n",
          "\n## Entity types\n", "| Entity type | Lakehouse | Table | Key property | Properties | Bind in challenge |", "|---|---|---|---|---|---|"]
    for en, (lh, tb, key, *_ , props) in E.items():
        used = ", ".join(k for k in BIND if en in BIND[k][0])
        md.append(f"| {en} | `{lh}` | `{tb}` | `{key}` | {len(props)} | {used or '-'} |")
    md += ["\n## Relationship types\n", "| Relationship | Origin -> Target | Mapping table | Match with origin | Match with target | Bind in challenge |", "|---|---|---|---|---|---|"]
    for r in R:
        used = ", ".join(k for k in BIND if r[0] in BIND[k][1])
        md.append(f"| `{r[0]}` | {r[1]} -> {r[2]} | `{r[3]}.{r[4]}` | `{r[5]}` | `{r[6]}` | {used or '-'} |")
    md += ["\nOrigin entity property = the origin entity's key; target entity property = the target entity's key. Rows whose target column is empty "
           "(for example a framework engagement with no matter) simply produce no relationship instance.\n"]
    open(f"{OD}/bindings.md", "w").write("\n".join(md))

if __name__ == "__main__":
    for n, (ents, rels, label) in SLICES.items():
        p = rdf(n, ents, rels, label)
        print(f"{n}: {len(ents)} entity types, {p} properties, {len(rels)} relationship types")
    binding_md()
