# Compares who lives in shoreline communities near marshes vs without marshes,
# and how much of their housing floods as the water rises.
# Run shoreline_communities.py first.

from pathlib import Path

import matplotlib.pyplot as plt
import geopandas as gpd
import pandas as pd

root = Path(__file__).resolve().parents[1]
shore = gpd.read_parquet(root / "data/processed/shoreline_communities.parquet")
bay = gpd.read_parquet(root / "data/processed/cleaned_community_vulnerability.parquet")

groups = ["Marsh with wave data", "Marsh, no wave data", "No marsh"]
levels = ["12", "24", "36", "48", "52", "66", "77", "84", "96", "108"]


def summarize(df):
    # add up the counts first, then divide, so big and small block groups are weighted fairly
    people = df["estimate_totPop"].sum()
    households = df["estimate_totHH"].sum()
    vulnerable = df[df["socVulnRank"].isin(["High social vulnerability", "Highest social vulnerability"])]
    return {"block_groups": len(df), "people": people, "low_income_pct": df["estimate_B200Pv"].sum() / people * 100, "people_of_color_pct": df["estimate_PoC"].sum() / people * 100,
            "limited_english_pct": df["estimate_LEP_HH"].sum() / households * 100, "renter_pct": df["estimate_renter"].sum() / households * 100,
            "high_vulnerability_pct": vulnerable["estimate_totPop"].sum() / people * 100}


def exposure(df):
    # percent of homes exposed to flooding at each total water level (2010 housing)
    homes = df["SUM_total_residential_units_201"].sum()
    return {level: df["SUM_res_units_2010_exp_" + level].sum() / homes * 100 for level in levels}


table = {}
flooding = {}
for group in groups:
    table[group] = summarize(shore[shore["marsh_group"] == group])
    flooding[group] = exposure(shore[shore["marsh_group"] == group])
table["All shoreline"] = summarize(shore)
flooding["All shoreline"] = exposure(shore)
table["Whole Bay Area"] = summarize(bay)
flooding["Whole Bay Area"] = exposure(bay)

table = pd.DataFrame(table).T.round(1)
flooding = pd.DataFrame(flooding).T.round(1)
print(table)
print(flooding)

# by part of the Bay: how the protection is spread across places
by_bay = {}
for name in sorted(shore["subembayment"].unique()):
    df = shore[shore["subembayment"] == name]
    row = summarize(df)
    row["behind_modeled_marsh_pct"] = df.loc[df["marsh_group"] == "Marsh with wave data", "estimate_totPop"].sum() / row["people"] * 100
    row["avg_wave_reduction_pct"] = (df["attenuation_pct"] * df["estimate_totPop"]).sum() / row["people"]  # for the average resident, 0 if no marsh
    row["homes_exposed_100yr_pct"] = df["SUM_res_units_2010_exp_FEMA100"].sum() / df["SUM_total_residential_units_201"].sum() * 100
    high = df["socVulnRank"].isin(["High social vulnerability", "Highest social vulnerability"])
    no_marsh = df["marsh_group"] == "No marsh"
    row["high_vulnerability_no_marsh_pct"] = df.loc[high & no_marsh, "estimate_totPop"].sum() / df.loc[high, "estimate_totPop"].sum() * 100
    row["other_areas_no_marsh_pct"] = df.loc[~high & no_marsh, "estimate_totPop"].sum() / df.loc[~high, "estimate_totPop"].sum() * 100
    by_bay[name] = row
by_bay = pd.DataFrame(by_bay).T.round(1)
print(by_bay)

tables = root / "outputs/tables"
table.to_csv(tables / "community_comparison.csv")
flooding.to_csv(tables / "homes_exposed_by_water_level.csv")
by_bay.to_csv(tables / "community_comparison_by_subembayment.csv")

# chart 1: who lives in each group
labels = {"low_income_pct": "Low income", "people_of_color_pct": "People of color", "limited_english_pct": "Limited English (households)", "renter_pct": "Renters (households)", "high_vulnerability_pct": "High or highest social vulnerability"}
colors = ["#2171b5", "#9ecae1", "#bdbdbd", "#636363", "#000000"]
ax = table[list(labels)].rename(columns=labels).T.plot.barh(figsize=(9, 6), color=colors, width=0.8)
ax.invert_yaxis()
ax.set_xlabel("Percent")
ax.set_title("Who lives in shoreline communities with and without marshes nearby")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)

figures = root / "outputs/figures"
plt.savefig(figures / "community_comparison.png", dpi=200, bbox_inches="tight")

# chart 2: share of homes flooded as the water rises
fig, ax = plt.subplots(figsize=(9, 5))
for group, color in zip(flooding.index, colors):
    ax.plot([int(level) for level in levels], flooding.loc[group], marker="o", color=color, label=group)
ax.set_xlabel("Total water level (inches above average high tide)")
ax.set_ylabel("Percent of homes exposed")
ax.set_title("Share of homes exposed to flooding as the water rises")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(figures / "homes_exposed_by_water_level.png", dpi=200, bbox_inches="tight")

# chart 3: protection, vulnerability and flooding in each part of the Bay
labels = {"behind_modeled_marsh_pct": "People behind a modeled marsh", "high_vulnerability_pct": "People with high or highest social vulnerability", "homes_exposed_100yr_pct": "Homes in the 100-year flood zone"}
ax = by_bay[list(labels)].rename(columns=labels).plot.barh(figsize=(9, 6), color=["#2171b5", "#c8102e", "#bdbdbd"], width=0.8)
ax.invert_yaxis()
ax.set_xlabel("Percent")
ax.set_title("Marsh protection, vulnerability and flooding by part of the Bay")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12))
ax.spines[["top", "right"]].set_visible(False)
plt.savefig(figures / "comparison_by_subembayment.png", dpi=200, bbox_inches="tight")
print("saved tables and charts")
