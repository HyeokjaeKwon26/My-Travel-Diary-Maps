"""Python 3.12 + numpy, scipy, rasterio, netCDF4. Run from the checkout root."""
from pathlib import Path
import gzip, hashlib, urllib.request, zipfile
import netCDF4, numpy as np, rasterio
from scipy.ndimage import distance_transform_edt
from rasterio.enums import Resampling

raw=Path('inputs')
out=Path('out')
raw.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)

def fetch(path, url, sha):
    p=raw/path
    if not p.exists():
        urllib.request.urlretrieve(url,p)
    with p.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==sha, p
    return p

def save(name, *arrays):
    with (out/name).open('wb') as f, gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=6) as stream:
        for x in arrays: stream.write(x.tobytes())

def coastal_values(a, null, distance):
    # Very small islands and coasts can be absent at the target resolution.
    mask = a==null
    d,idx=distance_transform_edt(mask,return_indices=True)
    sel=mask & (d<=distance)
    a[sel]=a[idx[0][sel],idx[1][sel]]

with rasterio.open(fetch('koppen.tif','https://data.naturalcapitalalliance.stanford.edu/download/global/koppen_geiger_climatezones/koppen_geiger_climatezones_1991_2020_1km.tif','3b5a7ddda98e501d7045a7dc35951d22b486630aee4ac015dde04e0d1216a9d0')) as src:
    assert src.bounds==(-180,-90,180,90)
    climate=src.read(1,out_shape=(1800,3600),resampling=Resampling.nearest)
    coastal_values(climate,0,2)
with rasterio.open(fetch('etopo.tif','https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/60s/60s_surface_elev_gtif/ETOPO_2022_v1_60s_N90W180_surface.tif','9d27d4b8ea8e76977e2988bca667d7c8fa68b927355feffcddd6b4875a7fd08e')) as src:
    assert src.bounds==(-180,-90,180,90)
    mean=src.read(1,out_shape=(1800,3600),resampling=Resampling.average)
    height=np.clip(np.rint(mean/32),0,255).astype('uint8')
save('zones.gz',climate,height)
with zipfile.ZipFile(fetch('months.zip','https://ndownloader.figshare.com/files/61012816','40e957d5085bb21ffdb3cbcda1f0fca4c75e2981a6a98ae48ea9fefc72e31c71')) as z:
    ds=netCDF4.Dataset('normals',memory=z.read('1991_2020/ensemble_mean_0p5.nc'))
    assert ds['lat'][0]==89.75 and ds['lon'][0]==-179.75 and list(ds['time'][:])==list(range(1,13))
    def months(key, mul, offset):
        values=np.ma.filled(ds[key][:],np.nan)
        grid=np.where(np.isfinite(values),np.clip(np.rint(values*mul)+offset,0,254),255).astype(np.uint8)
        for a in grid: coastal_values(a,255,2)
        return grid
    save('normals.gz',months('air_temperature',2,150),months('precipitation',.5,0))
    ds.close()
