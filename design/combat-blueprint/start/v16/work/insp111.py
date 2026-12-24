
from PIL import Image
import numpy as np
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
rows=[]
for k in ['chinese','european']:
    v=np.asarray(Image.open(f'../../v15/chars/char_v15_{k}.png').convert('RGBA'))
    vp=np.concatenate([np.zeros((40,v.shape[1],4),np.uint8),v],0)
    w=np.load(f'p6_wa_{k}.npy').astype(np.uint8)
    c=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA'))
    print(k, vp.shape, w.shape, c.shape)
    ys,xs=np.nonzero(c[...,3]>10); top=ys.min()
    cols=np.nonzero((c[top:top+90,:,3]>10).any(0))[0]
    x0=max(0,cols.min()-10); x1=cols.max()+10
    cx=(x0+x1)//2
    sl=(slice(top-6,top+40), slice(cx-60,cx+70))
    row=np.concatenate([comp(x[sl],(235,235,225)) for x in (vp,w,c)],1)
    rows.append(np.repeat(np.repeat(row,3,0),3,1))
Image.fromarray(np.concatenate(rows,0)).save('insp111.png')
