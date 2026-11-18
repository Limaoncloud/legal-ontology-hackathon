# NOSLegal taxonomy v4.02 files

Notebook `01_load_lakehouses` reads the NOSLegal taxonomy from CSV files in this folder, exactly as published. Add these four files before you run it:

| File | Facet |
|---|---|
| `v4.02_1.0_work_types.csv` | 1 - Work types |
| `v4.02_5.0_sectors_core .csv` | 5 - Sectors (core); note the space before `.csv` in the published file name |
| `v4.02_6.0_places_core.csv` | 6 - Places (core) |
| `v4.02_6.5_xp_legal_system_subdivisions.csv` | 6 - Places extension: legal system subdivisions (England and Wales, Scotland, Northern Ireland and others) |

Where to get them:

* The starter repository, [fabric-ontology-hackathon](https://github.com/david-pizzi-msft/fabric-ontology-hackathon), folder `data/noslegal-taxonomy/v4`, or
* NOSLegal's own distribution ([noslegal.org](https://www.noslegal.org/resources/the-taxonomy/) or [github.com/noslegal/taxonomy](https://github.com/noslegal/taxonomy)): export each facet sheet to CSV with the names above.

The notebook matches files by pattern (`*1.0_work_types.csv`, `*5.0_sectors_core*.csv`, `*6.0_places_core.csv`, `*6.5_xp_legal_system_subdivisions.csv`) and logs two data-quality fixes it applies to v4.02: a mistyped parent code and an unquoted comma.

The NOSLegal taxonomy is open source under the Apache 2.0 licence.
