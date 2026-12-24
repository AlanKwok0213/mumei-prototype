
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
for k,cur,b in [('japanese','comp11_japanese.png',(150,40,330,300)),('european','comp13_european.png',(100,40,330,300)),('chinese','comp9_chinese.png',(100,40,320,300))]:
    c=load(cur); w=np.load(f'p6_wa_{k}.npy').astype(np.uint8)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    x0,y0,x1,y1=b
    ts=[comp(vp,(255,0,255)),comp(w,(255,0,255)),comp(c,(255,0,255)),comp(c,(235,235,225))]
    ims=[Image.fromarray(t[y0:y1,x0:x1]).resize(((x1-x0)*3,(y1-y0)*3),Image.NEAREST) for t in ts]
    o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(f'insp82_{k}.png')
