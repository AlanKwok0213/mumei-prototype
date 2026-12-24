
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
    ys,xs=np.nonzero(c[...,3]>10); top=ys.min()
    cols=np.nonzero((c[top:top+90,:,3]>10).any(0))[0]
    sl=(slice(top-5,top+90), slice(max(0,cols.min()-10),cols.max()+10))
    row=[comp(x[sl],(235,235,225)) for x in (vp,w,c)]
    row=np.concatenate(row,1); row=np.repeat(np.repeat(row,2,0),2,1)
    rows.append(row)
W=max(r.shape[1] for r in rows)
rows=[np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=128) for r in rows]
Image.fromarray(np.concatenate(rows,0)).save('insp109.png')
