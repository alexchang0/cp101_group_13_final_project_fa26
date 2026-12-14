# Links shoreline communities (census block groups) to the marshes in front of them.
# A block group is a shoreline community if it is within 1 km of the Bay shoreline.
# Each one gets the average wave attenuation of the modeled marshes within 1 km, or 0 if there are none.

from pathlib import Path

import geopandas as gpd

root = Path(__file__).resolve().parents[1]
processed = root / "data/processed"
distance = 1000  # meters, all layers are in EPSG:26910

blocks = gpd.read_parquet(processed / "cleaned_community_vulnerability.parquet")
shore = gpd.read_parquet(processed / "cleaned_shore_inventory_bhm2020_update.parquet")
metrics = gpd.read_parquet(processed / "cleaned_baylands_resilience_metrics.parquet", columns=["Unit_Type", "Subembayment_Name", "geometry"])
waves = gpd.read_parquet(processed / "wave_attenuation.parquet")
print("block groups in the Bay Area:", len(blocks))

# 1. shoreline communities: block groups that touch a 1 km buffer around the shoreline
shore_buffer = gpd.GeoDataFrame(geometry=shore.buffer(distance), crs=shore.crs)
near_shore = gpd.sjoin(blocks, shore_buffer, predicate="intersects").index
blocks = blocks[blocks.index.isin(near_shore)].reset_index(drop=True)
print("shoreline block groups:", len(blocks))

# 2. near a marsh: any tidal marsh unit within 1 km, even ones SFEI did not model waves for
marshes = metrics[metrics["Unit_Type"] == "Marsh Unit"]
marsh_buffer = gpd.GeoDataFrame(geometry=marshes.buffer(distance), crs=marshes.crs)
near_marsh = gpd.sjoin(blocks, marsh_buffer, predicate="intersects").index
blocks["near_marsh"] = blocks.index.isin(near_marsh)

# 3. attenuation: average of the modeled marshes within 1 km
wave_buffer = gpd.GeoDataFrame(waves[["attenuation_ft", "attenuation_pct"]], geometry=waves.buffer(distance), crs=waves.crs)
hits = gpd.sjoin(blocks[["GEOID", "geometry"]], wave_buffer, predicate="intersects")
by_block = hits.groupby("GEOID").agg(modeled_marshes=("attenuation_ft", "count"), attenuation_ft=("attenuation_ft", "mean"), attenuation_pct=("attenuation_pct", "mean"))
blocks = blocks.merge(by_block, on="GEOID", how="left")

# no modeled marsh in front means no wave reduction, so 0
blocks[["modeled_marshes", "attenuation_ft", "attenuation_pct"]] = blocks[["modeled_marshes", "attenuation_ft", "attenuation_pct"]].fillna(0)

# three groups to compare later
blocks["marsh_group"] = "No marsh"
blocks.loc[blocks["near_marsh"], "marsh_group"] = "Marsh, no wave data"
blocks.loc[blocks["modeled_marshes"] > 0, "marsh_group"] = "Marsh with wave data"

# part of the Bay: SFEI splits the Bay into 5 subembayments, give each community the closest one
bays = metrics[["Subembayment_Name", "geometry"]].copy()
bays["geometry"] = bays.simplify(50)  # much faster, and 50 m does not change which one is closest
bays = bays.dissolve(by="Subembayment_Name")
for name in bays.index:
    blocks[name] = blocks.distance(bays.loc[name, "geometry"])
blocks["subembayment"] = blocks[list(bays.index)].idxmin(axis=1)
blocks = blocks.drop(columns=list(bays.index))

print(blocks.groupby("marsh_group").agg(block_groups=("GEOID", "count"), people=("estimate_totPop", "sum"), attenuation_pct=("attenuation_pct", "mean")).round(1))

blocks.to_parquet(processed / "shoreline_communities.parquet")
columns = ["GEOID", "NAME", "subembayment", "marsh_group", "modeled_marshes", "attenuation_ft", "attenuation_pct", "socVulnRank", "estimate_totPop"]
blocks[columns].round(2).to_csv(root / "outputs/tables/shoreline_communities.csv", index=False)
print("saved shoreline communities")
