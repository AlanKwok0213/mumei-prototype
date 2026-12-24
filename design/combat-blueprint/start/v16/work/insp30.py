
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
for k in ['japanese','european','chinese']:
    v=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
    c=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
    vp=np.zeros_like(c); vp[40:]=v
    d=np.abs(c-vp).sum(2)>12
    rows=np.where(d.any(1))[0]
    print(k,'changed rows',rows.min(),rows.max(), 'changed px',d.sum())
    # per band
    for y0 in range(0,c.shape[0],60):
        print('   ',y0, d[y0:y0+60].sum())
