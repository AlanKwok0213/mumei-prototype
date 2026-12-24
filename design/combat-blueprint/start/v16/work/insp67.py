
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=3,bg=(236,228,206)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
box=(110,40,310,270)
ts=[sh(load('comp9_european.png'),box),sh(load('comp12_european.png'),box),sh(load('comp12b_european.png'),box)]
o=Image.new('RGB',(sum(t.width+4 for t in ts),ts[0].height)); x=0
for t in ts: o.paste(t,(x,0)); x+=t.width+4
o.save('insp67_eu.png')
