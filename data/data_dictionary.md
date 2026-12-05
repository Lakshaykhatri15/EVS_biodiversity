# Data Dictionary

Defines every column in `data/clean/clean_records.csv` and `data/clean/clean_records_with_ni.csv`.

| Column | Type | Source | Description |
|--------|------|--------|-------------|
| `id` | string | iNat/GBIF | Unique observation or occurrence identifier. iNaturalist observation ID or GBIF occurrence ID. |
| `observed_on` | datetime | iNat/GBIF | Date the organism was observed (YYYY-MM-DD). |
| `quality_grade` | string | iNat | iNaturalist quality grade: `research` (community-verified), `needs_id`, or `casual`. GBIF records are tagged as `research`. |
| `user_login` | string | iNat/GBIF | Observer's iNaturalist login name, or GBIF `recordedBy` field. Used for observer counts and deduplication. |
| `license` | string | iNat/GBIF | Licence code. iNaturalist uses short codes (`cc0`, `cc-by`, `cc-by-nc`). GBIF uses full URLs. |
| `url` | string | iNat/GBIF | Direct URL to the observation on iNaturalist or occurrence on GBIF. |
| `latitude` | float | iNat/GBIF | Decimal latitude (EPSG:4326, WGS84). |
| `longitude` | float | iNat/GBIF | Decimal longitude (EPSG:4326, WGS84). |
| `positional_accuracy` | float | iNat/GBIF | GPS accuracy in metres. Records >250 m removed in cleaning step 3. |
| `coordinates_obscured` | string | iNat | Whether coordinates were obscured by iNaturalist for sensitive species. All `True` values removed in step 4. |
| `captive_cultivated` | string | iNat | Whether the organism was captive or cultivated. Casual-grade (which includes cultivated) records are removed by quality-grade filter. |
| `scientific_name` | string | iNat/GBIF | Original scientific name as recorded by the observer or data source. |
| `taxon_id` | string | iNat/GBIF | Taxon identifier from iNaturalist or GBIF occurrence ID for GBIF records. |
| `taxon_species_name` | string | iNat/GBIF | Species-level binomial name from the source. May be empty for genus-level or higher identifications. |
| `taxon_family_name` | string | iNat/GBIF | Taxonomic family name. Backfilled via iNaturalist taxa API for iNat records; directly from GBIF for GBIF records. |
| `iconic_taxon_name` | string | iNat/GBIF | High-level taxon group from iNaturalist (`Plantae`, `Insecta`). For GBIF records, this is the kingdom. |
| `source` | string | Pipeline | Data source: `inat` (iNaturalist) or `gbif` (GBIF, after overlap removal). Added in step 1. |
| `zone` | string | Pipeline | Study zone: `park` (Lalbagh Botanical Garden) or `urban` (Basavanagudi/Jayanagar). Assigned from filename in step 1, verified by spatial filter in step 2. |
| `taxon_group` | string | Pipeline | Taxon group: `plantae` or `insecta`. Assigned from filename in step 1. |
| `accuracy_missing` | boolean | Pipeline | `True` if `positional_accuracy` was null/missing. These records are kept but flagged (step 3). |
| `accepted_species` | string | Pipeline | Accepted species name after GBIF species match API standardisation (step 8). Used for richness counts. |
| `match_type` | string | Pipeline | GBIF species match result: `EXACT`, `FUZZY`, `HIGHERRANK`, `NONE`, or `ERROR`. Non-exact matches reviewed manually. |
| `is_species` | boolean | Pipeline | `True` if `accepted_species` contains a binomial (genus + epithet). Only species-level records (is_species=True) count towards observed richness S (step 9). |
| `licence_ok` | boolean | Pipeline | `True` if licence is CC0, CC BY, or CC BY-NC (acceptable for this study). Records with other licences are flagged but not removed (step 10). |

## File Differences

- **clean_records.csv**: Research Grade observations only (quality_grade = `research`).
- **clean_records_with_ni.csv**: Research Grade + Needs ID observations (quality_grade = `research` or `needs_id`). Used for sensitivity check only.
