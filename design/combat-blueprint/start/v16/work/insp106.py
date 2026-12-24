
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA'))
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
def head(c,pad):
    h,w=c.shape[:2]
    ys,xs=np.nonzero(c[...,3]>10)
    top=ys.min(); cx=(xs[ys<ys.min()+150]).mean()
    x0=int(max(0,cx-170)); x1=int(min(w,cx+170))
    return c[max(0,top-pad):top-pad+340, x0:x1]
rows=[]
for k in ['japanese','european','chinese']:
    a=head(load(f'../../v13/chars/char_v13_{k}.png'),10)
    b=head(load(f'comp16_{k}.png'),10)
    hh=min(a.shape[0],b.shape[0]); ww=max(a.shape[1],b.shape[1])
    def pw(x):
        o=np.zeros((hh,ww,4),np.uint8); o[:,:x.shape[1]]=x[:hh]; return o
    a=pw(a); b=pw(b)
    rows.append(np.concatenate([comp(a,(235,235,225)),comp(b,(235,235,225))],1))
o=np.concatenate(rows,0)
Image.fromarray(o).save('insp106.png'); print(o.shape)
