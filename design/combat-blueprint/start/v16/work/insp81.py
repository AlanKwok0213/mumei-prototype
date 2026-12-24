
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
tiles=[]
for k in ['japanese','european','chinese']:
    v=load(R+f'v13/chars/char_v13_{k}.png')
    a=v[...,3]; ys,xs=np.where(a>10)
    print(k,v.shape,'bbox',xs.min(),xs.max(),ys.min(),ys.max())
    tiles.append(Image.fromarray(np.concatenate([comp(v,(255,0,255)),comp(v,(235,235,225)),comp(v,(20,20,25))],1)))
H=max(t.height for t in tiles); W=sum(t.width for t in tiles)
o=Image.new('RGB',(W,H)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width
o.thumbnail((2400,1600))
o.save('insp81.png'); print(o.size)
