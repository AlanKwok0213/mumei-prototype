
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,frac=0.25,hgt=380,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop((0,0,b.width,int(b.height*frac))); return c.resize((int(c.width*hgt/c.height),hgt),Image.LANCZOS)
for k in ['japanese','european','chinese']:
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros((v.shape[0]+40,)+v.shape[1:],int); vp[40:]=v
    ts=[sh(vp), sh(np.load(f'p6_wa_{k}.npy')), sh(load(f'comp6_{k}.png')), sh(load(f'comp7_{k}.png'))]
    o=Image.new('RGB',(sum(t.width+4 for t in ts),380)); x=0
    for t in ts: o.paste(t,(x,0)); x+=t.width+4
    o.save(f'insp40_{k}.png')
