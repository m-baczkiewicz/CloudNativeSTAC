# ☁️ Cloud-Native STAC Analytics Tool dla QGIS

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![QGIS](https://img.shields.io/badge/PyQGIS-589632?style=for-the-badge&logo=qgis&logoColor=white)
![AWS](https://img.shields.io/badge/AWS_Element84-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)
![Microsoft](https://img.shields.io/badge/Planetary_Computer-0078D4?style=for-the-badge&logo=microsoft&logoColor=white)
![GDAL](https://img.shields.io/badge/GDAL_VFS-275591?style=for-the-badge)

## 📖 Opis Projektu
Narzędzie stworzone w środowisku PyQGIS służące do błyskawicznej, interaktywnej analizy wskaźników wegetacyjnych (NDVI) oraz wizualizacji danych satelitarnych w czasie rzeczywistym. Algorytm w pełni opiera się na architekturze chmurowej, **całkowicie eliminując konieczność pobierania i przechowywania scen satelitarnych na dysku lokalnym** (architektura *diskless*).

## ✨ Funkcjonalności
* 🎯 **Dynamiczna Ekstrakcja Danych:** Pobieranie wyłącznie pikseli widocznych w aktualnym oknie mapy (*Bounding Box Culling*).
* 🌍 **Multi-Provider STAC:** Pełna obsługa katalogów SpatioTemporal Asset Catalog z automatycznym uwierzytelnianiem:
  * **AWS Element84 (Sentinel-2 L2A)** - otwarta autoryzacja.
  * **Microsoft Planetary Computer (Landsat 8/9 C2L2)** - dynamiczne generowanie tokenów SAS (*Shared Access Signature*) w locie.
* ⚡ **Obliczenia In-Memory:** Alokacja wyników kalkulatora rastrów bezpośrednio do pamięci operacyjnej RAM przy użyciu wirtualnego systemu plików GDAL (`/vsimem/`).
* 🌾 **Agronomiczny Rendering:** Automatyczne nakładanie dedykowanej palety pseudocolor dopasowanej do monitorowania wigoru upraw w rolnictwie precyzyjnym.
* 🙋‍♂️ **Selekcja Scen (User-in-the-loop):** Mechanizm wstrzymujący odpytywanie, pozwalający użytkownikowi na ręczny wybór najkorzystniejszego zdjęcia na podstawie dokładnych danych o zachmurzeniu i dacie akwizycji z chmurowych metadanych.

## 🛠 Wykorzystane Technologie
* **Język / API:** Python 3, PyQGIS (QGIS 3.x API), PyQt5.
* **Standardy Danych:** Cloud Optimized GeoTIFF (COG), GeoJSON.
* **Protokoły / Infrastruktura:** STAC API, HTTP Range Requests.
* **Silniki analityczne:** GDAL Virtual File Systems (`/vsicurl/`, `/vsimem/`), `QgsRasterCalculator`.

## ⚙️ Architektura Działania (Workflow)
1. **Trigger:** Kliknięcie użytkownika na płótnie mapy przechwytuje współrzędne geograficzne i transformuje je do `EPSG:4326`.
2. **STAC Discovery:** Wysłanie zapytania POST do chmury z określeniem geometrii przecięcia (Point), okna czasowego oraz limitu zachmurzenia.
3. **Autoryzacja (on-the-fly):** W przypadku wyboru zasobów MPC, algorytm uderza do API Microsoftu, podpisując linki do surowych plików COG unikalnym tokenem SAS.
4. **VSI Streaming:** QGIS mapuje zdalne pliki przy użyciu prefiksu `/vsicurl/`. Silnik czyta natywną rozdzielczość przestrzenną (np. 10m dla S2, 30m dla L8) bezpośrednio z metadanych pliku.
5. **Raster Algebra:** `QgsRasterCalculator` przetwarza równanie NDVI, ograniczając zapytania HTTP typu *Range Request* wyłącznie do zakresu przecięcia widoku okna (`canvas.extent()`) z danymi satelitarnymi.
6. **Wizualizacja:** Wynik ładowany jest z `/vsimem/` na szczyt drzewa warstw z natychmiastowo zaaplikowanym stylem `QgsColorRampShader`.

## 🚀 Instalacja (QGIS 3.x)
1. Pobierz repozytorium jako plik `.zip` lub sklonuj je lokalnie.
2. Skopiuj folder `CloudNativeSTAC` do katalogu wtyczek QGIS (zazwyczaj: `%AppData%\QGIS\QGIS3\profiles\default\python\plugins\`).
3. Zrestartuj QGIS.
4. Przejdź do `Wtyczki > Zarządzanie wtyczkami` i zaznacz **Cloud-Native STAC Analytics**.