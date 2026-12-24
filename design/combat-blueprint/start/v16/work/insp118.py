
from PIL import Image
import numpy as np
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
def rs(arr):
    im=Image.fromarray(arr.astype(np.uint8)); s=600/im.height
    return np.asarray(im.resize((max(1,int(im.width*s)),600)))
L=lambda p: np.asarray(Image.open(p).convert('RGBA'))
rows=[]
for k in ['chinese','european','japanese']:
    a=L(f'comp17_{k}.png'); b=L(f'comp17d2_{k}.png')
    ys,xs=np.nonzero(a[...,3]>10)
    y0,y1=ys.min(),ys.max(); x0,x1=xs.min(),xs.max()
    cols=[]
    for im in (a,b):
        crop=im[max(0,y0-3):y1+3, max(0,x0-3):x1+3]
        cols += [rs(comp(crop,(255,0,255))), rs(comp(crop,(235,235,225))), rs(comp(crop,(20,20,25)))]
    rows.append(np.concatenate(cols,1))
W=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=128) for r in rows]
o=np.concatenate(rows,0); print(o.shape)
Image.fromarray(o.astype(np.uint8)).save('insp118.png')
