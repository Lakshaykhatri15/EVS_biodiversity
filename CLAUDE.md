# EVS Biodiversity Project

## Overview
Plant and Insect Biodiversity Comparison Using Citizen-Science Secondary Data: Lalbagh Botanical Garden vs. Adjacent Urban Zone.  
BMSIT&M, Dept. of CSE, V Sem Mini Project (BCS506).  
Single executor | Secondary data only | No fieldwork.

## Project Architecture
```
evs-biodiversity/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/              # Untouched downloads (never edit)
│   ├── clean/            # clean_records.csv, cleaning_audit.csv
│   ├── feasibility_log.md
│   ├── retrieval_log.md
│   └── data_dictionary.md
├── geo/                  # park.geojson, urban.geojson
├── src/
│   ├── clean.py          # 10-step cleaning pipeline
│   └── analysis.py       # Metrics, rarefaction, sensitivity
├── app.py                # Streamlit dashboard
├── outputs/              # Figures, summary tables
└── report/               # Final report and slides
```

## Phases (execute in strict order, gate each before proceeding)

### Phase 0: Setup and Study Frame (Build plan rows 1-4)
- Create repo with folder layout, .gitignore, requirements.txt
- Draw park polygon (Lalbagh ~12.943-12.958°N, 77.578-77.591°E) → geo/park.geojson
- Draw urban polygon (Basavanagudi/Jayanagar 4th Block, south of Lalbagh, 300m buffer) → geo/urban.geojson
- Compute areas in UTM 43N (EPSG:32643), must be within 10%
- Feasibility check: manual iNaturalist/GBIF counts → data/feasibility_log.md
- Decision rule: ≥30 plant + ≥30 insect records from ≥5 observers per zone
- Write README with research question, sites, window (2020-2025), taxa (Plantae 47126, Insecta 47158), rules
- **Exit**: Repo exists, polygons saved, feasibility passed, README complete

### Phase 1: Data Retrieval (Build plan rows 5-7)
- Download 4 iNaturalist CSVs (park/urban × plants/insects) with 16 columns
- Download GBIF zips with DOIs
- Remove iNaturalist-GBIF overlap (dataset key doi.org/10.15468/ab3s5x)
- Log everything in retrieval_log.md
- **Exit**: All files in data/raw/, retrieval log complete, overlap removed, raw files untouched

### Phase 2: Cleaning and Validation (Build plan rows 8-9)
- Write src/clean.py with 10 steps (load/tag, spatial filter, accuracy>250m, obscured, date filter, quality grade, dedup, taxonomy via GBIF API, rank filter, licence check)
- Produce clean_records.csv (RG only) and clean_records_with_ni.csv (RG+NI)
- Produce cleaning_audit.csv (one row per step)
- Write data/data_dictionary.md
- **Exit**: Deterministic output, audit complete, data dictionary done

### Phase 3: Analysis and Metrics (Build plan rows 10-11)
- Write src/analysis.py with fixed seed=42
- Metrics: records, observers, observed S, rarefied S (1000 repeats), Chao1, Jaccard, unique species, monthly coverage, top families
- NO Shannon H' (presence data, not counts) — write justification
- 3 sensitivity checks: RG vs RG+NI, CNC removal (Apr 25-May 2), top observer removed
- 6 figures as PNG at 300dpi
- **Exit**: summary_table.csv, all figures, sensitivity_checks.csv, shannon_justification.txt

### Phase 4: Visualisation and Dashboard (Build plan row 12)
- Write app.py (Streamlit) with sidebar filters, summary panel, map, charts, species table, Limitations panel
- 7 limitations always visible; every chart caption says "recorded species, not abundance"
- **Exit**: `streamlit run app.py` works, all panels render

### Phase 5: Report, Slides and Release (Build plan rows 13-16)
- 11-section report, every number from outputs/
- Reference verification (all DOIs resolve)
- Fresh-clone reproducibility test
- Viva preparation (10 questions)
- **Exit**: Report complete, references verified, fresh-clone passes

## Key Rules
- No raw data committed to git
- No polygon changes after Phase 1
- No new analysis after Phase 4
- No Shannon H' (presence data only)
- Seed = 42 for all random operations
- GBIF Simple CSV is tab-separated (sep='\t')
- Obscured coordinates always removed
- Research Grade main; RG+NI for sensitivity only
- Every number in report must match a file in outputs/
- Fallback sites: Cubbon Park vs MG Road if data insufficient

## Sites
- **Park**: Lalbagh Botanical Garden (~0.97 sq km)
- **Urban**: Basavanagudi/Jayanagar 4th Block (matched area, 300m buffer from park)
- **Time window**: 2020-01-01 to 2025-12-31
- **Taxa**: Plantae (taxon_id 47126), Insecta (taxon_id 47158)
- **CRS**: EPSG:32643 (UTM 43N) for area computation, EPSG:4326 for coordinates
