import osmnx as ox
import geopandas as gpd
import folium

# Configure OSMnx timeout & caching so it never hangs
ox.settings.timeout = 30
ox.settings.use_cache = True

print("1. Downloading City of Mbombela administrative boundary...")
boundary = ox.geocode_to_gdf("Mbombela, Mpumalanga, South Africa")
print("   Boundary downloaded!")

print("2. Downloading real healthcare facilities (fast bounding-box query)...")
# Bounding box covering Greater Mbombela (west, south, east, north)
bbox = (30.80, -25.65, 31.35, -25.25)
health_tags = {"amenity": ["clinic", "hospital", "doctors"]}
health_raw = ox.features_from_bbox(bbox=bbox, tags=health_tags)

# Clip to exact Mbombela boundary & convert building polygons to center points
health_clipped = gpd.clip(health_raw, boundary)
health_lo31 = health_clipped.to_crs(epsg=2054)
health_lo31["geometry"] = health_lo31.geometry.centroid

if "name" not in health_lo31.columns:
    health_lo31["name"] = "Unnamed Healthcare Facility"
health_lo31["name"] = health_lo31["name"].fillna("Unnamed Healthcare Facility")
health_lo31 = health_lo31[["name", "amenity", "geometry"]].copy()

print(f"   Found {len(health_lo31)} healthcare facilities inside Mbombela!")

print("3. Calculating 2.5km Town Planning service accessibility buffers (EPSG:2054)...")
buffers_lo31 = health_lo31.copy()
buffers_lo31["geometry"] = buffers_lo31.geometry.buffer(2500)
covered_zone_lo31 = buffers_lo31.dissolve()

boundary_lo31 = boundary.to_crs(epsg=2054)
total_area_ha = boundary_lo31.geometry.area.sum() / 10000
covered_area_ha = gpd.clip(covered_zone_lo31, boundary_lo31).geometry.area.sum() / 10000
coverage_pct = round((covered_area_ha / total_area_ha) * 100, 2)

print(f"   Total Area: {total_area_ha:,.0f} ha | 2.5km Coverage: {covered_area_ha:,.0f} ha ({coverage_pct}%)")

print("4. Reprojecting to WGS84 (EPSG:4326) and building index.html...")
boundary_web = boundary_lo31.to_crs(epsg=4326)
covered_web = gpd.clip(covered_zone_lo31, boundary_lo31).to_crs(epsg=4326)
health_web = health_lo31.to_crs(epsg=4326)

m = folium.Map(location=[-25.4753, 30.9703], zoom_start=11, tiles="OpenStreetMap")

folium.TileLayer(
    tiles="https://arcgisonline.com{z}/{y}/{x}",
    attr="Esri World Imagery",
    name="Satellite Imagery",
    overlay=False,
    control=True,
).add_to(m)

folium.GeoJson(
    boundary_web[["display_name", "geometry"]],
    name="Mbombela Municipal Boundary",
    style_function=lambda x: {
        "fillColor": "#ff7800",
        "color": "#222222",
        "weight": 2,
        "fillOpacity": 0.08,
    },
).add_to(m)

folium.GeoJson(
    covered_web[["geometry"]],
    name="2.5km Healthcare Coverage Zone",
    style_function=lambda x: {
        "fillColor": "#2b83ba",
        "color": "#1d5b82",
        "weight": 1,
        "fillOpacity": 0.35,
    },
).add_to(m)

health_group = folium.FeatureGroup(name="Clinics & Hospitals")
for _, row in health_web.iterrows():
    folium.CircleMarker(
        location=[row.geometry.y, row.geometry.x],
        radius=5,
        color="#d7191c",
        fill=True,
        fill_color="#d7191c",
        fill_opacity=0.9,
        tooltip=f"{row['name']} ({row['amenity']})",
        popup=f"<b>{row['name']}</b><br>Type: {str(row['amenity']).title()}<br>Buffer: 2.5 km",
    ).add_to(health_group)
health_group.add_to(m)

title_html = f"""
<div style="position: fixed; bottom: 20px; left: 20px; z-index: 9999; background-color: white;
            padding: 12px 16px; border: 2px solid #333; border-radius: 6px; font-family: Arial, sans-serif;
            box-shadow: 0 2px 6px rgba(0,0,0,0.3); max-width: 320px;">
    <h4 style="margin: 0 0 6px 0; font-size: 14px;">City of Mbombela: Healthcare Accessibility Audit</h4>
    <p style="margin: 0; font-size: 12px; line-height: 1.4;">
        <b>Facilities Mapped:</b> {len(health_lo31)}<br>
        <b>2.5km Service Coverage:</b> {coverage_pct}% of municipal area<br>
        <b>CRS:</b> Hartebeesthoek94 / Lo31 (EPSG:2054)<br>
        <i>By Bandile Khoza | BICT & NDip Town Planning</i>
    </p>
</div>
"""
m.get_root().html.add_child(folium.Element(title_html))

folium.LayerControl(collapsed=False).add_to(m)
m.save("index.html")
print("SUCCESS: index.html created! Refresh http://localhost:8000/index.html")
