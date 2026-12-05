"""
Phase 2: 10-step cleaning pipeline.

Reads all raw iNaturalist and deduplicated GBIF files from data/raw/.
Writes:
  - data/clean/clean_records.csv        (Research Grade only)
  - data/clean/clean_records_with_ni.csv (Research Grade + Needs ID)
  - data/clean/cleaning_audit.csv       (one row per step, row count after each)

Deterministic: running twice produces byte-identical output.
Never modifies files in data/raw/.
"""

import json
import os
import sys
import time
import warnings

import geopandas as gpd
import pandas as pd
import requests
from shapely.geometry import Point

warnings.filterwarnings("ignore", category=FutureWarning)

TAXONOMY_CACHE_FILE = os.path.join("data", "clean", "taxonomy_cache.json")

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
RAW_DIR = "data/raw"
CLEAN_DIR = "data/clean"
GEO_DIR = "geo"

INAT_FILES = {
    ("park", "plantae"): "inat_park_plantae.csv",
    ("park", "insecta"): "inat_park_insecta.csv",
    ("urban", "plantae"): "inat_urban_plantae.csv",
    ("urban", "insecta"): "inat_urban_insecta.csv",
}

GBIF_FILES = {
    ("park", "plantae"): "gbif_park_plantae_deduped.csv",
    ("park", "insecta"): "gbif_park_insecta_deduped.csv",
    ("urban", "plantae"): "gbif_urban_plantae_deduped.csv",
    ("urban", "insecta"): "gbif_urban_insecta_deduped.csv",
}

ACCURACY_THRESHOLD = 250  # metres
DATE_START = "2020-01-01"
DATE_END = "2025-12-31"

ACCEPTED_LICENCES_INAT = {"cc0", "cc-by", "cc-by-nc"}
ACCEPTED_LICENCES_GBIF = {
    "http://creativecommons.org/publicdomain/zero/1.0/legalcode",
    "http://creativecommons.org/licenses/by/4.0/legalcode",
    "http://creativecommons.org/licenses/by-nc/4.0/legalcode",
}

GBIF_MATCH_API = "https://api.gbif.org/v1/species/match"
GBIF_RATE_LIMIT = 0.1  # 10 req/s


