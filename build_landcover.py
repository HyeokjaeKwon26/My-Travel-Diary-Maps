"""Build Traveler's world.gz and 648 regional land-cover grids from public sources."""
import gzip
import hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import shutil

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.windows import Window
import shapefile

RAW = Path("raw")
OUT = Path("out")
PPD = 120
SIZE = 10 * PPD
MODIS = "https://zenodo.org/records/8338928/files/lc_mcd12q1v061.t1_c_500m_s_20210101_20211231_go_epsg.4326_v20230818.tif?download=1"
LAND = "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip"
# Index is LC_Type1 (IGBP). Both savanna classes are grouped with grassland.
LUT = np.zeros(256, dtype=np.uint8)
LUT[1:18] = [2, 3, 4, 4, 5, 6, 6, 7, 7, 7, 12, 8, 9, 8, 11, 10, 1]


def fetch(name, url, sha):
    path = RAW / name
    if not path.exists():
        temp = path.with_suffix(".part")
        with urlopen(url, timeout=180) as src, temp.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        temp.replace(path)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(f"Source checksum mismatch: {path}")
    return path


def save(name, data):
    path = OUT / name
    with path.open("wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f,
                                            compresslevel=6, mtime=0) as stream:
        stream.write(data.tobytes())


def aggregate(data):
    """Modal class of each 2x2 block. Prefer the first sample in row order for ties."""
    a, b = data[::2, ::2], data[::2, 1::2]
    c, d = data[1::2, ::2], data[1::2, 1::2]
    return np.where((a == b) | (a == c) | (a == d), a,
                    np.where((b == c) | (b == d), b, np.where(c == d, c, a)))


def write_tile(row, col, tile):
    save(f"t{row:02}_{col:02}.gz", tile)
    # Collapse 12x12 pixels to each 0.1-degree cell. Lower class wins ties.
    blocks = tile.reshape(100, 12, 100, 12)
    counts = np.stack([(blocks == k).sum(axis=(1, 3), dtype=np.uint8) for k in range(13)])
    return counts.argmax(axis=0).astype(np.uint8)


def build():
    RAW.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    source = fetch("modis.tif", MODIS, "2f3d30048f1d02394a5564c05c7011ffd0b087a676796b7d1f149cbc6325d764")
    coast = fetch("land.zip", LAND, "e547d749445eaa0964aba76738090ec88f5e63c4585122170f98c67a7ea922dc")
    with shapefile.Reader(str(coast)) as sf:
        land = rasterize([s.__geo_interface__ for s in sf.iterShapes()],
                         out_shape=(180 * PPD, 360 * PPD), dtype="uint8",
                         transform=from_origin(-180, 90, 1 / PPD, 1 / PPD))
    world = np.empty((1800, 3600), dtype=np.uint8)
    with rasterio.open(source) as src, ThreadPoolExecutor(max_workers=5) as pool:
        assert src.crs.to_epsg() == 4326 and src.width == 86400
        assert abs(src.transform.a - 1 / 240) < 1e-8 and abs(src.transform.e + 1 / 240) < 1e-8
        assert src.bounds.left == -180
        offset = round((90 - src.bounds.top) * 240)
        for row in range(18):
            start = row * SIZE
            y0 = 2 * start - offset
            lo, hi = max(0, y0), min(src.height, y0 + 2 * SIZE)
            data = np.zeros((2 * SIZE, src.width), dtype=np.uint8)
            if hi > lo:
                window = Window(0, lo, src.width, hi - lo)
                data[lo - y0:hi - y0] = LUT[src.read(1, window=window)]
            strip = aggregate(data)
            mask = land[start:start + SIZE]
            # Unknown/open ocean in MODIS is water only outside mapped land.
            strip[(strip == 0) & (mask == 0)] = 1
            south = max(0, (90 + 62) * PPD - start)
            if south < SIZE:
                # Antarctica is missing in the mosaic. Use an explicit polar proxy.
                strip[south:] = np.where(mask[south:], 11, 1)
            tasks = [pool.submit(write_tile, row, c, strip[:, c * SIZE:(c + 1) * SIZE])
                     for c in range(36)]
            world[row * 100:(row + 1) * 100] = np.hstack([f.result() for f in tasks])
            print(f"{row + 1}/18", flush=True)
    save("world.gz", world)


if __name__ == "__main__":
    build()
