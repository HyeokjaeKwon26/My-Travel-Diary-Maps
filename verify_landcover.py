"""Verify all output grids, gzip checksums and representative land-cover classes."""
import gzip
from pathlib import Path

import numpy as np

OUT = Path("out")


def read(name, shape):
    return np.frombuffer(gzip.decompress((OUT / name).read_bytes()), dtype=np.uint8).reshape(shape)


def verify():
    world = read("world.gz", (1800, 3600))
    assert world.max() == 12
    counts = np.zeros(256, dtype=np.int64)
    assert len(list(OUT.glob("t??_??.gz"))) == 648
    for row in range(18):
        for col in range(36):
            tile = read(f"t{row:02}_{col:02}.gz", (1200, 1200))
            counts += np.bincount(tile.ravel(), minlength=256)
    print("Class frequencies", counts[:13])
    assert not counts[13:].any()
    assert counts.sum() == 43200 * 21600
    assert counts[1:13].min() > 0
    for location, lat, lon, expected in [
        ("Seoul", 37.57, 126.98, 9), ("Sahara", 25, 15, 10),
        ("Amazon", -5, -60, 3), ("Pacific", 25, -140, 1),
        ("Greenland", 75, -42, 11), ("South Pole", -89.9, 0, 11),
        ("Southern Ocean", -65, 90, 1), ("Sydney", -33.87, 151.2, 9),
    ]:
        y, x = int((90 - lat) * 120), int((180 + lon) * 120)
        tile = read(f"t{y // 1200:02}_{x // 1200:02}.gz", (1200, 1200))
        actual = tile[y % 1200, x % 1200]
        print(location, "detail", actual, "coarse", world[y // 12, x // 12])
        assert actual == expected, location


if __name__ == "__main__":
    verify()
