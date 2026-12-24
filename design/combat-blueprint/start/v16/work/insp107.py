
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA'))
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
outs=[]
for k in ['european','chinese','japanese']:
    c=load(f'comp16_{k}.png')
    ys,xs=np.nonzero(c[...,3]>10)
    top=ys.min()
    crop=c[top-5:top+90]
    cols=np.nonzero((crop[...,3]>10).any(0))[0]
    crop=crop[:, max(0,cols.min()-10):cols.max()+10]
    im=np.concatenate([comp(crop,(255,0,255)),comp(crop,(235,235,225))],1)
    im=np.repeat(np.repeat(im,2,0),2,1)
    outs.append(im)
    print(k,im.shape)
W=max(o.shape[1] for o in outs)
outs=[np.pad(o,((0,4),(0,W-o.shape[1]),(0,0)),constant_values=128) for o in outs]
Image.fromarray(np.concatenate(outs,0)).save('insp107.png')
