"""STAC engine for the Cloud-Native STAC Analytics QGIS plugin.

Defines data profiles (Sentinel-2, Landsat, NAIP) served by the
Microsoft Planetary Computer STAC catalogue and a map tool that,
on click, searches for the latest scene covering the clicked point
and streams its Cloud-Optimized GeoTIFF assets into QGIS via
GDAL's /vsicurl/ virtual file system (HTTP range requests only).
"""

from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsProject,
    QgsRasterLayer,
)
from qgis.gui import QgsMapToolEmitPoint

STAC_API_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"

# Profile name -> STAC collection + assets (bands) to load.
STAC_PROFILES = {
    "Sentinel-2 L2A (10 m)": {
        "collection": "sentinel-2-l2a",
        "assets": ["B04", "B03", "B02", "B08"],  # R, G, B, NIR
        "query": {"eo:cloud_cover": {"lt": 30}},
    },
    "Landsat C2 L2 (30 m)": {
        "collection": "landsat-c2-l2",
        "assets": ["red", "green", "blue", "nir08"],
        "query": {"eo:cloud_cover": {"lt": 30}},
    },
    "NAIP (1 m, USA)": {
        "collection": "naip",
        "assets": ["image"],
        "query": None,
    },
}


class UnifiedStacClickTool(QgsMapToolEmitPoint):
    """Map tool: click a point, load the latest STAC scene for it."""

    def __init__(self, canvas, profile_name):
        super().__init__(canvas)
        self.canvas = canvas
        self.profile_name = profile_name

    def set_profile(self, profile_name):
        self.profile_name = profile_name

    def canvasReleaseEvent(self, event):
        point = self.toMapCoordinates(event.pos())
        lon, lat = self._to_wgs84(point)
        profile = STAC_PROFILES.get(self.profile_name)
        if profile is None:
            self._warn(f"Unknown profile: {self.profile_name}")
            return
        try:
            item = self._search_latest(profile, lon, lat)
        except Exception as exc:  # network / catalogue errors
            self._warn(f"STAC search failed: {exc}")
            return
        if item is None:
            self._warn("No scene found for the clicked location.")
            return
        self._load_assets(item, profile)

    # -- internals -----------------------------------------------------

    def _to_wgs84(self, point):
        src = self.canvas.mapSettings().destinationCrs()
        dst = QgsCoordinateReferenceSystem("EPSG:4326")
        transform = QgsCoordinateTransform(src, dst, QgsProject.instance())
        wgs_point = transform.transform(point)
        return wgs_point.x(), wgs_point.y()

    def _search_latest(self, profile, lon, lat):
        import planetary_computer
        from pystac_client import Client

        catalog = Client.open(STAC_API_URL)
        # Small bbox around the click (~5 km) to intersect scenes.
        delta = 0.05
        bbox = [lon - delta, lat - delta, lon + delta, lat + delta]
        search = catalog.search(
            collections=[profile["collection"]],
            bbox=bbox,
            query=profile.get("query"),
            sortby=[{"field": "properties.datetime", "direction": "desc"}],
            max_items=1,
        )
        items = list(search.items())
        if not items:
            return None
        return planetary_computer.sign(items[0])

    def _load_assets(self, item, profile):
        date = item.datetime.date().isoformat() if item.datetime else "unknown-date"
        loaded = 0
        for asset_key in profile["assets"]:
            asset = item.assets.get(asset_key)
            if asset is None:
                continue
            uri = f"/vsicurl/{asset.href}"
            name = f"{self.profile_name} {date} {asset_key}"
            layer = QgsRasterLayer(uri, name, "gdal")
            if layer.isValid():
                QgsProject.instance().addMapLayer(layer)
                loaded += 1
        if loaded:
            self._info(f"Loaded {loaded} band(s) from {item.id} ({date}).")
        else:
            self._warn("Scene found, but no raster assets could be loaded.")

    def _info(self, message):
        self.canvas.window().messageBar().pushMessage(
            "Cloud-Native STAC", message, level=Qgis.Info, duration=5)

    def _warn(self, message):
        self.canvas.window().messageBar().pushMessage(
            "Cloud-Native STAC", message, level=Qgis.Warning, duration=8)
