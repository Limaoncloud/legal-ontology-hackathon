# Ontology bindings

Challenges 1 and 2 build one shared ontology and Challenge 4 (optional) builds a second. Participants create them with the Ontology agent and use this guide to check its draft: Challenge 1 covers the entity types and relationship types marked **1** below, Challenge 2 adds the ones marked **2** to the same ontology, and Challenge 4's ontology has the ones marked **4**. On the optional import route, import `contoso-legal-challenges-1-2-know-how.rdf` into a new, empty ontology item and bind the types marked **1** in Challenge 1 and those marked **2** in Challenge 2; Challenge 4 imports `contoso-legal-challenge-4-sector-alignment.rdf` into a second new ontology and binds the ones marked **4**. Rows marked - are only in `contoso-legal-full.rdf`, the complete model the facilitators bind for the demo.

All relationship types use **Use mapping table: On**; the *Match with* columns are columns of the mapping table. Lakehouse `lh_knowledge` holds taxonomy and know-how; `lh_finance` holds clients, matters and financials. The ontology joins the two silos.


## Entity types

| Entity type | Lakehouse | Table | Key property | Properties | Bind in challenge |
|---|---|---|---|---|---|
| Sector | `lh_knowledge` | `noslegal_sectors` | `sector_code` | 9 | 2, 4 |
| WorkType | `lh_knowledge` | `noslegal_work_types` | `work_type_code` | 8 | 2 |
| Place | `lh_knowledge` | `noslegal_places` | `place_code` | 8 | 1, 4 |
| FirmSector | `lh_finance` | `firm_sectors` | `firm_sector_code` | 6 | 4 |
| FirmMarket | `lh_finance` | `firm_markets` | `market_code` | 4 | 4 |
| SectorMapping | `lh_knowledge` | `sector_mappings` | `mapping_id` | 11 | 4 |
| Client | `lh_finance` | `clients` | `client_id` | 9 | 1, 4 |
| Matter | `lh_finance` | `matters` | `matter_id` | 15 | 1, 4 |
| FinancialPeriod | `lh_finance` | `financial_periods` | `period_id` | 8 | 1, 4 |
| MatterFinancials | `lh_finance` | `matter_financials` | `matter_period_id` | 11 | 1, 4 |
| KnowHowDocument | `lh_knowledge` | `knowhow_documents` | `document_id` | 15 | 1 |
| EngagementTerms | `lh_knowledge` | `engagement_terms` | `terms_id` | 18 | 1 |
| PrecedentClause | `lh_knowledge` | `precedent_clauses` | `clause_id` | 11 | 2 |
| ClauseUse | `lh_knowledge` | `clause_uses` | `clause_use_id` | 6 | 2 |
| MatterLesson | `lh_knowledge` | `matter_lessons` | `lesson_id` | 5 | 2 |

## Relationship types

