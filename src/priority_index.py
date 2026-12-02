# Priority index: which shoreline communities are flood exposed, socially vulnerable,
# and get little wave protection from marshes. Each check is True/False, the score adds them up (0 to 3).
# Run shoreline_communities.py first.

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import geopandas as gpd

root = Path(__file__).resolve().parents[1]
blocks = gpd.read_parquet(root / "data/processed/shoreline_communities.parquet")

# 1. high flood risk: 10% or more of homes in the FEMA 100-year flood zone (the top quarter of shoreline communities)
blocks["homes_flooded_pct"] = blocks["SUM_res_units_2010_exp_FEMA100"] / blocks["SUM_total_residential_units_201"] * 100
blocks["high_flood_risk"] = blocks["homes_flooded_pct"] >= 10

# 2. high social vulnerability: BCDC ranks it high or highest
blocks["high_vulnerability"] = blocks["socVulnRank"].isin(["High social vulnerability", "Highest social vulnerability"])

# 3. low wave protection: marshes in front cut the 100-year wave by less than half (0 if no modeled marsh)
blocks["low_protection"] = blocks["attenuation_pct"] < 50

blocks["priority_score"] = blocks["high_flood_risk"].astype(int) + blocks["high_vulnerability"].astype(int) + blocks["low_protection"].astype(int)
print(blocks["priority_score"].value_counts().sort_index())

priority = blocks[blocks["priority_score"] == 3]
print("priority communities:", len(priority), "with", int(priority["estimate_totPop"].sum()), "people")

by_bay = priority.groupby("subembayment").agg(communities=("GEOID", "count"), people=("estimate_totPop", "sum"), homes_flooded_pct=("homes_flooded_pct", "mean")).round(1)
print(by_bay)

blocks.to_parquet(root / "data/processed/priority_index.parquet")
columns = ["GEOID", "NAME", "subembayment", "marsh_group", "attenuation_pct", "socVulnRank", "homes_flooded_pct", "estimate_totPop", "priority_score"]
priority[columns].sort_values("estimate_totPop", ascending=False).round(1).to_csv(root / "outputs/tables/priority_communities.csv", index=False)
by_bay.to_csv(root / "outputs/tables/priority_communities_by_subembayment.csv")

# chart: people living in priority communities in each part of the Bay
by_bay = by_bay.sort_values("people")
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(by_bay.index, by_bay["people"], color="#c8102e")
ax.set_xlabel("People in priority communities")
ax.set_title("Where flood exposed, vulnerable communities lack marsh protection")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(root / "outputs/figures/priority_communities_by_subembayment.png", dpi=200, bbox_inches="tight")
print("saved priority index")
