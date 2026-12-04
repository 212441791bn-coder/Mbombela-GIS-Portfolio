import ezdxf

# Create a new AutoCAD R2010 DXF drawing
doc = ezdxf.new("R2010")
msp = doc.modelspace()

# Create standard South African Town Planning CAD layers
layers = {
    "RESIDENTIAL_1": 2,    # Yellow
    "PUBLIC_OPEN_SPACE": 3, # Green
    "BUSINESS_1": 1,        # Red
    "ROAD_RESERVE": 8,      # Grey
}
for name, color in layers.items():
    doc.layers.add(name, color=color)

# Base coordinates in Hartebeesthoek94 / Lo31 (EPSG:2054) near Mbombela
base_x = -2900.0
base_y = -2818500.0

# 1. Valid Residential Erven (20m x 30m = 600 sqm each)
erven = [
    ("ERF_101", "RESIDENTIAL_1", [(0, 0), (20, 0), (20, 30), (0, 30)]),
    ("ERF_102", "RESIDENTIAL_1", [(20, 0), (40, 0), (40, 30), (20, 30)]),
    ("ERF_103", "RESIDENTIAL_1", [(40, 0), (60, 0), (60, 30), (40, 30)]),
    # 2. Intentional CAD error: Self-intersecting "bowtie" polygon on ERF_104
    ("ERF_104_ERR", "RESIDENTIAL_1", [(60, 0), (80, 30), (80, 0), (60, 30)]),
    # 3. Public Open Space / Park (40m x 25m = 1,000 sqm)
    ("ERF_105_PARK", "PUBLIC_OPEN_SPACE", [(0, 42), (40, 42), (40, 67), (0, 67)]),
    # 4. Commercial / Business Stand (40m x 25m = 1,000 sqm)
    ("ERF_106_BIZ", "BUSINESS_1", [(40, 42), (80, 42), (80, 67), (40, 67)]),
    # 5. Internal 12m Road Reserve
    ("ROAD_1", "ROAD_RESERVE", [(0, 30), (80, 30), (80, 42), (0, 42)]),
]

for erf_id, layer, pts in erven:
    # Shift local offsets to real South African Lo31 coordinates
    real_pts = [(base_x + x, base_y + y) for x, y in pts]
    msp.add_lwpolyline(real_pts, close=True, dxfattribs={"layer": layer})
    
    # Add CAD text label at center of stand
    cx = sum(p[0] for p in real_pts) / len(real_pts)
    cy = sum(p[1] for p in real_pts) / len(real_pts)
    msp.add_text(erf_id, dxfattribs={"layer": layer, "height": 2.0}).set_placement((cx - 5, cy))

doc.saveas("mbombela_township_layout.dxf")
print("SUCCESS: mbombela_township_layout.dxf created with 7 stands (including 1 topology error).")
