
from PIL import Image
import numpy as np
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
L=lambda p: np.asarray(Image.open(p).convert('RGBA'))
rows=[]
for k in ['chinese','european','japanese']:
    a=L(f'comp17_{k}.png'); b=L(f'comp17d2_{k}.png')
    ys,xs=np.nonzero(a[...,3]>10); top=ys.min()
    cols=np.nonzero((a[top:top+120,:,3]>10).any(0))[0]
    sl=(slice(max(0,top-8),top+300), slice(max(0,cols.min()-8),cols.max()+8))
    row=np.concatenate([comp(a[sl],(235,235,225)),comp(b[sl],(235,235,225)),comp(b[sl],(20,20,25)),comp(b[sl],(255,0,255))],1)
    rows.append(row)
W=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=128) for r in rows]
Image.fromarray(np.concatenate(rows,0).astype(np.uint8)).save('insp119.png')
