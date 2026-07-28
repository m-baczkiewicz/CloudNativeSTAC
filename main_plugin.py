import os
from qgis.PyQt.QtWidgets import QAction, QInputDialog
from qgis.PyQt.QtGui import QIcon
from qgis.core import Qgis
from .stac_engine import UnifiedStacClickTool, STAC_PROFILES

class CloudNativeSTAC:
    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.action = None
        self.active_tool = None

    def initGui(self):
        # Wczytanie ikonki (upewnij się, że masz plik icon.png w folderze wtyczki)
        icon_path = os.path.join(self.plugin_dir, 'icon.png')
        self.action = QAction(QIcon(icon_path), "Cloud-Native STAC Analytics", self.iface.mainWindow())
        self.action.setCheckable(True)
        self.action.triggered.connect(self.run_stac)

        # Dodanie do paska QGIS i menu "Wtyczki"
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Cloud-Native STAC", self.action)

    def unload(self):
        # Usuwanie kursora mapy, jeśli był aktywny
        if self.active_tool and self.iface.mapCanvas().mapTool() == self.active_tool:
            self.iface.mapCanvas().unsetMapTool(self.active_tool)

        # Usuwanie przycisków z interfejsu QGIS
        if self.action:
            self.iface.removePluginMenu("&Cloud-Native STAC", self.action)
            self.iface.removeToolBarIcon(self.action)

    def run_stac(self):
        if self.action.isChecked():
            # Interfejs wyboru profilu satelitarnego z pliku silnika
            options = list(STAC_PROFILES.keys())
            choice, ok = QInputDialog.getItem(
                self.iface.mainWindow(), 
                "Cloud-Native STAC", 
                "Wybierz produkt satelitarny:", 
                options, 0, False
            )
            
            if ok and choice:
                self.active_tool = UnifiedStacClickTool(self.iface.mapCanvas(), choice, STAC_PROFILES[choice])
                self.iface.mapCanvas().setMapTool(self.active_tool)
                self.iface.messageBar().pushMessage(
                    "Cloud-Native STAC", 
                    f"Tryb: {choice}. Kliknij pole na mapie (Bounding Box Culling włączony).", 
                    level=Qgis.Info, 
                    duration=5
                )
            else:
                self.action.setChecked(False)
        else:
            # Odpięcie narzędzia, gdy użytkownik odkliknie ikonę
            if self.active_tool:
                self.iface.mapCanvas().unsetMapTool(self.active_tool)