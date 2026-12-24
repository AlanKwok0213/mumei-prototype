
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
jobs=[('jp_top','japanese','comp15_japanese.png',(180,45,300,95)),
      ('jp_left','japanese','comp15_japanese.png',(150,90,215,250)),
      ('eu_chin','european','comp15_european.png',(170,180,290,270)),
      ('eu_right','european','comp15_european.png',(250,60,330,230)),
      ('cn_edge','chinese','comp15_chinese.png',(120,50,320,130)),
      ('cn_right','chinese','comp15_chinese.png',(220,90,300,250))]
for nm,k,f,b in jobs:
    c=load(f); w=np.load(f'p6_wa_{k}.npy').astype(np.uint8)
    x0,y0,x1,y1=b
    S=6
    ts=[comp(w,(255,0,255)),comp(c,(255,0,255)),comp(c,(235,235,225))]
    ims=[Image.fromarray(t[y0:y1,x0:x1]).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST) for t in ts]
    o=Image.new('RGB',(sum(i.width for i in ims)+20,ims[0].height),(128,128,128)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save(f'insp95_{nm}.png')
