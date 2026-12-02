# CYPLAN 101 final project

**Identifying Flood Risk Reduction from Marshes** — San Francisco Bay Area.

Research question: How does modeled wave attenuation vary across tidal marshes in the San Francisco Bay Area, and how do these patterns spatially relate to shoreline community vulnerability?

## Raw data downloads and required paths

Raw source data are excluded from Git. A fresh clone does not contain `data/raw/`; download the datasets below and arrange them at the configured paths before running the pipeline. Do not commit raw downloads.

Download the indicated releases and extract the geodatabases to these repository-relative paths.

An easier option may be to download the raw datasets from [this Google Drive folder](https://drive.google.com/drive/folders/1Kb6uFQyoLTLZGsSp5szwX5WuMfOZ7R-g?usp=sharing) and place them in `data/raw/`.

| Dataset | Download source | Required geodatabase path |
|---|---|---|
| Baylands Habitat Map 2020 v1.3 | [SFEI / WRMP](https://www.sfei.org/data/baylands-habitat-map-2020-bhm-2020-version-13-gis-data) | `data/raw/BHM2020/BHM2020_v1_3/BHM2020_v1_3.gdb` |
| Baylands Resilience Metrics v1.2 | [SFEI](https://www.sfei.org/data/baylands-resilience-metrics) | `data/raw/Baylands_Resilience_Metrics_v1_2.gdb` |
| Community Vulnerability (BCDC 2020) | [CA Open Data](https://data.ca.gov/@san-francisco-bay-conservation-and-development-commission/community-vulnerability-bcdc-2020) | `data/raw/e221c89f-01bd-4e37-a742-31a7735df244.gdb` |
| SF Bay Shore Inventory (SFEI 2016) | [SFEI GIS data](https://www.sfei.org/data/sf-bay-shore-inventory-gis-data) | `data/raw/SFBayShoreInventory_SFEI_2016_0/ESRI ArcGIS/SFBayShoreInventory__SFEI_2016.gdb` |
| SF Bay Shore Inventory BHM2020 update | [SFEI GIS data](https://www.sfei.org/data/sf-bay-shore-inventory-gis-data) | `data/raw/SFEI_BayShoreInventory_BHM2020update_v1/SFEI_BayShoreInventory_BHM2020update_v1.gdb` |

Keep the Community Vulnerability geodatabase directory name as supplied; do not rename `e221c89f-01bd-4e37-a742-31a7735df244.gdb`. Click on "Download" -> "File Geodatabase".

## Install and run

The project uses Python 3.12. Run commands from the repository root, in this order (each script uses files made by the ones before it):

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/clean_data.py
.venv/bin/python src/wave_attenuation.py
.venv/bin/python src/shoreline_communities.py
.venv/bin/python src/compare_communities.py
.venv/bin/python src/priority_index.py
.venv/bin/python src/map_wave_attenuation.py
.venv/bin/python src/map_flood_exposure.py
```

## Workflow outputs

- `src/clean_data.py` reads raw inputs and rebuilds GeoParquet files under `data/processed/`. It does not modify raw files. The Community Vulnerability layer is copied to GeoParquet without changing its attributes or geometry.
- `src/wave_attenuation.py` calculates wave attenuation for each modeled marsh (100-year wave height offshore minus at the back of the marsh, SFEI's definition) and writes `outputs/tables/wave_attenuation_*.csv`, `outputs/figures/wave_attenuation_by_subembayment.png` and `data/processed/wave_attenuation.parquet`.
- `src/shoreline_communities.py` keeps block groups within 1 km of the shoreline, gives each one the average attenuation of modeled marshes within 1 km (0 if none), a marsh group and its closest part of the Bay. Writes `outputs/tables/shoreline_communities.csv` and `data/processed/shoreline_communities.parquet`.
- `src/compare_communities.py` compares demographics, social vulnerability and flood exposure across marsh groups and parts of the Bay. Writes `outputs/tables/community_comparison*.csv`, `outputs/tables/homes_exposed_by_water_level.csv` and three charts in `outputs/figures/`.
- `src/priority_index.py` flags communities that are flood exposed, socially vulnerable and get less than half the wave cut. Writes `outputs/tables/priority_communities*.csv` and a chart.
- `src/map_wave_attenuation.py` makes the interactive map `outputs/maps/marsh_wave_attenuation_map.html` (lonboard).
- `src/map_flood_exposure.py` makes the animated map `outputs/maps/flood_exposure_animation.html` (Plotly) and `outputs/tables/people_flooding_by_protection.csv`.

Earlier exploratory scripts (not part of the main pipeline): `src/inspect_data.py`, `src/map_tidal_marsh.py`, `src/plot_marsh_area_by_class.py`, `src/plot_shoreline_by_marsh_proximity.py`, `src/plot_wave_height_by_connectivity.py`, and `src/analyze_community_vulnerability.py` (reads `data/processed/cleaned_community_vulnerability.parquet`).
