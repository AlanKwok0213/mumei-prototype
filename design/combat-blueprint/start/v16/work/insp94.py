
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
jobs=[('jp','japanese',(150,40,330,290)),('eu','european',(100,40,340,310)),('cn','chinese',(100,50,320,310))]
for nm,k,b in jobs:
    c=load(f'comp15_{k}.png')
    x0,y0,x1,y1=b
    S=4
    ts=[comp(c,(255,0,255)),comp(c,(235,235,225)),comp(c,(20,20,25))]
    ims=[Image.fromarray(t[y0:y1,x0:x1]).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST) for t in ts]
    o=Image.new('RGB',(sum(i.width for i in ims)+20,ims[0].height),(128,128,128)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save(f'insp94_{nm}.png')
