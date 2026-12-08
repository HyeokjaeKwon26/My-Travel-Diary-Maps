# My Travel Diary Maps

Public, versioned **land-cover grids** for My Travel Diary 2D and 3D. No travel logs, GPS tracks or user media are stored here.

[Latest release index](https://github.com/HyeokjaeKwon26/My-Travel-Diary-Maps/releases/latest/download/manifest.json) · [Source land cover](https://doi.org/10.5281/zenodo.8338928) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

## Using the grids

The APK contains a 0.1° overview (3,600 × 1,800). For finer detail, read the index, then fetch only matching files under `releases/download/{version}/{key}.gz`. Check compressed size and SHA-256 before inflating. Tiles with no changes from the overview are omitted. Region IDs use zero-padded north-to-south rows 00–17 and west-to-east columns 00–35. Each 10° tile starts at 90 − row × 10 latitude, −180 + column × 10 longitude. Wrap at the date line. Values are row-major unsigned bytes with the northwestern cell first. Detail has 120 cells per degree, approximately 0.93 km north to south.

Codes 0 through 12 represent unknown, water, evergreen needleleaf, evergreen broadleaf, deciduous forest, mixed woodland, shrubland, grassland or savanna, cropland, developed land, bare ground, ice or snow and wetland.

## Data credits and limitations

Land-cover grids including the APK overview are adapted from Rolf Simoes / OpenGeoHub, MODIS MCD12Q1 v061 IGBP 2021 mosaic, [Zenodo](https://doi.org/10.5281/zenodo.8338928). Reprojected source classes are grouped and downsampled. South of 62° S the [Natural Earth](https://www.naturalearthdata.com/) public-domain land mask supplies a simplified polar ice proxy. Adapted grids are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Map classes represent broad surroundings and can miss narrow features.

The independent offline climate and elevation layers use [Beck et al. (2023)](https://doi.org/10.1038/s41597-023-02549-6), [1991–2020 climate normals and Köppen–Geiger](https://doi.org/10.6084/m9.figshare.21789074) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [NOAA ETOPO 2022](https://doi.org/10.25921/fd45-gt74). Data have been resampled and quantized. Seasons illustrate typical conditions for the recorded month, not observed weather.

## Rebuild

Use Python 3.12 with numpy, rasterio, pyshp, scipy and netCDF4. Run `python build_landcover.py`, `python manifest.py`, then `python build_climate.py`. Publish only the gzipped regional files listed in the index and manifest.json. Keep previous release assets intact. Copy the three gzip streams world.gz, zones.gz and normals.gz unchanged into each app’s assets/environment directory as world.bin, zones.bin and normals.bin. This preserves gzip framing through Android resource packaging. Include manifest.json as the offline index.
