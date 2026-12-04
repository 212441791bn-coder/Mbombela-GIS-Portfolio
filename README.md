# City of Mbombela: Spatial Healthcare Accessibility Audit
**Live Interactive Map:** https://github.io

## Overview
An automated geospatial analysis pipeline built in Python (`GeoPandas`, `OSMnx`, `Folium`) evaluating 2.5km healthcare service accessibility across the City of Mbombela Local Municipality, Mpumalanga.

## Technical Stack & Methodology
- **Data Extraction:** Automated spatial querying of municipal boundaries and healthcare facilities (`OSMnx`).
- **Coordinate Reference System:** Reprojected geometries to **Hartebeesthoek94 / Lo31 (`EPSG:2054`)** for accurate South African metric buffering and hectare area calculations.
- **Spatial Overlay:** Dissolved 2,500m service buffers and clipped against the municipal boundary to quantify spatial service coverage.
- **Web Cartography:** Built an interactive Leaflet/Folium web map with street/satellite toggles and facility metadata.
