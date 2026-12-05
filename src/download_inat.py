"""
Phase 1: Download iNaturalist observations via API v1.
Produces 4 CSV files in data/raw/ with the 16 required columns.
quality_grade=any (filtering happens in Phase 2 to track removal counts).
Rate-limited to 60 requests per minute per iNaturalist policy.
"""

import json
import time
import csv
import sys
import requests

API_URL = "https://api.inaturalist.org/v1/observations"
PER_PAGE = 200
RATE_LIMIT_DELAY = 1.0  # 1 second between requests (safe under 60/min)

COLUMNS = [
    "id", "observed_on", "quality_grade", "user_login",
    "license", "url", "latitude", "longitude",
    "positional_accuracy", "coordinates_obscured", "captive_cultivated",
    "scientific_name", "taxon_id", "taxon_species_name",
    "taxon_family_name", "iconic_taxon_name"
]

ZONES = {
    "park": "geo/park.geojson",
    "urban": "geo/urban.geojson"
}

TAXA = {
    "plantae": 47126,
    "insecta": 47158
}


def bbox_from_geojson(path):
    with open(path) as f:
        data = json.load(f)
    coords = data["features"][0]["geometry"]["coordinates"][0]
    lons = [c[0] for c in coords]
    lats = [c[1] for c in coords]
    return min(lats), min(lons), max(lats), max(lons)


def extract_row(obs):
    taxon = obs.get("taxon") or {}
    user = obs.get("user") or {}
    loc = obs.get("location", "") or ""
    parts = loc.split(",") if loc else ["", ""]
    lat = parts[0].strip() if len(parts) >= 2 else ""
    lng = parts[1].strip() if len(parts) >= 2 else ""

    ancestors = (taxon.get("ancestors") or [])
    family_name = ""
    for a in ancestors:
        if a.get("rank") == "family":
            family_name = a.get("name", "")
            break

    species_name = ""
    if taxon.get("rank") == "species":
        species_name = taxon.get("name", "")
    elif taxon.get("rank_level", 99) < 10:
        species_name = taxon.get("name", "").rsplit(" ", 1)[0] if " " in taxon.get("name", "") else ""

    return {
        "id": obs.get("id", ""),
        "observed_on": obs.get("observed_on", ""),
        "quality_grade": obs.get("quality_grade", ""),
        "user_login": user.get("login", ""),
        "license": obs.get("license_code", ""),
        "url": obs.get("uri", ""),
        "latitude": lat,
        "longitude": lng,
        "positional_accuracy": obs.get("positional_accuracy", ""),
        "coordinates_obscured": obs.get("obscured", ""),
        "captive_cultivated": obs.get("captive", ""),
        "scientific_name": taxon.get("name", ""),
        "taxon_id": taxon.get("id", ""),
        "taxon_species_name": species_name,
        "taxon_family_name": family_name,
        "iconic_taxon_name": taxon.get("iconic_taxon_name", "")
    }


def download_observations(zone_name, zone_path, taxon_name, taxon_id):
    swlat, swlng, nelat, nelng = bbox_from_geojson(zone_path)
    filename = f"data/raw/inat_{zone_name}_{taxon_name}.csv"

    params = {
        "swlat": swlat, "swlng": swlng,
        "nelat": nelat, "nelng": nelng,
        "d1": "2020-01-01", "d2": "2025-12-31",
        "taxon_id": taxon_id,
        "quality_grade": "any",
        "order": "asc", "order_by": "id",
        "per_page": PER_PAGE,
        "page": 1
    }

    all_rows = []
    total = None
    page = 1

    while True:
        params["page"] = page
        resp = requests.get(API_URL, params=params, timeout=60)
        resp.raise_for_status()
        data = resp.json()

        if total is None:
            total = data["total_results"]
            print(f"  {zone_name} {taxon_name}: {total} total records to fetch")

        results = data.get("results", [])
        if not results:
            break

        for obs in results:
            all_rows.append(extract_row(obs))

        fetched = len(all_rows)
        print(f"    page {page}: fetched {len(results)}, total so far {fetched}/{total}")

        if fetched >= total:
            break

        page += 1
        time.sleep(RATE_LIMIT_DELAY)

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"  Saved {len(all_rows)} rows to {filename}")
    return filename, len(all_rows), params


if __name__ == "__main__":
    print("Phase 1: iNaturalist Data Retrieval")
    print("=" * 50)

    results = {}
    for zone_name, zone_path in ZONES.items():
        for taxon_name, taxon_id in TAXA.items():
            fname, count, params = download_observations(
                zone_name, zone_path, taxon_name, taxon_id
            )
            results[f"{zone_name}_{taxon_name}"] = {
                "file": fname, "count": count, "params": params
            }
            print()

    print("=" * 50)
    print("Download complete. Summary:")
    for key, val in results.items():
        print(f"  {key}: {val['count']} rows -> {val['file']}")