def flush(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------------------
# Audit tracker
# ---------------------------------------------------------------------------
audit_rows = []


def audit(step_num, step_name, df):
    n = len(df)
    audit_rows.append({
        "step": step_num,
        "step_name": step_name,
        "rows_after": n,
    })
    if len(audit_rows) > 1:
        removed = audit_rows[-2]["rows_after"] - n
        flush(f"Step {step_num}: {step_name} — removed {removed} rows, {n} remain")
    else:
        flush(f"Step {step_num}: {step_name} — {n} rows loaded")


# ---------------------------------------------------------------------------
# Step 1: Load and tag
# ---------------------------------------------------------------------------
def step1_load_and_tag():
    frames = []

    for (zone, taxon_group), filename in INAT_FILES.items():
        path = os.path.join(RAW_DIR, filename)
        df = pd.read_csv(path, dtype=str)
        df["source"] = "inat"
        df["zone"] = zone
        df["taxon_group"] = taxon_group
        df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
        df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
        df["positional_accuracy"] = pd.to_numeric(
            df["positional_accuracy"], errors="coerce"
        )
        frames.append(df)

    for (zone, taxon_group), filename in GBIF_FILES.items():
        path = os.path.join(RAW_DIR, filename)
        df = pd.read_csv(path, dtype=str)
        if len(df) == 0:
            continue
        gbif_df = pd.DataFrame()
        gbif_df["id"] = df["gbifID"]
        gbif_df["observed_on"] = df["eventDate"].apply(
            lambda x: str(x)[:10] if pd.notna(x) else ""
        )
        gbif_df["quality_grade"] = "research"  # GBIF records treated as research-grade
        gbif_df["user_login"] = df["recordedBy"].fillna("unknown_gbif")
        gbif_df["license"] = df["license"]
        gbif_df["url"] = df.apply(
            lambda r: f"https://www.gbif.org/occurrence/{r['gbifID']}", axis=1
        )
        gbif_df["latitude"] = pd.to_numeric(df["decimalLatitude"], errors="coerce")
        gbif_df["longitude"] = pd.to_numeric(df["decimalLongitude"], errors="coerce")
        gbif_df["positional_accuracy"] = pd.to_numeric(
            df["coordinateUncertaintyInMeters"], errors="coerce"
        )
        gbif_df["coordinates_obscured"] = "False"
        gbif_df["captive_cultivated"] = "False"
        gbif_df["scientific_name"] = df["scientificName"]
        gbif_df["taxon_id"] = df["gbifID"]
        gbif_df["taxon_species_name"] = df["species"]
        gbif_df["taxon_family_name"] = df["family"]
        gbif_df["iconic_taxon_name"] = df["kingdom"]
        gbif_df["source"] = "gbif"
        gbif_df["zone"] = zone
        gbif_df["taxon_group"] = taxon_group
        frames.append(gbif_df)

    combined = pd.concat(frames, ignore_index=True)
    combined = combined.sort_values(["zone", "taxon_group", "source", "id"]).reset_index(
        drop=True
    )
    return combined


# ---------------------------------------------------------------------------
# Step 2: Spatial filter (point-in-polygon)
# ---------------------------------------------------------------------------
def step2_spatial_filter(df):
    park_poly = gpd.read_file(os.path.join(GEO_DIR, "park.geojson")).geometry.iloc[0]
    urban_poly = gpd.read_file(os.path.join(GEO_DIR, "urban.geojson")).geometry.iloc[0]

    has_coords = df["latitude"].notna() & df["longitude"].notna()
    df = df[has_coords].copy()

    points = [Point(lon, lat) for lon, lat in zip(df["longitude"], df["latitude"])]

    inside = []
    for i, (_, row) in enumerate(df.iterrows()):
        pt = points[i]
        if row["zone"] == "park":
            inside.append(park_poly.contains(pt))
        else:
            inside.append(urban_poly.contains(pt))

    df = df[inside].reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Step 3: Positional accuracy filter
# ---------------------------------------------------------------------------
def step3_accuracy_filter(df):
    df["accuracy_missing"] = df["positional_accuracy"].isna()
    keep = df["accuracy_missing"] | (df["positional_accuracy"] <= ACCURACY_THRESHOLD)
    df = df[keep].reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Step 4: Obscured coordinates filter
# ---------------------------------------------------------------------------
def step4_obscured_filter(df):
    is_obscured = df["coordinates_obscured"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
    df = df[~is_obscured].reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Step 5: Date filter (2020-01-01 to 2025-12-31)
# ---------------------------------------------------------------------------
def step5_date_filter(df):
    df["observed_on"] = pd.to_datetime(df["observed_on"], errors="coerce")
    has_date = df["observed_on"].notna()
    in_range = (df["observed_on"] >= DATE_START) & (df["observed_on"] <= DATE_END)
    df = df[has_date & in_range].reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Step 6: Quality grade filter (produces two branches)
# ---------------------------------------------------------------------------
def step6_quality_grade(df):
    qg = df["quality_grade"].astype(str).str.lower().str.strip()

    df_rg = df[qg == "research"].copy().reset_index(drop=True)
    df_rg_ni = df[qg.isin(["research", "needs_id"])].copy().reset_index(drop=True)

    return df_rg, df_rg_ni


# ---------------------------------------------------------------------------
# Step 7: Deduplication
# ---------------------------------------------------------------------------
def step7_deduplicate(df):
    before = len(df)
    df = df.drop_duplicates(subset=["id"], keep="first")

    df["_dedup_key"] = (
        df["taxon_species_name"].fillna("").astype(str)
        + "|"
        + df["user_login"].fillna("").astype(str)
        + "|"
        + df["observed_on"].astype(str).str[:10]
        + "|"
        + df["zone"]
    )
    df = df.drop_duplicates(subset=["_dedup_key"], keep="first")
    df = df.drop(columns=["_dedup_key"]).reset_index(drop=True)
    return df


# ---------------------------------------------------------------------------
# Step 8: Taxonomy standardisation via GBIF species match API
# ---------------------------------------------------------------------------
def _load_taxonomy_cache():
    if os.path.exists(TAXONOMY_CACHE_FILE):
        with open(TAXONOMY_CACHE_FILE) as f:
            return json.load(f)
    return {}


def _save_taxonomy_cache(cache):
    os.makedirs(os.path.dirname(TAXONOMY_CACHE_FILE), exist_ok=True)
    with open(TAXONOMY_CACHE_FILE, "w") as f:
        json.dump(cache, f)


def step8_taxonomy(df):
    unique_names = sorted(df["scientific_name"].dropna().unique().tolist())
    flush(f"    Matching {len(unique_names)} unique names via GBIF API...")

    cache = _load_taxonomy_cache()
    to_fetch = [n for n in unique_names if n not in cache]
    flush(f"    {len(unique_names) - len(to_fetch)} cached, {len(to_fetch)} to fetch")

    for i, name in enumerate(to_fetch):
        try:
            resp = requests.get(
                GBIF_MATCH_API,
                params={"name": name, "verbose": "false"},
                timeout=15,
            )
            data = resp.json()
            accepted = data.get("species", data.get("canonicalName", name))
            match_type = data.get("matchType", "NONE")
            cache[name] = {"accepted": accepted, "match_type": match_type}
        except Exception:
            cache[name] = {"accepted": name, "match_type": "ERROR"}

        if (i + 1) % 50 == 0:
            flush(f"      {i + 1}/{len(to_fetch)} names matched")
            _save_taxonomy_cache(cache)
        time.sleep(GBIF_RATE_LIMIT)

    _save_taxonomy_cache(cache)

    df["accepted_species"] = df["scientific_name"].map(
        lambda n: cache.get(n, {}).get("accepted", n) if pd.notna(n) else n
    )
    df["match_type"] = df["scientific_name"].map(
        lambda n: cache.get(n, {}).get("match_type", "NONE") if pd.notna(n) else "NONE"
    )

    non_exact = df["match_type"].isin(["FUZZY", "HIGHERRANK", "NONE", "ERROR"])
    pct = non_exact.sum() / len(df) * 100 if len(df) > 0 else 0
    flush(f"    Non-exact matches: {non_exact.sum()} ({pct:.1f}%)")

    return df


# ---------------------------------------------------------------------------
# Step 9: Rank filter (species-level only for richness counts)
# ---------------------------------------------------------------------------
def step9_rank_filter(df):
    df["is_species"] = df["accepted_species"].notna() & (
        df["accepted_species"].str.strip() != ""
    ) & (
        df["accepted_species"].str.contains(" ", na=False)
    )
    return df


# ---------------------------------------------------------------------------
# Step 10: Licence check
# ---------------------------------------------------------------------------
def step10_licence_check(df):
    def check_licence(row):
        lic = str(row.get("license", "")).strip().lower()
        if row["source"] == "inat":
            if lic in ACCEPTED_LICENCES_INAT or lic in {"", "nan", "none"}:
                return True
            return False
        else:
            for accepted in ACCEPTED_LICENCES_GBIF:
                if accepted.lower() in lic:
                    return True
            if lic in {"", "nan", "none"}:
                return True
            return False

    df["licence_ok"] = df.apply(check_licence, axis=1)
    flagged = (~df["licence_ok"]).sum()
    flush(f"    Licence check: {flagged} records with non-standard licence flagged")
    return df


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------
def main():
    os.makedirs(CLEAN_DIR, exist_ok=True)

    flush("=" * 60)
    flush("Phase 2: Cleaning Pipeline")
    flush("=" * 60)

    # Step 1
    df = step1_load_and_tag()
    audit(1, "Load and tag", df)

    # Step 2
    df = step2_spatial_filter(df)
    audit(2, "Spatial filter", df)

    # Step 3
    df = step3_accuracy_filter(df)
    audit(3, "Accuracy filter (>250 m removed)", df)

    # Step 4
    df = step4_obscured_filter(df)
    audit(4, "Obscured coordinates removed", df)

    # Step 5
    df = step5_date_filter(df)
    audit(5, "Date filter (2020-2025)", df)

    # Step 6 — produces two branches
    df_rg, df_rg_ni = step6_quality_grade(df)
    audit(6, "Quality grade (Research Grade only)", df_rg)
    flush(f"       Sensitivity branch (RG + Needs ID): {len(df_rg_ni)} rows")

    # Steps 7–10 on both branches
    for label, branch_df, outfile in [
        ("main (RG)", df_rg, "clean_records.csv"),
        ("sensitivity (RG+NI)", df_rg_ni, "clean_records_with_ni.csv"),
    ]:
        flush(f"\n--- Processing {label} branch ---")
        bdf = branch_df.copy()

        # Step 7
        bdf = step7_deduplicate(bdf)
        if label.startswith("main"):
            audit(7, "Deduplication", bdf)

        # Step 8
        bdf = step8_taxonomy(bdf)
        if label.startswith("main"):
            audit(8, "Taxonomy standardisation", bdf)

        # Step 9
        bdf = step9_rank_filter(bdf)
        if label.startswith("main"):
            audit(9, "Rank filter (is_species flag added)", bdf)

        # Step 10
        bdf = step10_licence_check(bdf)
        if label.startswith("main"):
            audit(10, "Licence check", bdf)

        # Sort deterministically and save
        bdf = bdf.sort_values(
            ["zone", "taxon_group", "source", "observed_on", "id"]
        ).reset_index(drop=True)

        outpath = os.path.join(CLEAN_DIR, outfile)
        bdf.to_csv(outpath, index=False)
        flush(f"  Saved {len(bdf)} rows to {outpath}")

    # Save audit
    audit_df = pd.DataFrame(audit_rows)
    audit_path = os.path.join(CLEAN_DIR, "cleaning_audit.csv")
    audit_df.to_csv(audit_path, index=False)
    flush(f"\nSaved cleaning audit to {audit_path}")

    flush("\n" + "=" * 60)
    flush("Cleaning complete.")
    flush("=" * 60)


if __name__ == "__main__":
    main()
