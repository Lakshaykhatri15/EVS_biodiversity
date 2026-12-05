# Feasibility Log

**Date checked:** 2026-12-05  
**Checked by:** Lakshay Khatri  
**Method:** iNaturalist API v1 and GBIF occurrence search API  
**Date range:** 2020-01-01 to 2025-12-31

## iNaturalist Counts

| Zone   | Taxon    | Observations | Species | Observers |
|--------|----------|--------------|---------|-----------|
| Park   | Plantae  | 2,462        | 504     | 378       |
| Park   | Insecta  | 2,168        | 511     | 288       |
| Urban  | Plantae  | 87           | 70      | 27        |
| Urban  | Insecta  | 77           | 57      | 26        |

## GBIF Counts (includes iNaturalist-sourced records; overlap removed in Phase 1)

| Zone   | Taxon    | Records |
|--------|----------|---------|
| Park   | Plantae  | 268     |
| Park   | Insecta  | 541     |
| Urban  | Plantae  | 11      |
| Urban  | Insecta  | 9       |

## Decision Rule

Threshold: ≥30 records and ≥5 observers per zone per taxon group.

| Zone   | Taxon    | Records ≥ 30 | Observers ≥ 5 | Result |
|--------|----------|--------------|---------------|--------|
| Park   | Plantae  | ✓ (2,462)    | ✓ (378)       | PASS   |
| Park   | Insecta  | ✓ (2,168)    | ✓ (288)       | PASS   |
| Urban  | Plantae  | ✓ (87)       | ✓ (27)        | PASS   |
| Urban  | Insecta  | ✓ (77)       | ✓ (26)        | PASS   |

**Outcome:** All zones pass the threshold. No fallback required.

## Notes

- Park zone has substantially more observations than the urban zone, which is expected for a well-documented botanical garden. Rarefaction in Phase 3 will correct for this sampling effort difference.
- Urban zone records are modest but sufficient for rarefied comparison.
- GBIF records will add non-iNaturalist sources (herbaria, museums) after overlap removal.
