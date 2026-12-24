
from PIL import Image
import numpy as np, cv2
from scipy import ndimage
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k,cur in [('japanese','comp11_japanese.png'),('european','comp13_european.png'),('chinese','comp9_chinese.png')]:
    c=load(cur); w=np.load(f'p6_wa_{k}.npy').astype(int)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    sil=(c[...,3]>20)|(w[...,3]>20)
    filled=ndimage.binary_fill_holes(sil)
    inner=cv2.erode(filled.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    semi=inner&(c[...,3]<250)
    print(k,'inner semi',semi.sum(),'alpha0 inner',(inner&(c[...,3]<20)).sum())
    # components
    n,lab,st,_=cv2.connectedComponentsWithStats(semi.astype(np.uint8))
    order=np.argsort(-st[1:,4])[:8]+1
    for i in order:
        print('   comp',st[i].tolist())
    # v15 opaque but cur semi
    print('  v15 opaque & cur semi inner', (inner&(vp[...,3]>250)&(c[...,3]<250)).sum())
