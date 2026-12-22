# ☁️ Cloud-Native STAC Analytics Tool for QGIS

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![QGIS](https://img.shields.io/badge/PyQGIS-589632?style=for-the-badge&logo=qgis&logoColor=white)
![STAC](https://img.shields.io/badge/STAC-Planetary_Computer-0078D4?style=for-the-badge&logo=microsoft&logoColor=white)
![GDAL](https://img.shields.io/badge/GDAL_VFS-275591?style=for-the-badge)

A QGIS plugin for fast, interactive analysis of vegetation indices (NDVI) and visualisation of satellite imagery **without downloading whole scenes**. Click anywhere on the map and the plugin streams only the needed pixels of Cloud-Optimized GeoTIFFs (COGs) straight from cloud STAC catalogues.

## ✨ Features

- **Click-to-load imagery** — pick a data profile in the toolbar, click the map, get the latest scene for that location
- **Cloud-native streaming** — COGs are read over HTTP range requests via GDAL's virtual file system (`/vsicurl/`), so only the required window is transferred
- **Multiple sensors** — Sentinel-2, Landsat and NAIP profiles served from the Microsoft Planetary Computer STAC catalogue
- **NDVI-ready bands** — red/NIR band pairs loaded for vegetation analysis in QGIS
- **No API keys** — uses public STAC endpoints with anonymous SAS signing via `planetary-computer`

## 🏗️ Architecture

```
QGIS toolbar (profile selector + map tool)
        │  main_plugin.py
        ▼
UnifiedStacClickTool  (stac_engine.py)
        │  click → WGS84 point → STAC search (pystac-client)
        ▼
Microsoft Planetary Computer STAC API
        │  latest matching item, signed asset URLs
        ▼
GDAL /vsicurl/ COG streaming → QGIS raster layers
```

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| GIS host | QGIS 3.x, PyQGIS |
| Catalogue | STAC API (Microsoft Planetary Computer) |
| Client libraries | `pystac-client`, `planetary-computer` |
| Raster access | GDAL virtual file system, Cloud-Optimized GeoTIFF |
| Data | Sentinel-2 L2A, Landsat Collection 2 L2, NAIP |

## 📁 Project Structure

```
CloudNativeSTAC/
├── __init__.py       # QGIS plugin entry point (classFactory)
├── main_plugin.py    # Toolbar, profile selector, plugin lifecycle
├── stac_engine.py    # STAC profiles + click map tool
├── metadata.txt      # QGIS plugin metadata
├── icon.png          # Plugin icon
└── requirements.txt  # Python dependencies
```

## 🚀 Installation

1. Clone this repository into your QGIS plugins folder:

   ```bash
   # Linux
   git clone https://github.com/m-baczkiewicz/CloudNativeSTAC.git \
     ~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/CloudNativeSTAC
   # Windows: %APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\CloudNativeSTAC
   ```

2. Install the Python dependencies into QGIS's Python environment (OSGeo4W shell on Windows):

   ```bash
   pip install -r requirements.txt
   ```

3. Restart QGIS and enable **Cloud-Native STAC Analytics** in *Plugins → Manage and Install Plugins → Installed*.

## 🛰️ Usage

1. Choose a data profile (e.g. Sentinel-2) from the toolbar dropdown.
2. Activate the **STAC Click Tool**.
3. Click any location on the map — the latest available scene's bands are streamed and added as raster layers.
4. Use the red/NIR bands with the QGIS Raster Calculator to compute NDVI: `(NIR - Red) / (NIR + Red)`.
