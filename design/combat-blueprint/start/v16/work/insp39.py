
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,frac=0.36,hgt=420,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop((0,0,b.width,int(b.height*frac))); return c.resize((int(c.width*hgt/c.height),hgt),Image.LANCZOS)
rows=[]
for k in ['japanese','european','chinese']:
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros((v.shape[0]+40,)+v.shape[1:],int); vp[40:]=v
    a=load(R+f'v13/chars/char_v13_{k}.png')
    rows.append([sh(vp), sh(a), sh(load(f'comp6_{k}.png')), sh(load(f'comp7_{k}.png'))])
W=sum(t.width+4 for t in rows[0]); H=sum(r[0].height+4 for r in rows)
o=Image.new('RGB',(W,H)); y=0
for r in rows:
    x=0
    for t in r: o.paste(t,(x,y)); x+=t.width+4
    y+=r[0].height+4
o.save('insp39.png')
