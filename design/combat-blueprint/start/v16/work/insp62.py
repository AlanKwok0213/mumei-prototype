
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=3,bg=(236,228,206)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
box=(100,20,340,330)
for k,p in [('japanese','comp9_japanese.png'),('european','comp9_european.png'),('chinese','comp9_chinese.png')]:
    ts=[sh(load(p),box,bg=(236,228,206)),sh(load(p),box,bg=(255,0,255)),sh(load(p),box,bg=(20,20,24))]
    o=Image.new('RGB',(sum(t.width+4 for t in ts),ts[0].height)); x=0
    for t in ts: o.paste(t,(x,0)); x+=t.width+4
    o.save(f'insp62_{k}.png')
