# Animated map: as the water rises from 12 to 108 inches, which shoreline communities flood
# with a modeled marsh within 1 km and which flood without one (BCDC flood exposure, 2010 homes).
# Run shoreline_communities.py first.

from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.express as px

root = Path(__file__).resolve().parents[1]
blocks = gpd.read_parquet(root / "data/processed/shoreline_communities.parquet")
shore = gpd.read_parquet(root / "data/processed/cleaned_shore_inventory_bhm2020_update.parquet")

# shapes for drawing only, the numbers below still use every community.
# same as map 1: only draw the part within 1 km of the shoreline, simplify, then lon/lat
shapes = blocks[["GEOID", "geometry"]].clip(shore.buffer(1000).union_all())
shapes["geometry"] = shapes.simplify(200)  # the shapes get repeated in every frame, so keep them light
shapes = shapes.to_crs(4326)
shapes["geometry"] = shapes.set_precision(0.001)  # round coordinates to about 100 m, also to keep the file small
shapes = shapes[~shapes.is_empty]  # rounding shrinks a few tiny block groups to nothing, and empty shapes break the map
shapes["geometry"] = shapes.orient_polygons(exterior_cw=True)  # plotly needs the outer edge of each shape drawn clockwise

# for each water level, sort every community into one of three groups:
# not flooding yet (under 10% of homes exposed, same cutoff as the priority index),
# flooding with a modeled marsh within 1 km, or flooding with no modeled marsh within 1 km
levels = ["12", "24", "36", "48", "52", "66", "77", "84", "96", "108"]
protected = blocks["marsh_group"] == "Marsh with wave data"
tables = []
for level in levels:
    homes = blocks["SUM_res_units_2010_exp_" + level] / blocks["SUM_total_residential_units_201"] * 100
    flooding = homes >= 10
    status = pd.Series("Not flooding yet", index=blocks.index)
    status[flooding & protected] = "Flooding, modeled marsh within 1 km"
    status[flooding & ~protected] = "Flooding, no modeled marsh within 1 km"
    table = pd.DataFrame({"GEOID": blocks["GEOID"], "water_level": level + " inches", "status": status, "homes_exposed_pct": homes.clip(upper=100).round(1),
                          "people": blocks["estimate_totPop"], "bay": blocks["subembayment"], "vulnerability": blocks["socVulnRank"]})
    tables.append(table)
long = pd.concat(tables)

# people living in each group at each water level
people = long.groupby(["water_level", "status"], sort=False)["people"].sum().unstack(sort=False)
print(people)
people.to_csv(root / "outputs/tables/people_flooding_by_protection.csv")

colors = {"Not flooding yet": "#dddddd", "Flooding, modeled marsh within 1 km": "#2171b5", "Flooding, no modeled marsh within 1 km": "#c8102e"}
fig = px.choropleth(long, geojson=shapes.set_index("GEOID").geometry.__geo_interface__, locations="GEOID", color="status", color_discrete_map=colors,
                    category_orders={"status": list(colors)}, animation_frame="water_level", hover_data=["bay", "vulnerability", "homes_exposed_pct", "people"],
                    labels={"status": "", "water_level": "Water level", "bay": "Bay", "vulnerability": "Social vulnerability", "homes_exposed_pct": "Homes exposed (%)", "people": "People"}, height=700,
                    title="As the water rises, which communities flood with a modeled marsh within 1 km and which flood without one<br><sup>Shoreline communities, BCDC total water levels. Flooding = 10% or more of homes exposed. Press play.</sup>")
fig.update_geos(fitbounds="locations", visible=False)  # zoom to the Bay and hide the world map
fig.update_traces(marker_line_width=0)

output_path = root / "outputs/maps/flood_exposure_animation.html"
fig.write_html(output_path, include_plotlyjs="cdn")  # load plotly from the web to keep the file small
html = output_path.read_text()
html = html.replace("<style>html, body {height: 100%;}</style>", "<style>html, body {height: 100%; margin: 0; overflow: hidden;}</style>")  # no scrollbars on the website
output_path.write_text(html)
print("saved map")
