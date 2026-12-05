# Plant and Insect Biodiversity Comparison Using Citizen-Science Secondary Data: Lalbagh Botanical Garden vs. Adjacent Urban Zone

**Course:** Environmental Studies (BCS506)  
**Institution:** BMS Institute of Technology & Management, Dept. of CSE  
**Semester:** V Sem Mini Project  
**Author:** Lakshay Khatri  
**Date:** December 2026

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Study Area and Sites](#2-study-area-and-sites)
3. [Data Sources](#3-data-sources)
4. [Methodology](#4-methodology)
5. [Data Cleaning Pipeline](#5-data-cleaning-pipeline)
6. [Results](#6-results)
7. [Sensitivity Analysis](#7-sensitivity-analysis)
8. [Discussion](#8-discussion)
9. [Limitations](#9-limitations)
10. [Conclusion](#10-conclusion)
11. [References](#11-references)

---

## 1. Introduction

Urban green spaces such as botanical gardens serve as refugia for biodiversity amid rapidly expanding cities. Bengaluru, one of India's fastest-growing metropolitan areas, has experienced significant loss of vegetation cover over recent decades. Lalbagh Botanical Garden, a heritage green space of approximately 0.97 km² in south Bengaluru, is one such refugium. Understanding whether such curated green spaces harbour richer plant and insect communities than the surrounding built-up neighbourhoods is a question of both ecological and urban-planning significance.

**Research Question:** Does Lalbagh Botanical Garden support higher recorded plant and insect species richness than the adjacent urban zone (Basavanagudi/Jayanagar 4th Block) over the period 2020–2025, as measured by citizen-science secondary data from iNaturalist and GBIF?

This study uses exclusively secondary data from two global citizen-science platforms — iNaturalist and the Global Biodiversity Information Facility (GBIF) — to compare species richness of Plantae and Insecta between the park and an area-matched urban zone immediately south of it. No fieldwork was conducted; all observations are contributed by independent citizen scientists.

---

## 2. Study Area and Sites

### 2.1 Park Zone — Lalbagh Botanical Garden

Lalbagh Botanical Garden (12.943–12.958°N, 77.578–77.591°E) is a 240-year-old botanical garden in south Bengaluru, Karnataka. The garden contains over 1,800 species of plants, including several century-old trees, a glasshouse, a lake, and landscaped lawns. It is a designated heritage site and a popular destination for walkers, photographers, and naturalists.

- **Area:** ~0.97 km² (computed in EPSG:32643, UTM Zone 43N)
- **Polygon:** 19-vertex boundary stored in `geo/park.geojson`

### 2.2 Urban Zone — Basavanagudi / Jayanagar 4th Block

The urban comparison zone lies immediately south of Lalbagh, covering parts of Basavanagudi and Jayanagar 4th Block. This is a medium-density residential neighbourhood with tree-lined streets, small parks, and commercial establishments.

- **Area:** ~0.98 km² (within 0.8% of the park area)
- **Buffer:** 332 m from the park boundary (exceeds the 300 m minimum)
- **Polygon:** Rectangular boundary stored in `geo/urban.geojson`

Both polygons were drawn in EPSG:4326 (WGS84) and areas computed by projecting to EPSG:32643 (UTM Zone 43N). The area difference of 0.8% satisfies the ≤10% matching criterion.

---

## 3. Data Sources

### 3.1 iNaturalist

iNaturalist (https://www.inaturalist.org) is a citizen-science platform where users upload geo-tagged photographs of organisms, which are then identified by the community. Observations reaching community consensus receive "Research Grade" status.

- **API:** iNaturalist API v1 (`/observations` endpoint)
- **Query parameters:** Bounding box from GeoJSON polygons, taxon IDs 47126 (Plantae) and 47158 (Insecta), date range 2020-01-01 to 2025-12-31
- **Records retrieved:** 4,794 observations across 4 zone × taxon combinations

### 3.2 GBIF

The Global Biodiversity Information Facility (https://www.gbif.org) aggregates occurrence records from museums, herbaria, and citizen-science platforms worldwide.

- **API:** GBIF Occurrence Search API (`/occurrence/search` endpoint)
- **Query parameters:** WKT polygon geometry, taxon keys 6 (Plantae) and 212 (Insecta), date range 2020-01-01 to 2025-12-31
- **Records retrieved:** 829 occurrences across 4 zone × taxon combinations

### 3.3 Overlap Removal

GBIF ingests iNaturalist data via the iNaturalist Research-grade Observations dataset (DOI: 10.15468/ab3s5x, dataset key `50c9509d-22c7-4a22-a47d-8c48425ef4a7`). To avoid double-counting, all GBIF records originating from this dataset were removed before merging. Of 829 GBIF records, 700 were iNaturalist duplicates, leaving 129 GBIF-only records.

- **Combined raw total:** 4,794 (iNat) + 129 (GBIF-only) = 4,923 records

---

## 4. Methodology

### 4.1 Study Design

This is a comparative, observational study using presence-only secondary data. It compares recorded species richness between two spatially matched zones over a fixed time window. No abundance data are available; each record represents a single observation event, not a count of individuals.

### 4.2 Metrics

All metrics were computed by `src/analysis.py` with a fixed random seed of 42 for reproducibility.

| Metric | Description |
|--------|-------------|
| **Records** | Total cleaned observation count per zone × taxon group |
| **Observers** | Count of unique observer logins |
| **Observed S** | Count of unique accepted species (species-level identifications only) |
| **Rarefied S** | Expected species richness at equal sample size (1,000 bootstrap replicates) |
| **Chao1** | Non-parametric estimator of true species richness from incidence data |
| **Jaccard Index** | Proportion of shared species: J = \|A ∩ B\| / \|A ∪ B\| |

### 4.3 Why Shannon H' Is Not Used

Shannon diversity (H') requires abundance data — the count of individuals per species. Citizen-science platforms record presence events, not population counts. A single observation may represent one individual or a colony of thousands. Using observation counts as a proxy for abundance would be misleading. Therefore, Shannon H' is intentionally excluded from this analysis. A full justification is provided in `outputs/shannon_justification.txt`.

### 4.4 Rarefaction

Sampling effort differs dramatically between zones (park: 931 records; urban: 60 records for species-level observations). Direct comparison of observed richness would be confounded by this imbalance. Rarefaction addresses this by subsampling the richer zone to the sample size of the poorer zone, repeated 1,000 times, to estimate expected richness at equal effort. 95% confidence intervals are derived from the 2.5th and 97.5th percentiles of the bootstrap distribution.

---

## 5. Data Cleaning Pipeline

The cleaning pipeline (`src/clean.py`) applies 10 deterministic steps. Running the pipeline twice produces byte-identical output files.

| Step | Operation | Records After | Removed |
|------|-----------|---------------|---------|
| 1 | Load and tag all sources | 4,923 | — |
| 2 | Spatial filter (point-in-polygon) | 4,835 | 88 |
| 3 | Positional accuracy >250 m removed | 3,706 | 1,129 |
| 4 | Obscured coordinates removed | 3,697 | 9 |
| 5 | Date filter (2020–2025) | 3,697 | 0 |
| 6 | Quality grade (Research Grade only) | 1,043 | 2,654 |
| 7 | Deduplication (by ID, then species\|observer\|day\|zone) | 991 | 52 |
| 8 | Taxonomy standardisation (GBIF species match API) | 991 | 0 |
| 9 | Species rank flag (is_species = binomial name) | 991 | 0 |
| 10 | Licence check (CC0, CC BY, CC BY-NC) | 991 | 0 |

**Source:** `data/clean/cleaning_audit.csv`

Key decisions:
- **Step 3:** 1,129 records (23%) had GPS accuracy worse than 250 m and were removed. Records with missing accuracy were kept but flagged.
- **Step 4:** Only 9 records had obscured coordinates. All were removed to prevent spatial misassignment.
- **Step 6:** 2,654 records (72% of post-spatial-filter data) were Needs ID or Casual grade. Only Research Grade records (community-verified identifications) were retained for the main analysis. A parallel RG+NI branch (1,754 records) was produced for sensitivity analysis.
- **Step 7:** 52 duplicate records were removed (same ID, or same species × observer × date × zone).
- **Step 8:** All 415 unique scientific names were matched against the GBIF Backbone Taxonomy. 78 records (7.9%) had non-exact matches (fuzzy or higher-rank).

**Final dataset:** 991 records (Research Grade), 912 at species level.

---

## 6. Results

### 6.1 Summary Metrics

| Zone | Taxon Group | Records | Observers | Observed S | Chao1 | Rarefied S (mean) | 95% CI | Rarefied at n | Jaccard |
|------|-------------|---------|-----------|------------|-------|--------------------|--------|---------------|---------|
| Park | Plantae | 341 | 129 | 171 | 300.0 | 30.3 | [27, 33] | 34 | 0.058 |
| Park | Insecta | 590 | 159 | 171 | 265.1 | 22.3 | [19, 25] | 26 | 0.096 |
| Urban | Plantae | 34 | 7 | 31 | 161.7 | 31.0 | [31, 31] | 34 | 0.058 |
| Urban | Insecta | 26 | 11 | 23 | 89.7 | 23.0 | [23, 23] | 26 | 0.096 |

**Source:** `outputs/summary_table.csv`

### 6.2 Key Findings

1. **Park records far exceed urban records.** The park zone contains 931 records (94% of total) versus 60 for the urban zone (6%). This reflects the much higher observer activity in the well-known botanical garden.

2. **Observed species richness is higher in the park.** The park recorded 171 plant species and 171 insect species, compared to 31 plant and 23 insect species in the urban zone.

3. **Rarefied richness narrows the gap.** When subsampled to equal effort (n=34 for Plantae, n=26 for Insecta), park plant richness drops to 30.3 species (vs. 31.0 urban) and park insect richness drops to 22.3 (vs. 23.0 urban). The rarefied values are comparable, suggesting that much of the observed richness difference is driven by sampling effort, not true ecological difference.

4. **Chao1 estimates suggest substantial unrecorded diversity.** Chao1 estimates are 300.0 (park Plantae), 265.1 (park Insecta), 161.7 (urban Plantae), and 89.7 (urban Insecta) — all well above observed S, indicating that both zones are significantly under-sampled.

5. **Species overlap is very low.** Jaccard similarity is 0.058 for Plantae (11 shared species out of 191 total) and 0.096 for Insecta (17 shared out of 177 total). The vast majority of recorded species were found in only one zone.

6. **Top families.** The most recorded plant families are Fabaceae (57 records), Asteraceae (31), and Moraceae (28). For insects, Formicidae (ants, 186 records), Nymphalidae (butterflies, 109), and Apidae (bees, 33) dominate.

### 6.3 Figures

All figures are saved at 300 DPI in `outputs/figures/`.

| Figure | File | Description |
|--------|------|-------------|
| Fig. 1 | `fig1_richness_bar.png` | Observed and rarefied species richness by zone and taxon group |
| Fig. 2 | `fig2_rarefaction.png` | Rarefaction curves with 95% CI for all zone × taxon combinations |
| Fig. 3 | `fig3_monthly.png` | Monthly record coverage by zone, showing seasonal patterns |
| Fig. 4 | `fig4_shared_unique.png` | Venn-style counts of shared and unique species |
| Fig. 5 | `fig5_map.png` | Spatial distribution of observations with zone boundaries |
| Fig. 6 | `fig6_top_families.png` | Top 10 families by record count per taxon group |

---

## 7. Sensitivity Analysis

Three sensitivity checks were performed to assess robustness of the results.

### 7.1 Research Grade vs. Research Grade + Needs ID

Including Needs ID observations alongside Research Grade substantially increases observed richness in most groups:

| Zone | Taxon | RG only (S) | RG+NI (S) | Change |
|------|-------|-------------|------------|--------|
| Park | Plantae | 171 | 281 | +64.3% |
| Park | Insecta | 171 | 229 | +33.9% |
| Urban | Plantae | 31 | 46 | +48.4% |
| Urban | Insecta | 23 | 25 | +8.7% |

The large increases (33–64%) for most groups indicate that many observations await community identification. The restrictive RG-only filter provides a conservative but reliable estimate.

### 7.2 City Nature Challenge (CNC) Week Removal

Removing observations from the annual CNC bioblitz week (April 25–May 2) tests whether event-driven surges bias the results:

| Zone | Taxon | Full (S) | Without CNC (S) | Change |
|------|-------|----------|------------------|--------|
| Park | Plantae | 171 | 156 | −8.8% |
| Park | Insecta | 171 | 159 | −7.0% |
| Urban | Plantae | 31 | 28 | −9.7% |
| Urban | Insecta | 23 | 22 | −4.3% |

Removing the CNC week reduces richness by 4–10% across all groups. The CNC contributes meaningful records but does not dominate the dataset. Results are qualitatively stable without it.

### 7.3 Top Observer Removed

Removing the single most prolific observer per zone × taxon tests whether one individual's effort drives the pattern:

| Zone | Taxon | Full (S) | Without Top (S) | Change | Top Observer |
|------|-------|----------|-----------------|--------|--------------|
| Park | Plantae | 171 | 140 | −18.1% | unknown_gbif (73 records) |
| Park | Insecta | 171 | 152 | −11.1% | paul_ant (86 records) |
| Urban | Plantae | 31 | 11 | −64.5% | dhruthi2 (23 records) |
| Urban | Insecta | 23 | 14 | −39.1% | dhruthi2 (11 records) |

The urban zone is highly sensitive to the top observer: removing dhruthi2 cuts urban plant richness by 65% and insect richness by 39%. This confirms that the urban zone's small sample is heavily dependent on a single contributor — a significant limitation.

**Source:** `outputs/sensitivity_checks.csv`

---

## 8. Discussion

### 8.1 Sampling Effort Dominates the Comparison

The most striking finding is the extreme imbalance in sampling effort: 931 species-level records in the park versus 60 in the urban zone. Lalbagh is a well-known biodiversity hotspot that attracts naturalists, photographers, and organised bioblitz events. The adjacent residential area, while walkable and green, draws far fewer citizen-science participants. This imbalance means that any observed richness difference between zones is primarily an artefact of unequal effort, not necessarily a reflection of true ecological differences.

Rarefied richness — which corrects for this imbalance — shows near-parity between zones at equal sample sizes. Park Plantae rarefied richness (30.3 species at n=34) is comparable to urban Plantae (31.0 at n=34). Similarly, park Insecta (22.3 at n=26) is comparable to urban Insecta (23.0 at n=26). This suggests that at the per-observation level, both zones yield similar species discovery rates, though the high Chao1 estimates indicate both are far from fully sampled.

### 8.2 Low Species Overlap

The Jaccard indices (0.058 for Plantae, 0.096 for Insecta) indicate that the two zones share very few species. Only 11 plant species and 17 insect species were recorded in both zones. This low overlap likely reflects a combination of genuinely different species assemblages (curated garden vs. streetside vegetation; garden pollinators vs. urban generalists) and severe under-sampling in the urban zone. With only 34 plant and 26 insect records in the urban zone, the probability of re-detecting a park species there is inherently low.

### 8.3 Observer Dependency

The sensitivity analysis reveals that the urban zone's biodiversity profile depends heavily on a single observer (dhruthi2). Removing this observer eliminates 65% of urban plant species and 39% of urban insect species. This extreme dependency undermines confidence in the urban zone's species list and highlights a fundamental limitation of citizen-science data in under-observed areas.

### 8.4 Ecological Implications

Despite these caveats, the data support the general expectation that managed green spaces like Lalbagh serve as biodiversity repositories in urban landscapes. The high Chao1 estimates (161–300 species) suggest that even the urban zone harbours more species than currently documented. Targeted survey effort in the urban zone — particularly during different seasons and in underexplored microhabitats — would substantially improve the comparison.

---

## 9. Limitations

1. **Opportunistic data, not standardised sampling.** Citizen-science observations are not collected via systematic transects or plots. Spatial and temporal coverage is determined by volunteer behaviour, not study design.

2. **Observer bias towards accessible, charismatic taxa.** Large, colourful, or easily photographed organisms (butterflies, flowering plants) are over-represented relative to cryptic taxa (soil insects, grasses, lichens).

3. **Detection bias: small or nocturnal insects under-recorded.** Many insect orders (Coleoptera, Hemiptera, Diptera) are under-represented in photographic citizen-science data. Nocturnal species are especially under-sampled.

4. **Cultivated plants excluded by Research Grade filter.** iNaturalist's community identification process marks cultivated plants as "Casual" grade, which are excluded from the Research Grade dataset. This means that the garden's intentionally planted species are largely absent from the analysis — a significant omission for a botanical garden study.

5. **Obscured records removed; some threatened species may be missing.** iNaturalist automatically obscures coordinates of threatened species. These 9 records were removed because their reported locations cannot be reliably assigned to a zone.

6. **Records are presences, not abundances; Shannon H' not used.** Each record confirms a species was observed at a location and time. It does not indicate how many individuals were present. Abundance-dependent metrics like Shannon H' are therefore inappropriate.

7. **Results describe this window and these boundaries only.** Findings apply to the specific polygons, date range (2020–2025), and taxa (Plantae and Insecta) defined in this study. They do not generalise to other time periods, areas, or taxonomic groups.

---

## 10. Conclusion

This study compared recorded plant and insect biodiversity between Lalbagh Botanical Garden and an adjacent urban zone in Bengaluru using citizen-science data from iNaturalist and GBIF (2020–2025).

**Key conclusions:**

1. **Observed richness is much higher in the park** (171 plant species, 171 insect species) than in the urban zone (31 plants, 23 insects), but this difference is primarily driven by a ~15× imbalance in sampling effort.

2. **Rarefied richness shows near-parity** between zones when sampling effort is equalised, suggesting similar per-observation species discovery rates.

3. **Both zones are significantly under-sampled**, with Chao1 estimates 1.5–5× higher than observed richness in all groups.

4. **Species overlap is very low** (Jaccard 0.058–0.096), indicating distinct recorded assemblages that likely reflect both genuine ecological differences and severe under-sampling.

5. **Results are sensitive to individual observers**, particularly in the urban zone where a single contributor accounts for the majority of records.

6. **Citizen-science data provides valuable biodiversity baselines** for urban areas but must be interpreted with appropriate caveats about sampling bias and effort imbalance.

Future work should focus on increasing sampling effort in the urban zone, extending to additional taxonomic groups, and incorporating seasonal sampling protocols to improve the robustness of biodiversity comparisons.

---

## 11. References

1. iNaturalist. (2024). iNaturalist: A Community for Naturalists. Available at: https://www.inaturalist.org [Accessed December 2026].

2. GBIF.org. (2024). Global Biodiversity Information Facility. Available at: https://www.gbif.org [Accessed December 2026].

3. GBIF.org. (2024). iNaturalist Research-grade Observations. Dataset: https://doi.org/10.15468/ab3s5x [Accessed December 2026].

4. Chao, A. (1984). Nonparametric estimation of the number of classes in a population. *Scandinavian Journal of Statistics*, 11(4), 265–270.

5. Gotelli, N. J., & Colwell, R. K. (2001). Quantifying biodiversity: procedures and pitfalls in the measurement and comparison of species richness. *Ecology Letters*, 4(4), 379–391.

6. Jaccard, P. (1912). The distribution of the flora in the alpine zone. *New Phytologist*, 11(2), 37–50.

7. Chandler, M., See, L., Copas, K., Bonde, A. M., et al. (2017). Contribution of citizen science towards international biodiversity monitoring. *Biological Conservation*, 213, 280–294.

8. Sudhira, H. S., Ramachandra, T. V., & Jagadish, K. S. (2004). Urban sprawl: metrics, dynamics and modelling using GIS. *International Journal of Applied Earth Observation and Geoinformation*, 5(1), 29–39.

9. Isbell, F., Calcagno, V., Hector, A., et al. (2011). High plant diversity is needed to maintain ecosystem services. *Nature*, 477(7363), 199–202.

10. Colwell, R. K., & Coddington, J. A. (1994). Estimating terrestrial biodiversity through extrapolation. *Philosophical Transactions of the Royal Society B*, 345(1311), 101–118.

---

*All numbers in this report are sourced from files in `outputs/` and `data/clean/`. The complete analysis pipeline is deterministic and reproducible with seed=42.*
