"""
Phase 0 verification: compute polygon areas in UTM 43N (EPSG:32643)
and check they are within 10% of each other.
Also computes the minimum distance between polygons (buffer check >= 300 m).
"""

import geopandas as gpd
from shapely.ops import nearest_points

park = gpd.read_file("geo/park.geojson")
urban = gpd.read_file("geo/urban.geojson")

park_utm = park.to_crs(epsg=32643)
urban_utm = urban.to_crs(epsg=32643)

park_area_km2 = park_utm.geometry.area.iloc[0] / 1e6
urban_area_km2 = urban_utm.geometry.area.iloc[0] / 1e6

diff_pct = abs(park_area_km2 - urban_area_km2) / max(park_area_km2, urban_area_km2) * 100

min_dist_m = park_utm.geometry.iloc[0].distance(urban_utm.geometry.iloc[0])

print("=" * 50)
print("AREA CHECK (Phase 0 Verification)")
print("=" * 50)
print(f"Park area:   {park_area_km2:.4f} sq km")
print(f"Urban area:  {urban_area_km2:.4f} sq km")
print(f"Difference:  {diff_pct:.1f}%")
print(f"Within 10%:  {'PASS' if diff_pct <= 10 else 'FAIL'}")
print()
print(f"Min distance between polygons: {min_dist_m:.0f} m")
print(f"Buffer >= 300 m: {'PASS' if min_dist_m >= 300 else 'FAIL'}")
print("=" * 50)
