# Traveler land cover

## Attribution and reuse

The derived land-cover data in `world.gz` and `tRR_CC.gz` are distributed under [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/). Retain credit, link the license, indicate changes and apply the same license to adapted land-cover data. This notice covers these data files independently of the app code and other map layers.

- Rolf Simoes (OpenGeoHub), 2023. [MODIS MCD12Q1 Land Cover and Land Use Time Series Global Mosaics 2001-2022 (500 m)](https://doi.org/10.5281/zenodo.8338928), CC BY-SA 4.0. We used the 2021 `t1` mosaic derived from NASA's [MCD12Q1.061, LC_Type1](https://doi.org/10.5067/MODIS/MCD12Q1.061). The last available annual t1 file in this record is 2021.
- Made with [Natural Earth](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/), 1:10 million land polygons, [public domain](https://www.naturalearthdata.com/about/terms-of-use/).

Traveler groups the original IGBP classes, aligns and reduces the raster, fills unmapped ocean cells using Natural Earth, adds a polar approximation, and splits the result into compressed grids. The source mosaic omits Antarctica. South of 62°S, all Natural Earth land is shown as ice and all other cells as water. This proxy misses exposed rock and seasonal sea ice. The classification is a static annual snapshot. It cannot identify individual trees, small parks, narrow coastal features or current weather. Seasonal colors are an app rendering choice.

## Rebuild and check

Run in a dedicated directory with Python 3.12, about 4 GB of free RAM and internet access for the initial download.

```sh
python -m pip install numpy==2.3.5 rasterio==1.5.2 pyshp==3.1.12
python build_landcover.py
python verify_landcover.py
```

The generator caches the two sources in `raw/` and checks their SHA-256 hashes before processing. It writes only the land-cover grids under `out/`. The verifier inflates each grid, checks dimensions and class ranges, and tests eight representative locations. Different zlib versions may produce different compressed bytes.

## Grid layout

Each gzip stream holds headerless unsigned bytes, row-major from the northwest corner, longitude increasing eastward and latitude decreasing southward. The full extent is 180°W to 180°E and 90°N to 90°S in WGS84. Each cell represents an area.

- `tRR_CC.gz` spans 10° × 10° at 120 cells per degree (about 0.93 km north to south). Each tile is 1,200 × 1,200 pixels. Rows run from 00 to 17 and columns from 00 to 35. For example, `t05_30.gz` covers 40°N to 30°N and 120°E to 130°E.
- `world.gz` is 3,600 × 1,800 pixels at 10 cells per degree (about 11.1 km north to south).

The 86,400-column input has 240 cells per degree according to its GeoTIFF transform. The first row is aligned to the closest global source-grid boundary. The detail layer takes the mode over each 2 × 2 block after reclassification, with ties decided in row order. The coarse layer takes the mode of each 12 × 12 detail block, with ties going to the lower code.

| Byte | Display class | Source LC_Type1 |
| --- | --- | --- |
| 0 | Unknown | Unclassified on land |
| 1 | Water | 17 or unmapped ocean |
| 2 | Evergreen needleleaf forest | 1 |
| 3 | Evergreen broadleaf forest | 2 |
| 4 | Deciduous forest | 3, 4 |
| 5 | Mixed forest | 5 |
| 6 | Shrubland | 6, 7 |
| 7 | Grassland and savanna | 8, 9, 10 |
| 8 | Cropland and crop mosaics | 12, 14 |
| 9 | Built-up land | 13 |
| 10 | Bare or sparsely vegetated ground | 16 |
| 11 | Snow and ice | 15 or polar land proxy |
| 12 | Permanent wetland | 11 |
