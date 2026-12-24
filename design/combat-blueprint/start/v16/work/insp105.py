
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA'))
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
rows=[]
for k in ['japanese','european','chinese']:
    c=load(f'comp16_{k}.png'); h,w=c.shape[:2]
    ys,xs=np.nonzero(c[...,3]>10)
    top=ys.min(); cx=(xs[ys<ys.min()+150]).mean()
    x0=int(max(0,cx-170)); x1=int(min(w,cx+170))
    crop=c[top-10:top+330, x0:x1]
    rows.append(np.concatenate([comp(crop,(255,0,255)),comp(crop,(235,235,225)),comp(crop,(20,20,25))],1))
o=np.concatenate(rows,0)
Image.fromarray(o).save('insp105.png'); print(o.shape)
