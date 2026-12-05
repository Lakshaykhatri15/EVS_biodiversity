# EVS Biodiversity: Plant and Insect Biodiversity Comparison

**Plant and Insect Biodiversity Comparison Using Citizen-Science Secondary Data: Lalbagh Botanical Garden vs. Adjacent Urban Zone**

BMSIT&M, Dept. of CSE, V Sem Mini Project (BCS506)  
Single executor | Secondary data only | No fieldwork | Version 1.0

---

## Research Question

Does Lalbagh Botanical Garden support measurably higher recorded plant and insect species richness than an adjacent urban area of comparable size, based on publicly available citizen-science observations from iNaturalist and GBIF (2020–2025)?

## Study Sites

| Parameter | Park Zone | Urban Zone |
|-----------|-----------|------------|
| **Name** | Lalbagh Botanical Garden | Basavanagudi / Jayanagar 4th Block |
| **Location** | ~12.944–12.956°N, 77.580–77.590°E | ~12.930–12.941°N, 77.580–77.590°E |
| **Area** | ~1.25 sq km | ~1.26 sq km |
| **Buffer** | 300 m minimum gap between park boundary and urban polygon edge |
| **Polygon files** | `geo/park.geojson` | `geo/urban.geojson` |
| **CRS for area** | EPSG:32643 (UTM 43N) | EPSG:32643 (UTM 43N) |

## Time Window

**2020-01-01 to 2025-12-31** (6 full calendar years)

## Taxa

| Taxon Group | iNaturalist taxon_id | Rank Rule |
|-------------|---------------------|-----------|
| Plantae (plants) | 47126 | Species-level only (is_species = True) |
| Insecta (insects) | 47158 | Species-level only (is_species = True) |

## Data Sources

| Source | Access | Use |
|--------|--------|-----|
| iNaturalist observation export | inaturalist.org/observations/export (login required) | Primary source; 4 exports (park/urban × plants/insects) |
| GBIF occurrence download | gbif.org/occurrence/search (download with DOI) | Secondary source; adds non-iNaturalist records |
| GBIF species match API | api.gbif.org/v1/species/match | Taxonomic name standardisation |

## Cleaning Rules

1. **Spatial filter:** point-in-polygon against GeoJSON polygons (EPSG:4326)
2. **Positional accuracy:** drop records with accuracy > 250 m; flag missing accuracy
3. **Obscured coordinates:** remove all (coordinates_obscured = true)
4. **Date filter:** keep 2020-01-01 to 2025-12-31
5. **Quality grade (main):** Research Grade only
6. **Quality grade (sensitivity):** Research Grade + Needs ID
7. **Deduplication:** one record per species per observer per day per zone
8. **Taxonomy:** GBIF species match API; keep accepted name
9. **Rank filter:** species-level only for richness counts
10. **Licence:** confirm CC0, CC BY or CC BY-NC

## Quality Grade Rule

- **Main analysis:** Research Grade only (excludes cultivated plants, which iNaturalist classifies as Casual)
- **Sensitivity check:** Research Grade + Needs ID (to test whether inclusion changes results by >10%)

## Buffer

300 m minimum gap between the park polygon boundary and the urban polygon edge, to prevent edge effects.

## Metrics

| Metric | Description |
|--------|-------------|
| Records (n) | Row count after cleaning |
| Observers | Unique user_login values |
| Observed S | Unique accepted species names (species-level only) |
| Rarefied S | Subsample larger zone to smaller zone's n; 1,000 repeats; seed=42 |
| Chao1 (optional) | Lower bound on unseen species (interpret cautiously) |
| Jaccard similarity | Species list overlap: \|A ∩ B\| / \|A ∪ B\| |
| Unique species | Park-only and urban-only species lists |
| Monthly coverage | Records per month and per year |
| Top families | Species count by family, ranked |

**Not computed:** Shannon H' (presence data, not counts of individuals; justification written in outputs/).

## How to Run

```bash
# 1. Set up environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Clean data (after placing raw files in data/raw/)
python src/clean.py

# 3. Run analysis
python src/analysis.py

# 4. Launch dashboard
streamlit run app.py
```

## Repository Layout

```
evs-biodiversity/
├── README.md
├── requirements.txt
├── area_check.py
├── data/
│   ├── raw/                    # Untouched downloads (not in git)
│   ├── clean/                  # Cleaned data (not in git)
│   ├── feasibility_log.md
│   ├── retrieval_log.md
│   └── data_dictionary.md
├── geo/
│   ├── park.geojson
│   └── urban.geojson
├── src/
│   ├── clean.py
│   └── analysis.py
├── app.py
├── outputs/
│   ├── figures/
│   ├── summary_table.csv
│   ├── sensitivity_checks.csv
│   └── shannon_justification.txt
└── report/
    ├── evs_report.docx (or .pdf)
    └── evs_slides.pptx
```

## References

1. Daru, B.H., Park, D.S., Primack, R.B. et al. (2018). Widespread sampling biases in herbaria revealed from large-scale digitization. *New Phytologist*, 217(2), 939–955. doi:10.1111/nph.14855
2. Chandler, M., See, L., Copas, K. et al. (2017). Contribution of citizen science towards international biodiversity monitoring. *Biological Conservation*, 213, 280–294. doi:10.1016/j.biocon.2016.09.004
3. Callaghan, C.T., Poore, A.G.B., Major, R.E. et al. (2021). Optimizing future biodiversity sampling by citizen scientists. *Proceedings of the Royal Society B*, 288(1962), 20211254. doi:10.1098/rspb.2021.1254
4. Chao, A., Gotelli, N.J., Hsieh, T.C. et al. (2014). Rarefaction and extrapolation with Hill numbers: a framework for sampling and estimation in species diversity studies. *Ecological Monographs*, 84(1), 45–67. doi:10.1890/13-0133.1
5. iNaturalist (2025). iNaturalist Research-grade Observations. GBIF.org. doi:10.15468/ab3s5x
6. GBIF.org (2025). GBIF Occurrence Download. [DOI to be added in Phase 1]
7. Arasumani, M., Khan, D., Vishnudas, C.K. et al. (2019). Mapping plant species richness in a tropical urban environment using high-resolution satellite imagery. *Urban Ecosystems*, 22(5), 1005–1017. doi:10.1007/s11252-019-00876-y
8. United Nations (2015). Sustainable Development Goal 15: Life on Land. https://sdgs.un.org/goals/goal15
9. Citizen Matters (2026). Bengaluru Biodiversity Datajam analyses 151,471 research-grade observations. citizenmatters.in
10. OpenCity (2025). Bengaluru Biodiversity Datajam, December 2025. opencity.in

## Licence

Data sourced from iNaturalist and GBIF under their respective open licences (CC0, CC BY, CC BY-NC). Code in this repository is for academic use.
