
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,cx,y0,y1,hw,sc,bg):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop((max(0,cx-hw),y0,cx+hw,y1)); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
for k in ['japanese','european','chinese']:
    a=load(f'comp7_{k}.png')
    al=a[...,3]>20; rows=al[:80]; xs=np.where(rows.any(0))[0]; cx=(xs.min()+xs.max())//2
    top=np.where(al.any(1))[0][0]
    ts=[sh(a,cx,max(0,top-10),top+300,160,2,bg) for bg in [(255,0,255),(236,228,206),(20,22,30)]]
    o=Image.new('RGB',(sum(t.width+6 for t in ts),ts[0].height)); x=0
    for t in ts: o.paste(t,(x,0)); x+=t.width+6
    o.save(f'insp32_{k}.png'); print(k,cx,top)
