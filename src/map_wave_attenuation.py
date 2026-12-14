# Interactive map of how much wave reduction each shoreline community gets
# from the marshes in front of it. Communities with no modeled marsh within 1 km get 0.
# Priority communities (see priority_index.py) get a red outline.
# Run wave_attenuation.py, shoreline_communities.py and priority_index.py first.

from pathlib import Path

import geopandas as gpd
import numpy as np
from lonboard import Map, PolygonLayer
from lonboard.basemap import MaplibreBasemap, CartoStyle
from lonboard.colormap import apply_continuous_cmap
from palettable.colorbrewer.sequential import Blues_9

root = Path(__file__).resolve().parents[1]
marsh = gpd.read_parquet(root / "data/processed/wave_attenuation.parquet")
blocks = gpd.read_parquet(root / "data/processed/priority_index.parquet")
shore = gpd.read_parquet(root / "data/processed/cleaned_shore_inventory_bhm2020_update.parquet")

# only draw the part of each block group within 1 km of the shoreline, so big rural
# block groups don't spread across the map. this only changes the drawing, not the numbers
zone = shore.buffer(1000).union_all()
blocks = blocks.clip(zone)

# simplify to keep the html small, then lon/lat for lonboard
marsh["geometry"] = marsh.simplify(10)
marsh = marsh.to_crs(4326)
blocks["geometry"] = blocks.simplify(25)
blocks = blocks.to_crs(4326)
print("marsh units:", len(marsh))
print("shoreline block groups:", len(blocks))

# community colors: darker blue = more wave reduction, gray = no modeled marsh in front
block_colors = apply_continuous_cmap(blocks["attenuation_pct"] / 100, Blues_9)
block_colors[blocks["attenuation_pct"] == 0] = [220, 220, 220]

# red outline on priority communities: flood exposed, socially vulnerable and little marsh protection
outline = np.array([[200, 30, 30] if score == 3 else [255, 255, 255] for score in blocks["priority_score"]], dtype="uint8")

# click a community or marsh to see data. short names so they fit in the side panel,
# and text instead of numbers so they don't print like 3.0799999237
blocks = gpd.GeoDataFrame({"Area": blocks["NAME"].str.replace(", California", ""), "Bay": blocks["subembayment"], "Marsh": blocks["marsh_group"], "Reduced": blocks["attenuation_pct"].round().astype(int).astype(str) + "%",
                           "Social": blocks["socVulnRank"], "Priority": blocks["priority_score"].astype(str) + " of 3", "People": blocks["estimate_totPop"].astype(int).astype(str)}, geometry=blocks["geometry"]).reset_index(drop=True)
marsh = gpd.GeoDataFrame({"Location": marsh["OLU_Name"], "Bay": marsh["Subembayment_Name"], "Wave in": marsh["wave_offshore_ft"].round(2).astype(str) + " ft",
                          "Wave out": marsh["wave_back_of_marsh_ft"].round(2).astype(str) + " ft", "Reduced": marsh["attenuation_pct"].round().astype(int).astype(str) + "%"}, geometry=marsh["geometry"]).reset_index(drop=True)

block_layer = PolygonLayer.from_geopandas(blocks, get_fill_color=block_colors, get_line_color=outline, line_width_min_pixels=1.5, opacity=0.8)
marsh_layer = PolygonLayer.from_geopandas(marsh, get_fill_color=[35, 139, 69], get_line_color=[0, 68, 27], line_width_min_pixels=1)

m = Map([block_layer, marsh_layer], basemap=MaplibreBasemap(style=CartoStyle.Positron), view_state={"longitude": -122.25, "latitude": 37.8, "zoom": 9})

maps = root / "outputs/maps"
maps.mkdir(parents=True, exist_ok=True)
output_path = maps / "marsh_wave_attenuation_map.html"
m.to_html(output_path)

# color key
items = [("No modeled marsh within 1 km", [220, 220, 220]), ("Small wave reduction", Blues_9.colors[1]), ("Medium", Blues_9.colors[4]), ("Large", Blues_9.colors[8]), ("Marsh with wave data", [35, 139, 69]), ("Priority community (outline)", [200, 30, 30])]
dots = ""
for label, c in items:
    dots += f'<span style="margin-right:14px"><span style="display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:4px;background:rgb({c[0]},{c[1]},{c[2]})"></span>{label}</span>'

# lonboard legend
html = output_path.read_text()
html = html.replace("<body>", f'<body><div style="font-size:13px;margin:4px 0">{dots}</div>')
output_path.write_text(html)
print("saved map")
