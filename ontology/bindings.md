# Ontology bindings

Import the RDF for your challenge into a new, empty ontology item, then bind each entity type and relationship type as below. All relationship types use **Use mapping table: On**; the *Match with* columns are columns of the mapping table. Lakehouse `lh_knowledge` holds taxonomy and know-how; `lh_finance` holds clients, matters and financials. The ontology joins the two silos.


## Entity types

| Entity type | Lakehouse | Table | Key property | Properties | Used in |
|---|---|---|---|---|---|
| Sector | `lh_knowledge` | `noslegal_sectors` | `sector_code` | 9 | 1, 3 |
| WorkType | `lh_knowledge` | `noslegal_work_types` | `work_type_code` | 8 | 3 |
| Place | `lh_knowledge` | `noslegal_places` | `place_code` | 8 | 1, 2, 3 |
| FirmSector | `lh_finance` | `firm_sectors` | `firm_sector_code` | 6 | 1 |
| FirmMarket | `lh_finance` | `firm_markets` | `market_code` | 4 | 1 |
| SectorMapping | `lh_knowledge` | `sector_mappings` | `mapping_id` | 11 | 1 |
| Client | `lh_finance` | `clients` | `client_id` | 9 | 1, 2, 3 |
| Matter | `lh_finance` | `matters` | `matter_id` | 15 | 1, 2, 3 |
| FinancialPeriod | `lh_finance` | `financial_periods` | `period_id` | 8 | 1, 2 |
| MatterFinancials | `lh_finance` | `matter_financials` | `matter_period_id` | 11 | 1, 2, 3 |
| KnowHowDocument | `lh_knowledge` | `knowhow_documents` | `document_id` | 15 | 2 |
| EngagementTerms | `lh_knowledge` | `engagement_terms` | `terms_id` | 18 | 2 |
| PrecedentClause | `lh_knowledge` | `precedent_clauses` | `clause_id` | 11 | 3 |
| ClauseUse | `lh_knowledge` | `clause_uses` | `clause_use_id` | 6 | 3 |
| MatterLesson | `lh_knowledge` | `matter_lessons` | `lesson_id` | 5 | 3 |

## Relationship types

| Relationship | Origin -> Target | Mapping table | Match with origin | Match with target | Used in |
|---|---|---|---|---|---|
| `SectorHasParent` | Sector -> Sector | `lh_knowledge.noslegal_sectors` | `sector_code` | `parent_sector_code` | 1, 3 |
| `WorkTypeHasParent` | WorkType -> WorkType | `lh_knowledge.noslegal_work_types` | `work_type_code` | `parent_work_type_code` | 3 |
| `PlaceWithin` | Place -> Place | `lh_knowledge.noslegal_places` | `place_code` | `parent_place_code` | - |
| `MappingFromFirmSector` | SectorMapping -> FirmSector | `lh_knowledge.sector_mappings` | `mapping_id` | `firm_sector_code` | 1 |
| `MappingToSector` | SectorMapping -> Sector | `lh_knowledge.sector_mappings` | `mapping_id` | `noslegal_sector_code` | 1 |
| `MarketIsPlace` | FirmMarket -> Place | `lh_knowledge.market_place_map` | `market_code` | `place_code` | 1 |
| `MarketIsSector` | FirmMarket -> Sector | `lh_knowledge.market_sector_map` | `market_code` | `sector_code` | 1 |
| `ClientPrimarySector` | Client -> Sector | `lh_finance.clients` | `client_id` | `primary_sector_code` | 1 |
| `ClientDomiciledIn` | Client -> Place | `lh_finance.clients` | `client_id` | `domicile_place_code` | - |
| `ClientRecordedUnderFirmSector` | Client -> FirmSector | `lh_finance.clients` | `client_id` | `crm_firm_sector_code` | - |
| `MatterForClient` | Matter -> Client | `lh_finance.matters` | `matter_id` | `client_id` | 1, 2, 3 |
| `MatterHasWorkType` | Matter -> WorkType | `lh_finance.matters` | `matter_id` | `work_type_code` | 3 |
| `MatterInSector` | Matter -> Sector | `lh_finance.matter_sectors` | `matter_id` | `sector_code` | 1, 3 |
| `MatterGovernedBy` | Matter -> Place | `lh_finance.matters` | `matter_id` | `governing_law_code` | 3 |
| `MatterRecordedUnderFirmSector` | Matter -> FirmSector | `lh_finance.matters` | `matter_id` | `firm_sector_code` | 1 |
| `MatterInMarket` | Matter -> FirmMarket | `lh_finance.matters` | `matter_id` | `market_code` | 1 |
| `FinancialsForMatter` | MatterFinancials -> Matter | `lh_finance.matter_financials` | `matter_period_id` | `matter_id` | 1, 2, 3 |
| `FinancialsInPeriod` | MatterFinancials -> FinancialPeriod | `lh_finance.matter_financials` | `matter_period_id` | `period_id` | 1, 2 |
| `DocumentForClient` | KnowHowDocument -> Client | `lh_knowledge.knowhow_documents` | `document_id` | `client_id` | 2 |
| `DocumentForMatter` | KnowHowDocument -> Matter | `lh_knowledge.knowhow_documents` | `document_id` | `matter_id` | - |
| `DocumentInSector` | KnowHowDocument -> Sector | `lh_knowledge.knowhow_documents` | `document_id` | `sector_code` | - |
| `TermsFromDocument` | EngagementTerms -> KnowHowDocument | `lh_knowledge.engagement_terms` | `terms_id` | `document_id` | 2 |
| `TermsForClient` | EngagementTerms -> Client | `lh_knowledge.engagement_terms` | `terms_id` | `client_id` | 2 |
| `TermsForMatter` | EngagementTerms -> Matter | `lh_knowledge.engagement_terms` | `terms_id` | `matter_id` | 2 |
| `TermsGovernedBy` | EngagementTerms -> Place | `lh_knowledge.engagement_terms` | `terms_id` | `governing_law_code` | 2 |
| `MatterHasApplicableTerms` | Matter -> EngagementTerms | `lh_knowledge.matter_applicable_terms` | `matter_id` | `terms_id` | 2 |
| `ClauseFromDocument` | PrecedentClause -> KnowHowDocument | `lh_knowledge.precedent_clauses` | `clause_id` | `document_id` | - |
| `ClauseForJurisdiction` | PrecedentClause -> Place | `lh_knowledge.precedent_clauses` | `clause_id` | `jurisdiction_code` | - |
| `ClauseUseOnMatter` | ClauseUse -> Matter | `lh_knowledge.clause_uses` | `clause_use_id` | `matter_id` | 3 |
| `ClauseUseOfPrecedent` | ClauseUse -> PrecedentClause | `lh_knowledge.clause_uses` | `clause_use_id` | `clause_id` | 3 |
| `ClauseUseEvidence` | ClauseUse -> KnowHowDocument | `lh_knowledge.clause_uses` | `clause_use_id` | `document_id` | - |
| `LessonForMatter` | MatterLesson -> Matter | `lh_knowledge.matter_lessons` | `lesson_id` | `matter_id` | 3 |
| `LessonFromDocument` | MatterLesson -> KnowHowDocument | `lh_knowledge.matter_lessons` | `lesson_id` | `document_id` | - |

Origin entity property = the origin entity's key; target entity property = the target entity's key. Rows whose target column is empty (for example a framework engagement with no matter) simply produce no relationship instance.
