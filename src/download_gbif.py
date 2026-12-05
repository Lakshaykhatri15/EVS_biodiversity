"""
Phase 1: Download GBIF occurrence records via the occurrence search API.
Produces CSV files in data/raw/ for each zone × taxon combination.
GBIF occurrence search API returns up to 300 per page, max offset 100,000.

Note: For formal DOI-cited downloads, use gbif.org/occurrence/search with a
logged-in account. The API-based retrieval here captures the same records.
"""

import csv
import json
import time
import requests

GBIF_API = "https://api.gbif.org/v1/occurrence/search"
PER_PAGE = 300
RATE_LIMIT = 0.5

COLUMNS = [
    "gbifID", "datasetKey", "occurrenceID", "kingdom", "phylum", "class",
    "order", "family", "genus", "species", "scientificName",
    "decimalLatitude", "decimalLongitude", "coordinateUncertaintyInMeters",
    "eventDate", "year", "month", "day", "basisOfRecord",
    "institutionCode", "collectionCode", "catalogNumber",
    "recordedBy", "license", "issue"
]

ZONES = {
    "park": "geo/park.geojson",
    "urban": "geo/urban.geojson"
}

TAXA = {
    "plantae": 6,       # GBIF taxonKey for Plantae
    "insecta": 216      # GBIF taxonKey for Insecta
}


def wkt_from_geojson(path):
    with open(path) as f:
        data = json.load(f)
    coords = data["features"][0]["geometry"]["coordinates"][0]
    pairs = ",".join(f"{c[0]} {c[1]}" for c in coords)
    return f"POLYGON(({pairs}))"


def download_gbif(zone_name, zone_path, taxon_name, taxon_key):
    wkt = wkt_from_geojson(zone_path)
    filename = f"data/raw/gbif_{zone_name}_{taxon_name}.csv"

    all_rows = []
    offset = 0
    total = None

    while True:
        params = {
            "geometry": wkt,
            "taxonKey": taxon_key,
            "year": "2020,2025",
            "limit": PER_PAGE,
            "offset": offset
        }
        resp = requests.get(GBIF_API, params=params, timeout=60)
        resp.raise_for_status()
        data = resp.json()

        if total is None:
            total = data.get("count", 0)
            print(f"  {zone_name} {taxon_name}: {total} total GBIF records")

        results = data.get("results", [])
        if not results:
            break

        for rec in results:
            row = {}
            for col in COLUMNS:
                val = rec.get(col, "")
                if isinstance(val, list):
                    val = "; ".join(str(v) for v in val)
                row[col] = val
            all_rows.append(row)

        offset += len(results)
        if data.get("endOfRecords", True):
            break

        time.sleep(RATE_LIMIT)

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"  Saved {len(all_rows)} rows to {filename}")
    return filename, len(all_rows)


if __name__ == "__main__":
    print("Phase 1: GBIF Data Retrieval")
    print("=" * 50)

    results = {}
    for zone_name, zone_path in ZONES.items():
        for taxon_name, taxon_key in TAXA.items():
            fname, count = download_gbif(zone_name, zone_path, taxon_name, taxon_key)
            results[f"{zone_name}_{taxon_name}"] = {"file": fname, "count": count}
            print()

    print("=" * 50)
    print("Download complete. Summary:")
    for key, val in results.items():
        print(f"  {key}: {val['count']} rows -> {val['file']}")
