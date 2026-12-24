
from PIL import Image, ImageDraw
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
for k in ['japanese','european','chinese']:
    v=load(R+f'v15/chars/char_v15_{k}.png')
    a=v[...,3]; ys,xs=np.where(a>10)
    print(k,v.shape,'bbox',xs.min(),xs.max(),ys.min(),ys.max())
tiles=[]
for k in ['japanese','european','chinese']:
    v=load(R+f'v15/chars/char_v15_{k}.png')
    tiles.append(Image.fromarray(comp(v,(255,0,255))[:330]).resize((v.shape[1]*2,660),Image.NEAREST))
    tiles.append(Image.fromarray(comp(v,(235,235,225))[:330]).resize((v.shape[1]*2,660),Image.NEAREST))
W=sum(t.width for t in tiles)
o=Image.new('RGB',(W,660)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width
o.save('insp80.png'); print(o.size)
