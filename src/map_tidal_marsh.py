# Map of every tidal marsh around the Bay and the mapped shoreline.
# Run clean_data.py first.

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

root = Path(__file__).resolve().parents[1]
marsh = gpd.read_parquet(root / "data/processed/cleaned_bhm2020.parquet", columns=["geometry"])
shore = gpd.read_parquet(root / "data/processed/cleaned_shore_inventory_bhm2020_update.parquet", columns=["geometry"])
print("marsh polygons:", len(marsh))
print("tidal marsh area (sq km):", round(marsh.area.sum() / 1_000_000, 1))


marsh["geometry"] = marsh.simplify(20)
shore["geometry"] = shore.simplify(20)

fig, ax = plt.subplots(figsize=(8, 10))
shore.plot(ax=ax, color="#636363", linewidth=0.4)
marsh.plot(ax=ax, color="#238b45", edgecolor="#238b45", linewidth=0.3)
ax.set_title("Tidal marshes around San Francisco Bay, 2020")
ax.legend(handles=[Patch(color="#238b45", label="Tidal marsh"), Line2D([0], [0], color="#636363", label="Mapped shoreline")], frameon=False, loc="lower left")

# 10 km scale bar
ax.plot([540000, 550000], [4152000, 4152000], color="black", linewidth=2)
ax.text(545000, 4153000, "10 km", ha="center")

# place names, positions are in meters like the map
places = {"San Pablo Bay": (553000, 4214000), "Suisun Bay": (588000, 4237000), "Central Bay": (552000, 4190000), "South Bay": (567000, 4164000), "San Francisco": (546000, 4178000), "Oakland": (574000, 4185000), "San Jose": (598000, 4134000)}
for name, (x, y) in places.items():
    ax.text(x, y, name, ha="center")
ax.set_axis_off()

fig.savefig(root / "outputs/figures/tidal_marsh_shoreline_map.png", dpi=200, bbox_inches="tight")
print("saved map")