| Relationship | Origin -> Target | Mapping table | Match with origin | Match with target | Bind in challenge |
|---|---|---|---|---|---|
| `SectorHasParent` | Sector -> Sector | `lh_knowledge.noslegal_sectors` | `sector_code` | `parent_sector_code` | 2, 4 |
| `WorkTypeHasParent` | WorkType -> WorkType | `lh_knowledge.noslegal_work_types` | `work_type_code` | `parent_work_type_code` | 2 |
| `PlaceWithin` | Place -> Place | `lh_knowledge.noslegal_places` | `place_code` | `parent_place_code` | - |
| `MappingFromFirmSector` | SectorMapping -> FirmSector | `lh_knowledge.sector_mappings` | `mapping_id` | `firm_sector_code` | 4 |
| `MappingToSector` | SectorMapping -> Sector | `lh_knowledge.sector_mappings` | `mapping_id` | `noslegal_sector_code` | 4 |
| `MarketIsPlace` | FirmMarket -> Place | `lh_knowledge.market_place_map` | `market_code` | `place_code` | 4 |
| `MarketIsSector` | FirmMarket -> Sector | `lh_knowledge.market_sector_map` | `market_code` | `sector_code` | 4 |
| `ClientPrimarySector` | Client -> Sector | `lh_finance.clients` | `client_id` | `primary_sector_code` | 4 |
| `ClientDomiciledIn` | Client -> Place | `lh_finance.clients` | `client_id` | `domicile_place_code` | - |
| `ClientRecordedUnderFirmSector` | Client -> FirmSector | `lh_finance.clients` | `client_id` | `crm_firm_sector_code` | - |
| `MatterForClient` | Matter -> Client | `lh_finance.matters` | `matter_id` | `client_id` | 1, 4 |
| `MatterHasWorkType` | Matter -> WorkType | `lh_finance.matters` | `matter_id` | `work_type_code` | 2 |
| `MatterInSector` | Matter -> Sector | `lh_finance.matter_sectors` | `matter_id` | `sector_code` | 2, 4 |
| `MatterGovernedBy` | Matter -> Place | `lh_finance.matters` | `matter_id` | `governing_law_code` | 2 |
| `MatterRecordedUnderFirmSector` | Matter -> FirmSector | `lh_finance.matters` | `matter_id` | `firm_sector_code` | 4 |
| `MatterInMarket` | Matter -> FirmMarket | `lh_finance.matters` | `matter_id` | `market_code` | 4 |
| `FinancialsForMatter` | MatterFinancials -> Matter | `lh_finance.matter_financials` | `matter_period_id` | `matter_id` | 1, 4 |
| `FinancialsInPeriod` | MatterFinancials -> FinancialPeriod | `lh_finance.matter_financials` | `matter_period_id` | `period_id` | 1, 4 |
| `DocumentForClient` | KnowHowDocument -> Client | `lh_knowledge.knowhow_documents` | `document_id` | `client_id` | 1 |
| `DocumentForMatter` | KnowHowDocument -> Matter | `lh_knowledge.knowhow_documents` | `document_id` | `matter_id` | - |
| `DocumentInSector` | KnowHowDocument -> Sector | `lh_knowledge.knowhow_documents` | `document_id` | `sector_code` | - |
| `TermsFromDocument` | EngagementTerms -> KnowHowDocument | `lh_knowledge.engagement_terms` | `terms_id` | `document_id` | 1 |
| `TermsForClient` | EngagementTerms -> Client | `lh_knowledge.engagement_terms` | `terms_id` | `client_id` | 1 |
| `TermsForMatter` | EngagementTerms -> Matter | `lh_knowledge.engagement_terms` | `terms_id` | `matter_id` | 1 |
| `TermsGovernedBy` | EngagementTerms -> Place | `lh_knowledge.engagement_terms` | `terms_id` | `governing_law_code` | 1 |
| `MatterHasApplicableTerms` | Matter -> EngagementTerms | `lh_knowledge.matter_applicable_terms` | `matter_id` | `terms_id` | 1 |
| `ClauseFromDocument` | PrecedentClause -> KnowHowDocument | `lh_knowledge.precedent_clauses` | `clause_id` | `document_id` | - |
| `ClauseForJurisdiction` | PrecedentClause -> Place | `lh_knowledge.precedent_clauses` | `clause_id` | `jurisdiction_code` | - |
| `ClauseUseOnMatter` | ClauseUse -> Matter | `lh_knowledge.clause_uses` | `clause_use_id` | `matter_id` | 2 |
| `ClauseUseOfPrecedent` | ClauseUse -> PrecedentClause | `lh_knowledge.clause_uses` | `clause_use_id` | `clause_id` | 2 |
| `ClauseUseEvidence` | ClauseUse -> KnowHowDocument | `lh_knowledge.clause_uses` | `clause_use_id` | `document_id` | - |
| `LessonForMatter` | MatterLesson -> Matter | `lh_knowledge.matter_lessons` | `lesson_id` | `matter_id` | 2 |
| `LessonFromDocument` | MatterLesson -> KnowHowDocument | `lh_knowledge.matter_lessons` | `lesson_id` | `document_id` | - |

Origin entity property = the origin entity's key; target entity property = the target entity's key. Rows whose target column is empty (for example a framework engagement with no matter) simply produce no relationship instance.
