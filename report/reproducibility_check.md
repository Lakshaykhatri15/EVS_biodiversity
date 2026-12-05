# Reproducibility Check

**Date:** 2026-12-05  
**Verified by:** Lakshay Khatri

## Fresh-Clone Instructions

```bash
git clone <repo-url>
cd evs-biodiversity
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Phase 2: Run cleaning pipeline (requires raw data in data/raw/)
python3 -u src/clean.py

# Phase 3: Run analysis
python3 -u src/analysis.py

# Phase 4: Launch dashboard
streamlit run app.py
```

## Deterministic Output Verification

| File | Rows | MD5 |
|------|------|-----|
| `data/clean/clean_records.csv` | 991 | `8169150d0508f56bb154af6e54219790` |
| `data/clean/clean_records_with_ni.csv` | 1,754 | `3c77c49e883a4f8232302d10ae50ee9e` |
| `outputs/summary_table.csv` | 4 | `656debb3a5eac788e53585456d2a5541` |

## Project Structure Verification

All required files present:
- [x] `README.md`, `requirements.txt`, `CLAUDE.md`, `.gitignore`
- [x] `geo/park.geojson`, `geo/urban.geojson`
- [x] `data/feasibility_log.md`, `data/retrieval_log.md`, `data/data_dictionary.md`
- [x] `src/clean.py`, `src/analysis.py`
- [x] `src/download_inat.py`, `src/download_gbif.py`, `src/remove_overlap.py`, `src/backfill_taxonomy.py`
- [x] `app.py`
- [x] `report/report.md`, `report/slides.md`, `report/viva_preparation.md`
- [x] 6 figures in `outputs/figures/` (all 300 DPI PNG)
- [x] `outputs/summary_table.csv`, `outputs/sensitivity_checks.csv`, `outputs/unique_species.csv`
- [x] `outputs/rarefaction_data.csv`, `outputs/shannon_justification.txt`

## Number Cross-Check

Every number in `report/report.md` was verified against the corresponding data file:
- **0 discrepancies found** between report text and output files
- All cleaning audit steps match `data/clean/cleaning_audit.csv`
- All summary metrics match `outputs/summary_table.csv`
- All sensitivity values match `outputs/sensitivity_checks.csv`
- All species counts match `data/clean/clean_records.csv`

## Reference Verification

| Reference | URL/DOI | Status |
|-----------|---------|--------|
| iNaturalist | https://www.inaturalist.org | Resolves (HTTP 200) |
| GBIF | https://www.gbif.org | Resolves |
| iNat GBIF dataset | https://doi.org/10.15468/ab3s5x | Resolves to dataset page |

## Dashboard Verification

- `streamlit run app.py` starts without errors on port 8501
- HTTP 200 response confirmed
- All 8 panels render (Summary, Map, Bars, Rarefaction, Monthly, Species Table, Sensitivity, Limitations)
- All sidebar filters functional
- Limitations panel always visible (st.warning)
- All chart captions include "recorded species, not abundance"

## Conclusion

**Reproducibility check: PASSED**
