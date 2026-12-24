
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
for k,b in [('japanese',(150,30,330,300)),('european',(100,40,340,310)),('chinese',(100,50,320,310))]:
    c=load(f'comp14_{k}.png').astype(float); w=np.load(f'p6_wa_{k}.npy').astype(float)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    vc=comp(vp.astype(np.uint8),(255,0,255)).astype(float); wc=comp(w.astype(np.uint8),(255,0,255)).astype(float)
    ov=(0.5*vc+0.5*wc).astype(np.uint8)
    x0,y0,x1,y1=b
    S=3
    ts=[ov,comp(c.astype(np.uint8),(255,0,255))]
    ims=[Image.fromarray(t[y0:y1,x0:x1]).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST) for t in ts]
    o=Image.new('RGB',(sum(i.width for i in ims)+10,ims[0].height),(128,128,128)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save(f'insp90_{k}.png')
