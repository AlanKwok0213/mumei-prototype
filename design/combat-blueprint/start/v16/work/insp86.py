
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
for k,b in [('japanese',(150,40,330,300)),('european',(100,40,330,300)),('chinese',(100,40,320,300))]:
    c=load(f'comp14_{k}.png')
    x0,y0,x1,y1=b
    ts=[comp(c,(255,0,255)),comp(c,(235,235,225)),comp(c,(20,20,25))]
    ims=[Image.fromarray(t[y0:y1,x0:x1]).resize(((x1-x0)*3,(y1-y0)*3),Image.NEAREST) for t in ts]
    o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(f'insp86_{k}.png')
