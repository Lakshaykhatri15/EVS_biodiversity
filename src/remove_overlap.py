"""
Phase 1: Remove iNaturalist-sourced records from GBIF files.
The iNaturalist Research-grade Observations dataset on GBIF has
datasetKey = 50c9509d-22c7-4a22-a47d-8c48425ef4a7
(doi.org/10.15468/ab3s5x).

Saves deduplicated files alongside originals. Never modifies raw files.
"""

import pandas as pd

INAT_DATASET_KEY = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"

GBIF_FILES = [
    ("data/raw/gbif_park_plantae.csv", "data/raw/gbif_park_plantae_deduped.csv"),
    ("data/raw/gbif_park_insecta.csv", "data/raw/gbif_park_insecta_deduped.csv"),
    ("data/raw/gbif_urban_plantae.csv", "data/raw/gbif_urban_plantae_deduped.csv"),
    ("data/raw/gbif_urban_insecta.csv", "data/raw/gbif_urban_insecta_deduped.csv"),
]


def remove_overlap(input_path, output_path):
    df = pd.read_csv(input_path)
    original_count = len(df)

    is_inat = df["datasetKey"] == INAT_DATASET_KEY
    removed_count = is_inat.sum()

    df_deduped = df[~is_inat].copy()
    df_deduped.to_csv(output_path, index=False)

    remaining = len(df_deduped)
    print(f"  {input_path}:")
    print(f"    Original: {original_count}, iNat removed: {removed_count}, Remaining: {remaining}")

    return original_count, removed_count, remaining


if __name__ == "__main__":
    print("Phase 1: iNaturalist-GBIF Overlap Removal")
    print("=" * 55)
    print(f"iNaturalist dataset key: {INAT_DATASET_KEY}")
    print(f"(doi.org/10.15468/ab3s5x)")
    print()

    total_original = 0
    total_removed = 0
    total_remaining = 0

    for input_path, output_path in GBIF_FILES:
        orig, removed, remaining = remove_overlap(input_path, output_path)
        total_original += orig
        total_removed += removed
        total_remaining += remaining
        print()

    print("=" * 55)
    print(f"Total GBIF records:    {total_original}")
    print(f"iNat overlap removed:  {total_removed}")
    print(f"GBIF-only remaining:   {total_remaining}")
