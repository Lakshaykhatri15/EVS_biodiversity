# EVS Biodiversity Project — Presentation Slides

---

## Slide 1: Title

**Plant and Insect Biodiversity Comparison Using Citizen-Science Secondary Data:**  
**Lalbagh Botanical Garden vs. Adjacent Urban Zone**

- Course: Environmental Studies (BCS506)
- Institution: BMSIT&M, Dept. of CSE, V Semester
- Author: Lakshay Khatri
- Date: December 2026

---

## Slide 2: Research Question

> Does Lalbagh Botanical Garden support higher recorded plant and insect species richness than the adjacent urban zone (Basavanagudi/Jayanagar 4th Block) over 2020–2025?

- **Method:** Secondary data only (no fieldwork)
- **Data sources:** iNaturalist + GBIF citizen-science platforms
- **Taxa:** Plantae and Insecta

---

## Slide 3: Study Sites

| Feature | Park (Lalbagh) | Urban (Basavanagudi) |
|---------|---------------|---------------------|
| Area | ~0.97 km² | ~0.98 km² (0.8% diff) |
| Character | 240-year-old botanical garden | Residential neighbourhood |
| Buffer | — | 332 m from park boundary |

- Polygons matched to within 0.8% area difference
- CRS: EPSG:32643 (UTM 43N) for area computation

*[Show: fig5_map.png]*

---

## Slide 4: Data Pipeline

| Source | Records | After Dedup |
|--------|---------|-------------|
| iNaturalist | 4,794 | 4,794 |
| GBIF | 829 | 129 (700 iNat overlap removed) |
| **Combined** | **—** | **4,923** |

**10-step cleaning pipeline → 991 Research Grade records**

Key removals: accuracy >250m (1,129), quality grade (2,654), spatial filter (88)

---

## Slide 5: Results — Summary Table

| Zone | Taxon | Records | Observed S | Rarefied S | Chao1 |
|------|-------|---------|------------|------------|-------|
| Park | Plantae | 341 | 171 | 30.3 | 300.0 |
| Park | Insecta | 590 | 171 | 22.3 | 265.1 |
| Urban | Plantae | 34 | 31 | 31.0 | 161.7 |
| Urban | Insecta | 26 | 23 | 23.0 | 89.7 |

Park has 15× more records but rarefied richness shows near-parity.

---

## Slide 6: Observed vs. Rarefied Richness

*[Show: fig1_richness_bar.png]*

- **Observed S:** Park >> Urban (driven by sampling effort)
- **Rarefied S:** Park ≈ Urban (equalised effort)
- Conclusion: Effort imbalance, not ecology, explains the gap

*Recorded species, not abundance.*

---

## Slide 7: Rarefaction Curves

*[Show: fig2_rarefaction.png]*

- Park curves still rising → not saturated
- Urban curves flat (small n) → cannot distinguish saturation from under-sampling
- Chao1 estimates 1.5–5× above observed S in all groups

---

## Slide 8: Species Overlap

*[Show: fig4_shared_unique.png]*

| Taxon | Park Only | Shared | Urban Only | Jaccard |
|-------|-----------|--------|------------|---------|
| Plantae | 160 | 11 | 20 | 0.058 |
| Insecta | 154 | 17 | 6 | 0.096 |

Very low overlap — distinct recorded communities (or under-sampling artefact).

---

## Slide 9: Sensitivity Analysis

| Check | Key Finding |
|-------|-------------|
| RG vs RG+NI | +33–64% richness with Needs ID; RG is conservative |
| CNC removal | −4 to −10% richness; results stable without bioblitz |
| Top observer removed | Urban drops 39–65%; highly dependent on one person |

Urban results are **fragile** — dependent on a single observer (dhruthi2).

---

## Slide 10: Limitations

1. Opportunistic data, not standardised sampling
2. Observer bias towards charismatic taxa
3. Small/nocturnal insects under-recorded
4. Cultivated plants excluded by Research Grade filter
5. Obscured records removed (threatened species may be missing)
6. Presence data only — no Shannon H'
7. Results specific to this window and these boundaries

---

## Slide 11: Conclusions

1. **Observed richness much higher in park** (171 vs 23–31 species) but driven by 15× effort imbalance
2. **Rarefied richness near-parity** when effort equalised
3. **Both zones significantly under-sampled** (Chao1 >> observed S)
4. **Very low species overlap** (Jaccard 0.06–0.10)
5. **Urban results fragile** — single observer dominates
6. **Citizen-science data provides useful baselines** but needs careful interpretation

---

## Slide 12: Tools and Reproducibility

- **Languages:** Python 3.14
- **Key libraries:** pandas, geopandas, plotly, streamlit, scikit-bio
- **Seed:** 42 for all random operations
- **Pipeline:** Deterministic (byte-identical reruns)
- **Dashboard:** `streamlit run app.py`
- **Data:** iNaturalist API v1 + GBIF Occurrence Search API

---

## Slide 13: Thank You

**Questions?**

All code, data, and outputs available in the project repository.

*Data: iNaturalist & GBIF (2020–2025). Secondary data only, no fieldwork.*
