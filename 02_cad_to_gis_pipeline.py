import ezdxf
import geopandas as gpd
from shapely.geometry import Polygon
from shapely.validation import make_valid
import folium

doc = ezdxf.readfile("mbombela_township_layout.dxf")
msp = doc.modelspace()
records = []
fixed = 0

for idx, ent in enumerate(msp.query("LWPOLYLINE"), 1):
    pts = [(p[0], p[1]) for p in ent.get_points("xy")]
    if len(pts) < 3:
        continue
    poly = Polygon(pts)
    status = "Valid"
    if not poly.is_valid:
        poly = make_valid(poly)
        status = "Repaired (Self-Intersection Fixed)"
        fixed += 1
    records.append({
        "stand_no": "Stand " + str(100 + idx),
        "land_use_zone": ent.dxf.layer,
        "topology_status": status,
        "geometry": poly,
    })

gdf = gpd.GeoDataFrame(records, crs="EPSG:2054")
gdf["area_sqm"] = gdf.geometry.area.round(2)
gdf["area_ha"] = (gdf["area_sqm"] / 10000).round(4)

tot_n = len(gdf)
tot_a = round(float(gdf["area_sqm"].sum()), 1)
print("Parcels:", tot_n, "| Fixed:", fixed)

s = gdf.groupby("land_use_zone")["area_sqm"].sum()
print(s)

web = gdf.to_crs(epsg=4326)
web.to_file("mbombela_validated_layout.geojson")
gdf.drop(columns="geometry").to_csv(
    "township_area_audit.csv", index=False
)

b = web.total_bounds
lat = (b[1] + b[3]) / 2
lon = (b[0] + b[2]) / 2

m = folium.Map([lat, lon], zoom_start=18)

colors = {
    "RESIDENTIAL_1": "#f1c40f",
    "PUBLIC_OPEN_SPACE": "#2ecc71",
    "BUSINESS_1": "#e74c3c",
    "ROAD_RESERVE": "#7f8c8d",
}

def style_fn(f):
    z = f["properties"]["land_use_zone"]
    return {
        "fillColor": colors.get(z, "#3498db"),
        "color": "#111111",
        "weight": 2,
        "fillOpacity": 0.65,
    }

folium.GeoJson(
    web,
    name="Township Layout",
    style_function=style_fn,
    tooltip=folium.GeoJsonTooltip(
        fields=["stand_no", "land_use_zone",
                "area_sqm", "topology_status"]
    ),
).add_to(m)

box = (
    "<div style='position:fixed;bottom:20px;"
    "left:20px;z-index:9999;background:#fff;"
    "padding:12px;border:2px solid #333;"
    "font-family:Arial;font-size:12px;'>"
    "<b>CAD (.dxf) to GIS Validator</b><br>"
    "Parcels: " + str(tot_n) +
    " | Fixed: " + str(fixed) + "<br>"
    "Total Area: " + str(tot_a) + " m2<br>"
    "CRS: Lo31 (EPSG:2054)<br>"
    "<i>By Bandile Khoza</i></div>"
)
m.get_root().html.add_child(folium.Element(box))
m.save("cad_to_gis_map.html")
print("SUCCESS: cad_to_gis_map.html created!")
