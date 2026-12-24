
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=3,bg=(236,228,206)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
box=(100,20,340,330)
ts=[sh(load('comp9_japanese.png'),box),sh(load('comp11_japanese.png'),box),sh(load('comp11_japanese.png'),box,bg=(255,0,255))]
o=Image.new('RGB',(sum(t.width+4 for t in ts),ts[0].height)); x=0
for t in ts: o.paste(t,(x,0)); x+=t.width+4
o.save('insp63_jp.png')
c=load('comp7_european.png')
v=load('/workspace/mumei-combat-blueprint/start/v15/chars/char_v15_european.png')
print(c.shape)
