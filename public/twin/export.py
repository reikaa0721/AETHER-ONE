"""Regenerate web asset from the film's hub.py. Run from repository root."""
from pathlib import Path
import inspect
import gzip
import sys
import numpy as np
from PIL import Image

output = Path(__file__).resolve().parent
sys.path.insert(0, str(output.parents[1]))
import hub

# Tag each sweep/box as it is built. This preserves even very small mechanical parts
# when separating the upper and lower shells during the exploded view.
source = inspect.getsource(hub.build)
for marker, tag in [
    ('    # Axial', '0'),
    ('    band(.331', '1'),
    ('        for y,h,r,m', '2 if k==1 else 3'),
    ('    # Twin', '4'),
    ('        ring([(6.57', '5'),
    ('            y0=.29', '6 if k==1 else 7'),
    ('        for t in np.arange(72)', '5'),
    ('    # Six', '8'),
    ('        for y in (-2.13', '9 if k==1 else 10'),
]:
    assert marker in source
    source = source.replace(marker, ' '*(len(marker)-len(marker.lstrip()))+'tag = '+tag+'\n'+marker)

source = source.replace('M,U,V),-1)', 'M,U,V,tag),-1)').replace('-1,9','-1,10').replace('3,9)', '3,10)')
g = dict(vars(hub))
exec(source, g)
m = g['build']()
assert np.array_equal(m[:,:9],hub.build())
# Save indexed array for uncompressed zero-copy upload, with one extra tag per vertex
vertices, ids = np.unique(m,axis=0,return_inverse=True)
payload = np.uint32([len(vertices),len(ids)]).tobytes()+vertices.astype('<f4').tobytes()+ids.astype('<u4').tobytes()
(output/'meridian.dat').write_bytes(gzip.compress(payload, compresslevel=9, mtime=0))
print('Vertices',vertices.shape,'indices',ids.shape)
print('Groups',np.unique(m[:,9],return_counts=True))
rgba=hub.Hub().draw(30,4000,1460)
im=Image.fromarray(rgba).crop((1440,0,3840,1460))
im.thumbnail((1280,900))
im.save(output/'offline.webp',quality=91,method=5)
