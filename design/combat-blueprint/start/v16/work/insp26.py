
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=5,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.NEAREST)
v=load(R+'v15/chars/char_v15_european.png'); c=load('comp6_european.png'); wa=np.load('p6_wa_european.npy')
vp=np.zeros_like(c); vp[40:]=v
box=(215,70,275,125)
ts=[sh(vp,box),sh(c,box),sh(wa,box)]
o=Image.new('RGB',(sum(t.width+6 for t in ts),ts[0].height)); x=0
for t in ts: o.paste(t,(x,0)); x+=t.width+6
o.save('insp26.png')
for y in range(86,112,3):
    print(y, [ (c[y,x].tolist(), vp[y,x].tolist(), wa[y,x].astype(int).tolist()) for x in range(240,252,4)])
