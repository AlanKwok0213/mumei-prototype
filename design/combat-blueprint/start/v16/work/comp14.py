
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def outerbg_of(al):
    bg=(al<10).astype(np.uint8)
    n,lab=cv2.connectedComponents(bg)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))); border.discard(0)
    return np.isin(lab,list(border))
for k,cur in [('japanese','comp11_japanese.png'),('european','comp13_european.png'),('chinese','comp9_chinese.png')]:
    c=load(cur).copy()
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    al=c[...,3]
    outer=outerbg_of(al)
    near=cv2.dilate(outer.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    fix=(al<250)&~near
    # colour: if v15 opaque there use v15 colour, else keep
    usev=fix&(vp[...,3]>=250)
    c[usev,:3]=vp[usev,:3]
    rest=fix&~usev
    # for rest, take nearest opaque non-bg pixel colour if current alpha low
    c[fix,3]=255
    # chinese eye restore
    if k=='chinese':
        yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]]
        box=(yy>=150)&(yy<=180)&(xx>=230)&(xx<=262)
        d=box&(np.abs(c-vp).sum(2)>12)&(vp[...,3]>=250)
        print('cn eye restore',d.sum())
        c[d]=vp[d]
    Image.fromarray(c.astype(np.uint8),'RGBA').save(f'comp14_{k}.png')
    print(k,'fixed',fix.sum(),'usev',usev.sum())
