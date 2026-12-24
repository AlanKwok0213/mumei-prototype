
from PIL import Image
import numpy as np, cv2
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
rows=[]
for k in ['chinese','european']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    c=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA')).astype(int)
    ys,xs=np.nonzero(c[...,3]>10); top=ys.min()
    band=np.zeros(c.shape[:2],bool); band[max(0,top-10):top+70]=True
    d=(np.abs(w-c).sum(2)>60)&band
    vis=comp(c,(235,235,225)); vis[d]=[255,0,0]
    cols=np.nonzero((c[top:top+90,:,3]>10).any(0))[0]
    sl=(slice(top-10,top+80), slice(max(0,cols.min()-10),cols.max()+10))
    row=np.concatenate([comp(c[sl],(235,235,225)),vis[sl]],1)
    rows.append(np.repeat(np.repeat(row,2,0),2,1))
    print(k,'top',top,'diff in band',d.sum())
W=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=128) for r in rows]
Image.fromarray(np.concatenate(rows,0)).save('insp113.png')
