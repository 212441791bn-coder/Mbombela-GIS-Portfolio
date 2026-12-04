import geopandas as gpd
from shapely.geometry import Point
import folium

# 1. Create sample Mbombela planning points in WGS84 (EPSG:4326)
data = {
    "name": ["Mbombela Civic Centre", "Riverside Precinct", "Nelspruit Nature Reserve"],
    "category": ["Municipal Admin", "Commercial Node", "Environmental Buffer"],
    "geometry": [
        Point(30.9703, -25.4753),
        Point(30.9685, -25.4395),
        Point(30.9610, -25.4920),
    ],
}
gdf = gpd.GeoDataFrame(data, crs="EPSG:4326")

# 2. Reproject to Hartebeesthoek94 / Lo31 (EPSG:2054) for accurate 1,000m buffer
gdf_lo31 = gdf.to_crs(epsg=2054)
gdf_lo31["buffer_1km"] = gdf_lo31.geometry.buffer(1000)

# 3. Convert buffers back to WGS84 for interactive web mapping
buffers_web = gdf_lo31.set_geometry("buffer_1km").to_crs(epsg=4326)

# 4. Build map with OpenStreetMap (works cleanly over http://localhost:8000)
m = folium.Map(location=[-25.4680, 30.9680], zoom_start=12, tiles="OpenStreetMap")

folium.GeoJson(
    buffers_web[["name", "category", "buffer_1km"]],
    name="1km Planning Buffers",
    tooltip=folium.GeoJsonTooltip(fields=["name", "category"]),
).add_to(m)

m.save("mbombela_test_map.html")
print("SUCCESS: mbombela_test_map.html created!")
