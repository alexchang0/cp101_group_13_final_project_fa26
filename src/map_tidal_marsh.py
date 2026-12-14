# Map of every tidal marsh around the Bay, the mapped shoreline and the nine Bay Area counties.
# Run clean_data.py first.

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

root = Path(__file__).resolve().parents[1]
marsh = gpd.read_parquet(root / "data/processed/cleaned_bhm2020.parquet", columns=["geometry"])
shore = gpd.read_parquet(root / "data/processed/cleaned_shore_inventory_bhm2020_update.parquet", columns=["geometry"])
blocks = gpd.read_parquet(root / "data/processed/cleaned_community_vulnerability.parquet", columns=["GEOID", "geometry"])

# county borders: digits 3 to 5 of a block group's GEOID are its county code, so join block groups by county
names = {"001": "Alameda", "013": "Contra Costa", "041": "Marin", "055": "Napa", "075": "San Francisco", "081": "San Mateo", "085": "Santa Clara", "095": "Solano", "097": "Sonoma"}
blocks["county"] = blocks["GEOID"].str[2:5].map(names)
counties = blocks.dissolve(by="county")
print("counties:", len(counties))
print("marsh polygons:", len(marsh))
print("tidal marsh area (sq km):", round(marsh.area.sum() / 1_000_000, 1))


marsh["geometry"] = marsh.simplify(20)
shore["geometry"] = shore.simplify(20)

fig, ax = plt.subplots(figsize=(8, 10))
counties.plot(ax=ax, color="#f5f5f5", edgecolor="#bdbdbd", linewidth=0.8)
shore.plot(ax=ax, color="#636363", linewidth=0.4)
marsh.plot(ax=ax, color="#238b45", edgecolor="#238b45", linewidth=0.3)
ax.set_title("Tidal marshes around San Francisco Bay, 2020")
ax.legend(handles=[Patch(color="#238b45", label="Tidal marsh"), Line2D([0], [0], color="#636363", label="Mapped shoreline")], frameon=False, loc="lower left")

# 10 km scale bar
ax.plot([524000, 534000], [4152000, 4152000], color="black", linewidth=2)
ax.text(529000, 4153000, "10 km", ha="center")

# county names, positions are in meters like the map
places = {"Sonoma": (533000, 4240000), "Napa": (557000, 4243000), "Solano": (589000, 4241500), "Marin": (532000, 4212000), "Contra Costa": (583000, 4198000),
          "San Francisco": (533000, 4177000), "Alameda": (590000, 4175000), "San Mateo": (561000, 4138000), "Santa Clara": (600000, 4133000)}
for name, (x, y) in places.items():
    ax.text(x, y, name, ha="center", fontsize=11)

# zoom to the Bay
ax.set_xlim(520000, 613000)
ax.set_ylim(4128000, 4250000)
ax.set_axis_off()

fig.savefig(root / "outputs/figures/tidal_marsh_shoreline_map.png", dpi=200, bbox_inches="tight")
print("saved map")
