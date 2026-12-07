# Ontology bindings

Challenges 1 and 3 build one shared ontology, `onto_know_how`. Participants create it with the Ontology agent and use this guide to check its draft. Entity types are marked **1** or **3** in the entity table; relationship types are grouped into separate Challenge 1, Challenge 3 and full-model-only tables below. The optional Challenge 3 builds on the types of Challenge 1. `contoso-legal-know-how.rdf` is the reference model for both. On the optional import route, import it once into a new, empty ontology item and bind the types for your challenge. The full-model-only relationships are in `contoso-legal-full.rdf`, the complete model the facilitators bind for the demo.

Lakehouse `lh_knowledge` holds taxonomy and know-how; `lh_finance` holds clients, matters and financials. The ontology joins the two silos.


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

Set Fabric's **Use mapping table** switch as shown in each row:

* **Off:** join the listed origin and target properties directly. The origin property is the foreign key on the origin entity's source table, not necessarily that entity's key.
* **On:** select the listed mapping table. Match each endpoint's key property to its corresponding *Match with* column in that table. Both *Match with* columns belong to the mapping table.

Properties are written as `EntityType.property_name`. These settings do not change the entity keys listed above.

### Challenge 1 - 17 relationship types

| Relationship | Origin entity property | Target entity property | Use mapping table | Mapping table | Match with origin | Match with target |
|---|---|---|---|---|---|---|
| `SectorHasParent` | `Sector.parent_sector_code` | `Sector.sector_code` | Off | - | - | - |
| `WorkTypeHasParent` | `WorkType.parent_work_type_code` | `WorkType.work_type_code` | Off | - | - | - |
| `MatterForClient` | `Matter.client_id` | `Client.client_id` | Off | - | - | - |
| `MatterHasWorkType` | `Matter.work_type_code` | `WorkType.work_type_code` | Off | - | - | - |
| `MatterInSector` | `Matter.matter_id` | `Sector.sector_code` | On | `lh_finance.matter_sectors` | `matter_id` | `sector_code` |
| `MatterGovernedBy` | `Matter.governing_law_code` | `Place.place_code` | Off | - | - | - |
| `FinancialsForMatter` | `MatterFinancials.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `FinancialsInPeriod` | `MatterFinancials.period_id` | `FinancialPeriod.period_id` | Off | - | - | - |
| `DocumentForClient` | `KnowHowDocument.client_id` | `Client.client_id` | Off | - | - | - |
| `TermsFromDocument` | `EngagementTerms.document_id` | `KnowHowDocument.document_id` | Off | - | - | - |
| `TermsForClient` | `EngagementTerms.client_id` | `Client.client_id` | Off | - | - | - |
| `TermsForMatter` | `EngagementTerms.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `TermsGovernedBy` | `EngagementTerms.governing_law_code` | `Place.place_code` | Off | - | - | - |
| `MatterHasApplicableTerms` | `Matter.matter_id` | `EngagementTerms.terms_id` | On | `lh_knowledge.matter_applicable_terms` | `matter_id` | `terms_id` |
| `ClauseUseOnMatter` | `ClauseUse.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `ClauseUseOfPrecedent` | `ClauseUse.clause_id` | `PrecedentClause.clause_id` | Off | - | - | - |
| `LessonForMatter` | `MatterLesson.matter_id` | `Matter.matter_id` | Off | - | - | - |

### Challenge 3 - 7 additional relationship types

| Relationship | Origin entity property | Target entity property | Use mapping table | Mapping table | Match with origin | Match with target |
|---|---|---|---|---|---|---|
| `MappingFromFirmSector` | `SectorMapping.firm_sector_code` | `FirmSector.firm_sector_code` | Off | - | - | - |
| `MappingToSector` | `SectorMapping.noslegal_sector_code` | `Sector.sector_code` | Off | - | - | - |
| `MarketIsPlace` | `FirmMarket.market_code` | `Place.place_code` | On | `lh_knowledge.market_place_map` | `market_code` | `place_code` |
| `MarketIsSector` | `FirmMarket.market_code` | `Sector.sector_code` | On | `lh_knowledge.market_sector_map` | `market_code` | `sector_code` |
| `ClientPrimarySector` | `Client.primary_sector_code` | `Sector.sector_code` | Off | - | - | - |
| `MatterRecordedUnderFirmSector` | `Matter.firm_sector_code` | `FirmSector.firm_sector_code` | Off | - | - | - |
| `MatterInMarket` | `Matter.market_code` | `FirmMarket.market_code` | Off | - | - | - |

### Full model only - 9 additional relationship types

These relationships are only in `contoso-legal-full.rdf`, not the Challenge 1 or combined Challenges 1 and 3 reference.

| Relationship | Origin entity property | Target entity property | Use mapping table | Mapping table | Match with origin | Match with target |
|---|---|---|---|---|---|---|
| `PlaceWithin` | `Place.parent_place_code` | `Place.place_code` | Off | - | - | - |
| `ClientDomiciledIn` | `Client.domicile_place_code` | `Place.place_code` | Off | - | - | - |
| `ClientRecordedUnderFirmSector` | `Client.crm_firm_sector_code` | `FirmSector.firm_sector_code` | Off | - | - | - |
| `DocumentForMatter` | `KnowHowDocument.matter_id` | `Matter.matter_id` | Off | - | - | - |
| `DocumentInSector` | `KnowHowDocument.sector_code` | `Sector.sector_code` | Off | - | - | - |
| `ClauseFromDocument` | `PrecedentClause.document_id` | `KnowHowDocument.document_id` | Off | - | - | - |
| `ClauseForJurisdiction` | `PrecedentClause.jurisdiction_code` | `Place.place_code` | Off | - | - | - |
| `ClauseUseEvidence` | `ClauseUse.document_id` | `KnowHowDocument.document_id` | Off | - | - | - |
| `LessonFromDocument` | `MatterLesson.document_id` | `KnowHowDocument.document_id` | Off | - | - | - |

For example, `FinancialsForMatter` joins `matter_financials.matter_id = matters.matter_id`. `matter_period_id` still identifies a financial row; it is not the join column for this relationship.

`MatterHasApplicableTerms` uses `lh_knowledge.matter_applicable_terms` so that framework terms can apply even when `engagement_terms.matter_id` is empty. Do not substitute `TermsForMatter`, which links only terms with a specific matter reference.

If you want to expose assignment attributes as entity properties, you can model a bridge table as its own entity with direct relationships to both endpoints (for example, a `MatterSector` entity with `is_primary`). That is an alternative model, not a requirement for the reference RDFs in this guide.

An empty reference, such as `EngagementTerms.matter_id` for framework terms, produces no instance of that relationship. Keep the source entity; do not invent a target.
