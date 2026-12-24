
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
for k,b in [('japanese',(150,30,330,300)),('european',(100,40,340,310)),('chinese',(100,50,320,310))]:
    c=load(f'comp15_{k}.png'); p=load(f'comp14_{k}.png'); w=np.load(f'p6_wa_{k}.npy').astype(np.uint8)
    x0,y0,x1,y1=b
    S=3
    ts=[comp(w,(255,0,255)),comp(p,(255,0,255)),comp(c,(255,0,255)),comp(c,(235,235,225)),comp(c,(20,20,25))]
    ims=[Image.fromarray(t[y0:y1,x0:x1]).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST) for t in ts]
    o=Image.new('RGB',(sum(i.width for i in ims)+40,ims[0].height),(128,128,128)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save(f'insp93_{k}.png')
