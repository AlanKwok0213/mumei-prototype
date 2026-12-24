
from PIL import Image
import numpy as np
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
L=lambda p: np.asarray(Image.open(p).convert('RGBA'))
rows=[]
for k in ['chinese','european','japanese']:
    b=L(f'comp17d2_{k}.png')
    ys,xs=np.nonzero(b[...,3]>10); top=ys.min()
    cols=np.nonzero((b[top:top+120,:,3]>10).any(0))[0]
    # left edge strip and right edge strip
    for x0,x1 in [(cols.min()-6, cols.min()+40),(cols.max()-40, cols.max()+6)]:
        sl=(slice(top+20,top+200), slice(max(0,x0),x1))
        row=np.concatenate([comp(b[sl],(235,235,225)),comp(b[sl],(20,20,25)),comp(b[sl],(255,0,255))],1)
        rows.append(np.repeat(np.repeat(row,2,0),2,1))
W=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=128) for r in rows]
Image.fromarray(np.concatenate(rows,0).astype(np.uint8)).save('insp120.png')
