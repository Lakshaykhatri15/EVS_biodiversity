# Retrieval Log

All data downloads for the EVS Biodiversity project, with query parameters, dates, row counts, and DOIs.

---

## iNaturalist Downloads

Retrieved via iNaturalist API v1 (`api.inaturalist.org/v1/observations`), paginated at 200 records per page, rate-limited to 60 req/min. Taxonomy (family names, species names) backfilled via the taxa API endpoint.

### iNat Park Plantae
- **Date:** 2026-12-05
- **Query:** swlat=12.9435, swlng=77.5796, nelat=12.9562, nelng=77.59, d1=2020-01-01, d2=2025-12-31, taxon_id=47126, quality_grade=any
- **File:** `data/raw/inat_park_plantae.csv`
- **Row count:** 2,462
- **Columns:** 16 (id, observed_on, quality_grade, user_login, license, url, latitude, longitude, positional_accuracy, coordinates_obscured, captive_cultivated, scientific_name, taxon_id, taxon_species_name, taxon_family_name, iconic_taxon_name)

### iNat Park Insecta
- **Date:** 2026-12-05
- **Query:** swlat=12.9435, swlng=77.5796, nelat=12.9562, nelng=77.59, d1=2020-01-01, d2=2025-12-31, taxon_id=47158, quality_grade=any
- **File:** `data/raw/inat_park_insecta.csv`
- **Row count:** 2,168

### iNat Urban Plantae
- **Date:** 2026-12-05
- **Query:** swlat=12.9300, swlng=77.58, nelat=12.9405, nelng=77.59, d1=2020-01-01, d2=2025-12-31, taxon_id=47126, quality_grade=any
- **File:** `data/raw/inat_urban_plantae.csv`
- **Row count:** 87

### iNat Urban Insecta
- **Date:** 2026-12-05
- **Query:** swlat=12.9300, swlng=77.58, nelat=12.9405, nelng=77.59, d1=2020-01-01, d2=2025-12-31, taxon_id=47158, quality_grade=any
- **File:** `data/raw/inat_urban_insecta.csv`
- **Row count:** 77

---

## GBIF Downloads

Retrieved via GBIF occurrence search API (`api.gbif.org/v1/occurrence/search`) with WKT polygon geometry, paginated at 300 records per page.

**Citation:** GBIF.org (2026) GBIF Occurrence Download. Available at https://www.gbif.org.  
**iNaturalist dataset on GBIF:** doi.org/10.15468/ab3s5x (datasetKey: 50c9509d-22c7-4a22-a47d-8c48425ef4a7)

### GBIF Park Plantae
- **Date:** 2026-12-05
- **Query:** WKT polygon for Lalbagh, taxonKey=6 (Plantae), year=2020-2025
- **File:** `data/raw/gbif_park_plantae.csv`
- **Row count:** 268

### GBIF Park Insecta
- **Date:** 2026-12-05
- **Query:** WKT polygon for Lalbagh, taxonKey=216 (Insecta), year=2020-2025
- **File:** `data/raw/gbif_park_insecta.csv`
- **Row count:** 541

### GBIF Urban Plantae
- **Date:** 2026-12-05
- **Query:** WKT polygon for urban zone, taxonKey=6 (Plantae), year=2020-2025
- **File:** `data/raw/gbif_urban_plantae.csv`
- **Row count:** 11

### GBIF Urban Insecta
- **Date:** 2026-12-05
- **Query:** WKT polygon for urban zone, taxonKey=216 (Insecta), year=2020-2025
- **File:** `data/raw/gbif_urban_insecta.csv`
- **Row count:** 9

---

## Overlap Removal

iNaturalist records identified in GBIF files by datasetKey `50c9509d-22c7-4a22-a47d-8c48425ef4a7` (iNaturalist Research-grade Observations, doi.org/10.15468/ab3s5x).

| GBIF File | Original | iNat Removed | GBIF-only Remaining |
|-----------|----------|--------------|---------------------|
| gbif_park_plantae | 268 | 156 | 112 |
| gbif_park_insecta | 541 | 530 | 11 |
| gbif_urban_plantae | 11 | 5 | 6 |
| gbif_urban_insecta | 9 | 9 | 0 |
| **Total** | **829** | **700** | **129** |

Deduplicated files saved as `data/raw/gbif_*_deduped.csv` alongside originals.

**Note:** The urban insecta GBIF file has 0 non-iNaturalist records after deduplication. All 9 original records were sourced from iNaturalist. This zone/taxon combination relies entirely on iNaturalist data.
