# Viva Preparation — 10 Expected Questions and Answers

---

## Q1: Why did you choose citizen-science data instead of conducting field surveys?

**Answer:** This is a secondary-data-only project as specified by the course requirements (BCS506 mini project). Citizen-science platforms like iNaturalist and GBIF provide large-scale, geo-tagged biodiversity records collected by hundreds of independent observers over multiple years. Field surveys by a single person over a semester would yield far fewer records and cover a much narrower time window. The trade-off is that citizen-science data has known biases (observer effort, detection bias, taxonomic bias) which we explicitly address in our limitations and sensitivity analysis.

---

## Q2: Why did you not use the Shannon Diversity Index (H')?

**Answer:** Shannon H' requires abundance data — the count of individuals per species. Our data consists of presence records: each observation confirms a species was seen at a location and time, but does not indicate how many individuals were present. One observation could represent a single butterfly or a swarm of hundreds. Using observation counts as a proxy for abundance would be statistically misleading. We instead use metrics appropriate for presence data: observed richness (S), rarefied richness, Chao1 estimator, and Jaccard similarity. This decision is documented in `outputs/shannon_justification.txt`.

---

## Q3: What is rarefaction and why is it necessary here?

**Answer:** Rarefaction is a resampling technique that estimates species richness at a standardised sample size. In our data, the park zone has 931 species-level records while the urban zone has only 60. Directly comparing observed richness would be unfair because more sampling effort inherently discovers more species. Rarefaction subsamples the richer zone down to the size of the poorer zone (repeated 1,000 times with seed=42) to estimate what richness would look like at equal effort. Our results show that rarefied richness is nearly identical between zones (30.3 vs 31.0 for Plantae), suggesting the observed richness gap is primarily a sampling artefact.

---

## Q4: What is the Chao1 estimator and what does it tell us?

**Answer:** Chao1 is a non-parametric estimator of the true number of species in a community, based on the number of species observed exactly once (singletons) and exactly twice (doubletons). It estimates lower-bound true richness from incidence data. In our study, Chao1 estimates range from 89.7 to 300.0, all substantially higher than observed S (23 to 171). This indicates both zones are significantly under-sampled — there are many more species present than have been recorded. For example, the park's plant Chao1 of 300 suggests that only about 57% of the estimated true species pool has been documented.

---

## Q5: How did you handle the overlap between iNaturalist and GBIF data?

**Answer:** GBIF aggregates data from many sources, including iNaturalist. The iNaturalist Research-grade Observations dataset is published to GBIF with a known dataset key (`50c9509d-22c7-4a22-a47d-8c48425ef4a7`, DOI: 10.15468/ab3s5x). We filtered GBIF records by this dataset key and removed any matching records before merging with our iNaturalist downloads. Of 829 GBIF records, 700 (84%) were iNaturalist duplicates, leaving only 129 genuinely independent GBIF records. This prevents double-counting.

---

## Q6: Why are the Jaccard similarity values so low?

**Answer:** The Jaccard index measures species overlap between two zones as the ratio of shared species to total species. Our values (0.058 for Plantae, 0.096 for Insecta) indicate very little overlap — only 11 of 191 total plant species and 17 of 177 total insect species were found in both zones. Two factors contribute: (1) genuinely different species assemblages — a curated botanical garden hosts different plants than residential streetscapes, and (2) severe under-sampling in the urban zone, where only 34 plant and 26 insect records make it statistically unlikely to re-detect park species. With more urban sampling, Jaccard values would likely increase.

---

## Q7: What was the most important finding from your sensitivity analysis?

**Answer:** The most critical finding is that the urban zone's biodiversity profile depends heavily on a single observer (dhruthi2). Removing this one person eliminates 65% of urban plant species and 39% of insect species. This extreme dependency means the urban zone's species list is not robust — it essentially reflects one person's observations rather than a representative survey. This highlights a fundamental limitation of citizen-science data in under-observed areas and means that any conclusions about the urban zone's biodiversity should be treated with caution.

---

## Q8: Why did you remove observations with positional accuracy >250 metres?

**Answer:** Our study zones are approximately 1 km² each, and the buffer between them is 332 metres. A GPS error of 250 metres could potentially misplace an observation from one zone into the other. By removing records with accuracy worse than 250 m, we ensure that each observation is reliably assigned to its correct zone. This step removed 1,129 records (23% of the spatially filtered data), which is substantial but necessary for spatial integrity. Records with missing accuracy values were kept but flagged, as many of these come from precise smartphone GPS readings that simply don't report the accuracy field.

---

## Q9: How did you ensure reproducibility of your analysis?

**Answer:** Five mechanisms ensure full reproducibility: (1) **Fixed seed** — all random operations use seed=42, including rarefaction bootstrapping. (2) **Deterministic sorting** — all output files are sorted by consistent keys before saving. (3) **Taxonomy cache** — GBIF species match results are cached in a JSON file so reruns don't depend on API availability. (4) **Byte-identical outputs** — running the cleaning and analysis pipelines twice produces files with identical MD5 checksums. (5) **Pinned dependencies** — `requirements.txt` pins all library versions. A fresh clone with `pip install -r requirements.txt` followed by running the pipeline scripts produces the same results.

---

## Q10: What would you do differently or add if you had more time?

**Answer:** Three improvements: (1) **Increase urban sampling** — the 60 species-level urban records are too few for robust comparison. I would organise targeted observations in the urban zone, particularly during different seasons and in underexplored microhabitats like garden walls, storm drains, and street trees. (2) **Additional taxonomic groups** — adding birds (Aves) and fungi would provide a more complete biodiversity picture, as these groups have strong iNaturalist coverage in Bengaluru. (3) **Temporal analysis** — examining year-over-year richness trends and seasonal turnover would reveal whether biodiversity is changing over the study period, though this requires more data per time unit than the urban zone currently provides.

---

*Prepared for viva examination. All answers reference data from `outputs/` and `data/clean/`.*
