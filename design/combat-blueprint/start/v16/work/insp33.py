
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=3,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
for k,box in [('european',(170,40,330,300)),('chinese',(140,50,310,310))]:
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(load(f'comp7_{k}.png')); vp[40:]=v
    ts=[sh(vp,box),sh(load(f'comp6_{k}.png'),box),sh(load(f'comp7_{k}.png'),box),sh(np.load(f'p6_wa_{k}.npy'),box)]
    o=Image.new('RGB',(sum(t.width+6 for t in ts),ts[0].height)); x=0
    for t in ts: o.paste(t,(x,0)); x+=t.width+6
    o.save(f'insp33_{k}.png')
