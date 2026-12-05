"""
Phase 3: Analysis and Metrics.

Reads data/clean/clean_records.csv and produces:
  - outputs/summary_table.csv
  - outputs/sensitivity_checks.csv
  - outputs/shannon_justification.txt
  - outputs/rarefaction_data.csv
  - outputs/unique_species.csv
  - outputs/figures/*.png (6 figures at 300 dpi)

All random operations use seed=42. Deterministic.
"""

import os
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

SEED = 42
RAREFACTION_REPS = 1000
DPI = 300
CLEAN_FILE = "data/clean/clean_records.csv"
CLEAN_NI_FILE = "data/clean/clean_records_with_ni.csv"
OUTPUT_DIR = "outputs"
FIG_DIR = "outputs/figures"

PARK_COLOR = "#2E86AB"
URBAN_COLOR = "#E84855"
PLANTAE_COLOR = "#4CAF50"
INSECTA_COLOR = "#FF9800"


def flush(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------------------
# Core metric functions
# ---------------------------------------------------------------------------

def observed_richness(df):
    sp = df[df["is_species"] == True]
    return sp["accepted_species"].nunique()


def rarefied_richness(df_large, n_small, rng):
    species_list = df_large[df_large["is_species"] == True]["accepted_species"].values
    if len(species_list) <= n_small:
        return observed_richness(df_large), 0.0, observed_richness(df_large), observed_richness(df_large)

    s_values = []
    for _ in range(RAREFACTION_REPS):
        subsample = rng.choice(species_list, size=n_small, replace=False)
        s_values.append(len(set(subsample)))

    mean_s = np.mean(s_values)
    ci_low = np.percentile(s_values, 2.5)
    ci_high = np.percentile(s_values, 97.5)
    return mean_s, np.std(s_values), ci_low, ci_high


def jaccard(set_a, set_b):
    intersection = set_a & set_b
    union = set_a | set_b
    if len(union) == 0:
        return 0.0
    return len(intersection) / len(union)


def chao1(species_counts):
    """Chao1 estimator. species_counts: array of counts per species."""
    s_obs = len(species_counts)
    f1 = np.sum(species_counts == 1)  # singletons
    f2 = np.sum(species_counts == 2)  # doubletons
    if f2 == 0:
        if f1 == 0:
            return float(s_obs)
        return s_obs + f1 * (f1 - 1) / 2.0
    return s_obs + (f1 ** 2) / (2.0 * f2)


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def compute_metrics(df):
    flush("Computing core metrics...")
    rng = np.random.default_rng(SEED)
    rows = []

    groups = list(df.groupby(["zone", "taxon_group"]))

    for (zone, taxon_group), grp in groups:
        sp_df = grp[grp["is_species"] == True]
        n_records = len(grp)
        n_observers = grp["user_login"].nunique()
        s_obs = sp_df["accepted_species"].nunique()

        species_counts = sp_df.groupby("accepted_species").size().values
        chao1_val = chao1(species_counts) if len(species_counts) > 0 else 0

        rows.append({
            "zone": zone,
            "taxon_group": taxon_group,
            "records": n_records,
            "observers": n_observers,
            "observed_S": s_obs,
            "chao1": round(chao1_val, 1),
        })

    summary = pd.DataFrame(rows)

    # Rarefaction per taxon group (compare park vs urban at equal effort)
    flush("Computing rarefaction (1000 reps, seed=42)...")
    for taxon_group in ["plantae", "insecta"]:
        park_df = df[(df["zone"] == "park") & (df["taxon_group"] == taxon_group)]
        urban_df = df[(df["zone"] == "urban") & (df["taxon_group"] == taxon_group)]

        park_sp = park_df[park_df["is_species"] == True]
        urban_sp = urban_df[urban_df["is_species"] == True]

        n_small = min(len(park_sp), len(urban_sp))

        if len(park_sp) >= len(urban_sp):
            large_df, small_df = park_sp, urban_sp
            large_zone, small_zone = "park", "urban"
        else:
            large_df, small_df = urban_sp, park_sp
            large_zone, small_zone = "urban", "park"

        mean_s, std_s, ci_low, ci_high = rarefied_richness(large_df, n_small, rng)

        # Rarefied S for the larger zone
        idx = summary[(summary["zone"] == large_zone) & (summary["taxon_group"] == taxon_group)].index[0]
        summary.loc[idx, "rarefied_S_mean"] = round(mean_s, 1)
        summary.loc[idx, "rarefied_S_ci_low"] = round(ci_low, 1)
        summary.loc[idx, "rarefied_S_ci_high"] = round(ci_high, 1)
        summary.loc[idx, "rarefied_at_n"] = n_small

        # Smaller zone: rarefied = observed (no subsampling needed)
        idx2 = summary[(summary["zone"] == small_zone) & (summary["taxon_group"] == taxon_group)].index[0]
        s_small = observed_richness(small_df)
        summary.loc[idx2, "rarefied_S_mean"] = float(s_small)
        summary.loc[idx2, "rarefied_S_ci_low"] = float(s_small)
        summary.loc[idx2, "rarefied_S_ci_high"] = float(s_small)
        summary.loc[idx2, "rarefied_at_n"] = n_small

        flush(f"  {taxon_group}: rarefied at n={n_small}, {large_zone} rarefied S={mean_s:.1f} [{ci_low:.1f}-{ci_high:.1f}]")

    # Jaccard per taxon group
    flush("Computing Jaccard similarity...")
    for taxon_group in ["plantae", "insecta"]:
        park_species = set(df[(df["zone"] == "park") & (df["taxon_group"] == taxon_group) & (df["is_species"] == True)]["accepted_species"])
        urban_species = set(df[(df["zone"] == "urban") & (df["taxon_group"] == taxon_group) & (df["is_species"] == True)]["accepted_species"])
        j = jaccard(park_species, urban_species)
        for zone in ["park", "urban"]:
            idx = summary[(summary["zone"] == zone) & (summary["taxon_group"] == taxon_group)].index[0]
            summary.loc[idx, "jaccard"] = round(j, 3)
        flush(f"  {taxon_group}: Jaccard = {j:.3f}")

    return summary


def compute_unique_species(df):
    flush("Computing unique species lists...")
    rows = []
    for taxon_group in ["plantae", "insecta"]:
        park_sp = set(df[(df["zone"] == "park") & (df["taxon_group"] == taxon_group) & (df["is_species"] == True)]["accepted_species"])
        urban_sp = set(df[(df["zone"] == "urban") & (df["taxon_group"] == taxon_group) & (df["is_species"] == True)]["accepted_species"])
        shared = park_sp & urban_sp
        park_only = park_sp - urban_sp
        urban_only = urban_sp - park_sp

        for sp in sorted(park_only):
            rows.append({"taxon_group": taxon_group, "species": sp, "found_in": "park_only"})
        for sp in sorted(urban_only):
            rows.append({"taxon_group": taxon_group, "species": sp, "found_in": "urban_only"})
        for sp in sorted(shared):
            rows.append({"taxon_group": taxon_group, "species": sp, "found_in": "shared"})

        flush(f"  {taxon_group}: {len(park_only)} park-only, {len(urban_only)} urban-only, {len(shared)} shared")

    return pd.DataFrame(rows)


def compute_rarefaction_curves(df):
    """Generate rarefaction curve data for plotting."""
    flush("Computing rarefaction curves...")
    rng = np.random.default_rng(SEED)
    curve_data = []

    for taxon_group in ["plantae", "insecta"]:
        for zone in ["park", "urban"]:
            sp_df = df[(df["zone"] == zone) & (df["taxon_group"] == taxon_group) & (df["is_species"] == True)]
            species_list = sp_df["accepted_species"].values
            n_total = len(species_list)
            if n_total == 0:
                continue

            steps = np.unique(np.concatenate([
                np.arange(1, min(n_total, 20)),
                np.linspace(1, n_total, 30).astype(int)
            ]))

            for n in steps:
                s_values = []
                for _ in range(100):
                    subsample = rng.choice(species_list, size=n, replace=False)
                    s_values.append(len(set(subsample)))
                curve_data.append({
                    "zone": zone, "taxon_group": taxon_group,
                    "n": int(n), "mean_S": np.mean(s_values),
                    "ci_low": np.percentile(s_values, 2.5),
                    "ci_high": np.percentile(s_values, 97.5),
                })

    return pd.DataFrame(curve_data)


# ---------------------------------------------------------------------------
# Sensitivity checks
# ---------------------------------------------------------------------------

def sensitivity_checks(df_rg, df_ni):
    flush("Running sensitivity checks...")
    results = []

    # 1. RG only vs RG + Needs ID
    for taxon_group in ["plantae", "insecta"]:
        for zone in ["park", "urban"]:
            s_rg = df_rg[(df_rg["zone"] == zone) & (df_rg["taxon_group"] == taxon_group) & (df_rg["is_species"] == True)]["accepted_species"].nunique()
            s_ni = df_ni[(df_ni["zone"] == zone) & (df_ni["taxon_group"] == taxon_group) & (df_ni["is_species"] == True)]["accepted_species"].nunique()
            pct_change = ((s_ni - s_rg) / s_rg * 100) if s_rg > 0 else 0
            results.append({
                "check": "RG_vs_RG+NI",
                "zone": zone,
                "taxon_group": taxon_group,
                "main_value": s_rg,
                "variant_value": s_ni,
                "pct_change": round(pct_change, 1),
                "flag": abs(pct_change) > 10,
            })
    flush("  Check 1 (RG vs RG+NI): done")

    # 2. CNC removal (25 April to 2 May each year)
    df_no_cnc = df_rg.copy()
    df_no_cnc["_date"] = pd.to_datetime(df_no_cnc["observed_on"])
    df_no_cnc["_md"] = df_no_cnc["_date"].dt.strftime("%m-%d")
    cnc_mask = (df_no_cnc["_md"] >= "04-25") & (df_no_cnc["_md"] <= "05-02")
    cnc_removed = cnc_mask.sum()
    df_no_cnc = df_no_cnc[~cnc_mask]

    for taxon_group in ["plantae", "insecta"]:
        for zone in ["park", "urban"]:
            s_main = df_rg[(df_rg["zone"] == zone) & (df_rg["taxon_group"] == taxon_group) & (df_rg["is_species"] == True)]["accepted_species"].nunique()
            s_no_cnc = df_no_cnc[(df_no_cnc["zone"] == zone) & (df_no_cnc["taxon_group"] == taxon_group) & (df_no_cnc["is_species"] == True)]["accepted_species"].nunique()
            pct_change = ((s_no_cnc - s_main) / s_main * 100) if s_main > 0 else 0
            results.append({
                "check": "CNC_removal",
                "zone": zone,
                "taxon_group": taxon_group,
                "main_value": s_main,
                "variant_value": s_no_cnc,
                "pct_change": round(pct_change, 1),
                "flag": abs(pct_change) > 10,
            })
    flush(f"  Check 2 (CNC removal): {cnc_removed} records in CNC window removed")

    # 3. Top observer removed
    for taxon_group in ["plantae", "insecta"]:
        for zone in ["park", "urban"]:
            zone_df = df_rg[(df_rg["zone"] == zone) & (df_rg["taxon_group"] == taxon_group)]
            if len(zone_df) == 0:
                continue
            top_observer = zone_df["user_login"].value_counts().index[0]
            top_count = zone_df["user_login"].value_counts().iloc[0]
            df_no_top = zone_df[zone_df["user_login"] != top_observer]

            s_main = zone_df[zone_df["is_species"] == True]["accepted_species"].nunique()
            s_no_top = df_no_top[df_no_top["is_species"] == True]["accepted_species"].nunique()
            pct_change = ((s_no_top - s_main) / s_main * 100) if s_main > 0 else 0
            results.append({
                "check": "top_observer_removed",
                "zone": zone,
                "taxon_group": taxon_group,
                "main_value": s_main,
                "variant_value": s_no_top,
                "pct_change": round(pct_change, 1),
                "flag": abs(pct_change) > 10,
                "note": f"removed {top_observer} ({top_count} records)",
            })
    flush("  Check 3 (top observer removed): done")

    return pd.DataFrame(results)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def fig1_richness_bar(summary):
    """Side-by-side bar chart: S per zone and taxon group."""
    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(2)
    width = 0.35

    for i, taxon in enumerate(["plantae", "insecta"]):
        park_s = summary[(summary["zone"] == "park") & (summary["taxon_group"] == taxon)]["observed_S"].values[0]
        urban_s = summary[(summary["zone"] == "urban") & (summary["taxon_group"] == taxon)]["observed_S"].values[0]
        offset = (i - 0.5) * width
        bars = ax.bar(x + offset, [park_s, urban_s], width,
                      label=taxon.capitalize(),
                      color=[PLANTAE_COLOR, INSECTA_COLOR][i], alpha=0.85)
        for bar, val in zip(bars, [park_s, urban_s]):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                    str(int(val)), ha="center", va="bottom", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(["Park (Lalbagh)", "Urban"])
    ax.set_ylabel("Observed Species Richness (S)")
    ax.set_title("Observed Species Richness by Zone and Taxon Group\n(recorded species, not abundance)")
    ax.legend()
    ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig1_richness_bar.png"), dpi=DPI)
    plt.close()
    flush("  Figure 1: Richness bar chart saved")


def fig2_rarefaction(curve_data):
    """Rarefaction curves with 95% interval shaded."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    for ax, taxon in zip(axes, ["plantae", "insecta"]):
        for zone, color, label in [("park", PARK_COLOR, "Park"), ("urban", URBAN_COLOR, "Urban")]:
            cd = curve_data[(curve_data["zone"] == zone) & (curve_data["taxon_group"] == taxon)]
            if len(cd) == 0:
                continue
            ax.plot(cd["n"], cd["mean_S"], color=color, label=label, linewidth=2)
            ax.fill_between(cd["n"], cd["ci_low"], cd["ci_high"], color=color, alpha=0.2)

        ax.set_xlabel("Number of Records")
        ax.set_ylabel("Species Richness (S)")
        ax.set_title(f"{taxon.capitalize()}\n(recorded species, not abundance)")
        ax.legend()

    plt.suptitle("Rarefaction Curves with 95% Confidence Interval", fontsize=13, y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig2_rarefaction.png"), dpi=DPI, bbox_inches="tight")
    plt.close()
    flush("  Figure 2: Rarefaction curves saved")


def fig3_monthly(df):
    """Records per month, one line per zone."""
    df = df.copy()
    df["month"] = pd.to_datetime(df["observed_on"]).dt.to_period("M")
    monthly = df.groupby(["month", "zone"]).size().reset_index(name="records")
    monthly["month"] = monthly["month"].dt.to_timestamp()

    fig, ax = plt.subplots(figsize=(10, 5))
    for zone, color, label in [("park", PARK_COLOR, "Park"), ("urban", URBAN_COLOR, "Urban")]:
        z = monthly[monthly["zone"] == zone].sort_values("month")
        ax.plot(z["month"], z["records"], color=color, label=label, linewidth=1.5, marker="o", markersize=3)

    ax.set_xlabel("Month")
    ax.set_ylabel("Number of Records")
    ax.set_title("Monthly Record Coverage by Zone\n(recorded species, not abundance)")
    ax.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig3_monthly.png"), dpi=DPI)
    plt.close()
    flush("  Figure 3: Monthly coverage saved")


def fig4_shared_unique(df):
    """Shared vs unique species: grouped bar chart."""
    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(2)
    width = 0.25

    for i, taxon in enumerate(["plantae", "insecta"]):
        park_sp = set(df[(df["zone"] == "park") & (df["taxon_group"] == taxon) & (df["is_species"] == True)]["accepted_species"])
        urban_sp = set(df[(df["zone"] == "urban") & (df["taxon_group"] == taxon) & (df["is_species"] == True)]["accepted_species"])
        shared = len(park_sp & urban_sp)
        park_only = len(park_sp - urban_sp)
        urban_only = len(urban_sp - park_sp)

        offset = (i - 0.5) * width * 3
        color = [PLANTAE_COLOR, INSECTA_COLOR][i]
        bars = ax.bar([0 + offset, 1 + offset, 2 + offset],
                      [park_only, shared, urban_only],
                      width, label=taxon.capitalize(), color=color, alpha=0.85)
        for bar in bars:
            if bar.get_height() > 0:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                        str(int(bar.get_height())), ha="center", fontsize=9)

    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["Park Only", "Shared", "Urban Only"])
    ax.set_ylabel("Number of Species")
    ax.set_title("Shared vs. Unique Species\n(recorded species, not abundance)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig4_shared_unique.png"), dpi=DPI)
    plt.close()
    flush("  Figure 4: Shared vs unique species saved")


def fig5_map(df):
    """Map: observation points over both polygons, coloured by zone."""
    import geopandas as gpd
    import json

    fig, ax = plt.subplots(figsize=(8, 8))

    for geojson_file, color, label in [
        ("geo/park.geojson", PARK_COLOR, "Park"),
        ("geo/urban.geojson", URBAN_COLOR, "Urban"),
    ]:
        gdf = gpd.read_file(geojson_file)
        gdf.plot(ax=ax, facecolor=color, edgecolor="black", alpha=0.2, linewidth=1.5)

    for zone, color, label in [("park", PARK_COLOR, "Park"), ("urban", URBAN_COLOR, "Urban")]:
        z = df[df["zone"] == zone]
        ax.scatter(z["longitude"], z["latitude"], c=color, s=8, alpha=0.5, label=f"{label} ({len(z)} pts)")

    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title("Observation Points by Zone\n(recorded species, not abundance)")
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_map.png"), dpi=DPI)
    plt.close()
    flush("  Figure 5: Map saved")


def fig6_top_families(df):
    """Top 10 families: horizontal bar chart per zone."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))

    for ax, (zone, color) in zip(axes, [("park", PARK_COLOR), ("urban", URBAN_COLOR)]):
        sp = df[(df["zone"] == zone) & (df["is_species"] == True)]
        family_counts = sp.groupby("taxon_family_name")["accepted_species"].nunique().sort_values(ascending=False).head(10)
        family_counts = family_counts.sort_values()
        ax.barh(family_counts.index, family_counts.values, color=color, alpha=0.85)
        ax.set_xlabel("Number of Species")
        ax.set_title(f"Top 10 Families — {zone.capitalize()}\n(recorded species, not abundance)")
        for i, v in enumerate(family_counts.values):
            ax.text(v + 0.3, i, str(v), va="center", fontsize=9)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig6_top_families.png"), dpi=DPI)
    plt.close()
    flush("  Figure 6: Top families saved")


# ---------------------------------------------------------------------------
# Shannon justification
# ---------------------------------------------------------------------------

SHANNON_TEXT = """Why Shannon H' Is Not Computed in This Study

The Shannon diversity index (H') requires abundance data: counts of individual
organisms per species. iNaturalist and GBIF records are presence observations,
not standardised counts of individuals. Each record represents one observation
event, which may correspond to one individual or many, depending on the
observer's behaviour and the species' detectability.

Computing Shannon H' on presence records treats each record as one individual,
producing a number that conflates sampling effort with diversity. A zone with
more observers would appear more "diverse" simply because more species were
recorded once, even if the actual community structure is identical.

For this reason, this study reports observed species richness (S), rarefied
richness at equal effort, Jaccard similarity, and Chao1 as a rough lower bound.
These metrics are valid for presence data. Shannon H' is omitted to avoid
producing a misleading statistic.

References:
- Magurran, A.E. (2004). Measuring Biological Diversity. Blackwell Publishing.
- Gotelli, N.J. & Colwell, R.K. (2001). Quantifying biodiversity: procedures
  and pitfalls in the measurement and comparison of species richness.
  Ecology Letters, 4(4), 379-391.
"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    os.makedirs(FIG_DIR, exist_ok=True)

    flush("=" * 60)
    flush("Phase 3: Analysis and Metrics")
    flush("=" * 60)

    # Load data
    df = pd.read_csv(CLEAN_FILE)
    df_ni = pd.read_csv(CLEAN_NI_FILE)
    flush(f"Loaded {len(df)} RG records, {len(df_ni)} RG+NI records")

    # Core metrics
    summary = compute_metrics(df)

    # Monthly coverage
    flush("Computing monthly coverage...")
    df_dated = df.copy()
    df_dated["year"] = pd.to_datetime(df_dated["observed_on"]).dt.year
    df_dated["month_num"] = pd.to_datetime(df_dated["observed_on"]).dt.month
    yearly = df_dated.groupby(["zone", "taxon_group", "year"]).size().reset_index(name="records_per_year")
    monthly = df_dated.groupby(["zone", "taxon_group", "month_num"]).size().reset_index(name="records_per_month")

    # Top families
    flush("Computing top families...")
    sp_df = df[df["is_species"] == True]
    top_fam = sp_df.groupby(["zone", "taxon_group", "taxon_family_name"])["accepted_species"].nunique()
    top_fam = top_fam.reset_index(name="species_count").sort_values(
        ["zone", "taxon_group", "species_count"], ascending=[True, True, False]
    )

    # Unique species
    unique_df = compute_unique_species(df)

    # Rarefaction curves
    curve_data = compute_rarefaction_curves(df)

    # Sensitivity checks
    sensitivity = sensitivity_checks(df, df_ni)

    # Save outputs
    flush("\nSaving outputs...")
    summary.to_csv(os.path.join(OUTPUT_DIR, "summary_table.csv"), index=False)
    flush(f"  summary_table.csv: {len(summary)} rows")

    sensitivity.to_csv(os.path.join(OUTPUT_DIR, "sensitivity_checks.csv"), index=False)
    flush(f"  sensitivity_checks.csv: {len(sensitivity)} rows")

    unique_df.to_csv(os.path.join(OUTPUT_DIR, "unique_species.csv"), index=False)
    flush(f"  unique_species.csv: {len(unique_df)} rows")

    curve_data.to_csv(os.path.join(OUTPUT_DIR, "rarefaction_data.csv"), index=False)
    flush(f"  rarefaction_data.csv: {len(curve_data)} rows")

    with open(os.path.join(OUTPUT_DIR, "shannon_justification.txt"), "w") as f:
        f.write(SHANNON_TEXT.strip())
    flush("  shannon_justification.txt: saved")

    # Figures
    flush("\nGenerating figures (300 dpi)...")
    fig1_richness_bar(summary)
    fig2_rarefaction(curve_data)
    fig3_monthly(df)
    fig4_shared_unique(df)
    fig5_map(df)
    fig6_top_families(df)

    flush("\n" + "=" * 60)
    flush("Analysis complete.")
    flush("=" * 60)

    # Print summary table
    flush("\nSummary Table:")
    flush(summary.to_string(index=False))


if __name__ == "__main__":
    main()
