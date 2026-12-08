"""Run after build_landcover.py. Omit tiles identical to the bundled grid."""
from pathlib import Path
import gzip,hashlib,json,numpy as np
out=Path('out')
world=np.frombuffer(gzip.decompress((out/'world.gz').read_bytes()),dtype=np.uint8).reshape(1800,3600)
packs={}
for p in sorted(out.glob('t??_??.gz')):
    row,col=map(int,p.stem[1:].split('_'))
    data=p.read_bytes()
    cells=np.frombuffer(gzip.decompress(data),dtype=np.uint8).reshape(1200,1200)
    coarse=world[row*100:row*100+100,col*100:col*100+100]
    if not np.all(cells.reshape(100,12,100,12)==coarse[:,None,:,None]):
        packs[p.stem]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
report={'schema':1,'version':'world-v1.0.0','pixelsPerDegree':120,'packs':packs}
(out/'manifest.json').write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
print(len(packs),sum(p['bytes'] for p in packs.values()))
