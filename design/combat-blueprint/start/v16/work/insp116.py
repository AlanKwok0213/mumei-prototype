
from PIL import Image
import numpy as np
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
rows=[]
for k in ['chinese','european','japanese']:
    a=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA'))
    b=np.asarray(Image.open(f'comp17df_{k}.png').convert('RGBA'))
    ys,xs=np.nonzero(a[...,3]>10); top=ys.min()
    cols=np.nonzero((a[top:top+90,:,3]>10).any(0))[0]
    sl=(slice(top-8,top+115), slice(max(0,cols.min()-10),cols.max()+10))
    row=np.concatenate([comp(a[sl],(235,235,225)),comp(b[sl],(235,235,225)),comp(b[sl],(255,0,255))],1)
    rows.append(np.repeat(np.repeat(row,2,0),2,1))
W=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=128) for r in rows]
Image.fromarray(np.concatenate(rows,0)).save('insp116.png')
