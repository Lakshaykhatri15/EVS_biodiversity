"""
Phase 1: Backfill taxon_family_name and taxon_species_name in iNaturalist CSVs
using the iNaturalist taxa API endpoint (which includes ancestors).
Batch queries up to 30 taxon IDs at a time. Rate-limited.
"""

import csv
import time
import requests
import pandas as pd

INAT_FILES = [
    "data/raw/inat_park_plantae.csv",
    "data/raw/inat_park_insecta.csv",
    "data/raw/inat_urban_plantae.csv",
    "data/raw/inat_urban_insecta.csv",
]

TAXA_API = "https://api.inaturalist.org/v1/taxa"
BATCH_SIZE = 30
RATE_LIMIT = 1.0


def get_taxa_info(taxon_ids):
    """Fetch family name and species name for a batch of taxon IDs."""
    ids_str = ",".join(str(tid) for tid in taxon_ids)
    resp = requests.get(f"{TAXA_API}/{ids_str}", timeout=60)
    resp.raise_for_status()
    results = resp.json().get("results", [])

    info = {}
    for t in results:
        tid = t["id"]
        family = ""
        for anc in t.get("ancestors", []):
            if anc.get("rank") == "family":
                family = anc.get("name", "")
                break

        species_name = ""
        if t.get("rank") == "species":
            species_name = t.get("name", "")

        info[tid] = {"family": family, "species_name": species_name}
    return info


def backfill_file(filepath):
    df = pd.read_csv(filepath)
    unique_ids = df["taxon_id"].dropna().astype(int).unique().tolist()
    print(f"  {filepath}: {len(df)} rows, {len(unique_ids)} unique taxon IDs")

    df["taxon_family_name"] = df["taxon_family_name"].astype(object)
    df["taxon_species_name"] = df["taxon_species_name"].astype(object)

    taxa_map = {}
    for i in range(0, len(unique_ids), BATCH_SIZE):
        batch = unique_ids[i:i + BATCH_SIZE]
        info = get_taxa_info(batch)
        taxa_map.update(info)
        print(f"    Fetched {min(i + BATCH_SIZE, len(unique_ids))}/{len(unique_ids)} taxa")
        if i + BATCH_SIZE < len(unique_ids):
            time.sleep(RATE_LIMIT)

    family_filled = 0
    species_filled = 0
    for idx, row in df.iterrows():
        tid = row["taxon_id"]
        if pd.notna(tid):
            tid = int(tid)
            if tid in taxa_map:
                if taxa_map[tid]["family"]:
                    df.at[idx, "taxon_family_name"] = taxa_map[tid]["family"]
                    family_filled += 1
                if taxa_map[tid]["species_name"]:
                    df.at[idx, "taxon_species_name"] = taxa_map[tid]["species_name"]
                    species_filled += 1

    df.to_csv(filepath, index=False)
    print(f"    Backfilled {family_filled} family names, {species_filled} species names")


if __name__ == "__main__":
    print("Phase 1: Taxonomy Backfill")
    print("=" * 50)
    for f in INAT_FILES:
        backfill_file(f)
        print()
    print("Done.")
