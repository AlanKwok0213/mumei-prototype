
from PIL import Image
import numpy as np, os
os.makedirs('../chars',exist_ok=True)
for k in ['japanese','european','chinese']:
    a=np.asarray(Image.open(f'comp17d2_{k}.png').convert('RGBA')).copy()
    v=np.asarray(Image.open(f'../../v15/chars/char_v15_{k}.png').convert('RGBA'))
    # body identical to v15 below the neck area: keep v15 pixels where identical region
    out=a.copy()
    # find first row (v15 coords) from bottom where rows match
    d=(np.abs(a[40:].astype(int)-v.astype(int)).sum(2)>8)
    rows=np.nonzero(d.any(1))[0]
    last=rows.max()
    print(k,'last differing row (v15 coords)',last)
    # replace below last+3 with v15 exactly
    cut=last+3
    out[40+cut:]=v[cut:]
    out=out[:40+v.shape[0]]
    Image.fromarray(out,'RGBA').save(f'../chars/char_v16_{k}.png')
    print('  saved',out.shape, 'bottom rows dropped', a.shape[0]-(40+v.shape[0]))
