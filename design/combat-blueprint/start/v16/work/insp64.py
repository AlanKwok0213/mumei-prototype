
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=4,bg=(236,228,206)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
R='/workspace/mumei-combat-blueprint/start/'
v=load(R+'v15/chars/char_v15_japanese.png'); vp=np.zeros_like(load('comp6_japanese.png')); vp[40:]=v
box=(140,60,230,200)
ts=[sh(vp,box),sh(np.load('p6_wa_japanese.npy'),box),sh(load('comp11_japanese.png'),box)]
o=Image.new('RGB',(sum(t.width+4 for t in ts),ts[0].height)); x=0
for t in ts: o.paste(t,(x,0)); x+=t.width+4
o.save('insp64_jp.png')
