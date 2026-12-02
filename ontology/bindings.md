# Ontology bindings

Challenges 1 and 3 build one shared ontology, `onto_know_how`. Participants create it with the Ontology agent and use this guide to check its draft: Challenge 1 covers the entity types and relationship types marked **1** below, and the optional Challenge 3 adds the ones marked **3** and builds on the types of Challenge 1. `contoso-legal-know-how.rdf` is the reference model for both. On the optional import route, import it once into a new, empty ontology item and bind the types marked **1** in Challenge 1 and **3** in Challenge 3. Rows marked - are only in `contoso-legal-full.rdf`, the complete model the facilitators bind for the demo.

All relationship types use **Use mapping table: On**; the *Match with* columns are columns of the mapping table. Lakehouse `lh_knowledge` holds taxonomy and know-how; `lh_finance` holds clients, matters and financials. The ontology joins the two silos.


## Entity types

| Entity type | Lakehouse | Table | Key property | Properties | Bind in challenge |
|---|---|---|---|---|---|
| Sector | `lh_knowledge` | `noslegal_sectors` | `sector_code` | 9 | 1 |
| WorkType | `lh_knowledge` | `noslegal_work_types` | `work_type_code` | 8 | 1 |
| Place | `lh_knowledge` | `noslegal_places` | `place_code` | 8 | 1 |
| FirmSector | `lh_finance` | `firm_sectors` | `firm_sector_code` | 6 | 3 |
| FirmMarket | `lh_finance` | `firm_markets` | `market_code` | 4 | 3 |
| SectorMapping | `lh_knowledge` | `sector_mappings` | `mapping_id` | 11 | 3 |
| Client | `lh_finance` | `clients` | `client_id` | 9 | 1 |
| Matter | `lh_finance` | `matters` | `matter_id` | 15 | 1 |
| FinancialPeriod | `lh_finance` | `financial_periods` | `period_id` | 8 | 1 |
| MatterFinancials | `lh_finance` | `matter_financials` | `matter_period_id` | 11 | 1 |
| KnowHowDocument | `lh_knowledge` | `knowhow_documents` | `document_id` | 15 | 1 |
| EngagementTerms | `lh_knowledge` | `engagement_terms` | `terms_id` | 18 | 1 |
| PrecedentClause | `lh_knowledge` | `precedent_clauses` | `clause_id` | 11 | 1 |
| ClauseUse | `lh_knowledge` | `clause_uses` | `clause_use_id` | 6 | 1 |
| MatterLesson | `lh_knowledge` | `matter_lessons` | `lesson_id` | 5 | 1 |

## Relationship types

| Relationship | Origin -> Target | Mapping table | Match with origin | Match with target | Bind in challenge |
|---|---|---|---|---|---|
| `SectorHasParent` | Sector -> Sector | `lh_knowledge.noslegal_sectors` | `sector_code` | `parent_sector_code` | 1 |
| `WorkTypeHasParent` | WorkType -> WorkType | `lh_knowledge.noslegal_work_types` | `work_type_code` | `parent_work_type_code` | 1 |
| `PlaceWithin` | Place -> Place | `lh_knowledge.noslegal_places` | `place_code` | `parent_place_code` | - |
| `MappingFromFirmSector` | SectorMapping -> FirmSector | `lh_knowledge.sector_mappings` | `mapping_id` | `firm_sector_code` | 3 |
| `MappingToSector` | SectorMapping -> Sector | `lh_knowledge.sector_mappings` | `mapping_id` | `noslegal_sector_code` | 3 |
| `MarketIsPlace` | FirmMarket -> Place | `lh_knowledge.market_place_map` | `market_code` | `place_code` | 3 |
| `MarketIsSector` | FirmMarket -> Sector | `lh_knowledge.market_sector_map` | `market_code` | `sector_code` | 3 |
| `ClientPrimarySector` | Client -> Sector | `lh_finance.clients` | `client_id` | `primary_sector_code` | 3 |
| `ClientDomiciledIn` | Client -> Place | `lh_finance.clients` | `client_id` | `domicile_place_code` | - |
| `ClientRecordedUnderFirmSector` | Client -> FirmSector | `lh_finance.clients` | `client_id` | `crm_firm_sector_code` | - |
| `MatterForClient` | Matter -> Client | `lh_finance.matters` | `matter_id` | `client_id` | 1 |
| `MatterHasWorkType` | Matter -> WorkType | `lh_finance.matters` | `matter_id` | `work_type_code` | 1 |
| `MatterInSector` | Matter -> Sector | `lh_finance.matter_sectors` | `matter_id` | `sector_code` | 1 |
| `MatterGovernedBy` | Matter -> Place | `lh_finance.matters` | `matter_id` | `governing_law_code` | 1 |
| `MatterRecordedUnderFirmSector` | Matter -> FirmSector | `lh_finance.matters` | `matter_id` | `firm_sector_code` | 3 |
| `MatterInMarket` | Matter -> FirmMarket | `lh_finance.matters` | `matter_id` | `market_code` | 3 |
| `FinancialsForMatter` | MatterFinancials -> Matter | `lh_finance.matter_financials` | `matter_period_id` | `matter_id` | 1 |
| `FinancialsInPeriod` | MatterFinancials -> FinancialPeriod | `lh_finance.matter_financials` | `matter_period_id` | `period_id` | 1 |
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
| `ClauseUseOnMatter` | ClauseUse -> Matter | `lh_knowledge.clause_uses` | `clause_use_id` | `matter_id` | 1 |
| `ClauseUseOfPrecedent` | ClauseUse -> PrecedentClause | `lh_knowledge.clause_uses` | `clause_use_id` | `clause_id` | 1 |
| `ClauseUseEvidence` | ClauseUse -> KnowHowDocument | `lh_knowledge.clause_uses` | `clause_use_id` | `document_id` | - |
| `LessonForMatter` | MatterLesson -> Matter | `lh_knowledge.matter_lessons` | `lesson_id` | `matter_id` | 1 |
| `LessonFromDocument` | MatterLesson -> KnowHowDocument | `lh_knowledge.matter_lessons` | `lesson_id` | `document_id` | - |

Origin entity property = the origin entity's key; target entity property = the target entity's key. Rows whose target column is empty (for example a framework engagement with no matter) simply produce no relationship instance.
