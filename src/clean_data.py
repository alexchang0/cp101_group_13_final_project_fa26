# Cleans the raw datasets and saves them as GeoParquet files in data/processed.
# Every layer ends up in EPSG:26910 (meters), so distances and spatial joins line up.

from pathlib import Path

import geopandas as gpd

root = Path(__file__).resolve().parents[1]
raw = root / "data/raw"
processed = root / "data/processed"
processed.mkdir(parents=True, exist_ok=True)


def clean_layer(layer):
    """Drop missing and empty shapes, repair broken ones, remove duplicates and reproject."""
    print("rows before cleaning:", len(layer))
    layer = layer.dropna(subset=["geometry"])
    layer = layer[~layer.is_empty]
    broken = ~layer.is_valid
    print("broken shapes repaired:", broken.sum())
    layer.loc[broken, "geometry"] = layer[broken].make_valid()
    layer = layer.drop_duplicates()
    print("rows after cleaning:", len(layer))
    return layer.to_crs(26910)


# 1. community vulnerability: nothing to fix, so just check it and save it
print("Community Vulnerability")
vulnerability = gpd.read_file(raw / "e221c89f-01bd-4e37-a742-31a7735df244.gdb", layer="CommunityVulnerability_BCDC_2020")
print("rows:", len(vulnerability))
print("GEOID missing:", vulnerability["GEOID"].isna().sum())
print("GEOID duplicates:", vulnerability["GEOID"].duplicated().sum())
print("GEOID not 12 digits:", (vulnerability["GEOID"].str.len() != 12).sum())
print(vulnerability["socVulnRank"].value_counts())

# a few block groups have more homes in the FEMA 100-year zone than homes in total. count them, but keep them
exposed = vulnerability["SUM_res_units_2010_exp_FEMA100"]
total = vulnerability["SUM_total_residential_units_201"]
print("FEMA 100 homes missing:", exposed.isna().sum(), "negative:", (exposed < 0).sum())
print("FEMA 100 homes above total homes:", (exposed > total).sum())
vulnerability.to_parquet(processed / "cleaned_community_vulnerability.parquet")

# 2. marsh units, with SFEI's modeled wave heights
print("\nBaylands Resilience Metrics")
metrics = gpd.read_file(raw / "Baylands_Resilience_Metrics_v1_2.gdb", layer="Analysis_Units_2020_v1_2")
print(metrics["Unit_Type"].value_counts())
print("missing wave heights:", metrics["MEAN_MAX_Output_Wave_Height"].isna().sum())
metrics = clean_layer(metrics)
metrics.to_parquet(processed / "cleaned_baylands_resilience_metrics.parquet")
del metrics  # free up memory

# 3. habitat map: keep only tidal marsh. the full map is huge, so count the habitat types first
# and then load only the tidal marsh shapes, or an 8 GB laptop runs out of memory
print("\nBaylands Habitat Map 2020")
bhm_file = raw / "BHM2020/BHM2020_v1_3/BHM2020_v1_3.gdb"
habitats = gpd.read_file(bhm_file, layer="BaylandsHabitatMap2020_v1_3", columns=["Level4"], ignore_geometry=True)
print("rows in the full map:", len(habitats))
print(habitats["Level4"].value_counts())
marsh = gpd.read_file(bhm_file, layer="BaylandsHabitatMap2020_v1_3", where="Level4 = 'Tidal Marsh'")
marsh = clean_layer(marsh)
marsh.to_parquet(processed / "cleaned_bhm2020.parquet")

print("\nBaylands Habitat Map boundary")
boundary = gpd.read_file(bhm_file, layer="BaylandsHabitatMap2020_Boundary_v1_3")
boundary = clean_layer(boundary)
boundary.to_parquet(processed / "cleaned_bhm2020_map_boundary.parquet")

# 4. the mapped Bay shoreline
print("\nBay Shore Inventory")
shore = gpd.read_file(raw / "SFEI_BayShoreInventory_BHM2020update_v1/SFEI_BayShoreInventory_BHM2020update_v1.gdb", layer="SFEI_BayShoreInventory_BHM2020update_v1")
shore = clean_layer(shore)
shore.to_parquet(processed / "cleaned_shore_inventory_bhm2020_update.parquet")
print("\nsaved cleaned data")
